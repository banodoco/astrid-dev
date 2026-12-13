"""Matched OMP adapter for macOS. A dry probe never sends a prompt."""

import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time

HOME = Path.home().resolve()
MODELS = {
    "kimi": ("modal-kimi", "moonshotai/Kimi-K3.1-Pro"),
    "astra": ("replay-openai", "gpt-6.3-astra"),
}
TOOLS = ["read", "grep", "glob", "edit", "write"]
# OMP adds ast_edit when edit is selected (src/tools/index.ts).
FILE_TOOLS = TOOLS + ["ast_edit"]

CONFIG = """autoResume: false
retry:
  modelFallback: false
  usageAwareFallback: false
  fallbackChains:
    default: []
advisor:
  enabled: false
memories:
  enabled: false
mcp:
  enableProjectConfig: false
modelRoles:
  default: {model}
  smol: {model}
  slow: {model}
  plan: {model}
"""


def provider_config(arm):
    provider, model = MODELS[arm]
    if arm == "kimi":
        url = os.environ.get("REPLAY_MODAL_URL")
        if not url:
            text = (HOME / ".omp/agent/models.yml").read_text()
            block = re.search(r"(?ms)^  modal-kimi:\s*\n.*?(?=^  [^ \n]|\Z)", text)
            match = block and re.search(r"(?m)^    baseUrl: (\S+)\s*$", block[0])
            url = match[1] if match else ""
        if not re.fullmatch(r"https://[a-zA-Z0-9.-]+\.modal\.direct/v1", url):
            raise ValueError("Set REPLAY_MODAL_URL to the Modal Kimi v1 endpoint")
        api = "openai-completions"
    else:
        api, url = "openai-responses", "https://api.openai.com/v1"
    result = f"""providers:
  {provider}:
    baseUrl: {url}
    api: {api}
    apiKey: REPLAY_PROVIDER_KEY
    models:
      - id: {model}
        name: {model}
        input: [text, image]
        contextWindow: 262144
        reasoning: true
        thinking:
          mode: effort
          efforts: [low, medium, high]
          defaultLevel: high
"""
    if arm == "kimi":
        result += """        compat:
          supportsDeveloperRole: true
          supportsReasoningEffort: true
          reasoningContentField: reasoning_content
"""
    return result


def credential(arm):
    key = os.environ.get("OPENAI_API_KEY" if arm == "astra" else "REPLAY_MODAL_API_KEY")
    if arm == "kimi" and not key and (HOME / ".omp/agent/modal-key.py").is_file():
        key = subprocess.check_output(
            ["/usr/bin/python3", str(HOME / ".omp/agent/modal-key.py")],
            text=True,
            timeout=10,
        ).strip()
    if not key:
        raise RuntimeError(
            f"No {arm} credential. Check local setup before running a pair."
        )
    return key


def sandbox(home, source, live):
    roots = [
        "/System",
        "/usr",
        "/bin",
        "/sbin",
        "/dev",
        "/opt/homebrew",
        "/Library/Developer",
        "/private/etc",
        "/private/var/db",
        "/private/var/select",
        "/private/var/run",
        str(HOME / ".bun/bin"),
        str(HOME / ".bun/install/global"),
        str(source),
        str(home),
    ]

    def allow(op, paths):
        return (
            "(allow "
            + op
            + " "
            + " ".join("(subpath " + json.dumps(str(p)) + ")" for p in paths)
            + ")\n"
        )

    profile = '(version 1)\n(allow default)\n(deny file-read-data (with errno 2) (subpath "/Users") (subpath "/private/tmp") (subpath "/private/var/folders") (subpath "/Volumes"))\n(deny file-write*)\n'
    profile += allow("file-read-data", roots)
    profile += allow("file-write*", [source, home, "/dev/null", "/dev/tty"])
    if not live:
        profile += "(deny network-outbound)\n"
    return ["/usr/bin/sandbox-exec", "-p", profile]


def audit(path, arm, tools):
    PROVIDER, MODEL = MODELS[arm]
    reply = ""
    messages, bad_tools, malformed = [], set(), 0
    with path.open(errors="replace") as fp:
        for line in fp:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError:
                malformed += 1
                continue
            if event.get("type") == "tool_execution_start":
                tool = event.get("toolName")
                if tool not in tools:
                    bad_tools.add(str(tool))
            if event.get("type") != "message_end":
                continue
            msg = event.get("message", {})
            if msg.get("role") != "assistant":
                continue
            for part in msg.get("content", []):
                if (
                    isinstance(part, dict)
                    and part.get("type") == "toolCall"
                    and part.get("name") not in tools
                ):
                    bad_tools.add(str(part.get("name")))
            reply = "\n".join(
                c["text"]
                for c in msg.get("content", [])
                if isinstance(c, dict) and c.get("type") == "text"
            )
            messages.append(
                (
                    msg.get("provider"),
                    msg.get("model"),
                    msg.get("stopReason"),
                    msg.get("usage") or {},
                )
            )
    return dict(
        reply=reply,
        assistant_messages=len(messages),
        observed=sorted(set(str(p) + "/" + str(m) for p, m, _, _ in messages)),
        model_ok=bool(messages)
        and all((p, m) == (PROVIDER, MODEL) for p, m, _, _ in messages),
        unexpected_tools=sorted(bad_tools),
        malformed_lines=malformed,
        stop=messages[-1][2] if messages else None,
        tokens={
            k: sum((u.get(k) or 0) for _, _, _, u in messages)
            for k in ("input", "output", "cacheRead", "cacheWrite")
        },
    )


def run(arm, source, prompt, out, timeout, live, readonly=False):
    SELECTOR = "/".join(MODELS[arm])
    tools = TOOLS[:3] if readonly else TOOLS
    allowed = tools if readonly else FILE_TOOLS
    start = time.monotonic()
    LIMIT = timeout
    with tempfile.TemporaryDirectory(prefix="astrid-omp-") as tmp:
        home = Path(tmp).resolve()
        agent = home / ".omp/agent"
        agent.mkdir(parents=True)
        (agent / "config.yml").write_text(CONFIG.format(model=SELECTOR))
        (agent / "models.yml").write_text(provider_config(arm))
        omp = str(HOME / ".bun/bin/omp")
        env = dict(
            HOME=str(home),
            TMPDIR=str(home) + "/",
            PI_CODING_AGENT_DIR=str(agent),
            PATH=str(HOME / ".bun/bin")
            + ":/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin",
            LANG="en_US.UTF-8",
            NO_COLOR="1",
            REPLAY_PROVIDER_KEY="dry-run",
        )
        guard = sandbox(home, source, live)

        def local(cmd):
            return subprocess.run(
                guard + cmd,
                cwd=source,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=30,
            )

        if local(["/bin/cat", str(Path(__file__).resolve())]).returncode == 0:
            raise RuntimeError("Sandbox permitted a parent read")
        if local(["/bin/ls", str(source)]).returncode:
            raise RuntimeError("Sandbox denied source")
        settings = local([omp, "config", "list", "--json"])
        if settings.returncode:
            raise RuntimeError("OMP config lookup failed: " + settings.stderr[-800:])
        cfg = json.loads(settings.stdout)
        for setting in (
            "retry.modelFallback",
            "retry.usageAwareFallback",
            "autoResume",
            "memories.enabled",
            "mcp.enableProjectConfig",
            "advisor.enabled",
        ):
            if cfg[setting]["value"] is not False:
                raise RuntimeError("Unsafe setting: " + setting)
        catalog = local(
            [
                omp,
                "models",
                "find",
                MODELS[arm][1].split("/")[-1],
                "--no-extensions",
                "--json",
            ]
        )
        if catalog.returncode:
            raise RuntimeError("OMP models lookup failed: " + catalog.stderr[-800:])
        if not any(
            m["selector"] == SELECTOR and "high" in m["thinking"]
            for m in json.loads(catalog.stdout)["models"]
        ):
            raise RuntimeError("Exact model unavailable")
        args = [
            omp,
            "-p",
            "--mode",
            "json",
            "--cwd",
            str(source),
            "--no-session",
            "--model",
            SELECTOR,
            "--smol",
            SELECTOR,
            "--slow",
            SELECTOR,
            "--plan",
            SELECTOR,
            "--thinking",
            "high",
            "--no-prewalk",
            "--no-title",
            "--no-extensions",
            "--no-rules",
            "--no-skills",
            "--no-lsp",
            "--no-pty",
            "--tools",
            ",".join(tools),
            "--approval-mode",
            "write",
            "--max-time",
            f"{timeout}s",
        ]
        if not live:
            # Fail before any prompt. Validate tool resolution and session startup offline.
            probe = local(args + ["--tools", ",".join(tools + ["INVALID_TOOL_REPLAY"])])
            if "Unknown tool in --tools: INVALID_TOOL_REPLAY." not in probe.stderr:
                raise RuntimeError("Offline tool check failed: " + probe.stderr[-800:])
            help_run = local([omp, "--help"])
            if help_run.returncode or not all(
                x in help_run.stdout for x in args if x.startswith("-")
            ):
                raise RuntimeError("Unexpected OMP CLI")
            return dict(dry_run=True, selector=SELECTOR, tools=allowed)
        env["REPLAY_PROVIDER_KEY"] = credential(arm)
        metadata = dict(
            selector=SELECTOR,
            thinking="high",
            tools=allowed,
            cap_seconds=LIMIT,
            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
            started=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        )
        (out / "request.json").write_text(json.dumps(metadata, indent=2) + "\n")

        timed_out = False
        with (
            (out / "events.jsonl").open("xb") as events,
            (out / "stderr.log").open("xb") as stderr,
        ):
            proc = subprocess.Popen(
                guard + args + [prompt],
                stdin=subprocess.DEVNULL,
                stdout=events,
                stderr=stderr,
                cwd=source,
                env=env,
                start_new_session=True,
            )
            try:
                proc.wait(timeout=max(0, LIMIT - (time.monotonic() - start)))
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                timed_out = True
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
        metadata.update(
            returncode=proc.returncode,
            timeout=timed_out,
            elapsed_seconds=round(time.monotonic() - start, 1),
        )
        metadata.update(audit(out / "events.jsonl", arm, allowed))
        metadata["completed"] = bool(
            not proc.returncode
            and not timed_out
            and metadata["model_ok"]
            and not metadata["unexpected_tools"]
            and not metadata["malformed_lines"]
            and metadata["stop"] == "stop"
            and metadata["reply"].strip()
        )
        (out / "audit.json").write_text(json.dumps(metadata, indent=2) + "\n")
        (out / "events.jsonl").unlink()
        return metadata
