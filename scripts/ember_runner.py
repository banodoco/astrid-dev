#!/usr/bin/env python3
"""Headless Muse Ember and Codex Astra worker runner for astrid-dev dispatcher lanes."""
from __future__ import annotations

import argparse
import fcntl
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import zipfile
import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import dispatch_guard  # noqa: E402
import glm_runner as modal  # noqa: E402
import otto.runtime.routing as otto_routing  # noqa: E402
from workspace import ROOT, get_workspace, pin_notice  # noqa: E402

DEFAULT_MODEL = "muse-ember-1.1"
DEFAULT_MAX_STEPS = 80
DEFAULT_BASE_DIR = Path.home() / "ember" / "base"
# A supervising parent on this host (for example a cloud orchestrator) runs the author itself
# and relays its final message through the native handoff. Its exact binding comes from the lane assignment.
PARENT_PROVIDER = "parent"
MANAGED_PROFILE = "modal-v1"
_CODEX_WORKER = re.compile(r"^codex(?:[/-]|$)")
_MANAGED_DEFAULTS = {
    "N": ("deepseek-flash", modal.MANAGED_DEEPSEEK_MODEL, None),
    "X": (PARENT_PROVIDER, "aws/us.anthropic.claude-sonnet-5-5", "default"),
    "S": (PARENT_PROVIDER, "gcp-native/gemini-4-neon", "high"),
}


def managed_profile_binding(root: Path, route: str) -> tuple[str, str, str | None] | None:
    """Expected (provider, model, effort) for `route` under `MANAGED_PROFILE`.

    Reads `otto.runtime.routing.optional_routing(workspace=root)` identically to
    `task_dispatch.managed_routes`, falling back to `_MANAGED_DEFAULTS` when no
    routing table defines the route.
    """
    if route not in _MANAGED_DEFAULTS:
        return None
    table = otto_routing.optional_routing(workspace=root)
    entry = (table.get("routes") or {}).get(route) if table else None
    if entry is None:
        return _MANAGED_DEFAULTS[route]
    model = entry["model"]
    if route == "N":
        return ("deepseek-flash", model, None)
    transport = "cli" if _CODEX_WORKER.match(model) else entry["transport"]
    expected_provider = "codex" if transport == "cli" else PARENT_PROVIDER
    return (expected_provider, model, entry["effort"])
_PARENT_MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:@/-]{0,99}")
_PARENT_EFFORT = re.compile(r"[a-z][a-z0-9-]{0,15}")


def parent_binding_ok(model, effort) -> bool:
    return (isinstance(model, str) and _PARENT_MODEL.fullmatch(model) is not None
            and isinstance(effort, str) and _PARENT_EFFORT.fullmatch(effort) is not None)


_KEY_ENV = re.compile(r"[A-Z][A-Z0-9_]{0,63}")
# Names a bound Codex worker may see, beside its provider key. Its shell commands see only these.
CODEX_COMMAND_ENV = ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY",
                     "https_proxy", "http_proxy", "no_proxy", "SSL_CERT_FILE", "SSL_CERT_DIR",
                     "REQUESTS_CA_BUNDLE", "NODE_EXTRA_CA_CERTS", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
                     "XDG_CACHE_HOME", "UV_CACHE_DIR", "pnpm_config_store_dir", "npm_config_store_dir")


def check_codex_config(config: str, key_env: str = "") -> None:
    """A bound Codex route's config.toml: private, outside any checkout, with its key named and never held."""
    import tomllib
    path = Path(config)
    if not path.is_absolute() or not path.is_file():
        raise ValueError("codex_config must be an absolute path to an existing config.toml")
    if path.stat().st_mode & 0o077:
        raise ValueError("codex_config must be private (chmod 600)")
    if key_env and (not _KEY_ENV.fullmatch(key_env) or key_env in {"GH_TOKEN", "GITHUB_TOKEN", "META_API_KEY"}):
        raise ValueError("key_env must name the provider key variable")
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    provider = data.get("model_provider")
    table = (data.get("model_providers") or {}).get(provider) if isinstance(provider, str) else None
    if not isinstance(table, dict) or not table.get("base_url"):
        raise ValueError("codex_config must select a model_provider with a base_url")
    held = [k for k in table if re.search(r"token|bearer|secret|api_?key|password", k, re.I) and k != "env_key"]
    if held or "http_headers" in table or table.get("env_key", "") != key_env:
        raise ValueError("codex_config must read its key from key_env only and hold no credential")
    if key_env and not os.environ.get(key_env):
        raise ValueError(f"{key_env} is not set for the Codex worker")
DEFAULT_WORKTREE_DIR = Path.home() / "ember" / "worktrees"
DEFAULT_CACHE_DIR = Path.home() / "ember" / "cache"
DEFAULT_PROOF_WORKFLOW = "focused-proof.yml"
RECORDS_PROOF_REPO = "banodoco/astrid-dev"
PROOF_JOB = "proof"
# Agent PR #792 runs that workflow's one job definition as two matrix jobs, `proof (<part>)`, each
# uploading `focused-proof-<part>-<run>-<attempt>`. Together, and only together, they are the proof.
PROOF_PARTS = ("main", "remote")
# The own-job files of Agent PR #792's `OWN_JOB_FILES`: the `remote` part runs only selectors from
# these files and `main` runs every other selector. This reader mirrors that split, so a part that
# ran the other part's share is refused even when the two parts together cover the trailer.
PROOF_OWN_JOB_FILES = ("tests/integrations/test_remote_machine_cpu.py",)
# A records PR proves through the job that carries the documentation-tests shard, inside
# this workflow. The run is named after the workflow ("Documentation integrity"), so
# matching a run name finds nothing; the job's own verdict is the proof (Lead, 10 Dec 2026).
RECORDS_PROOF_WORKFLOW = ".github/workflows/docs.yml"
RECORDS_PROOF_JOB = "documentation-tests"
# A records card's branch starts at main, because its records PR targets main; a stale plan
# head makes a conflicting PR, and a conflicting PR runs no workflow at all.
RECORDS_PROOF_BASE_REF = "origin/main"

# Keep in sync with astrid-app/.github/focused-proof.py.
_APP_SELECTOR_RE = re.compile(r"(?:src|config/vite|supabase/functions)/(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*"
                              r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.test\.tsx?")
_PROOF_TRAILER_RE = re.compile(r"^Proof:\s*(.+)$", re.M)
_SELECTOR_RE = re.compile(
    r"(?:(?<![\w./:-])(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*tests?/[^\s`]+\.(?:py|tsx?)"
    r"|src/[\w./-]+\.test\.tsx?"
    r"|(?<![\w./:-])(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*test_\w+\.py)(?:::[\w:.\[\]-]+)?"
)
# Keep the entire Vitest token, including unsupported prefixes and suffixes.
# The push validator must see e.g. a line number or .snap and refuse it.
_APP_CARD_RE = re.compile(r"\S+\.test\.tsx?\S*|" + _SELECTOR_RE.pattern)
# Non-Vitest node --test files in banodoco/astrid-app (e.g. scripts/installer/*.test.mjs);
# not executable by astrid-app/.github/focused-proof.py until that workflow adds node --test.
_APP_NODE_TEST_RE = re.compile(
    r"(?<![\w./:-])(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.test\.mjs\b"
)


@dataclass(frozen=True)
class CardSpec:
    plan: str
    card: str
    outcome: str
    scope: str
    proof: str
    route: str
    repo: str
    plan_branch: str
    board_number: int
    board_url: str
    brief_path: str
    lane: str
    orchestrator: str
    run_id: str
    claims_left: str = "none"
    # A pack-PR card (below) branches from its recorded pinned revision instead of a
    # plan branch, and lands as a draft PR only. Empty on every other route.
    pinned_sha: str = ""
    landing: str = ""
    # The card's release as its plan records it: the release branch a pack PR targets when the
    # repository has one and the pin sits on it (`pack_pr_base`). Empty on every other route.
    release: str = ""

    @property
    def pack_pr(self) -> bool:
        return self.landing == "pack-pr"

    @property
    def task_branch(self) -> str:
        return f"task/{self.plan}/{self.card}"


def _run(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None,
         input_text: str | None = None, check: bool = True,
         timeout: float | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        input=input_text,
        text=True,
        capture_output=True,
        check=check,
        timeout=timeout,
    )


_SECRET = re.compile(
    r"(?<=://)[^/\s@\"']+(?=@)"  # A URL's userinfo; the `@` before the host stays
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"
    r"|v1\.[0-9a-f]{40}(?![0-9a-f]))"  # Token formats
    r"|(?P<name>\b(?:[\w-]*(?:token|secret|passw(?:or)?d|api[_-]?key|authorization|signature|credential|jwt)[\w-]*"
    r"|sig)[\"']?\s*[=:]\s*[\"']?(?:(?:Bearer|Basic|token)\s+)?)\S+"
    r"|(?P<scheme>\b(?:Bearer|Basic|token)\s+)[A-Za-z0-9._~+/=-]{8,}"
    r"|(?P<flag>(?<!\S)-{1,2}[\w-]*(?:token|secret|passw(?:or)?d|api[_-]?key)[\"']?\s+)\S+",
    re.I)


def redact(text: str) -> str:
    """`text` with credentials removed: a URL's userinfo, GitHub, JWT and legacy `v1.` token formats, and
    the value of any token, secret, password, authorization, signature, credential or JWT field, of a
    signed URL's `sig` field and of a `--token`-like flag. What a recorded reason may hold of a command."""
    return _SECRET.sub(lambda m: (m["name"] or m["scheme"] or m["flag"] or "") + "***", text)


# What a recorded reason carries of a failed command's stderr: its last lines, within this many characters.
STDERR_TAIL_LINES = 20
STDERR_TAIL_CHARS = 2000


def command_failure(cmd, returncode, stderr) -> str:
    """`<program> exited <code>: <argv> | stderr: <tail>` for one failed command: its argv with credentials
    redacted, then the tail of its stderr, its last `STDERR_TAIL_LINES` lines within `STDERR_TAIL_CHARS`
    characters. A recorded reason names the call, so one failure can be told from another."""
    name = Path(shlex.split(cmd)[0] if isinstance(cmd, str) else cmd[0]).name
    # One line: an argument's line breaks (a PR body) read as spaces.
    argv = cmd.replace("\n", " ") if isinstance(cmd, str) else shlex.join(str(a).replace("\n", " ") for a in cmd)
    tail = stderr.decode("utf-8", "replace") if isinstance(stderr, bytes) else stderr or ""
    text = f"{name} exited {returncode}: {_cut(redact(argv), 600)}"
    lines = [line.strip() for line in tail.splitlines() if line.strip()]
    return text + (f" | stderr: {_tail(redact(' | '.join(lines[-STDERR_TAIL_LINES:])), STDERR_TAIL_CHARS)}"
                   if lines else "")


def _cut(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _tail(text: str, limit: int) -> str:
    """The last `limit` characters of `text`: a failed command says why in its last lines."""
    return text if len(text) <= limit else "…" + text[1 - limit:]


def proof_workflow_path(repo: str, workflow: str, *, timeout: float = 30) -> str | None:
    """Return the proof workflow's path when the repository has it and None when it does not; raise
    `ProofUnavailable`, naming the call, when the lookup itself failed.

    A plain REST read whose JSON is decoded here, not by `gh --jq`: a restricted `gh` shim serves
    the plain form where it may refuse the flag (REST works on the fleet hosts)."""
    result = _run(["gh", "api", f"repos/{repo}/contents/.github/workflows/{workflow}"],
                  check=False, timeout=timeout)
    if not result.returncode:
        try:
            return json.loads(result.stdout)["path"]
        except (ValueError, KeyError, TypeError):
            raise ProofUnavailable(f"GitHub request returned no workflow path at "
                                    f"repos/{repo}/contents/.github/workflows/{workflow}") from None
    if re.search(r"\bHTTP 404\b", result.stderr or ""):
        return None
    raise _request_error(result, f"contents/.github/workflows/{workflow}")


def records_proof_route(repo: str) -> bool:
    """True when this repository proves on its records PR, not on a dispatched workflow.

    A card in banodoco/astrid-dev has no focused-proof.yml to dispatch; per the Lead's
    venue ruling it proves through its records PR's documentation-tests shard.
    """
    return repo == RECORDS_PROOF_REPO


def records_start_ref(repo: str, plan_branch: str) -> str:
    """Where a fresh card branch starts: main for a records repo, the plan branch otherwise.
    A pack-PR card records its pinned revision in place of a plan branch, so a full SHA
    there is itself the start ref, never an `origin/<sha>` branch."""
    if re.fullmatch(r"[0-9a-f]{40}", plan_branch or ""):
        return plan_branch
    return RECORDS_PROOF_BASE_REF if records_proof_route(repo) else f"origin/{plan_branch}"


class ProofError(Exception):
    """The hosted proof could not be tied to the requested work."""


def proof_job_names(jobs, run_id, job_name=PROOF_JOB):
    """The proof job names a run holds, in `PROOF_PARTS` order: exactly `job_name`, or exactly
    `job_name (<part>)` for every part. Nothing, one part alone, a repeated part or any other proof
    job is a mixed or partial shape and is refused."""
    parted = [f"{job_name} ({part})" for part in PROOF_PARTS]
    names = sorted(j["name"] for j in jobs
                   if j["name"] == job_name or j["name"].startswith(job_name + " ("))
    if not names:
        raise ProofError(f"run {run_id} is missing the proof job")
    if names != [job_name] and names != parted:
        raise ProofError(f"run {run_id} has a mixed or partial proof job set: {', '.join(names)}")
    return names


class ProofUnavailable(ProofError):
    """A read failed. This says nothing about the test result."""


class ProofFailed(ProofError):
    """The exact dispatched workflow completed with a failure."""


class ProofRefused(ProofUnavailable):
    """GitHub or the host's `gh` refused the request outright, so nothing changed: a call the host
    does not serve or is not logged in for (exit 4), or an HTTP 4xx answer, such as an App token
    without pull-request write ("Resource not accessible by integration")."""


class PrRefused(ProofError):
    """GitHub refused to look up or create the pack PR, so this side created none. `detail` names the
    refused call; `base` is where the PR goes, or None when GitHub would not say."""

    def __init__(self, detail: str, base: str | None = None):
        super().__init__(detail)
        self.detail, self.base = detail, base


def _remaining(deadline: float) -> float:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise ProofUnavailable("hosted proof timed out")
    return remaining


def refused(result: subprocess.CompletedProcess | subprocess.CalledProcessError) -> bool:
    """Whether a failed `gh` call was refused outright, so nothing changed: the host's shim does not
    serve it (exit 4), or GitHub answered an HTTP 4xx, such as an App token without pull-request write
    ("Resource not accessible by integration", 403). Any other outcome — a 5xx answer, a lost response
    or a timeout — may have changed something."""
    return result.returncode == 4 or bool(re.search(r"\(HTTP 4\d\d\)", result.stderr or ""))


def _request_error(result: subprocess.CompletedProcess, endpoint: str) -> ProofUnavailable:
    """The error for a `gh` call that exited non-zero, `gh api` or the `gh pr create` that stands in
    for it: `ProofRefused` when it was refused outright (`refused`: nothing changed),
    `ProofUnavailable` otherwise. Both name the call."""
    detail = command_failure(result.args, result.returncode, result.stderr)
    # The repository's own read has no endpoint to name; its path stands in.
    endpoint = endpoint or result.args[2]
    if refused(result):
        return ProofRefused(f"GitHub request refused at {endpoint}: {detail}")
    return ProofUnavailable(f"GitHub request failed at {endpoint}: {detail}")


def _open_pr_via_gh(repo: str, payload: dict, deadline: float) -> dict:
    """Open a pull request through `gh pr create` when the host's `gh` declined the write `gh api`
    outright (exit 4, or an HTTP 4xx such as an App token without pull-request write), so nothing was
    created: a broker-auth host serves `gh pr create` where it declines write `gh api`. This call is
    told apart the same way, naming the call: refused outright, `ProofRefused`; a 5xx answer,
    `ProofUnavailable`. An answer that is no PR URL may have opened one: `ProofUnavailable` too."""
    cmd = [
        "gh", "pr", "create",
        "--repo", repo,
        "--base", str(payload["base"]),
        "--head", str(payload["head"]),
        "--title", str(payload["title"]),
        "--body", str(payload.get("body", "")),
    ]
    if payload.get("draft"):
        cmd.append("--draft")
    dispatch_guard.check()
    result = _run(cmd, check=False, timeout=_remaining(deadline))
    if result.returncode:
        raise _request_error(result, "pulls")
    lines = [line.strip() for line in (result.stdout or "").splitlines() if line.strip()]
    url = lines[-1] if lines else ""
    match = re.fullmatch(rf"https://github\.com/{re.escape(repo)}/pull/(\d+)", url, re.I)
    if not match:
        raise ProofUnavailable("missing or invalid GitHub response at pulls")
    return {"number": int(match.group(1)), "html_url": url}


def _proof_api(repo: str, endpoint: str, deadline: float, *, payload: dict | None = None):
    # A repository's own read has no endpoint. GitHub answers 404 for the trailing slash a bare
    # `repos/{repo}/` spells, so the path is built without one (TOOL-FAULT #7950609266).
    cmd = ["gh", "api", f"repos/{repo}/{endpoint}" if endpoint else f"repos/{repo}"]
    if payload is not None:
        cmd += ["--method", "POST", "--input", "-"]
    try:
        result = _run(cmd, check=False, timeout=_remaining(deadline),
                      input_text=json.dumps(payload) if payload is not None else None)
        if result.returncode and endpoint == "pulls" and payload is not None and refused(result):
            # Refused outright, so nothing was created: `gh pr create` may still be served. Refused
            # there too, the refusal names both calls; any other of its outcomes raises as it is.
            try:
                return _open_pr_via_gh(repo, payload, deadline)
            except ProofRefused as exc:
                first = command_failure(result.args, result.returncode, result.stderr)
                raise ProofRefused(f"{exc} (after {first})") from exc
        if result.returncode:
            raise _request_error(result, endpoint)
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired as exc:
        raise ProofUnavailable(f"hosted proof timed out at {endpoint}") from exc
    except json.JSONDecodeError as exc:
        raise ProofUnavailable(f"missing or invalid GitHub response at {endpoint}") from exc

def close_ephemeral_pr(repo: str, number: int, reason: str, *, timeout: float = 30) -> None:
    """Close a draft PR this dispatcher itself opened for one proof run, leaving a one-line reason.

    Ephemeral only: a proof run's throwaway `records proof` draft is closed once the run is over, so
    a proof never leaves a zombie draft behind. A pre-existing PR (`find_records_pr` found one) and a
    pack PR (the card's own landing vehicle) are never closed this way. Best-effort: any failed
    comment or close is logged and swallowed, so cleanup can never mask the proof result or raise
    past it."""
    number = int(number)
    requests = (
        (["gh", "api", f"repos/{repo}/issues/{number}/comments", "--method", "POST", "--input", "-"],
         json.dumps({"body": reason})),
        (["gh", "api", f"repos/{repo}/pulls/{number}", "--method", "PATCH", "-f", "state=closed"], None),
    )
    for cmd, payload in requests:
        try:
            dispatch_guard.check()
            done = _run(cmd, check=False, timeout=timeout, input_text=payload)
            if done.returncode:
                print(f"warning: ephemeral PR #{number} cleanup failed: "
                      f"{command_failure(done.args, done.returncode, done.stderr)}", file=sys.stderr)
        except Exception as exc:  # A transient failure must never mask the proof result.
            print(f"warning: ephemeral PR #{number} cleanup failed at {cmd[2]}: {exc}", file=sys.stderr)


def dispatch_focus(repo, task_branch, selectors, deadline, proof_workflow=DEFAULT_PROOF_WORKFLOW):
    # Leave inputs.ref unset so checkout uses the dispatch event SHA.
    # The returned ID binds our selectors even when Actions omits inputs.
    receipt = _proof_api(repo, f"actions/workflows/{proof_workflow}/dispatches", deadline,
                         payload={"ref": task_branch, "inputs": {"selectors": selectors},
                                  "return_run_details": True})
    if type(receipt.get("workflow_run_id")) is not int or receipt["workflow_run_id"] <= 0:
        raise ProofError("dispatch returned no workflow run ID")
    run_id = receipt["workflow_run_id"]
    return run_id


def automatic_focus(repo, task_branch, proof_workflow=DEFAULT_PROOF_WORKFLOW):
    return (repo in {"banodoco/astrid-agent", "banodoco/astrid-app", "banodoco/astrid-runtime"}
            and task_branch.startswith("task/")
            and proof_workflow == DEFAULT_PROOF_WORKFLOW)


def _check_runtime_push(git, base_sha):
    """Check Runtime's stock trigger at the actual starting commit, including retries.

    The default branch's workflow can differ from a plan branch. Only recognize
    the known task-only push stanza, without path filters or an implicit fallback
    to workflow_dispatch on a host that may lack permission.
    """
    path = f".github/workflows/{DEFAULT_PROOF_WORKFLOW}"
    result = _run([*git, "show", f"{base_sha}:{path}"], check=False)
    in_events = in_push = False
    filters = []
    for raw in result.stdout.splitlines():
        line = raw.partition("#")[0].rstrip()
        if not line:
            continue
        if not line.startswith(" "):
            in_events = line in ("on:", "'on':", '"on":')
            in_push = False
        elif in_events and not line.startswith("   "):
            in_push = line == "  push:"
        elif in_push:
            filters.append(line.strip())
    trigger = "\n".join(filters)
    if result.returncode or not re.fullmatch(
            r"""branches: *(?:\[ *(["']?)task/\*\*\1 *\]|\n- (["']?)task/\*\*\2)""", trigger):
        raise _WorkerBlocked(f"cannot verify {path} push trigger for task/** at {base_sha}. "
                             "Check the Runtime workflow before starting an author")


def _proof_difference(expected: str, values: list[str]) -> str:
    """Keep author input bounded and redacted in durable refusal records."""
    def display(value: str) -> str:
        return _cut(redact(" ".join(value.split())), 400) or "<missing>"

    return f"expected {display(expected)}, received {display(' | '.join(values))}"


def check_push_trailer(message, selectors, *, repo=None):
    """Match the stock Agent, App and Runtime workflows' Git trailer parser without a card fallback."""
    parsed = _run(["git", "interpret-trailers", "--parse"], input_text=message, check=False)
    values = [line[6:].strip() for line in parsed.stdout.splitlines() if line.lower().startswith("proof:")]
    if (parsed.returncode or not selectors or values != [selectors]
            or len(re.findall(r"^Proof[ \t]*:", message, re.I | re.M)) != 1):
        raise ProofError("expected exactly one matching Proof trailer on the pushed commit. "
                         + _proof_difference(selectors, values))
    if repo == "banodoco/astrid-app" and not all(_APP_SELECTOR_RE.fullmatch(word) for word in selectors.split()):
        raise ProofError("expected App focused proof Vitest file selectors")


def _check_focus(info, repo, task_branch, head_sha, selectors, run_id, path, event):
    if (type(run_id) is not int or run_id <= 0 or type(info["id"]) is not int
            or info["id"] != run_id or info["repository"]["full_name"] != repo
            or info["path"] != path or info["event"] != event
            or info["head_branch"] != task_branch or info["head_sha"] != head_sha):
        raise ProofError(f"run {run_id} does not match expected workflow and head")
    if event == "push":
        if (not automatic_focus(repo, task_branch) or path != f".github/workflows/{DEFAULT_PROOF_WORKFLOW}"
                or info["head_commit"]["id"] != head_sha or info.get("inputs")):
            raise ProofError(f"run {run_id} does not match the automatic push proof")
        check_push_trailer(info["head_commit"]["message"], selectors, repo=repo)
    elif event != "workflow_dispatch":
        raise ProofError("unexpected proof event")
    elif "inputs" in info and (info["inputs"]["selectors"] != selectors or info["inputs"].get("ref")):
        raise ProofError(f"run {run_id} has different proof inputs")


def push_focus(repo, task_branch, head_sha, selectors, deadline, *, wait=True):
    """Discover the unique automatic proof. Only an empty listing may lag the push."""
    from urllib.parse import urlencode

    query = urlencode({"event": "push", "branch": task_branch, "head_sha": head_sha})
    endpoint = f"actions/workflows/{DEFAULT_PROOF_WORKFLOW}/runs?{query}"
    for remaining in range(6 if wait else 0, -1, -1):
        page = _proof_api(repo, endpoint, deadline)
        runs = page["workflow_runs"]
        if (not isinstance(runs, list) or type(page["total_count"]) is not int
                or page["total_count"] != len(runs) or len(runs) > 1):
            raise ProofError("could not identify a unique automatic push proof")
        if runs:
            run_id = runs[0]["id"]
            _check_focus(runs[0], repo, task_branch, head_sha, selectors, run_id,
                         f".github/workflows/{DEFAULT_PROOF_WORKFLOW}", "push")
            return run_id
        if not wait:
            return None
        if remaining:
            time.sleep(min(5, _remaining(deadline)))
    raise ProofError("no automatic push proof found for the pushed head")


def focus_green(repo, task_branch, head_sha, selectors, run_id, deadline, path, *,
                event="workflow_dispatch", run_attempt=None):
    info = _proof_api(repo, f"actions/runs/{run_id}", deadline)
    _check_focus(info, repo, task_branch, head_sha, selectors, run_id, path, event)
    if run_attempt is not None and info["run_attempt"] != run_attempt:
        raise ProofError(f"run {run_id} changed attempt")
    if info["status"] == "completed":
        conclusion = info["conclusion"]
        if conclusion == "failure":
            raise ProofFailed("hosted proof failure")
        if conclusion != "success":
            raise ProofError(f"hosted proof {conclusion}")
        if run_attempt is not None:
            data = _proof_api(repo, f"actions/runs/{run_id}/attempts/{run_attempt}/jobs?per_page=100", deadline)
            jobs = data["jobs"]
            if not jobs or len(jobs) != data["total_count"]:
                raise ProofUnavailable(f"run {run_id} has incomplete job metadata")
            if repo == "banodoco/astrid-agent" and path == f".github/workflows/{DEFAULT_PROOF_WORKFLOW}":
                proof_job_names(jobs, run_id)
            if any(j["run_id"] != run_id or j["head_sha"] != head_sha or j["run_attempt"] != run_attempt
                   or j["status"] != "completed" or j["conclusion"] != "success" for j in jobs):
                raise ProofError(f"run {run_id} has a mismatched or unsuccessful job")
        return True
    if info["status"] not in {"queued", "in_progress", "waiting", "pending", "requested"}:
        raise ProofUnavailable(f"run {run_id} has unknown status")
    return False


def _proof_download(repo: str, endpoint: str, deadline: float) -> bytes:
    """Bytes of one GitHub API download: an artifact archive or a job log."""
    try:
        result = subprocess.run(["gh", "api", f"repos/{repo}/{endpoint}"], capture_output=True,
                                timeout=_remaining(deadline))
    except subprocess.TimeoutExpired as exc:
        raise ProofUnavailable(f"hosted proof timed out at {endpoint}") from exc
    if result.returncode:
        raise ProofUnavailable(f"GitHub request failed at {endpoint}: "
                               f"{command_failure(result.args, result.returncode, result.stderr)}")
    return result.stdout


# Job log lines carry a timestamp; pytest's `-rA` short summary and final counts follow it.
_LOG_STAMP = r"(?:\d{4}-\d\d-\d\dT[\d:.]+Z )?"
_STAMPED_LINE = re.compile(r"\d{4}-\d\d-\d\dT[\d:.]+Z (.*)")
_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_PASSED_LINE = re.compile(r"(?m)^" + _LOG_STAMP + r"PASSED (tests/\S+)[ \t]*$")
# The final counts, with or without pytest's `=` borders: `11 passed, 1 warning in 86.11s (0:01:26)`.
_COUNT = r"\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed|deselected|warnings?|rerun)"
_SUMMARY_LINE = re.compile(r"(?m)^" + _LOG_STAMP + r"(?:=+ )?(" + _COUNT + r"(?:, " + _COUNT + r")*)"
                           r" in [\d.]+s(?: \(\d+:\d\d:\d\d\))?(?: =+)?[\t ]*$")
_PYTEST_COMMAND = re.compile(r"(?m)^" + _LOG_STAMP + r"(?:##\[group\]Run )?(?:\S+ )*?"
                             r"(?:python[\d.]* -m |uv run )?pytest (.*?)\s*$")
_ENV_ENTRY = re.compile(r"  ([A-Za-z_][A-Za-z0-9_]*): ?(.*)")


def pytest_selectors(log):
    """The selectors of every `pytest` command the job log shows: the step's `Run` line or the
    command itself. Options and their values are left out."""
    commands = []
    for line in _PYTEST_COMMAND.findall(log):
        try:
            words = shlex.split(line)
        except ValueError:
            continue
        commands.append([w for w in words if not w.startswith("-")
                          and ("/" in w or "::" in w or w.endswith(".py"))])
    return commands


def _log_lines(log):
    """The job log as lines without ANSI escapes or the timestamp each line carries."""
    return [_STAMPED_LINE.sub(r"\1", line) for line in _ANSI.sub("", log).splitlines()]


def _focused_selectors(log, part=None):
    """The `PROOF_SELECTORS` of each `focused-proof.py` step the job log shows, proven by that step
    alone: its `env:` block names them exactly once, its `PROOF_DESELECT` is empty, and the first
    line after the step's `##[endgroup]` is `Running <the same selectors>`. A step that breaks one
    of these is refused here.

    The stock workflow (`astrid-runtime`, `astrid-app`, astrid-dev#6494) declares neither
    `PROOF_DESELECT` nor `FOCUSED_AGENT_SHA`: such a step records no deselect and no head and is read
    as it is. A step that declares `PROOF_DESELECT` still records exactly one, empty, entry; a step
    that declares only `FOCUSED_AGENT_SHA` is refused, so the bound Agent shape keeps its contract
    and nothing can deselect unseen.

    A part's job (`part`, Agent PR #792) records the run's whole selector list the same way but
    runs only its own share: its `env:` names that part, and it prints `Running <selector>` as each
    of its selectors starts, or that it has nothing to run. Those lines, each one of the recorded
    list and none twice, are what the step proves it ran.

    Returns `(proven, agent_shas, inputs, deselects)`: `proven` is the selectors each step proves it
    ran, or None when no step records selectors; `agent_shas` holds each step's `FOCUSED_AGENT_SHA`
    (None when it records none); `inputs` holds what each step's `env:` recorded; `deselects` holds
    each step's declared `PROOF_DESELECT` (None for the stock workflow, which declares none)."""
    proven = []
    agent_shas = []
    inputs = []
    deselects = []
    lines = _log_lines(log)
    for n, line in enumerate(lines):
        if not line.startswith("##[group]Run ") or "focused-proof.py" not in line:
            continue
        end = next((i for i in range(n + 1, len(lines)) if lines[i] == "##[endgroup]"), None)
        if end is None:
            raise ProofError("the focused-proof step's ##[group] never closes")
        env = lines[n + 1:end]
        env = env[env.index("env:") + 1:] if "env:" in env else []
        entries = [m.groups() for entry in env if (m := _ENV_ENTRY.match(entry))]
        recorded = [value.split() for name, value in entries if name == "PROOF_SELECTORS"]
        if not recorded:
            continue
        if len(recorded) != 1:
            raise ProofError("the focused-proof step's env names PROOF_SELECTORS more than once")
        wanted, = recorded
        deselect = [value.strip() for name, value in entries if name == "PROOF_DESELECT"]
        head = {value.strip() for name, value in entries
                if name == "FOCUSED_AGENT_SHA" and value.strip()}
        # The stock workflow declares neither (astrid-dev#6494); any other shape must record exactly
        # one, empty, PROOF_DESELECT, so a deselection can never hide from the proof.
        stock = not deselect and not head
        if len(deselect) > 1:
            raise ProofError("the focused-proof step's env names PROOF_DESELECT more than once")
        if not stock and len(deselect) != 1:
            raise ProofError("the focused-proof step's env does not record one PROOF_DESELECT")
        if deselect and deselect[0]:
            raise ProofError(f"the focused-proof step deselected {deselect[0]}: "
                             f"{' '.join(wanted)} was not proven as a whole")
        if len(head) > 1:
            raise ProofError("the focused-proof step's env names conflicting FOCUSED_AGENT_SHA values")
        recorded_sha = head
        shown = lines[end + 1] if end + 1 < len(lines) else "nothing"
        if part is None:
            if shown != "Running " + " ".join(wanted):
                raise ProofError(f"the line after the focused-proof step is {shown!r}, "
                                 f"not 'Running {' '.join(wanted)}'")
            proven.append(wanted)
        else:
            if not wanted:
                raise ProofError(f"the focused-proof step of part {part!r} records no selectors")
            step_parts = [value.strip() for name, value in entries if name == "FOCUSED_PART"]
            if step_parts != [part]:
                raise ProofError(f"the focused-proof step's env does not record this job's part {part!r}")
            stop = next((i for i in range(end + 1, len(lines)) if lines[i].startswith("##[group]Run ")),
                        len(lines))
            ran = [line[len("Running "):] for line in lines[end + 1:stop] if line.startswith("Running ")]
            idle = f"focused proof: no selector for part {part!r}; nothing to run"
            if shown != idle and (not ran or shown != "Running " + ran[0]):
                raise ProofError(f"the line after the focused-proof step of part {part!r} is {shown!r}, "
                                 f"not 'Running <one of its selectors>' or {idle!r}")
            if shown == idle and ran:
                raise ProofError(f"the focused-proof step of part {part!r} said it has nothing to run "
                                 f"but printed {' '.join(ran)}")
            if len(set(ran)) != len(ran) or any(selector not in wanted for selector in ran):
                raise ProofError(f"the focused-proof step of part {part!r} ran {' '.join(ran)}: "
                                 f"not its own share of {' '.join(wanted)}")
            own = [selector.split("::")[0] in PROOF_OWN_JOB_FILES for selector in ran]
            if (part == "remote" and not all(own)) or (part == "main" and any(own)):
                raise ProofError(f"the focused-proof step of part {part!r} ran {' '.join(ran)}: "
                                 f"not its own share of {' '.join(wanted)}")
            proven.append(ran)
        agent_shas.append(recorded_sha.pop() if recorded_sha else None)
        deselects.append(deselect[0] if deselect else None)
        inputs.append(wanted)
    return (proven or None), agent_shas, inputs, deselects


def focused_selectors(log):
    """`_focused_selectors(log)` without the inputs: `(proven, agent_shas)`."""
    proven, agent_shas, _, _ = _focused_selectors(log)
    return proven, agent_shas


def _job_results(repo, run_id, deadline, job, name, artifacts, detail, *, part=None):
    """What one proof job recorded, from its unique unexpired `name` artifact and its log. The job
    is one part of a two-part run when `part` is given: then its `focused-proof.py` step must
    record that part, and each selector it ran must show one pytest summary line, so a pytest
    process the runner lost (astrid-dev#4565) is a missing count, not a pass."""
    found = [a for a in artifacts if a.get("name") == name and not a.get("expired")]
    if len(found) != 1:
        raise ProofUnavailable(f"run {run_id} has no unique {name} artifact")
    try:
        archive = zipfile.ZipFile(io.BytesIO(_proof_download(repo, f"actions/artifacts/{found[0]['id']}/zip", deadline)))
        cases = [case for member in archive.namelist() if member.endswith(".xml")
                 for case in ET.fromstring(archive.read(member)).iter("testcase")]
        record = next((m for m in archive.namelist() if m.rsplit("/", 1)[-1] == "source-binding.json"), None)
        source_binding = json.loads(archive.read(record)) if record and detail is not None else None
    except (zipfile.BadZipFile, ET.ParseError, KeyError, ValueError) as exc:
        raise ProofUnavailable(f"run {run_id} has an unreadable proof report") from exc
    log = _ANSI.sub("", _proof_download(repo, f"actions/jobs/{job['id']}/logs", deadline)
                    .decode("utf-8", "replace"))
    passed = _PASSED_LINE.findall(log)
    summaries = _SUMMARY_LINE.findall(log)
    if detail is not None or part is not None:
        focused, focused_agent_shas, inputs, focused_deselect = _focused_selectors(log, part)
        if part is not None:
            # A part that records no focused-proof step (or more than one) proves nothing on its
            # own; the other part covering the trailer does not rescue it. The single shape keeps
            # its existing checks downstream and is not held to this per-job count.
            if len(inputs) != 1:
                raise ProofError(f"proof job {job['name']} does not record exactly one "
                                 f"focused-proof step")
            if len(summaries) != len(focused[0]):
                raise ProofError(f"proof job {job['name']} ran {len(focused[0])} selector(s) "
                                 f"but its log shows {len(summaries)} pytest summaries")
    if detail is not None:
        detail.update(cases=[(case.get("classname"), case.get("name")) for case in cases],
                      source_binding=source_binding, commands=pytest_selectors(log),
                      focused=focused, focused_agent_shas=focused_agent_shas,
                      focused_deselect=focused_deselect,
                      focused_input=inputs[0] if inputs else None)
    return dict(cases=len(cases),
                unpassed=sum(any(case.find(tag) is not None for tag in ("skipped", "failure", "error"))
                             for case in cases),
                passed=passed, summaries=summaries)


def proof_results(repo, run_id, run_attempt, deadline, *, job_name="proof", detail=None):
    """What one hosted proof recorded per test: the JUnit cases in its `focused-proof` artifact
    and pytest's own summary lines from the proof job's log. Returns `cases` (JUnit testcases),
    `unpassed` (those with a skipped, failure or error child), `passed` (node ids on `PASSED`
    lines) and `summaries` (pytest's final count lines, one per selector run). A given `detail`
    dict also receives what proves the run's scope: `cases` ((classname, name) per JUnit case),
    `source_binding` (the artifact's `source-binding.json`, or None), `commands` (the selectors of
    each pytest command in the log), `focused` (the selectors of each proven `focused-proof.py`
    step, or None) and `focused_agent_shas` (that step's `FOCUSED_AGENT_SHA` per proven step).

    A two-part run (Agent PR #792: jobs `proof (main)` and `proof (remote)`, artifacts
    `focused-proof-<part>-<run>-<attempt>`) reads every part its own way and refuses a mixed or
    partial shape. Each part must prove itself; the union of the parts is the proof, and `detail`
    also receives `parts` (each part's own detail dict) and `focused_order` (the selectors the run
    recorded, which order the union)."""
    data = _proof_api(repo, f"actions/runs/{run_id}/attempts/{run_attempt}/jobs?per_page=100", deadline)
    names = proof_job_names(data["jobs"], run_id, job_name)
    jobs = [next(j for j in data["jobs"] if j["name"] == name) for name in names]
    if any(type(job.get("id")) is not int for job in jobs):
        raise ProofError(f"run {run_id} is missing the proof job")
    parted = names != [job_name]
    if parted and any(job.get("status") != "completed" or job.get("conclusion") != "success"
                      or job.get("run_id") != run_id or job.get("run_attempt") != run_attempt
                      for job in jobs):
        raise ProofError(f"run {run_id} has a mismatched or unsuccessful job")
    artifacts = _proof_api(repo, f"actions/runs/{run_id}/artifacts?per_page=100", deadline)["artifacts"]
    expected = ({f"focused-proof-{part}-{run_id}-{run_attempt}" for part in PROOF_PARTS} if parted
                else {f"focused-proof-{run_id}-{run_attempt}"})
    unexpected = [a["name"] for a in artifacts if not a.get("expired")
                  and isinstance(a.get("name"), str) and a["name"].startswith("focused-proof-")
                  and a["name"].endswith(f"-{run_id}-{run_attempt}") and a["name"] not in expected]
    if unexpected:
        raise ProofError(f"run {run_id} has an unexpected proof artifact {unexpected[0]}")
    if not parted:
        return _job_results(repo, run_id, deadline, jobs[0], f"focused-proof-{run_id}-{run_attempt}",
                           artifacts, detail)
    parts, results = [], []
    for job, name in zip(jobs, names):
        part = name[len(job_name) + 2:-1]
        piece = {}
        results.append(_job_results(repo, run_id, deadline, job, f"focused-proof-{part}-{run_id}-{run_attempt}",
                                   artifacts, piece, part=part))
        parts.append(piece)
    if detail is not None:
        if any(not piece["focused_input"] for piece in parts):
            raise ProofError("a proof part does not record the run's selectors")
        orders = {tuple(piece["focused_input"]) for piece in parts if piece["focused_input"]}
        if len(orders) > 1:
            raise ProofError(f"the proof's parts record different selectors: "
                             f"{' '.join(sorted(' '.join(o) for o in orders))}")
        detail.update(cases=[case for piece in parts for case in piece["cases"]],
                      source_binding=None,
                      commands=[command for piece in parts for command in piece["commands"]],
                      focused=[step for piece in parts for step in piece["focused"] or []],
                      focused_agent_shas=[sha for piece in parts for sha in piece["focused_agent_shas"]],
                      focused_order=list(orders.pop()) if orders else None, parts=parts)
    return dict(cases=sum(r["cases"] for r in results),
                unpassed=sum(r["unpassed"] for r in results),
                passed=[node for r in results for node in r["passed"]],
                summaries=[line for r in results for line in r["summaries"]])


def _source_binding_heads(record):
    """The agent heads a `source-binding.json` record names, in its top-level keys or under
    `checkouts.agent`; empty when it is not an object or names none."""
    if not isinstance(record, dict):
        return set()
    checkouts = record.get("checkouts")
    agent = checkouts.get("agent") if isinstance(checkouts, dict) else None
    agent = agent if isinstance(agent, dict) else {}
    named = {record[k] for k in ("head_sha", "sha", "head") if isinstance(record.get(k), str)}
    named |= {agent[k] for k in ("head", "expected") if isinstance(agent.get(k), str)}
    return named


def _recorded_selectors(record, head):
    """The selectors the artifact's `source-binding.json` records for exactly `head`, else None.
    A record naming any other agent head, in its top-level keys or under `checkouts.agent`, is
    refused: whatever it proves, it is not this head."""
    named = _source_binding_heads(record)
    if any(sha != head for sha in named):
        raise ProofError(f"the proof's source-binding.json names agent head {' '.join(sorted(named))}, "
                         f"not {head}")
    if not named:
        return None
    selectors = record.get("selectors")
    if isinstance(selectors, list) and all(isinstance(s, str) for s in selectors):
        return " ".join(selectors) or None
    if isinstance(selectors, str) and selectors.strip():
        return selectors
    return None


def _focused_steps(detail):
    """(selector lists, agent shas) of the focused-proof steps a detail dict records: the selectors
    per step, and that step's `FOCUSED_AGENT_SHA` per step (None when it records none)."""
    steps = detail.get("focused") or []
    selector_lists, step_shas = [], []
    for step in steps:
        sha = None
        if isinstance(step, dict):
            selectors = step.get("selectors") or step.get("selector") or []
            sha = step.get("focused_agent_sha") or step.get("agent_sha") or step.get("sha")
        elif isinstance(step, tuple) and len(step) == 2 and isinstance(step[0], (list, tuple)):
            selectors, sha = step
        else:
            selectors = step
        if isinstance(selectors, str):
            selectors = selectors.split()
        selector_lists.append(list(selectors or []))
        step_shas.append(sha.strip() if isinstance(sha, str) and sha.strip() else None)
    for key in ("focused_agent_shas", "focused_agent_sha", "agent_shas", "focused_shas"):
        if detail.get(key) is not None:
            raw = detail[key]
            values = [raw] if isinstance(raw, str) else list(raw)
            return selector_lists, [v.strip() if isinstance(v, str) and v.strip() else None for v in values]
    recorded = getattr(steps, "agent_shas", None) or getattr(steps, "focused_agent_shas", None)
    if recorded is not None:
        return selector_lists, [v.strip() if isinstance(v, str) and v.strip() else None for v in recorded]
    return selector_lists, step_shas


def _stock_focused_step(detail):
    """Whether every proven `focused-proof.py` step a detail dict records is the stock shape
    (`astrid-runtime`, `astrid-app`, astrid-dev#6494): it declared no `PROOF_DESELECT`, so it also
    declared no `FOCUSED_AGENT_SHA` (a step that declared only the latter is refused in
    `_focused_selectors`). Such a proof records no agent head of its own, so the caller's head — the
    run object's, matched before the proof is read — is the only head. A hand-built detail that
    records no `focused_deselect` is not this shape and keeps the head requirement."""
    steps = detail.get("focused_deselect")
    focused = detail.get("focused") or []
    return bool(focused) and steps is not None and len(steps) == len(focused) and all(
        step is None for step in steps)


def proven_selectors(detail, head):
    """The selectors a proof run itself recorded, as the card's own whitespace-joined string. Each
    source records them on its own: the artifact's `source-binding.json` when it names exactly
    `head`, the job log's proven `focused-proof.py` steps and every pytest command in the log.
    None when no source records anything; sources that disagree are refused. The proof must also
    record the agent head it tested: either its `source-binding.json` names exactly `head`, or
    every proven focused-proof step's `FOCUSED_AGENT_SHA` is `head`. A step recording any other
    head, or a proof recording no head at all (pytest commands alone prove no head), is refused —
    except the stock workflow (`astrid-runtime`, `astrid-app`, astrid-dev#6494), whose steps declare
    neither `PROOF_DESELECT` nor `FOCUSED_AGENT_SHA` and so record no head of their own; the run
    object's already-matched head is then the only head (see `_stock_focused_step`).

    A two-part proof (`parts`, Agent PR #792) proves each part this way on its own; the parts,
    none running a selector twice, together are the proof, in the order the run recorded them."""
    parts = detail.get("parts")
    if parts is not None:
        if len(parts) != len(PROOF_PARTS):
            raise ProofError(f"the proof has {len(parts)} part(s), not the two parts "
                             f"{' '.join(PROOF_PARTS)}")
        proven = [p for p in (proven_selectors(piece, head) for piece in parts) if p]
        ran = [selector for p in proven for selector in p.split()]
        if len(set(ran)) != len(ran):
            raise ProofError("the proof's parts both ran " + " ".join(sorted(
                s for s in set(ran) if ran.count(s) > 1)))
        order = detail.get("focused_order") or ran
        return " ".join(s for s in order if s in ran) or None
    commands = detail.get("commands") or []
    focused_lists, focused_shas = _focused_steps(detail)
    named = _source_binding_heads(detail.get("source_binding"))
    sources = [_recorded_selectors(detail.get("source_binding"), head),
               " ".join(s for command in commands for s in command) or None,
               " ".join(s for step in focused_lists for s in step) or None]
    wrong = sorted({sha for sha in focused_shas if sha and sha != head})
    if wrong:
        raise ProofError(f"the proof records no agent head {head}: its focused-proof step records "
                         f"agent head {' '.join(wrong)}")
    recorded = {tuple(s.split()) for s in sources if s}
    if len(recorded) > 1:
        raise ProofError(f"the proof's source-binding, focused-proof step and pytest commands disagree: "
                         f"{sorted(' '.join(s) for s in recorded)}")
    if (not _stock_focused_step(detail) and named != {head}
            and not (focused_shas and all(sha == head for sha in focused_shas))):
        raise ProofError(f"the proof records no agent head {head}: neither its source-binding.json "
                         f"nor a focused-proof step's FOCUSED_AGENT_SHA names it")
    return " ".join(recorded.pop()) if recorded else None


@dataclass(frozen=True)
class RecordsRefresh:
    number: int
    previous_head: str
    pr_base: str


def find_records_pr(repo: str, branch: str, head_sha: str, deadline: float, *,
                    refresh: RecordsRefresh | None = None) -> dict | None:
    """Only a just-refreshed draft may briefly report its exact pre-push head."""
    from urllib.parse import urlencode

    query = urlencode({"head": f"{repo.split('/')[0]}:{branch}", "base": "main", "state": "open"})
    # Six five-second waits, with up to 15 seconds of additional API time.
    retries = 6 if refresh else 0
    if refresh:
        deadline = min(deadline, time.monotonic() + 45)
    for remaining in range(retries, -1, -1):
        pulls = _proof_api(repo, f"pulls?{query}", deadline)
        if pulls == [] and not refresh:
            return None
        if not isinstance(pulls, list) or len(pulls) != 1:
            raise ProofError("could not identify a unique open records PR")
        pr = pulls[0]
        if (type(pr.get("number")) is not int or pr["state"] != "open"
                or pr["head"]["repo"]["full_name"] != repo or pr["head"]["ref"] != branch
                or pr["base"]["ref"] != "main" or not pr["base"]["sha"]):
            break
        if refresh and (pr["number"] != refresh.number or pr.get("draft") is not True
                        or pr["base"]["sha"] != refresh.pr_base):
            break
        if pr["head"]["sha"] == head_sha:
            return pr
        if not refresh or pr["head"]["sha"] != refresh.previous_head or not remaining:
            break
        time.sleep(min(5, _remaining(deadline)))
    raise ProofError(f"records PR does not match {branch} at {head_sha} targeting main")


def _records_run(repo: str, pr: dict, deadline: float) -> dict | None:
    """Only the newest run for this PR and candidate can prove it."""
    head, base = pr["head"], pr["base"]
    workflow = Path(RECORDS_PROOF_WORKFLOW).name
    endpoint = f"actions/workflows/{workflow}/runs?event=pull_request&head_sha={head['sha']}"
    runs = _proof_api(repo, endpoint, deadline)["workflow_runs"]
    for run in sorted(runs, key=lambda row: row["id"], reverse=True):
        if (run["event"] == "pull_request" and run["path"] == RECORDS_PROOF_WORKFLOW
                and run["head_sha"] == head["sha"] and run["head_branch"] == head["ref"]
                and any(p["number"] == pr["number"] and p["head"]["sha"] == head["sha"]
                        and p["base"]["sha"] == base["sha"] for p in run["pull_requests"])):
            return run
    return None


def _check_records_jobs(run: dict, jobs: list[dict]) -> None:
    from ci_shards import SHARDS

    # docs.yml's aggregate checks that every shard used the same merge tree,
    # attempt and full test census. A records-only skip is not a test pass.
    prefix = f"run {run['id']} {RECORDS_PROOF_JOB}"
    shards = [j for j in jobs if j["name"].startswith(RECORDS_PROOF_JOB)]
    names = sorted(j["name"] for j in shards)
    for job in shards:
        if job["status"] != "completed" or job["conclusion"] != "success":
            raise ProofError(f"{prefix} {job['conclusion']} ({job['name']})")
    legacy = names == [RECORDS_PROOF_JOB]
    if not legacy and names != sorted(f"{RECORDS_PROOF_JOB} ({i})" for i in range(SHARDS)):
        raise ProofError(f"{prefix} needs exactly shards 0 through {SHARDS - 1}")
    aggregate = [j for j in jobs if j["name"] == "documentation"]
    if (aggregate or not legacy) and (len(aggregate) != 1 or aggregate[0]["status"] != "completed"
                                      or aggregate[0]["conclusion"] != "success"):
        raise ProofError(f"{prefix} has no green documentation aggregate")
    if run["status"] != "completed" or run["conclusion"] != "success":
        raise ProofError(f"{prefix} workflow {run['conclusion']}")


def prove_on_records_pr(
    spec: CardSpec,
    holder: str,
    task_branch: str,
    head_sha: str,
    selectors: str,
    *,
    no_post: bool,
    poll_interval: int,
    deadline: float,
    steps: int,
    base_sha: str,
    start_time: float,
    create_records_pr: bool = False,
    close_created_pr: bool = True,
    refresh: RecordsRefresh | None = None,
    before_post: Callable[[dict], None] | None = None,
) -> dict:
    """Verify one complete records PR run for the exact pushed head.

    A throwaway draft this proof itself opens (`created_pr_number`) is ephemeral: once the proof is
    over — green or blocked — it is closed (`close_created_pr`), so a proof run leaves no zombie
    draft behind. A pre-existing PR is only ever verified, never touched."""
    pr = run = None
    created_pr_number = None
    reason = ""
    try:
        pr = find_records_pr(spec.repo, task_branch, head_sha, deadline, refresh=refresh)
        if pr is None and create_records_pr and not refresh:
            dispatch_guard.check()
            try:
                opened = _proof_api(spec.repo, "pulls", deadline, payload={
                    "head": task_branch, "base": "main", "draft": True,
                    "title": f"{spec.card} records proof", "body": f"{spec.board_url}\n\nHead: {head_sha}"})
            except ProofRefused as exc:
                # Nothing was created. The BLOCKED published below names the draft the Lead opens by hand.
                raise PrRefused(f"PR to open: {spec.repo} {task_branch} -> main ({exc})", "main") from exc
            created_pr_number = opened.get("number") if isinstance(opened, dict) else None
            if type(created_pr_number) is not int:
                raise ProofError("the records draft this proof opened reported no PR number")
            pr = find_records_pr(spec.repo, task_branch, head_sha, deadline)
        if pr is None:
            raise ProofError(f"no records PR for {task_branch} at {head_sha}; open a draft against main")
        while True:
            run = _records_run(spec.repo, pr, deadline)
            if run and run["status"] == "completed":
                break
            time.sleep(min(max(1, poll_interval), _remaining(deadline)))
        jobs = _proof_api(spec.repo, f"actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs", deadline)
        if jobs.get("total_count", len(jobs["jobs"])) != len(jobs["jobs"]):
            raise ProofError("incomplete records workflow job list")
        _check_records_jobs(run, jobs["jobs"])
        current = find_records_pr(spec.repo, task_branch, head_sha, deadline)
        if (not current or current["number"] != pr["number"]
                or current["base"]["sha"] != pr["base"]["sha"]
                or (refresh and current.get("draft") is not True)):
            raise ProofError("records PR changed during proof")
    except ProofError as exc:
        reason = str(exc)
    except (KeyError, TypeError, AttributeError):
        reason = "incomplete GitHub records proof metadata"
    finally:
        # The ephemeral draft is closed whatever the proof concluded: a transient close failure is
        # logged by the helper, never raised, so it cannot mask the result published below.
        if created_pr_number is not None and close_created_pr:
            close_ephemeral_pr(spec.repo, created_pr_number,
                               "Closing ephemeral records-proof draft PR after proof completion.")

    if reason:
        kind = "BLOCKED"
        if pr:
            reason = f"records PR #{pr['number']} not green: {reason}"
        body = (f"BLOCKED {spec.card} {reason}\n"
                f"decision: verify the records PR and its documentation-tests for {task_branch} at {head_sha}\n"
                f"recommendation: inspect the PR before retrying proof\n"
                f"continuing work: none")
    else:
        kind = "READY-PROOF"
        body = (f"READY-PROOF {spec.repo} {task_branch} {head_sha} {selectors or spec.proof} "
                f"(records PR #{pr['number']}; documentation-tests green: run {run['id']}) "
                f"claims left: {spec.claims_left}")

    post_text = format_board_post(spec, holder, kind, body)
    result = {"status": kind, "steps": steps, "base_sha": base_sha, "head_sha": head_sha,
              "selectors": selectors, "records_pr": pr["number"] if pr else None,
              "run_ids": [run["id"]] if run else [],
              "elapsed_seconds": round(time.monotonic() - start_time, 1), "post": post_text}
    if reason:
        result["reason"] = reason
    return publish_result(spec, result, no_post, before_post)


# What a check on a pack PR's head may conclude and still pass, as GitHub's own merge box reads it.
PACK_PR_PASS = ("success", "neutral", "skipped")


def find_pack_pr(repo: str, branch: str, head_sha: str, deadline: float) -> dict | None:
    """The one open draft PR of a pack-PR card's task branch when its head is exactly `head_sha`; None
    when the branch has none. Any other shape refuses, a PR marked ready for review included: proof
    publishes on a draft only."""
    from urllib.parse import urlencode

    query = urlencode({"state": "open", "head": f"{repo.split('/')[0]}:{branch}"})
    pulls = _proof_api(repo, f"pulls?{query}", deadline)
    if not isinstance(pulls, list) or len(pulls) > 1:
        raise ProofError("could not identify a unique open pack PR")
    if not pulls:
        return None
    pr = pulls[0]
    # GitHub spells a repository as its name is cased (`banodoco/Steerable-Motion`); a card's is casefolded.
    if (pr["state"] != "open" or pr["head"]["repo"]["full_name"].casefold() != repo.casefold()
            or pr["head"]["ref"] != branch or pr["head"]["sha"] != head_sha
            or pr.get("draft") is not True):
        raise ProofError(f"pack PR does not match {branch} at {head_sha} as a draft")
    return pr


def pack_pr_base(repo: str, release: str, pinned_sha: str, deadline: float) -> str:
    """Where a pack PR goes: the branch its pin sits on — the repository's release branch for the
    card's release (`release/<N>/main`) when the pin is on it, the repository's default branch
    otherwise (`agent/shared/pipeline.md#branches-and-pull-requests`). A repository without that
    release branch, and a pin whose frozen legacy history shares none with it, land on the default
    branch. The default branch is read first, so a refusal below still names where the PR goes."""
    default = _proof_api(repo, "", deadline)["default_branch"]
    branch = f"release/{release}/main" if release else ""
    return branch if branch and _pin_on_branch(repo, branch, pinned_sha, deadline) else default


def _pin_on_branch(repo: str, branch: str, pinned_sha: str, deadline: float) -> bool:
    """Whether the pin sits on `branch`: a compare GitHub answers 404 for when the two share no
    history, and for a branch the repository does not have (`proof_workflow_path`'s convention).
    False when there is no pin to test; any other refused or failed read is raised as it is."""
    if not re.fullmatch(r"[0-9a-f]{40}", pinned_sha or ""):
        return False
    try:
        _proof_api(repo, f"compare/{branch}...{pinned_sha}", deadline)
    except ProofRefused as exc:
        if re.search(r"\bHTTP 404\b", str(exc)):
            return False
        raise
    return True


def open_pack_pr(spec: CardSpec, branch: str, head_sha: str, deadline: float) -> dict:
    """The draft PR a pack-PR card proves on: the open draft PR of its task branch at `head_sha`, or one
    opened from that branch to the branch its pin sits on (`pack_pr_base`). Draft only: the dispatcher
    never merges it or pushes that base.

    Unlike an ephemeral `records proof` draft, this PR is the card's landing vehicle, not a throwaway
    of the proof run: it stays open for the owner to land (`task_dispatch` persists its number and
    reads its checks on later passes, closing it only through `task close --pr`). It is therefore
    never closed by `close_ephemeral_pr`. A lookup or creation GitHub refuses outright creates
    nothing here (`PrRefused`): the receipt then names the PR the Lead opens by hand."""
    base = None
    try:
        base = pack_pr_base(spec.repo, spec.release, spec.pinned_sha, deadline)
        pr = find_pack_pr(spec.repo, branch, head_sha, deadline)
        if pr is not None:
            return pr
        dispatch_guard.check()
        _proof_api(spec.repo, "pulls", deadline, payload={
            "head": branch, "base": base, "draft": True,
            "title": f"{spec.card} pack proof", "body": f"{spec.board_url}\n\nHead: {head_sha}"})
    except ProofRefused as exc:
        # GitHub refused to say where the PR goes, to list it or to create it, so none was created
        # here: the receipt records the PR the Lead opens, and a later pass finds it.
        raise PrRefused(str(exc), base) from exc
    pr = find_pack_pr(spec.repo, branch, head_sha, deadline)
    if pr is None:
        raise ProofError(f"pack PR for {branch} is not listed after it opened")
    return pr


def repo_has_workflows(repo: str, deadline: float) -> bool:
    """Whether a repository declares any Actions workflow at all (`total_count` > 0), i.e. whether a
    check run can ever appear for a commit there. Steerable-Motion and poms_packs carry none, so
    their pack cards prove on an isolated focus and the PR itself (releases/18/briefs/
    steerable-motion.md), never on checks that cannot run."""
    page = _proof_api(repo, "actions/workflows?per_page=1", deadline)
    total = page.get("total_count") if isinstance(page, dict) else None
    if type(total) is not int:
        raise ProofError(f"{repo} has no readable Actions workflow list")
    return total > 0


def pack_pr_green(repo: str, pr_number: int, head_sha: str, deadline: float) -> bool:
    """Whether every check on the pack PR's head has completed and passed (True), or some is still
    queued or running (False). A failed, cancelled, timed-out or action-required check fails the
    proof. A head with no check yet normally proves nothing and stays pending; the one exception is
    a repository that declares no Actions workflow, which can never produce a check run."""
    page = _proof_api(repo, f"commits/{head_sha}/check-runs?per_page=100", deadline)
    runs = page["check_runs"]
    if not isinstance(runs, list) or page["total_count"] != len(runs):
        raise ProofError(f"pack PR #{pr_number} has an incomplete check list at {head_sha}")
    failed = sorted(f"{run['name']} {run['conclusion']}" for run in runs
                    if run["status"] == "completed" and run["conclusion"] not in PACK_PR_PASS)
    if failed:
        raise ProofFailed(f"pack PR #{pr_number} check {failed[0]}")
    if not runs:
        # No check run yet: pending unless the repository declares no workflow at all, in which case
        # none can ever appear and the empty list is final rather than premature.
        return not repo_has_workflows(repo, deadline)
    return all(run["status"] == "completed" for run in runs)


def pack_pr_result(spec: CardSpec, holder: str, branch: str, base: str, head: str, selectors: str,
                   pr_url: str, reason: str = "") -> dict:
    """A pack-PR card's board result, in the shape of `focus_result`: READY-PROOF when every check of
    its draft PR passed, BLOCKED when one did not. The PR stands where a dispatched run would."""
    if reason:
        kind = "BLOCKED"
        body = (f"BLOCKED {spec.card} {reason}\n"
                f"decision: verify the pack PR checks for {spec.repo} {branch} at {head}\n"
                f"recommendation: inspect {pr_url} before retrying\n"
                f"continuing work: none")
    else:
        kind = "READY-PROOF"
        body = (f"READY-PROOF {spec.repo} {branch} {head} {selectors} (pack PR checks: {pr_url}) "
                f"claims left: {spec.claims_left}")
    return dict(status=kind, base_sha=base, head_sha=head, run_id=None, run_url=pr_url, selectors=selectors,
                post=format_board_post(spec, holder, kind, body), **({"reason": reason} if reason else {}))


_PACK_ROUTE = re.compile(
    r"([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?"
    r"(?:\s*,\s*[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?|\s+and\s+[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?)*)"
    r"\s+by\s+pack\s+PR", re.I)


def _ctx_text(ctx, name: str) -> str:
    value = getattr(ctx, name, "")
    return value if isinstance(value, str) else ""


def pack_pr_route(ctx) -> dict[str, str]:
    """`{repository: its short name as recorded}` for the repositories this plan's branch record
    routes `by pack PR` (the lane brief's Branches cell, as `_dev_branch_pairs` reads it)."""
    owner = _ctx_text(ctx, "repository").split("/")[0]
    if not owner:
        return {}
    names = {}
    for match in _PACK_ROUTE.finditer(_ctx_text(ctx, "branch_record")):
        for piece in re.split(r"\s*,\s*|\s+and\s+", match.group(1), flags=re.I):
            token = piece.strip()
            if not token:
                continue
            repo = token if "/" in token else f"{owner}/{token}"
            names[repo.casefold()] = repo.rsplit("/", 1)[-1]
    return names


def pack_pr_pins(ctx) -> dict[str, str]:
    """`{repository: pinned SHA}` for the repositories this plan records as reached by pack PR.

    Both halves must be recorded for this plan, and both fail closed: the repository name in
    the branch record's `by pack PR` route (the lane brief's Branches cell, as
    `_dev_branch_pairs` reads it), and exactly one pinned revision naming that repository in
    the plan, its inputs or the lane brief. A name with no single recorded pin, and any
    repository the record does not name, is omitted, so the caller still refuses it."""
    names = pack_pr_route(ctx)
    texts = [_ctx_text(ctx, name) for name in ("inputs", "plan", "lane_text")]
    pins = {}
    for repo, name in names.items():
        found = set()
        for text in texts:
            found.update(m.group(1).casefold() for m in re.finditer(
                rf"github\.com/{re.escape(repo)}/(?:tree|blob)/([0-9a-f]{{40}})\b", text, re.I))
            found.update(m.group(1).casefold() for m in re.finditer(
                rf"\|\s*`?{re.escape(name)}`?\s*\|\s*`([0-9a-f]{{40}})`", text, re.I))
        if len(found) == 1:
            pins[repo] = found.pop()
    return pins


def resolve_target(pairs: dict[str, str], named: set[str], override: str | None, *, many: bool = False) -> str:
    """Choose one recorded repository. An input or proof mention is not a write grant.

    `many` is for a caller that runs each named repository as its own worker under one holder
    (the dispatcher's `also` grant): one run still writes one repository."""
    if len(named) > 1 and not many:
        raise ValueError("multi-repository card requires the orchestrator")
    if override:
        repo = override if "/" in override else f"banodoco/{override}"
    elif named:
        repo = "banodoco/" + next(iter(named))
    elif len(pairs) == 1:
        repo = next(iter(pairs))
    else:
        raise ValueError("ambiguous repository: specify a recorded target")
    if repo.casefold() not in pairs or (
            named and repo.rsplit("/", 1)[-1].casefold() not in {name.casefold() for name in named}):
        raise ValueError("target disagrees with the card or its recorded plan branches")
    return repo.casefold()


def _extract_orchestrator(brief_text: str | None) -> str:
    if brief_text:
        m = re.search(r"mailbox\s+`([^`]+)`|\*\*Orchestrator:\*\*[^\n]*?(?:signing|sign-off)\s+`([^`]+)`", brief_text)
        if m:
            return m[1] or m[2]
    return "all"


def _extract_lane_name(brief_text: str | None, brief_path: str) -> str:
    if brief_text:
        m = re.search(r"^\*\*Lane:\*\*\s*(\S+)", brief_text, re.M)
        if m:
            return m[1]
    return Path(brief_path).stem


def load_card_spec(root: Path, plan: str, card: str, *, lane: str | None = None,
                   repo_override: str | None = None, branch_override: str | None = None,
                   pairs: dict[str, str] | None = None, multi_repository: bool = False) -> CardSpec:
    """`pairs` replaces the plan's recorded repository/plan-branch pairs, for a caller that has
    checked another recorded landing (the dispatcher's direct release-main landing).
    `multi_repository` resolves `repo_override` as one repository of a card that names several."""
    import otto_dev
    from types import SimpleNamespace
    from records import source_repository

    from otto.config import load_workspace
    ws = load_workspace(root, validate_registrations=False)
    ctx = otto_dev._dev_context(ws, SimpleNamespace(plan=str(plan)))
    row = otto_dev._dev_task_row(ctx, card)
    board = otto_dev._dev_board(ctx)
    # _dev_board returns the whole issue dict; the spec (and gh issue comment) need the number.
    board_number = board["number"] if isinstance(board, dict) else board
    planning_repo = source_repository(root) or "banodoco/astrid-dev"
    board_url = f"https://github.com/{planning_repo}/issues/{board_number}"

    brief_path = str(getattr(ctx, "lane_path", None) or lane or "")
    brief_text = getattr(ctx, "lane_text", None)
    pairs = otto_dev._dev_branch_pairs(ctx) if pairs is None else pairs
    # The dispatcher expands path-labelled aliases when it builds a joined
    # grant. Resolve the same set here, before validating every branch.
    named = otto_dev._dev_dispatch_repositories(row)
    pinned_sha = landing = ""
    try:
        repo = resolve_target(pairs, named, repo_override, many=multi_repository)
    except ValueError as exc:
        if "target disagrees" not in str(exc):
            raise
        # A repository the plan records no plan branch for may still be its recorded
        # pack-PR repository, branched from its recorded pin (see `pack_pr_pins`).
        pins = pack_pr_pins(ctx)
        owner = _ctx_text(ctx, "repository").split("/")[0]
        if repo_override:
            candidates = [repo_override if "/" in repo_override else f"{owner}/{repo_override}"]
        else:
            candidates = [f"{owner}/{name}" for name in named]
        found = [c.casefold() for c in candidates if c.casefold() in pins]
        if len(found) != 1:
            raise
        pairs = {found[0]: pins[found[0]]}
        repo = resolve_target(pairs, named, repo_override)
        pinned_sha, landing = pairs[repo], "pack-pr"
    plan_branch = pairs[repo]
    orchestrator = _extract_orchestrator(brief_text)
    lane_name = _extract_lane_name(brief_text, brief_path)
    run_id = (otto_dev._dev_board_run(ws, board) if isinstance(board, dict) and board.get("body")
              else getattr(ctx, "run_id", None) or f"r{ctx.release}-p{plan}")

    return CardSpec(
        plan=str(plan),
        card=card,
        outcome=row.outcome,
        scope=row.scope,
        proof=row.proof,
        route=row.route.strip(),
        repo=repo,
        plan_branch=plan_branch,
        board_number=board_number,
        board_url=board_url,
        brief_path=brief_path,
        lane=lane_name,
        orchestrator=orchestrator,
        run_id=run_id,
        release=str(getattr(ctx, "release", "") or ""),
        pinned_sha=pinned_sha,
        landing=landing,
    )


# Long marked integration suites can outlast a worker's command limit; hosted proof runs them.
INTEGRATION_LOCAL_NOTE = ("Locally, run only the commands without `-m integration`; for each `-m integration` "
                          "command run just `--collect-only -q` on its files. Hosted proof runs the full "
                          "integration suites on your pushed commit. Commit before you finish. ")

# A native author judges instead of typing: its routine work goes to scripts/unit_helper.py
# (owner, 14 Dec 2026: Opus provides judgment and Muse or GLM do the work). Name it by absolute path:
# the author runs with cwd set to its task worktree, which may belong to another repository with no
# `scripts/unit_helper.py`, so a relative call finds nothing and the card silently makes no change
# (#5476/8248700752, RM#22/8248716166). A missing helper is not a reason to stop — the author does the
# work itself and still runs the focused tests.
UNIT_HELPER = SCRIPTS_DIR / "unit_helper.py"
FARM_OUT_NOTE = (
    "You are the judge, not the typist: send implementation, search, test runs and mechanical edits to "
    f"`python3 {UNIT_HELPER}` (route N for routine work, route X for hard work), which runs one bounded "
    "sub-task in a scratch worktree and returns its diff. If that helper is unavailable in this workspace, "
    "do the work yourself. Review each returned diff, apply what is right, "
    "write yourself only what needs your judgment, and name each helper call in your reply.\n")


def _proof_instruction(spec: CardSpec, *, native: bool) -> str:
    """Use the same selectors the runner will check, separate from the local command."""
    selectors = extract_proof_selectors("", spec.proof, spec.repo)
    action = "Return" if native else "Put on your last commit"
    instruction = (
        f"{action} exactly one trailer line, `Proof: {selectors or '<selectors>'}`. "
        "Include all and only the declared test files, separated by spaces. "
        "Never include the command, options or prose in the trailer. "
        "If a rerun or a second selector set is needed, fold its selectors onto this same single line, "
        "space-separated, rather than emitting a second Proof trailer line.")
    if not selectors:
        instruction += " Replace <selectors> with the focused test paths."
    if spec.repo != "banodoco/astrid-app":
        instruction += (" You may use pytest node IDs within those same files, covering every file. "
                        "Use repo-rooted paths for tests run from inside a subpack.")
    return instruction


def build_task_start_message(spec: CardSpec, holder: str, base_sha: str, task_branch: str,
                             plan_folder: str, *, provider: str = "muse",
                             start_ref: str | None = None, native: bool = False) -> str:
    author = {"muse": "Muse Ember", "codex": "Codex Astra", "codex-bound": "Codex",
              "deepseek-flash": "DeepSeek Flash"}.get(provider, "supervised native")
    # An author whose Git metadata is read-only — a native subagent, or Codex under its
    # `workspace-write` sandbox — must leave its edits in the worktree: the runner commits exactly the
    # files the author's reply names, so the base SHA the runner checks after it returns is unchanged.
    # Telling that author to commit would ask for something the read-only Git check refuses
    # (RM#22/8176423295); only an author that owns its Git metadata is told to commit on the branch.
    read_only_git = native or provider in {"codex", "codex-bound"}
    instruction = ("Leave edits uncommitted. The controller owns Git metadata. Work only in this worktree."
                   if read_only_git else f"Commit on {task_branch}, cut from that SHA.")
    return (
        f"You are {holder}, the {author} author of ONE task of the {spec.lane} lane, "
        f"created by dispatcher {spec.lane}-deployer-manager. "
        f"Follow agent/roles/worker/chatgpt-task.md in banodoco/astrid-dev; "
        f"the lane brief {spec.brief_path} on main is your authority and wins where they differ.\n"
        f"Task: {spec.card} in plans/{plan_folder}/tasks.md on main. "
        f"Outcome: {spec.outcome}. "
        f"Expected scope (advisory): {spec.scope}. Make necessary supporting edits for this outcome "
        "in the assigned repository. Explain unexpected files in the commit. Honor explicit exclusions, "
        "protected resources and other writers' reservations.\n"
        f"Repository: {spec.repo}. Base: {start_ref or spec.plan_branch} at {base_sha}. "
        f"{instruction} Open no pull request.\n"
        f"Focused tests: {spec.proof}. Run them in this workspace first. "
        f"{INTEGRATION_LOCAL_NOTE if '-m integration' in spec.proof else ''}"
        f"{_proof_instruction(spec, native=read_only_git)}\n"
        f"Board: {spec.board_url} (to: {spec.orchestrator}). "
        f"Do not post on GitHub or push branches yourself; the runner pushes your branch and "
        f"posts READY-PROOF or BLOCKED when you finish, "
        + (
            f"proving on the records PR opened for {task_branch}: its documentation-tests shards "
            f"are the venue, so a local pass is not the proof.\n"
            if records_proof_route(spec.repo)
            else f"on the draft pack PR opened for {task_branch} from the pinned {spec.pinned_sha}: "
                 f"draft PR only, never merge it yourself and never push that base branch.\n"
            if getattr(spec, "landing", "") == "pack-pr"
            else f"after dispatching {DEFAULT_PROOF_WORKFLOW} on {task_branch}.\n"
        )
        + f"Decide yourself anything inside May touch that keeps every existing assertion. "
        f"Then stop. Do not merge, tick tasks.md or start another task.\n"
        + (FARM_OUT_NOTE if native else "")
    )


def extract_proof_selectors(commit_msg: str, card_proof: str, repo: str) -> str:
    m = _PROOF_TRAILER_RE.search(commit_msg)
    if m and m[1].strip():
        return m[1].strip()
    if repo == "banodoco/astrid-app":
        found = []
        for index, part in enumerate(card_proof.split("`")):
            for token in _APP_CARD_RE.findall(part):
                # Backticks delimit literal code. Only strip prose punctuation outside it.
                if index % 2 == 0:
                    token = token.rstrip(",;").removesuffix(".")
                    if token.startswith("(") and token.endswith(")"):
                        token = token[1:-1]
                found.append(token)
    else:
        found = _SELECTOR_RE.findall(card_proof)
    if found:
        normalized = []
        for sel in found:
            if repo.endswith("astrid-agent") and sel.startswith("test_") and "/" not in sel:
                normalized.append(f"tests/packs/h3_av/{sel}")
            else:
                normalized.append(sel)
        return " ".join(dict.fromkeys(normalized))
    return ""


def _subpack_prefix_allowed(prefix: str, scope: str) -> bool:
    """Whether `prefix` (without trailing slash) is a valid pack/subpack root for a relative selector."""
    parts = prefix.split("/")
    if not parts or any(p in {"", ".", ".."} for p in parts):
        return False
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*", prefix):
        return False
    # A `subpacks/<name>` prefix is a standard pack sub-root; any other nested prefix must be
    # explicitly named in the card's Scope.
    if len(parts) >= 2 and parts[0] == "subpacks":
        return True
    return bool(scope) and bool(re.search(rf"(?<![\w./-]){re.escape(prefix)}(?![\w.-])", scope))


def _selector_matches_expected(actual: str, expected: str, *, repo: str = "", scope: str = "",
                               worktree: Path | None = None) -> bool:
    if actual == expected:
        return True
    if repo == "banodoco/astrid-app":
        return False
    if not _SELECTOR_RE.fullmatch(actual):
        return False
    suffix = "/" + expected
    if not actual.endswith(suffix):
        return False
    prefix = actual[:-len(suffix)]
    if not _subpack_prefix_allowed(prefix, scope):
        return False
    if worktree is not None:
        # Never let a nested file shadow an existing root-level selector named on the card.
        expected_file = worktree / expected.split("::", 1)[0]
        actual_file = worktree / actual.split("::", 1)[0]
        if expected_file.exists() or not actual_file.exists():
            return False
    return True


def _node_ids_inside(actual_tokens: list[str], expected_tokens: list[str], *, repo: str = "",
                     scope: str = "", worktree: Path | None = None) -> bool:
    """Whether every declared selector is covered by node ids inside it and nothing else is named."""
    if len(set(actual_tokens)) != len(actual_tokens):
        return False
    covered = set()
    for actual in actual_tokens:
        file, _, node = actual.partition("::")
        index = next((i for i, expected in enumerate(expected_tokens)
                      if (node and file == expected)
                      or _selector_matches_expected(file, expected, repo=repo, scope=scope,
                                                    worktree=worktree)), None)
        if index is None:
            return False
        covered.add(index)
    return len(covered) == len(expected_tokens)


def proof_selectors_match(actual: str, expected: str, *, repo: str = "", scope: str = "",
                          worktree: Path | None = None) -> bool:
    """Whether a commit's `Proof:` selectors match the card's expected selectors.

    Matching is order-insensitive (exact 1-to-1 correspondence without duplicates or extras).
    Outside `banodoco/astrid-app`, a repo-rooted pack/subpack selector (`<prefix>/<expected>`,
    such as `subpacks/context_smashing/tests/test_omni_blend.py`) also matches a card's
    subpack-relative selector (`tests/test_omni_blend.py`) when `<prefix>` is a valid subpack
    root (or named in the card's Scope) and, when a worktree is available, the unprefixed path
    does not exist while the repo-rooted path does.

    A pytest node-id list inside the card's own selectors also matches, which is what the
    generated worker prompt asks an author for (#6437 item 2): every declared selector must be
    covered by at least one node id in its own file, and no node id may name a file the card did
    not declare. A list that misses a declared selector, or adds one, is still refused.
    """
    actual_tokens = actual.split()
    expected_tokens = expected.split()
    if not actual_tokens or not expected_tokens:
        return False
    if set(actual_tokens) == set(expected_tokens):
        return True
    if _node_ids_inside(actual_tokens, expected_tokens, repo=repo, scope=scope, worktree=worktree):
        return True
    if len(actual_tokens) != len(expected_tokens) or len(set(actual_tokens)) != len(actual_tokens):
        return False
    if repo == "banodoco/astrid-app":
        return False
    expected_set = set(expected_tokens)
    actual_set = set(actual_tokens)
    unmatched_actual = [t for t in actual_tokens if t not in expected_set]
    unmatched_expected = [t for t in expected_tokens if t not in actual_set]
    if len(unmatched_actual) != len(unmatched_expected):
        return False
    remaining = list(unmatched_expected)
    for act in unmatched_actual:
        match_idx = next(
            (i for i, exp in enumerate(remaining)
             if _selector_matches_expected(act, exp, repo=repo, scope=scope, worktree=worktree)),
            None,
        )
        if match_idx is None:
            return False
        remaining.pop(match_idx)
    return not remaining


def parse_muse_json_steps(stdout: str) -> int:
    usage_calls = 0
    proposed = 0
    legacy_steps = 0
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        ptype = event.get("payload_type", "")
        payload = event.get("payload") or {}
        if ptype == "run.usage":
            usage_calls = max(usage_calls, int(payload.get("completed_calls") or payload.get("calls") or 0))
        elif ptype == "task.lifecycle.proposed":
            proposed += 1
        elif str(event.get("type", "")).lower() in ("step_start", "model_step", "turn_start"):
            legacy_steps += 1
    return usage_calls or proposed or legacy_steps


def parse_muse_terminal_reason(stdout: str) -> str:
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("payload_type") == "run.terminal.failed":
            reason = (event.get("payload") or {}).get("reason")
            if reason:
                return str(reason)
    return ""


def format_board_post(spec: CardSpec, holder: str, kind: str, body: str) -> str:
    msg_id = f"{holder}-{uuid.uuid4().hex[:8]}"
    return (
        f"run: {spec.run_id}\n"
        f"message_id: {msg_id}\n"
        f"from: worker\n"
        f"from_session: {holder}\n"
        f"to: orchestrator\n"
        f"to_session: {spec.orchestrator}\n"
        f"type: {kind}\n"
        f"reply_to: none\n\n"
        f"{body}\n"
    )


def publish_result(spec, result, no_post, before_post):
    if not no_post:
        if before_post:
            try:
                before_post(result)
            except Exception:
                # The branch may already be pushed. Preserve the proof IDs
                # and both SHAs without publishing an obsolete success.
                return dict(result, status="RECONCILE",
                            reason="verify reservation, base and tested head before posting")
        try:
            comment = _run(["gh", "issue", "comment", str(spec.board_number), "--repo", RECORDS_PROOF_REPO,
                            "--body-file", "-"], input_text=result["post"], timeout=30)
            if comment.stdout and comment.stdout.strip().startswith(spec.board_url + "#issuecomment-"):
                result["comment"] = comment.stdout.strip()
        except subprocess.TimeoutExpired:
            # A timed-out post may have arrived. Never send a contradictory BLOCKED, and never post twice.
            result["post_failed"] = True
        except (OSError, subprocess.SubprocessError):
            # `gh issue comment` is porcelain and is refused in Claude Code cloud sessions (REST only):
            # post the same body through the REST comments endpoint instead.
            dispatch_guard.check()
            try:
                url = _post_comment_rest(spec, result["post"])
                if url:
                    result["comment"] = url
            except (OSError, subprocess.SubprocessError):
                result["post_failed"] = True
        if result.get("post_failed"):
            # Keep the holder-signed post. Posting it by hand under the orchestrator's name makes
            # `task accept` refuse it (the READY-PROOF author must be the holder), which forced
            # release-and-re-claim workarounds (12-13 Dec 2026). `ember_runner.py repost` sends this exact body.
            try:
                result["post_file"] = str(save_unposted(spec, result["post"]))
            except OSError:
                pass
    return result


UNPOSTED_DIR = DEFAULT_CACHE_DIR / "unposted"
_MESSAGE_ID_RE = re.compile(r"(?m)^message_id: (\S+)$")


def save_unposted(spec, post: str, directory: Path | None = None) -> Path:
    """Save a board post whose delivery failed or is uncertain, with its board, for `repost`."""
    directory = directory or UNPOSTED_DIR
    directory.mkdir(parents=True, exist_ok=True)
    found = _MESSAGE_ID_RE.search(post)
    name = found[1] if found else uuid.uuid4().hex
    path = directory / f"{name}.json"
    path.write_text(json.dumps({"board_number": spec.board_number, "board_url": spec.board_url,
                                "saved_at": int(time.time()), "post": post}, indent=2))
    return path


def _board_has_message(board_number: int, message_id: str, since_epoch: int) -> str:
    """The URL of a board comment already carrying `message_id`, or "" (a timed-out post may have arrived)."""
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(max(0, since_epoch - 3600)))
    listed = _run(["gh", "api", "--paginate",
                   f"repos/{RECORDS_PROOF_REPO}/issues/{board_number}/comments?per_page=100&since={since}",
                   "--jq", f'.[] | select(.body | contains("message_id: {message_id}\\n")) | .html_url'],
                  timeout=120)
    return next((line.strip() for line in (listed.stdout or "").splitlines() if line.strip()), "")


def repost(path: Path) -> tuple[int, str]:
    """Post a saved, holder-signed board message once. Returns (exit code, message)."""
    saved = json.loads(Path(path).read_text())
    post, board_number, board_url = saved["post"], int(saved["board_number"]), saved["board_url"]
    found = _MESSAGE_ID_RE.search(post)
    if not found:
        return 2, f"{path}: no message_id header; refusing to post an unsigned body"
    already = _board_has_message(board_number, found[1], int(saved.get("saved_at") or 0))
    if already:
        return 0, f"already posted: {already}"
    spec = type("Spec", (), {"board_number": board_number, "board_url": board_url})()
    url = _post_comment_rest(spec, post)
    if not url:
        return 1, "post failed; the file is kept, try again"
    Path(path).rename(Path(path).with_suffix(".posted.json"))
    return 0, f"posted: {url}"


def _post_comment_rest(spec, body: str) -> str:
    """Post one board comment with the REST API (`gh api`), for sessions where `gh issue comment` is refused."""
    payload = json.dumps({"body": body})
    posted = _run(["gh", "api", "--method", "POST", f"repos/{RECORDS_PROOF_REPO}/issues/{spec.board_number}/comments",
                   "--input", "-", "--jq", ".html_url"], input_text=payload, timeout=30)
    url = (posted.stdout or "").strip()
    return url if url.startswith(spec.board_url + "#issuecomment-") else ""


def focus_result(spec, holder, branch, base, head, selectors, run_id, reason="", workflow=DEFAULT_PROOF_WORKFLOW):
    url = f"https://github.com/{spec.repo}/actions/runs/{run_id}" if run_id else None
    if reason:
        kind = "BLOCKED"
        body = (f"BLOCKED {spec.card} {reason}\n"
                f"decision: verify proof for {spec.repo} {branch} at {head}\n"
                f"recommendation: inspect {url or workflow} before retrying\n"
                f"continuing work: none")
    else:
        kind = "READY-PROOF"
        body = f"READY-PROOF {spec.repo} {branch} {head} {selectors} ({url}) claims left: {spec.claims_left}"
    return dict(status=kind, base_sha=base, head_sha=head, run_id=run_id, run_url=url, selectors=selectors,
                post=format_board_post(spec, holder, kind, body), **({"reason": reason} if reason else {}))


PROVIDER_400 = "provider-400"  # The worker's model provider refused the request itself, deterministically.
_PROVIDER_400 = re.compile(
    r"(?i)\b(?:http(?:/\d(?:\.\d)?)?|status(?: code)?|error(?: code)?)\b[\s:=\"']*400\b"
    r"|\b400 bad request\b|\binvalid_request_error\b")


def provider_answered_400(*texts) -> bool:
    """Whether a worker's own output shows its model provider answering HTTP 400. Only a worker
    process's output is read here, never a `gh` or `git` call's: a GitHub 400 says nothing of the
    worker's model route."""
    return any(_PROVIDER_400.search(text or "") for text in texts)


class _WorkerBlocked(Exception):
    """A safe, local reason for refusing to publish the worker's result.

    `error_class` is a fixed, sanitized label for a failure a later pass may act on, never text."""

    def __init__(self, message="", error_class=None):
        super().__init__(message)
        self.error_class = error_class


class _StartRefused(_WorkerBlocked):
    """A refusal before the start acknowledgement: no worker started, so nothing is posted."""


def _check_worker_paths(paths):
    """Enforce repository safety independently of the card's file predictions."""
    for path in paths:
        parts = path.split("/")
        if any(part.casefold() in {"", ".", "..", ".git", ".ssh", ".aws"} for part in parts):
            raise _WorkerBlocked("unsafe worker path or private configuration")
        if parts[-1].casefold() in {".env", ".env.local", "id_rsa", "id_ed25519", ".netrc"}:
            raise _WorkerBlocked("private credential file in worker changes")


def _scope_review(paths, expected):
    """Compare every published commit, including renames and later reversions."""
    changed = sorted(set(paths))
    extra = [p for p in changed if not any(p == a or p.startswith(a + "/") for a in expected)]
    return {"changed": changed, "unexpected": extra}


def note_scope(result, repo, review):
    """Keep proof fields intact. Only a bounded, escaped sample goes on the board."""
    if review is None:
        return result
    result = dict(result, scope_review=review)
    extra = review["unexpected"]
    if extra and result.get("post") and result["status"] == "READY-PROOF":
        # Filenames are data, never board instructions, mentions or proof fields.
        sample = ", ".join(json.dumps(redact(p)[:200]) for p in extra[:8])
        sample = sample.replace(chr(96), r"\u0060").replace("@", r"\u0040")
        more = f" (+{len(extra) - 8} more)" if len(extra) > 8 else ""
        result["post"] = (result["post"].rstrip() + "\n\n"
                          f"Scope advisory for {repo} — {len(extra)} of {len(review['changed'])} "
                          f"files beyond the forecast. Review the diff and commit rationale. "
                          f"`{sample}`{more}\n")
    return result


#: The one line that closes an author's reply. A native relay worker wraps its block in prose, so the
#: `Proof:` line is found by scanning rather than by position (RM#22/8179184238).
_PROOF_LINE = re.compile(r"Proof: [\w./][\w./:@\[\], +()-]{0,1023}")


def _commit_requested_files(worktree: Path, response: Path, spec: CardSpec,
                            allowed: tuple[str, ...] | None, *, allow_trailer_only: bool = False) -> None:
    """Codex workspace-write can edit files but may have read-only Git metadata.

    When `allow_trailer_only` is true (a supervised `task_tip` retry whose tree is already
    committed and only its `Proof:` trailer needs correction), an unchanged worktree with a
    card-matching `Proof:` line creates a fast-forward `--allow-empty` commit preserving the
    exact tree without rewriting history.
    """
    if allowed is None or not response.is_file() or response.stat().st_size > 8192:
        return
    lines = response.read_text(encoding="utf-8").strip().splitlines()
    # A native relay worker wraps its `COMMIT`/`Proof:` block in prose (a summary, "I updated the
    # file…"); the old parse aborted on the first non-`COMMIT` line and left the work uncommitted,
    # which the caller then reported as "worker left no new commit" (RM#22/8179184238). So the
    # `Proof:` line is found by scanning from the end, prose around the block is skipped rather than
    # fatal, and a reply with no usable `COMMIT` line commits nothing — the caller's
    # `_controller_commit` fallback then stages the whole dirty tree.
    proof = next((index for index in range(len(lines) - 1, -1, -1)
                  if _PROOF_LINE.fullmatch(lines[index])), None)
    min_lines = 0 if allow_trailer_only else 1
    if proof is None or proof < min_lines:
        return
    proof_line = lines[proof]
    body = list(lines[:proof])
    rationale = []
    if len(body) >= 2 and body[-1].startswith("WHY "):
        why = body.pop()[4:].strip()
        if not why or len(why) > 400:
            return
        rationale = ["-m", "Supporting edits: " + redact(why)]
    paths = []
    for line in body:
        match = re.fullmatch(r"COMMIT ([\w.][\w./ @+-]*)", line)
        if not match:
            continue
        if any(part in {"", ".", "..", ".git"} for part in match[1].split("/")):
            return
        if (worktree / match[1]).is_dir():
            return
        paths.append(match[1])
    if paths:
        _check_worker_paths(paths)
        _run(["git", "--literal-pathspecs", "add", "--", *paths], cwd=worktree)
    staged = _run(["git", "diff", "--cached", "--name-only", "--no-renames", "-z"], cwd=worktree)
    staged_paths = [p for p in staged.stdout.split("\0") if p]
    if staged_paths:
        dispatch_guard.check()
        _run(["git", "--literal-pathspecs", "commit", "-m", f"{spec.card} ({spec.plan})",
              *rationale, "-m", proof_line, "--", *paths], cwd=worktree)
        return
    if not allow_trailer_only or _run(["git", "status", "--porcelain"], cwd=worktree).stdout:
        return
    trailer_selectors = proof_line[6:].strip()
    expected = extract_proof_selectors("", spec.proof, spec.repo)
    if (not trailer_selectors
            or (expected and not proof_selectors_match(
                trailer_selectors, expected, repo=spec.repo, scope=spec.scope, worktree=worktree))
            or (spec.repo == "banodoco/astrid-app"
                and not all(_APP_SELECTOR_RE.fullmatch(w) for w in trailer_selectors.split()))):
        return
    dispatch_guard.check()
    _run(["git", "commit", "--allow-empty", "-m", f"{spec.card} ({spec.plan})",
          "-m", proof_line], cwd=worktree)

CONTROLLER_COMMIT_NOTE = "controller-committed; worker did not commit"


def _controller_commit(worktree: Path, spec: CardSpec, allowed: tuple[str, ...] | None) -> bool:
    """Commit a clean author's pending edits when the card names its selectors."""
    if allowed is None:
        return False
    selectors = extract_proof_selectors("", spec.proof, spec.repo)
    if not selectors:
        return False
    _run(["git", "add", "--all"], cwd=worktree)
    staged = _run(["git", "diff", "--cached", "--name-only", "--no-renames", "-z"], cwd=worktree)
    paths = [p for p in staged.stdout.split("\0") if p]
    try:
        if not paths:
            raise _WorkerBlocked("worker left no changes")
        _check_worker_paths(paths)
    except _WorkerBlocked:
        _run(["git", "reset", "-q"], cwd=worktree)
        return False
    dispatch_guard.check()
    _run(["git", "commit", "-q", "-m", f"{spec.card} ({spec.plan})", "-m", f"Proof: {selectors}"],
         cwd=worktree)
    return True


def _note_controller_commit(result: dict) -> dict:
    result = dict(result, controller_commit=CONTROLLER_COMMIT_NOTE)
    if result.get("post"):
        result["post"] = result["post"].rstrip("\n") + f"\nnote: {CONTROLLER_COMMIT_NOTE}\n"
    return result


def _worker_env(provider: str, cache_dir: Path, *, keep_host_home: bool = False) -> dict[str, str]:
    """Minimal worker environment. HOME is a fresh empty directory unless keep_host_home."""
    keys = {"HOME", "USER", "PATH", "SHELL", "TMPDIR", "LANG", "LC_ALL", "XDG_CONFIG_HOME",
            "XDG_DATA_HOME", "XDG_CACHE_HOME", "SSL_CERT_FILE", "SSL_CERT_DIR",
            "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy", "no_proxy",
            "NODE_EXTRA_CA_CERTS"}
    keys.add("CODEX_HOME" if provider == "codex" else "MUSE_HOME")
    env = {key: os.environ[key] for key in keys if key in os.environ}
    if not keep_host_home:
        # A fresh, empty HOME keeps the operator's personal skills, agent config and
        # login stores (for example ~/.claude/skills) out of the author's context.
        host_home = Path(os.environ.get("HOME") or Path.home())
        if provider == "codex":
            env["CODEX_HOME"] = os.environ.get("CODEX_HOME") or str(host_home / ".codex")
        cache_dir.mkdir(parents=True, exist_ok=True)
        clean = Path(tempfile.mkdtemp(prefix="worker-home-", dir=cache_dir))
        env["HOME"] = str(clean)
        env["XDG_CONFIG_HOME"] = str(clean / ".config")
        env["XDG_DATA_HOME"] = str(clean / ".local" / "share")
    env["UV_CACHE_DIR"] = str(cache_dir / "uv")
    env["pnpm_config_store_dir"] = str(cache_dir / "pnpm-store")
    env["npm_config_store_dir"] = str(cache_dir / "pnpm-store")
    return env


def worker_command(provider: str, model: str, prompt_file: Path, response: Path, worktree_path: Path, *,
                    max_steps: int = DEFAULT_MAX_STEPS, effort: str | None = None,
                    muse_cli_login: bool = False, codex_binding: dict | None = None) -> tuple[list[str], str]:
    """One CLI worker's argv and its stdin: `muse exec` for Muse, `codex exec` for Codex.

    Muse Standard reads `META_API_KEY` from stdin only (`--api-key-stdin`), never from argv. A bound
    Codex route confines its shell commands to `CODEX_COMMAND_ENV`; the key itself is passed by
    `run_worker`, by environment name only.
    """
    if provider == "muse":
        cmd = ["muse", "exec", "--provider", "meta", "--model", model,
               "--contributor-mode", "off", "--prompt-file", str(prompt_file),
               "--max-model-steps", str(max_steps), "--workspace", str(worktree_path),
               "--json", "--yolo"]
        stdin = ""
        if not muse_cli_login:
            if not os.environ.get("META_API_KEY"):
                raise _WorkerBlocked("Muse Standard requires META_API_KEY or explicit CLI login")
            cmd.append("--api-key-stdin")
            stdin = os.environ["META_API_KEY"] + "\n"
    else:
        cmd = ["codex", "exec", "--json", "--model", model, "--sandbox", "workspace-write",
               "-c", f'model_reasoning_effort="{effort}"', "--output-last-message", str(response), "-"]
        if codex_binding:
            names = ",".join(f'"{n}"' for n in CODEX_COMMAND_ENV)
            cmd[-1:-1] = ["-c", f"shell_environment_policy.include_only=[{names}]",
                          "-c", "shell_environment_policy.ignore_default_excludes=true"]
        stdin = prompt_file.read_text(encoding="utf-8")
    return cmd, stdin


def run_worker(cmd: list[str], stdin: str, worktree_path: Path, *, provider: str, cache_dir: Path,
               timeout_seconds: float, muse_cli_login: bool = False,
               codex_binding: dict | None = None) -> subprocess.CompletedProcess[str]:
    """Run one CLI worker (`worker_command`) in `worktree_path` under a fresh HOME (`_worker_env`).

    A bound Codex route gets a private CODEX_HOME inside that HOME, removed with it. The key goes by
    environment only, by name from the binding, never in argv, files or logs.
    """
    worker_env = _worker_env(provider, cache_dir, keep_host_home=provider == "muse" and muse_cli_login)
    try:
        if codex_binding:
            home = Path(worker_env["HOME"]) / ".codex"
            home.mkdir(mode=0o700)
            shutil.copyfile(codex_binding["config"], home / "config.toml")
            (home / "config.toml").chmod(0o600)
            worker_env["CODEX_HOME"] = str(home)
            key_env = codex_binding.get("key_env")
            if key_env:
                if not os.environ.get(key_env):
                    raise _WorkerBlocked(f"{key_env} is not set for the Codex worker")
                worker_env[key_env] = os.environ[key_env]
        dispatch_guard.check_spawn()
        return subprocess.run(cmd, cwd=str(worktree_path), env=worker_env,
                               input=stdin, text=True, capture_output=True, timeout=timeout_seconds)
    finally:
        if worker_env.get("HOME") != os.environ.get("HOME"):
            shutil.rmtree(worker_env["HOME"], ignore_errors=True)


def run_ember_card(**kwargs) -> dict:
    """Compatibility entry point for the existing Ember CLI and callers."""
    if not kwargs.get("muse_cli_login") and not os.environ.get("META_API_KEY"):
        raise RuntimeError("META_API_KEY must be set in the environment (Standard mode)")
    return run_card(provider="muse", model=DEFAULT_MODEL, **kwargs)


def _fetch_origin(base_git: list[str], deadline: float, plan_branch: str = "") -> None:
    """Serialize remote-tracking ref updates across workers sharing a clone."""
    common = _run([*base_git, "rev-parse", "--path-format=absolute", "--git-common-dir"])
    with (Path(common.stdout.strip()) / "ember-fetch.lock").open("a") as lock:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise _WorkerBlocked("fetch timed out")
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(min(0.05, remaining))
        _run([*base_git, "fetch", "origin"], timeout=remaining)
        if plan_branch and not re.fullmatch(r"[0-9a-f]{40}", plan_branch):
            # A single-branch or shallow base clone does not track the plan branch by default: fetch it
            # with an explicit refspec so `origin/<plan branch>` exists as the start ref. A pack-PR
            # pin is a commit the plain fetch already reaches, never a branch of its own.
            remaining = max(deadline - time.monotonic(), 1.0)
            _run([*base_git, "fetch", "origin",
                  f"+refs/heads/{plan_branch}:refs/remotes/origin/{plan_branch}"], timeout=remaining)


def _fetch_card_origin(base_git: list[str], deadline: float, spec: CardSpec) -> None:
    """Records cards start from main; product cards must fetch their plan branch."""
    _fetch_origin(base_git, deadline, "" if records_proof_route(spec.repo) else spec.plan_branch)


def check_base_repo(base_repo: Path, repo: str) -> None:
    """Fail, naming the path and `--base-dir`, unless `base_repo` is a base clone: the top level of a
    git repository of its own. A missing directory, or one that is no git repository (or only sits
    inside another checkout), is what a wrong or missing `--base-dir` leaves behind."""
    which, hint = f"base clone of {repo}", f"pass --base-dir <directory holding a clone of {base_repo.name}>"
    if not base_repo.is_dir():
        raise ValueError(f"{which} not found: {base_repo} does not exist; {hint}")
    top = _run(["git", "-C", str(base_repo), "rev-parse", "--show-toplevel"], check=False)
    if top.returncode or Path(top.stdout.strip()).resolve() != base_repo.resolve():
        raise ValueError(f"{which} is not a git repository of its own: {base_repo}; {hint}")


def _reserve_deepseek_flash(holder: str, binding: dict) -> str:
    """The attempt ID of one DeepSeek Flash reservation in its Modal ledger.

    ``run_card`` reserves here before it acknowledges the start, so a refusal
    (an uncertain charge, the ceiling) launches no worker and leaves the holder
    unstarted on the board. A missing key or endpoint reserves and spends nothing.
    """
    if not (binding.get("base_url") or modal.default_base_url("deepseek-flash")):
        raise _StartRefused("missing catalog endpoint for the DeepSeek Flash route")
    try:
        override = binding.get("uncertain_override", {})
        return modal.reserve_attempt(
            Path(binding["ledger"]), float(binding["ceiling"]),
            float(binding.get("reserve", modal.DEFAULT_RESERVE)), holder, route="deepseek-flash",
            allow_uncertain=tuple(override.get("attempts", ())),
            owner_authority=override.get("authority", ""))
    except modal.LedgerRefused as exc:
        raise _StartRefused(f"DeepSeek Flash ledger refused: {exc}") from exc
    except RuntimeError as exc:
        raise _StartRefused(str(exc)) from exc


def _run_deepseek_flash(worktree: Path, prompt_text: str, binding: dict, timeout: int,
                        events_path: Path, *, model: str, attempt: str) -> tuple[int | None, str]:
    """One reserved DeepSeek Flash attempt (`_reserve_deepseek_flash`) through the Modal
    OMP harness, run and settled inside its ledger.

    Returns (exit code, final text). An uncertain charge blocks the card until the
    ledger is reconciled.
    """
    result = modal.run_attempt(
        worktree, prompt_text, binding.get("base_url") or modal.default_base_url("deepseek-flash"),
        model, timeout, Path(binding["ledger"]), attempt, route="deepseek-flash", events_path=events_path)
    answered_400 = bool(result.error) and str(result.error.get("errorStatus")) == "400"
    if result.charge is None:
        # An uncertain charge holds the card either way; a provider 400 on top of it still has to reach
        # the breaker, or the route keeps spending uncertain attempts on a request it always refuses.
        raise _WorkerBlocked("DeepSeek Flash charge uncertain; reconcile the Modal ledger "
                             "before the next attempt", PROVIDER_400 if answered_400 else None)
    if answered_400:
        raise _WorkerBlocked("DeepSeek Flash provider answered HTTP 400", PROVIDER_400)
    if model == modal.MANAGED_DEEPSEEK_MODEL and result.models != [model]:
        raise _WorkerBlocked("missing or mismatched managed DeepSeek model in OMP events")
    return result.exit_code, result.final_text

def worktree_holding(base_git: list[str], branch: str) -> str:
    """The path of the checkout holding `branch` in this clone, or "" when no worktree holds it.

    A porcelain listing gives one blank-line-separated block per worktree, the clone's own checkout
    included; the block naming the branch is the only one whose writer is live at that path.
    """
    listed = _run([*base_git, "worktree", "list", "--porcelain"], check=False)
    for block in listed.stdout.split("\n\n"):
        lines = block.splitlines()
        if f"branch refs/heads/{branch}" in lines:
            return next((line[len("worktree "):] for line in lines if line.startswith("worktree ")), "")
    return ""


def run_card(
    *,
    root: Path,
    plan: str,
    card: str,
    holder: str,
    provider: str,
    model: str,
    effort: str | None = None,
    muse_cli_login: bool = False,
    native_handoff: Callable[[Path, Path, float], str] | None = None,
    codex_binding: dict | None = None,
    modal_binding: dict | None = None,
    managed_profile: str = "",
    spec: CardSpec | None = None,
    allowed_paths: tuple[str, ...] | None = None,
    on_start: Callable[[str], None] | None = None,
    on_reserve: Callable[[str], None] | None = None,
    integrate: Callable | None = None,
    focused_handoff: Callable | None = None,
    review_base: str = "",
    before_push: Callable[[], None] | None = None,
    before_post: Callable[[dict], None] | None = None,
    task_tip: str = "",
    prior_work: str = "",
    create_records_pr: bool = False,
    lane: str | None = None,
    branch: str | None = None,
    base_ref: str | None = None,
    repo: str | None = None,
    max_steps: int = DEFAULT_MAX_STEPS,
    base_dir: Path = DEFAULT_BASE_DIR,
    worktree_dir: Path = DEFAULT_WORKTREE_DIR,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    proof_workflow: str = DEFAULT_PROOF_WORKFLOW,
    poll_interval: int = 15,
    timeout_seconds: int = 2700,
    no_post: bool = False,
) -> dict:
    spec = spec or load_card_spec(root, plan, card, lane=lane, repo_override=repo, branch_override=base_ref)
    if (str(plan), card) != (spec.plan, spec.card):
        raise ValueError("resolved card does not match request")
    expected_managed = managed_profile_binding(root, spec.route) if managed_profile else None
    if managed_profile:
        if (managed_profile != MANAGED_PROFILE or expected_managed is None
                or (provider, model, effort) != expected_managed):
            raise ValueError("worker disagrees with managed profile")
    if provider == "muse":
        if spec.route != "N" or model != DEFAULT_MODEL or effort is not None:
            raise ValueError("Muse requires an N card and Ember Standard")
    elif provider == "deepseek-flash":
        expected_model = expected_managed[1] if expected_managed is not None else modal.MANAGED_DEEPSEEK_MODEL
        if (spec.route != "N" or model != expected_model or effort is not None
                or native_handoff or not modal_binding
                or "ledger" not in modal_binding or "ceiling" not in modal_binding):
            raise ValueError("DeepSeek Flash requires an N card, its preset model and a Modal spend ledger")
        # Fail before checkout or the start acknowledgement when the route
        # cannot spend: a missing key or endpoint reserves and spends nothing.
        if not os.environ.get(modal.KEY_ENV):
            raise ValueError(f"{modal.KEY_ENV} must be set for the DeepSeek Flash route; "
                             "the attempt fails closed and nothing is spent")
        if not modal_binding.get("base_url") and not modal.default_base_url("deepseek-flash"):
            raise ValueError("missing catalog endpoint for the DeepSeek Flash route")
    elif provider == "codex" and codex_binding:
        # An assignment-bound Codex route, such as GLM on a private provider. Its config names the key.
        if spec.route not in {"X", "S"} or native_handoff or not parent_binding_ok(model, effort):
            raise ValueError("a bound Codex route requires an X or S card and an exact model and effort")
        check_codex_config(codex_binding["config"], codex_binding.get("key_env", ""))
    elif provider == "codex":
        if (spec.route not in {"X", "S"} or not re.fullmatch(r"gpt-\d+(?:\.\d+)?-astra", model)
                or effort not in {"high", "xhigh"}):
            raise ValueError("Codex requires an X or S card, Astra and high or xhigh effort")
    elif provider == PARENT_PROVIDER:
        if spec.route not in {"X", "S"} or not native_handoff or not parent_binding_ok(model, effort):
            raise ValueError("a parent route requires an X or S card, an exact binding and a native handoff")
    else:
        raise ValueError("unknown worker provider")
    if allowed_paths is not None:
        allowed_paths = tuple(p.rstrip("/") for p in allowed_paths)
    if native_handoff and (provider not in {"codex", PARENT_PROVIDER} or allowed_paths is None):
        raise ValueError("native handoff requires a scoped Codex author")
    if any(not Path(p).parts or Path(p).is_absolute() or {"..", ".git"}.intersection(Path(p).parts)
           for p in allowed_paths or ()):
        raise ValueError("allowed paths must be repository-relative")
    task_branch = branch or f"task/{spec.plan}/{spec.card}"
    repo_short = spec.repo.split("/", 1)[-1]
    base_repo = base_dir / repo_short
    check_base_repo(base_repo, spec.repo)

    plan_folders = sorted(p for p in get_workspace(root).paths["projects"].glob("*-*")
                          if p.name.split("-", 1)[0].lstrip("0") == spec.plan.lstrip("0"))
    plan_folder = plan_folders[0].name if plan_folders else f"{spec.plan}-plan"

    worktree_dir.mkdir(parents=True, exist_ok=True)
    worktree_path = worktree_dir.resolve() / f"{repo_short}-{uuid.uuid4().hex}"
    prompt_dir = Path(tempfile.mkdtemp(prefix="worker-prompt-"))
    prompt_file = prompt_dir / "start.txt"
    response = prompt_dir / "response.txt"
    base_git = ["git", "-C", str(base_repo)]
    git = ["git", "-C", str(worktree_path)]
    start_time = time.monotonic()
    stage = "fetch"
    base_sha = head_sha = ""
    error_class = None
    created = pushed = awaiting_agent = retain = False
    steps = 0
    try:
        _fetch_card_origin(base_git, start_time + timeout_seconds, spec)
        if task_tip:
            # A supervised retry continues the preserved task branch from its exact tip.
            _run([*base_git, "fetch", "origin", f"+refs/heads/{task_branch}:refs/remotes/origin/{task_branch}"],
                 timeout=max(start_time + timeout_seconds - time.monotonic(), 1.0))
        has_remote = _run(
            [*base_git, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{task_branch}"],
            check=False,
        ).returncode == 0
        if task_tip and (base_ref or not has_remote or _run(
                [*base_git, "rev-parse", f"refs/remotes/origin/{task_branch}"]).stdout.strip() != task_tip):
            raise _WorkerBlocked("preserved task branch moved before the retry started")
        start_ref = base_ref or (
            f"origin/{task_branch}" if has_remote else records_start_ref(spec.repo, spec.plan_branch))
        stage = "worktree creation (check for an existing local task branch)"
        local_tip = _run([*base_git, "rev-parse", "--verify", "--quiet", f"refs/heads/{task_branch}"],
                         check=False).stdout.strip()
        # Never checkout over another writer: a local branch another worktree holds is left alone, so
        # `worktree add -b` refuses it, as it should. Any local ref no worktree holds is reset to the
        # start ref with `-B`: debris from a runner that died before its own cleanup — which `-b` would
        # refuse forever (exit 255) — and, critically, the branch WIP-preserve already pushed, whose
        # local ref equals `origin/task/...` (RM#22/8176722886). Resetting it is a no-op when the local
        # ref already sits at the start ref, so reusing it is safe.
        reusable = bool(local_tip and not worktree_holding(base_git, task_branch))
        _run([*base_git, "worktree", "add", "--no-track", "-B" if reusable else "-b", task_branch,
              str(worktree_path), start_ref])
        created = True
        base_sha = head_sha = _run([*git, "rev-parse", "HEAD"]).stdout.strip()
        if spec.repo == "banodoco/astrid-runtime" and automatic_focus(spec.repo, task_branch, proof_workflow):
            _check_runtime_push(git, base_sha)

        prompt = build_task_start_message(spec, holder, base_sha, task_branch, plan_folder,
                                          provider="codex-bound" if codex_binding else provider,
                                          start_ref=start_ref, native=bool(native_handoff))
        notice = pin_notice(root)
        if notice:
            prompt += "\n" + notice + "\n"
        if allowed_paths:
            prompt += "File hints for coordination and review (advisory): " + ", ".join(allowed_paths) + ".\n"
        if prior_work:
            # The same holder already wrote another repository of this card: one writer continues.
            prompt += prior_work
        if managed_profile and spec.route in ("X", "S"):
            prompt += (
                f"Managed {spec.route} author. Keep the hard decisions, integration and final proof. "
                f"Delegate most separable work to {modal.MANAGED_DEEPSEEK_MODEL} via Modal through "
                "the supervising parent. Use only approved helper capacity and ledger reservations. "
                "Give each helper a bounded, disjoint assignment inside this grant. "
                "No extra task holder, push, review or further delegation. Record parent and child IDs, "
                "observed models, scope and proof with the supervisor before the final reply. "
                "If unavailable, report the hold to the supervisor. Never substitute another model.\n")
        if provider in {"codex", PARENT_PROVIDER, "deepseek-flash"} and allowed_paths is not None:
            prompt += ("Request" if native_handoff else "If Git metadata is read-only, request")
            prompt += (" a controller commit only on success. Reply with "
                       "one COMMIT <repo-relative file> line per changed file, optionally one WHY <short "
                       "reason for supporting edits> line for the commit message, then the single "
                       "proof trailer specified above and nothing else. Do not list directories.\n")
        prompt_file.write_text(prompt, encoding="utf-8")
        stage = f"{provider} exec"
        if provider == "deepseek-flash":
            pass  # Runs through the Modal OMP harness below, not a local CLI.
        elif not native_handoff:
            cmd, stdin = worker_command(provider, model, prompt_file, response, worktree_path,
                                        max_steps=max_steps, effort=effort, muse_cli_login=muse_cli_login,
                                        codex_binding=codex_binding)
        attempt = None
        if provider == "deepseek-flash":
            # The ledger reserves before the start acknowledgement: a refused reserve starts no
            # worker, and a holder acknowledged as started with none could never start again.
            dispatch_guard.check()
            attempt = _reserve_deepseek_flash(holder, modal_binding)
            if on_reserve:
                on_reserve(attempt)  # Name the spend record before anything can run under it.
        if on_start:
            stage = "start acknowledgement"
            try:
                on_start(base_sha)
            except BaseException:
                if attempt is not None:
                    # Nothing was launched under the reservation, so it cost nothing.
                    modal.settle(Path(modal_binding["ledger"]), attempt, 0.0, None,
                                 note="start acknowledgement failed; nothing was launched")
                raise
            stage = f"{provider} exec"
        if native_handoff:
            awaiting_agent = True
            try:
                message = native_handoff(prompt_file, worktree_path, start_time + timeout_seconds)
            except ValueError as exc:
                return dict(status="RECONCILE",
                            reason=str(exc) or "native reply missing or invalid, verify worker stopped",
                            base_sha=base_sha, worktree=str(worktree_path))
            except Exception:
                return dict(status="RECONCILE", reason="native reply missing or invalid, verify worker stopped",
                            base_sha=base_sha, worktree=str(worktree_path))
            awaiting_agent = False
            if _run([*git, "rev-parse", "HEAD"]).stdout.strip() != base_sha:
                raise _WorkerBlocked("native worker changed Git history")
            response.write_text(message, encoding="utf-8")
        elif provider == "deepseek-flash":
            exit_code, final_text = _run_deepseek_flash(
                worktree_path, prompt_file.read_text(encoding="utf-8"), modal_binding,
                timeout_seconds, prompt_dir / "deepseek-events.jsonl", model=model, attempt=attempt)
            response.write_text(final_text, encoding="utf-8")
            steps = 1 if final_text else 0
            if exit_code:
                raise _WorkerBlocked(f"{stage} failed (exit {exit_code}, steps={steps})")
        else:
            # An explicit Muse CLI login lives in the host HOME; every other run gets a clean one.
            proc = run_worker(cmd, stdin, worktree_path, provider=provider, cache_dir=cache_dir,
                              timeout_seconds=timeout_seconds, muse_cli_login=muse_cli_login,
                              codex_binding=codex_binding)
            if provider == "muse":
                steps = parse_muse_json_steps(proc.stdout)
            else:
                steps = sum('"turn.completed"' in line for line in proc.stdout.splitlines())
            if proc.returncode or (provider == "muse" and parse_muse_terminal_reason(proc.stdout)):
                # Surface a launch failure without relaying private provider diagnostics.
                if provider == "codex" and not steps and re.search(
                        r"\b401\s+Unauthorized\b", (proc.stderr or "") + "\n" + proc.stdout, re.I):
                    raise _WorkerBlocked("codex exec returned HTTP 401, verify worker sign-in before retrying")
                raise _WorkerBlocked(f"{stage} failed (exit {proc.returncode}, steps={steps})",
                                     PROVIDER_400 if provider_answered_400(proc.stderr, proc.stdout) else None)

        stage = "checking worker changes"
        head_sha = _run([*git, "rev-parse", "HEAD"]).stdout.strip()
        if _run([*git, "branch", "--show-current"]).stdout.strip() != task_branch:
            raise _WorkerBlocked("worker switched branches")
        if provider in {"codex", PARENT_PROVIDER, "deepseek-flash"} and head_sha == base_sha:
            _commit_requested_files(worktree_path, response, spec, allowed_paths,
                                    allow_trailer_only=bool(task_tip))
            head_sha = _run([*git, "rev-parse", "HEAD"]).stdout.strip()
        controller_committed = False
        if (provider in {"muse", PARENT_PROVIDER, "deepseek-flash"} and head_sha == base_sha
                and _run([*git, "status", "--porcelain"]).stdout
                and _controller_commit(worktree_path, spec, allowed_paths)):
            # The worker finished cleanly (errors and timeouts raised above) but did not commit.
            controller_committed = True
            head_sha = _run([*git, "rev-parse", "HEAD"]).stdout.strip()
        if head_sha == base_sha or _run([*git, "status", "--porcelain"]).stdout:
            raise _WorkerBlocked("worker left no new commit or has uncommitted changes")
        _run([*git, "merge-base", "--is-ancestor", base_sha, head_sha])
        # A push publishes the whole history, including later-reverted changes.
        changed = _run([*git, "log", "--format=", "--diff-merges=first-parent", "--no-renames",
                        "--name-only", "-z", f"{review_base or base_sha}..{head_sha}"])
        changed_paths = [p for p in changed.stdout.split("\0") if p]
        _check_worker_paths(changed_paths)
        review = _scope_review(changed_paths, allowed_paths or ())
        commit_msg = _run([*git, "log", "-1", "--format=%B", head_sha]).stdout
        selectors = extract_proof_selectors(commit_msg, spec.proof, spec.repo)
        event = "push" if automatic_focus(spec.repo, task_branch, proof_workflow) else "workflow_dispatch"

        def verify_selectors():
            expected = extract_proof_selectors("", spec.proof, spec.repo)
            trailers = _PROOF_TRAILER_RE.findall(commit_msg)
            if (not selectors or len(trailers) > 1
                    or (expected and not proof_selectors_match(
                        selectors, expected, repo=spec.repo, scope=spec.scope, worktree=worktree_path))):
                raise ProofError("missing focused selectors or Proof trailer differs from the card. "
                                 + _proof_difference(expected, trailers))
            if event == "push":
                check_push_trailer(commit_msg, selectors, repo=spec.repo)

        if before_push:
            stage = "rechecking reservation"
            try:
                before_push()
            except Exception:
                return dict(status="RECONCILE", reason="reservation or base could not be revalidated before push",
                            base_sha=base_sha, head_sha=head_sha, worktree=str(worktree_path))
        # A dispatcher callback publishes this repo's proof, so its malformed-trailer outcome is RECONCILE;
        # every other repo blocks, so its author is re-run.
        handoff_route = bool(focused_handoff and not records_proof_route(spec.repo))
        # Refuse the commit the stock focused-proof workflow would itself reject, before publishing the
        # branch. Its trailer parser accepts exactly one `Proof:` trailer, so a second one (a file-level
        # set plus a node-id rerun set) burns a hosted run at the `Run focused proof` step, before any
        # test, with no diagnostic (RM#22/8227279451). Both paths below need a published branch, so the
        # check belongs here, ahead of the push.
        try:
            verify_selectors()
        except ProofError as exc:
            if handoff_route:
                return dict(status="RECONCILE", reason=str(exc), base_sha=base_sha, head_sha=head_sha,
                            worktree=str(worktree_path))
            raise _WorkerBlocked(str(exc))
        stage = "push"
        # An empty expected value makes creation atomic. Even a competing
        # branch that points at our own base must not be fast-forwarded.
        # A retry replaces only the exact preserved tip it started from.
        lease = [f"--force-with-lease=refs/heads/{task_branch}:{task_tip}"] if before_push else []
        _run([*git, "push", *lease, "origin", f"{head_sha}:refs/heads/{task_branch}"], timeout=timeout_seconds)
        pushed = True
        stage = "proof or reporting"

        deadline = start_time + timeout_seconds
        stage = "board post"

        if handoff_route:
            # The dispatcher owns publication after this point. Keep the checkout
            # until it confirms ownership and the exact remote tip.
            retain = True
            try:
                verify_selectors()
            except ProofError as exc:
                return dict(status="RECONCILE", reason=str(exc), base_sha=base_sha, head_sha=head_sha,
                            worktree=str(worktree_path))
            result = focused_handoff(base_sha, head_sha, selectors, worktree_path, review)
            retain = "worktree" in result
            return _note_controller_commit(result) if controller_committed else result

        def prove(base_sha, head_sha, *, refresh=None):
            if records_proof_route(spec.repo):
                return prove_on_records_pr(spec, holder, task_branch, head_sha, selectors,
                                           no_post=True, poll_interval=poll_interval,
                                           deadline=deadline, steps=steps, base_sha=base_sha,
                                           start_time=start_time, create_records_pr=create_records_pr,
                                           refresh=refresh, before_post=before_post)

            run_id = conclusion = None
            reason = ""
            try:
                path = proof_workflow_path(spec.repo, proof_workflow, timeout=_remaining(deadline))
                if path != f".github/workflows/{proof_workflow}":
                    raise ProofError(f"{spec.repo} has no {proof_workflow} to dispatch or lookup failed")
                verify_selectors()
                if event == "push":
                    run_id = push_focus(spec.repo, task_branch, head_sha, selectors, deadline)
                else:
                    dispatch_guard.check()
                    run_id = dispatch_focus(spec.repo, task_branch, selectors, deadline, proof_workflow)
                while not focus_green(spec.repo, task_branch, head_sha, selectors, run_id, deadline, path, event=event):
                    time.sleep(min(max(1, poll_interval), _remaining(deadline)))
                conclusion = "success"
            except ProofError as exc:
                reason = str(exc)
            except (KeyError, TypeError, AttributeError):
                reason = "incomplete GitHub proof metadata"

            return dict(focus_result(spec, holder, task_branch, base_sha, head_sha, selectors,
                                     run_id, reason, proof_workflow),
                        proof_event=event, steps=steps, conclusion=conclusion,
                        elapsed_seconds=round(time.monotonic() - start_time, 1))

        result = integrate(base_sha, head_sha, prove) if integrate else prove(base_sha, head_sha)
        result = note_scope(result, spec.repo, review)
        if controller_committed:
            result = _note_controller_commit(result)
        if result["status"] == "RECONCILE":
            return result
        return publish_result(spec, result, no_post, before_post)
    except _StartRefused as exc:
        # No worker started and nothing was acknowledged, so nothing is posted: a BLOCKED from a
        # holder that never started would end its reservation's unstarted state on the board, and
        # no later pass could start it under that reservation.
        return dict(status="BLOCKED", reason=str(exc), steps=steps, head_sha=head_sha, base_sha=base_sha,
                    elapsed_seconds=round(time.monotonic() - start_time, 1))
    except _WorkerBlocked as exc:
        reason = str(exc)
        error_class = exc.error_class
    except subprocess.TimeoutExpired:
        if stage in {"start acknowledgement", "rechecking reservation", "board post", "records proof or board post"}:
            raise
        reason = f"{stage} timed out"
    except subprocess.CalledProcessError as exc:
        if stage in {"start acknowledgement", "rechecking reservation", "board post", "records proof or board post"}:
            raise
        # Only the runner's own git or gh calls raise this (the worker's command runs without `check`),
        # so the failed call is named with its stderr, and no worker output is published with it.
        program = Path(exc.cmd[0] if not isinstance(exc.cmd, str) else shlex.split(exc.cmd)[0]).name
        reason = (f"{stage} failed ({command_failure(exc.cmd, exc.returncode, exc.stderr)})"
                  if program in {"gh", "git"} else f"{stage} failed ({program} exited {exc.returncode})")
    except (OSError, UnicodeError):
        if stage in {"start acknowledgement", "rechecking reservation", "board post", "records proof or board post"}:
            raise
        # Keep worker output, command arguments and environment out of public posts.
        reason = f"{stage} failed"
    finally:
        shutil.rmtree(prompt_dir, ignore_errors=True)
        if created and base_sha and not awaiting_agent and not retain:
            safe_head = head_sha if pushed else base_sha
            current = _run([*git, "rev-parse", "HEAD"], check=False)
            head_sha = current.stdout.strip()
            # A non-forced removal also protects uncommitted and untracked work.
            if head_sha == safe_head and not _run(
                    [*base_git, "worktree", "remove", str(worktree_path)], check=False).returncode:
                _run([*base_git, "update-ref", "-d", f"refs/heads/{task_branch}", safe_head],
                     check=False)

    if pushed:
        reason += f" ({task_branch} pushed at {head_sha})"
    body = (f"BLOCKED {spec.card} {reason}\n"
            f"decision: inspect {task_branch} before retrying {spec.card}\n"
            f"recommendation: keep the assigned route and recover any unpushed work\n"
            f"continuing work: none")
    post_text = format_board_post(spec, holder, "BLOCKED", body)
    result = {"status": "BLOCKED", "reason": reason, "steps": steps, "head_sha": head_sha,
              "base_sha": base_sha, "elapsed_seconds": round(time.monotonic() - start_time, 1),
              "post": post_text}
    if error_class:
        result["error_class"] = error_class
    if created and worktree_path.exists():
        result["worktree"] = str(worktree_path)
    return publish_result(spec, result, no_post, before_post)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["repost"]:
        reposter = argparse.ArgumentParser(prog="ember_runner.py repost",
                                           description="Post a saved holder-signed board message once.")
        reposter.add_argument("post_file", type=Path)
        code, message = repost(reposter.parse_args(argv[1:]).post_file)
        print(message, file=sys.stderr if code else sys.stdout)
        return code
    parser = argparse.ArgumentParser(description="Run one astrid-dev card in a headless Muse Ember worker.")
    parser.add_argument("plan", help="Plan number (e.g. 126)")
    parser.add_argument("card", help="Card id (e.g. TS-2)")
    parser.add_argument("--holder", required=True, help="Holder name (e.g. h3-TS-2-e1)")
    parser.add_argument("--lane", help="Lane brief name or path")
    parser.add_argument("--branch", help="Task branch override (default: task/<plan>/<card>)")
    parser.add_argument("--base-ref", help="Base ref override (default: origin/<plan_branch>)")
    parser.add_argument("--repo", help="Repository override (e.g. banodoco/astrid-agent)")
    parser.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS)
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--worktree-dir", type=Path, default=DEFAULT_WORKTREE_DIR)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--proof-workflow", default=DEFAULT_PROOF_WORKFLOW)
    parser.add_argument("--poll-interval", type=int, default=15)
    parser.add_argument("--timeout-seconds", type=int, default=2700)
    parser.add_argument("--no-post", action="store_true", help="Skip board posts only. Still runs and pushes.")
    parser.add_argument("--create-records-pr", action="store_true", help="Open a records PR for proof")
    parser.add_argument("--muse-cli-login", action="store_true", help="Use Muse's stored CLI login")
    args = parser.parse_args(argv)

    result = run_ember_card(
        root=ROOT,
        plan=args.plan,
        card=args.card,
        holder=args.holder,
        lane=args.lane,
        branch=args.branch,
        base_ref=args.base_ref,
        repo=args.repo,
        max_steps=args.max_steps,
        base_dir=args.base_dir,
        worktree_dir=args.worktree_dir,
        cache_dir=args.cache_dir,
        proof_workflow=args.proof_workflow,
        poll_interval=args.poll_interval,
        timeout_seconds=args.timeout_seconds,
        no_post=args.no_post,
        create_records_pr=args.create_records_pr,
        muse_cli_login=args.muse_cli_login,
    )
    print(json.dumps({k: v for k, v in result.items() if k != "post"}, indent=2))
    if result.get("post_failed"):
        hint = (f"run `scripts/ember_runner.py repost {result['post_file']}`" if result.get("post_file")
                else "post the saved holder-signed body; do not re-sign it under your own name")
        print(f"ember_runner: the board post failed; the proof and branch are intact: {hint}", file=sys.stderr)
    # A green proof whose only failure was the board post is not a failed card: the JSON carries post_failed.
    return 0 if result["status"] == "READY-PROOF" else 1


if __name__ == "__main__":
    raise SystemExit(main())
