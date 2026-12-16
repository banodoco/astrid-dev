"""Isolated OMP replay for macOS and Linux. A dry probe sends no prompt.

Linux uses bubblewrap by default. REPLAY_OMP_IMAGE selects an already installed,
immutable Docker image with OMP and Bun on PATH. Only the candidate and a
disposable home are mounted. Live networking is for a dedicated worker host.
"""

import datetime
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import subprocess
import tempfile
import time

HOME = Path.home().resolve()
MODELS = {
    "kimi": ("modal-kimi", "moonshotai/Kimi-K3.1-Pro"),
    "astra": ("replay-openai", "gpt-6.3-astra"),
}
SUPPORTED = (*MODELS, "deepseek", "qwen")


def model_for(arm):
    if arm == "deepseek":
        return "modal-deepseek", "deepseek-ai/DeepSeek-V4.1-Flash-1214"
    if arm == "qwen":
        model = os.environ.get("REPLAY_OLLAMA_MODEL", "")
        if (
            not re.fullmatch(r"qwen[a-z0-9.-]*:[A-Za-z0-9._-]+", model)
            or "cloud" in model.lower()
        ):
            raise ValueError("Set REPLAY_OLLAMA_MODEL to an exact local Qwen tag")
        return "replay-ollama", model
    return MODELS[arm]


def _check_ollama(tag):
    # Never download models or delegate to an Ollama cloud model.
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=5)
    try:
        conn.request("GET", "/api/tags")
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("Cannot list local Ollama tags")
        tags = json.loads(response.read(1024 * 1024))["models"]
        if not any(
            row["name"] == tag
            and row.get("size", 0) > 0
            and not row.get("remote_host")
            and not row.get("remote_model")
            for row in tags
        ):
            raise RuntimeError("Requested Qwen tag is not installed locally")
    except (OSError, KeyError, TypeError, ValueError, http.client.HTTPException):
        raise RuntimeError(
            "Local Ollama unavailable or returned invalid tags"
        ) from None
    finally:
        conn.close()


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
    provider, model = model_for(arm)
    if arm == "qwen":
        return f"""providers:
  {provider}:
    baseUrl: http://127.0.0.1:11434/v1
    api: openai-completions
    apiKey: REPLAY_PROVIDER_KEY
    models:
      - id: {model}
        name: {model}
        input: [text]
        contextWindow: 32768
        maxTokens: 8192
        reasoning: false
        compat:
          supportsDeveloperRole: false
          supportsReasoningEffort: false
"""
    if arm in ("kimi", "deepseek"):
        variable = "REPLAY_MODAL_URL" if arm == "kimi" else "REPLAY_DEEPSEEK_URL"
        url = os.environ.get(variable)
        if not url:
            text = (HOME / ".omp/agent/models.yml").read_text()
            block = re.search(rf"(?ms)^  {provider}:\s*\n.*?(?=^  [^ \n]|\Z)", text)
            match = block and re.search(r"(?m)^    baseUrl: (\S+)\s*$", block[0])
            url = match[1] if match else ""
        if not re.fullmatch(r"https://[a-zA-Z0-9.-]+\.modal\.direct/v1", url):
            raise ValueError(f"Set {variable} to the Modal {arm} v1 endpoint")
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
    if arm == "deepseek":
        result += """        maxTokens: 65536
        cost:
          input: 0.25
          output: 1.0
          cacheRead: 0.005
          cacheWrite: 0
"""
    if arm in ("kimi", "deepseek"):
        result += """        compat:
          supportsDeveloperRole: true
          supportsReasoningEffort: true
          reasoningContentField: reasoning_content
"""
    return result


def credential(arm):
    if arm == "qwen":
        _check_ollama(model_for(arm)[1])
        return "ollama-local"
    key = os.environ.get("OPENAI_API_KEY" if arm == "astra" else "REPLAY_MODAL_API_KEY")
    if (
        arm in ("kimi", "deepseek")
        and not key
        and (HOME / ".omp/agent/modal-key.py").is_file()
    ):
        key = subprocess.check_output(
            [sys.executable, "-I", str(HOME / ".omp/agent/modal-key.py")],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=10,
        ).strip()
    if not key:
        raise RuntimeError(
            f"No {arm} credential. Check local setup before running a pair."
        )
    return key


def _docker_image():
    image = os.environ.get("REPLAY_OMP_IMAGE")
    if image is not None and not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise ValueError("REPLAY_OMP_IMAGE must be a local immutable image ID")
    return image


def omp_version():
    image = sys.platform == "linux" and _docker_image()
    if image:
        cmd = [
            "docker",
            "run",
            "--rm",
            "--pull=never",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--tmpfs",
            "/tmp",
            "--env",
            "HOME=/tmp",
            "--entrypoint=omp",
            image,
        ]
    else:
        cmd = [shutil.which("omp") or str(HOME / ".bun/bin/omp")]
    return subprocess.check_output(cmd + ["--version"], text=True, timeout=30).strip()


def _linux_sandbox(home, source, live):
    image = _docker_image()
    if image:
        docker = shutil.which("docker")
        if not docker:
            raise RuntimeError("Docker unavailable for REPLAY_OMP_IMAGE")
        # No shell interpolation or secrets in argv. Only the OMP process gets
        # the named credential at execution time. Never pull a mutable image.
        guard = [
            docker,
            "run",
            "--rm",
            "--pull=never",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=256",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "--name",
            home.name,
            "--workdir",
            str(source),
            "--network",
            "host" if live else "none",
        ]
        for path in (source, home):
            if "," in str(path):
                raise ValueError("Docker mount paths must not contain commas")
            guard.extend(["--mount", f"type=bind,src={path},dst={path}"])
        for name in (
            "HOME",
            "TMPDIR",
            "PI_CODING_AGENT_DIR",
            "LANG",
            "NO_COLOR",
            "REPLAY_PROVIDER_KEY",
        ):
            guard.extend(["--env", name])
        return guard + ["--entrypoint=", image]
    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise RuntimeError("Linux replay requires bubblewrap or REPLAY_OMP_IMAGE")
    guard = [
        bwrap,
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
    ]
    if live:
        guard.append("--share-net")
    for path in map(
        Path,
        (
            "/usr",
            "/bin",
            "/lib",
            "/lib64",
            "/etc/ssl",
            "/etc/hosts",
            "/etc/nsswitch.conf",
            "/etc/resolv.conf",
            "/etc/ld.so.cache",
            HOME / ".bun/bin",
            HOME / ".bun/install/global",
        ),
    ):
        if path.exists():
            guard.extend(["--ro-bind", str(path), str(path)])
    for path in (source, home):
        guard.extend(["--bind", str(path), str(path)])
    return guard + ["--chdir", str(source), "--"]


def sandbox(home, source, live):
    if sys.platform == "linux":
        return _linux_sandbox(home, source, live)
    if sys.platform != "darwin":
        raise RuntimeError("Unsupported replay sandbox")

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
    with path.open(errors="replace") as fp:
        return _audit_stream(fp, arm, tools)


def _audit_stream(fp, arm, tools):
    PROVIDER, MODEL = model_for(arm)
    reply = ""
    messages, bad_tools, malformed = [], set(), 0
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
            for k in ("input", "output", "cacheRead", "cacheWrite", "reasoningTokens")
        },
    )


def run(arm, source, prompt, out, timeout, live, readonly=False):
    source = source.resolve(strict=True)
    if live and out.resolve().is_relative_to(source):
        raise ValueError("Worker evidence must be outside the candidate")
    SELECTOR = "/".join(model_for(arm))
    thinking = "off" if arm == "qwen" else "high"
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
        docker = sys.platform == "linux" and _docker_image()
        omp = "omp" if docker else (shutil.which("omp") or str(HOME / ".bun/bin/omp"))
        bun = shutil.which("bun") or str(HOME / ".bun/bin/bun")
        env = dict(
            HOME=str(home),
            TMPDIR=str(home) + "/",
            PI_CODING_AGENT_DIR=str(agent),
            PATH=os.pathsep.join(
                [
                    str(Path(bun).parent),
                    str(HOME / ".bun/bin"),
                    "/opt/homebrew/bin",
                    "/usr/local/bin",
                    "/usr/bin",
                    "/bin",
                    "/usr/sbin",
                    "/sbin",
                ]
            ),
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
                model_for(arm)[1].split("/")[-1],
                "--no-extensions",
                "--json",
            ]
        )
        if catalog.returncode:
            raise RuntimeError("OMP models lookup failed: " + catalog.stderr[-800:])
        if not any(
            m["selector"] == SELECTOR
            and (thinking == "off" or thinking in m["thinking"])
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
            thinking,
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
            thinking=thinking,
            tools=allowed,
            cap_seconds=LIMIT,
            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
            started=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        )
        with (out / "request.json").open("x") as request:
            request.write(json.dumps(metadata, indent=2) + "\n")

        timed_out = False
        # Do not keep raw model, tool or error payloads in the results.
        with tempfile.TemporaryFile(mode="w+", errors="replace", dir=out) as events:
            proc = subprocess.Popen(
                guard + args + [prompt],
                stdin=subprocess.DEVNULL,
                stdout=events,
                stderr=subprocess.DEVNULL,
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
                if docker:
                    # Killing the client alone need not stop the container.
                    subprocess.run(
                        [guard[0], "rm", "-f", home.name],
                        env=env,
                        capture_output=True,
                        timeout=15,
                    )
            events.seek(0)
            metadata.update(_audit_stream(events, arm, allowed))
        metadata.update(
            returncode=proc.returncode,
            timeout=timed_out,
            elapsed_seconds=round(time.monotonic() - start, 1),
        )
        if arm == "deepseek":
            # OMP reports its configured selector. Modal can return the family
            # name without identifying the weights of this exact revision.
            metadata["identity_scope"] = (
                "OMP selector only, serving revision unverified"
            )
            tokens = metadata["tokens"]
            metadata["estimated_cost_usd"] = (
                tokens["input"] * 0.25 + tokens["cacheRead"] * 0.005 + tokens["output"]
            ) / 1e6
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
        return metadata
