"""Verify the one-job native proof for the two authorized Plan 38 continuations.

This reader adds no authority to run a job or to claim/close a task.  The caller
must also apply the ordinary close, scope, reservation and review checks.
"""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
import re
import shlex

ANCHOR_URL = "https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409002271"
ANCHOR_TIME = "2026-12-04T10:38:41Z"
REPO = "banodoco/astrid-runtime"
FILES = {
    "38-02": ("tests/test_process_binding_provider.py", "tests/test_role_custody_authority.py",
              "tests/test_local_worker_handoff.py"),
    "38-03": ("tests/test_process_binding_provider.py", "tests/test_platform_signaling.py",
              "tests/test_windows_runtime_launch.py"),
}
_SHA = re.compile(r"[0-9a-f]{40}")
_JOB = re.compile(r"https://github\.com/banodoco/astrid-runtime/actions/runs/([1-9]\d*)/job/([1-9]\d*)")
_NODE = re.compile(r"tests/[A-Za-z0-9_./-]+\.py::test_[A-Za-z0-9_]+(?:\[[^\]\r\n]+\])?")
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_TIMESTAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?Z (.*)")
_CHECKOUT = re.compile(r'\[command\](?:"[A-Za-z]:\\[^"\r\n]*\\git\.exe"|(?:\S*/)?git) log -1 --format=%H', re.I)
_POSIX_SHELL = re.compile(r"shell: (?:\S*/)?(?:bash|sh) (?:--noprofile --norc )?-e(?: -o pipefail)? \{0\}")
_WINDOWS_SHELL = re.compile(r'''shell: [A-Za-z]:\\Program Files\\PowerShell\\[0-9]+\\pwsh\.EXE -command "\. '\{0\}'"''', re.I)


def _field(body, key):
    values = re.findall(rf"(?m)^{re.escape(key)}: ([^\r\n]+)$", body)
    if len(values) != 1:
        raise ValueError(f"native receipt needs exactly one {key} field")
    return values[0].strip()


def _time(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        raise ValueError("native proof needs exact UTC timestamps")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError("native proof has an invalid timestamp") from exc


def _parse_lines(log):
    if not isinstance(log, str) or not log:
        raise ValueError("native job log unavailable")
    lines = []
    for raw in log.removeprefix("\ufeff").splitlines():
        match = _TIMESTAMP.fullmatch(raw)
        if not match:
            raise ValueError("native job log has malformed timestamps")
        lines.append((_time(match[1] + "Z"), _ANSI.sub("", match[2]).rstrip()))
    return lines


def _group(prefix, name):
    indices = [i for i, (_, text) in enumerate(prefix) if text == f"##[group]{name}"]
    if len(indices) != 1:
        raise ValueError(f"native job needs one runner {name} group")
    start = indices[0] + 1
    end = next((i for i in range(start, len(prefix)) if prefix[i][1] == "##[endgroup]"), None)
    if end is None or any(prefix[i][1].startswith("##[group]") for i in range(start, end)):
        raise ValueError(f"native job has malformed runner {name} group")
    return [text for _, text in prefix[start:end]]


def _setup(lines, card, job):
    first = next((i for i, (_, text) in enumerate(lines) if text.startswith("##[group]Run ")), None)
    if first is None:
        raise ValueError("native job has no runner setup or test step")
    prefix = lines[:first]
    provisioner = _group(prefix, "Runner Image Provisioner")
    operating = _group(prefix, "Operating System")
    image = _group(prefix, "Runner Image")
    if provisioner.count("Hosted Compute Agent") != 1 or len(operating) < 2:
        raise ValueError("native proof requires GitHub-hosted runner setup")
    image_lines = [line.removeprefix("Image: ") for line in image if line.startswith("Image: ")]
    image_versions = [line.removeprefix("Version: ") for line in image if line.startswith("Version: ")]
    if (len(image_lines) != 1 or len(image_versions) != 1
            or not re.fullmatch(r"[A-Za-z0-9._-]+", image_lines[0])
            or not re.fullmatch(r"[A-Za-z0-9._-]+", image_versions[0])
            or not re.fullmatch(r"\d+(?:\.\d+)+", operating[1])):
        raise ValueError("native runner image or OS version is missing")
    expected = "macos" if card == "38-02" else "windows"
    if not image_lines[0].lower().startswith(expected + "-"):
        raise ValueError("native runner image is the wrong platform")
    if ((card == "38-02" and operating[0] != "macOS") or
            (card == "38-03" and not operating[0].startswith("Microsoft Windows"))):
        raise ValueError("native runner OS is the wrong platform")
    names = [text.removeprefix("Complete job name: ") for _, text in prefix
             if text.startswith("Complete job name: ")]
    if len(names) != 1 or names[0] != job.get("name"):
        raise ValueError("native job name does not match the runner log")
    return image_lines[0], image_versions[0], operating[0], operating[1]


def _direct_pytest(command):
    if re.search(r"[;&|<>`$#\r\n]", command):
        return None
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    if len(argv) < 5 or not re.fullmatch(r"python(?:3(?:\.\d+)?)?", argv[0]) or argv[1:3] != ["-m", "pytest"]:
        return None
    args = argv[3:]
    # Explicit neutral configuration prevents repository pytest settings from
    # silently narrowing the named files. The timeout plugin is deliberately
    # loaded: disabling plugin autoload must not remove the 600-second guard.
    if args.count("-m") != 1 or args.index("-m") + 1 >= len(args) or args[args.index("-m") + 1] != "":
        return None
    if args.count("-rA") != 1:
        return None
    overrides = {"addopts=", "python_files=test_*.py", "python_classes=Test*",
                 "python_functions=test_*", "timeout=600"}
    seen_overrides, plugins, selectors = set(), [], []
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "-m":
            i += 2
        elif arg in {"-q", "-v", "-vv", "-rA"}:
            i += 1
        elif arg == "-o" and i + 1 < len(args) and args[i + 1] in overrides:
            if args[i + 1] in seen_overrides:
                return None
            seen_overrides.add(args[i + 1])
            i += 2
        elif arg == "-p" and i + 1 < len(args) and args[i + 1] == "pytest_timeout":
            plugins.append(args[i + 1])
            i += 2
        elif re.fullmatch(r"tests/[A-Za-z0-9_./-]+\.py(?:::[A-Za-z0-9_]+(?:\[[^\]\r\n]+\])?)*", arg):
            path = arg.split("::", 1)[0]
            if any(part in {"", ".", ".."} for part in path.split("/")):
                return None
            selectors.append(arg)
            i += 1
        else:
            return None
    return (selectors if len(selectors) == len(set(selectors)) and selectors
            and seen_overrides == overrides and plugins == ["pytest_timeout"] else None)


def _neutral_pytest_env(lines):
    # GitHub prints the exact exported environment under the step header. All
    # three values must be present exactly once: omitted/inherited is unknown.
    if not lines or lines[0] != "env:":
        return False
    entries = {}
    for line in lines[1:]:
        match = re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_]*):(.*)", line)
        if not match or match[1] in entries:
            return False
        entries[match[1]] = match[2].strip()
    expected = {"PYTEST_ADDOPTS": "", "PYTEST_PLUGINS": "",
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONPATH": "",
                "PYTHONHOME": "", "PYTHONUSERBASE": "", "PYTHONOPTIMIZE": "",
                "PYTHONNOUSERSITE": "1", "COVERAGE_PROCESS_START": "",
                "LD_PRELOAD": "", "DYLD_INSERT_LIBRARIES": "", "BASH_ENV": "", "ENV": ""}
    # setup-python emits these location hints; unlike Python's all-caps
    # environment controls they do not select tests or add import roots.
    benign_hints = {"pythonLocation", "Python_ROOT_DIR", "Python2_ROOT_DIR", "Python3_ROOT_DIR"}
    def sensitive(key):
        upper = key.upper()
        return upper.startswith(("PYTEST_", "PYTHON", "COVERAGE_", "COV_CORE_"))
    return (all(entries.get(key) == value for key, value in expected.items())
            and not any(sensitive(key) and key not in expected and key not in benign_hints for key in entries))


def _proof_nodes(lines, job, sha, card, retained):
    starts = [i for i, (_, text) in enumerate(lines) if text.startswith("##[group]Run ")]
    proved = set()
    full_files = set()
    for start, stop in zip(starts, starts[1:] + [len(lines)]):
        command = lines[start][1].removeprefix("##[group]Run ")
        allowed = set(FILES[card]) | ({retained} if retained else set())
        # An attempted relevant pytest command with filtering, extra paths or
        # shell composition cannot be hidden behind a later passing attempt.
        relevant = any(path in command for path in allowed)
        is_pytest = bool(re.search(r"(?<![A-Za-z0-9_])pytest\b", command))
        if not relevant or not is_pytest:
            continue
        selectors = _direct_pytest(command)
        if not selectors or not set(selectors).issubset(allowed):
            raise ValueError("native job pytest invocation is not canonical")
        if start + 3 >= stop or lines[start + 1][1] != command:
            continue
        shell = lines[start + 2][1]
        if (card == "38-02" and not _POSIX_SHELL.fullmatch(shell)) or (card == "38-03" and not _WINDOWS_SHELL.fullmatch(shell)):
            continue
        end = next((i for i in range(start + 3, stop) if lines[i][1] == "##[endgroup]"), None)
        if end is None:
            continue
        # No script lines can hide behind a displayed direct command. Only the
        # runner's environment block may follow its shell declaration.
        if not _neutral_pytest_env([lines[i][1] for i in range(start + 3, end)]):
            raise ValueError("native job pytest environment is not explicit and neutral")
        checkouts = [lines[i + 1][1] for i in range(start - 1) if _CHECKOUT.fullmatch(lines[i][1])]
        if not checkouts or checkouts[-1] != sha:
            continue
        when = lines[start][0]
        steps = [step for step in job.get("steps", []) if isinstance(step, dict)
                 and step.get("started_at") and step.get("completed_at")
                 and _time(step["started_at"]) <= when <= _time(step["completed_at"])]
        if len(steps) != 1 or steps[0].get("status") != "completed" or steps[0].get("conclusion") != "success":
            continue
        step_start, step_end = _time(steps[0]["started_at"]), _time(steps[0]["completed_at"])
        if not (_time(job["started_at"]) <= step_start <= when <= step_end <= _time(job["completed_at"])):
            continue
        output = [text for at, text in lines[end + 1:stop] if at <= step_end]
        joined = "\n".join(output)
        summary = re.search(r"(?m)^=+\s*[1-9]\d* passed(?:, \d+ (?:skipped|deselected|warnings?))* in [\d.]+s(?: \([^)]+\))?\s*=+$|^[1-9]\d* passed(?:, \d+ (?:skipped|deselected|warnings?))* in [\d.]+s$", joined)
        if (re.search(r"(?im)^(?:FAILED|ERROR|XFAIL|XPASS)\b|^##\[error\]", joined)
                or re.search(r"\b[1-9]\d* (?:failed|errors?|xfailed|xpassed)\b", joined, re.I)):
            raise ValueError("native relevant test step has a failing result")
        if (re.search(r"(?im)^(?:SKIPPED|DESELECTED)(?:\s|$)", joined)
                or re.search(r"\b[1-9]\d* (?:skipped|deselected)\b", joined, re.I)):
            raise ValueError("native skipped checks require an authoritative supported disposition")
        if not summary:
            continue
        full_files.update(selector for selector in selectors if "::" not in selector)
        for text in output:
            match = re.match(r"^PASSED (tests/[^\s]+)", text)
            if not match:
                continue
            node = match[1]
            # Do not credit a node that the displayed command did not select.
            if not any(node == sel or node.startswith(sel + "::") or
                       ("::" in sel and node.startswith(sel + "[")) for sel in selectors):
                continue
            proved.add(node)
    return proved, full_files


def _read_github_log(repository, job_id):
    """Fetch GitHub's plaintext job log without accepting other destinations."""
    import subprocess

    if repository != REPO or type(job_id) is not int or job_id < 1:
        raise ValueError("native log needs the exact Runtime repository and job")
    endpoint = f"/repos/{REPO}/actions/jobs/{job_id}/logs"
    try:
        result = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
                                capture_output=True, encoding="utf-8", timeout=60, check=False)
    except (OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
        raise ValueError("native job log unavailable") from exc
    if result.returncode or not isinstance(result.stdout, str) or not result.stdout:
        raise ValueError("native job log unavailable")
    return result.stdout



# The admitted, retained v2 workflow is the trust anchor, not a workflow
# path or a digest asserted by the proof author. A successor may substitute
# only the exact frozen identities and its fresh branch literal.
_MACOS_TEMPLATE_BLOB = "3d86a287f986831df66b9c1bdcd9e493b188cb95"
_MACOS_TEMPLATE_SHA256 = "15785a667d1f9b7ab4fa3ed635bd4ed4960095c9710a92d12b81ecbd539854e7"
_MACOS_WORKFLOW = ".github/workflows/p38-02-macos-card-proof.yml"
_MACOS_BRANCH = re.compile(r"proof/38/02-macos-card-[a-z0-9][a-z0-9-]{0,40}")
_MACOS_OS_SKIPS = frozenset({
    FILES["38-02"][0] + "::test_linux_observation_token_details_and_identity_parity",
    FILES["38-02"][0] + "::test_owned_child_signal_requires_matching_retained_incarnation",
    FILES["38-02"][0] + "::test_token_observation_never_opens_signal_authority",
})
_MACOS_SKIP_REASON = "[declared:linux-tree-custody] Linux waitid WNOWAIT process-group custody"


def _git_commit(api, repo, sha):
    if not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise ValueError("native source identity is malformed")
    value = api("GET", f"/repos/{repo}/git/commits/{sha}")
    tree = value["tree"].get("sha") if isinstance(value, dict) and isinstance(value.get("tree"), dict) else None
    if (not isinstance(value, dict) or value.get("sha") != sha
            or not isinstance(tree, str) or not _SHA.fullmatch(tree)
            or not isinstance(value.get("parents"), list)):
        raise ValueError("native source Git commit unavailable or differs")
    return value, tree


def _git_tree(api, repo, tree):
    value = api("GET", f"/repos/{repo}/git/trees/{tree}?recursive=1")
    if (not isinstance(value, dict) or value.get("sha") != tree
            or value.get("truncated") is not False or not isinstance(value.get("tree"), list)):
        raise ValueError("native source needs an exact complete Git tree")
    entries, seen = {}, set()
    for entry in value["tree"]:
        if not isinstance(entry, dict):
            raise ValueError("native source Git tree entry is malformed")
        path, mode, kind, oid = (entry.get(k) for k in ("path", "mode", "type", "sha"))
        if (not isinstance(path, str) or not path or path in seen
                or any(part in {"", ".", ".."} for part in path.split("/"))
                or not isinstance(oid, str) or not _SHA.fullmatch(oid)
                or (kind, mode) not in {("tree", "040000"), ("blob", "100644"),
                                         ("blob", "100755"), ("blob", "120000"),
                                         ("commit", "160000")}):
            raise ValueError("native source Git tree entry is malformed or duplicate")
        seen.add(path)
        if kind != "tree":
            entries[path] = (mode, kind, oid)
    return entries


def _git_blob(api, repo, oid):
    value = api("GET", f"/repos/{repo}/git/blobs/{oid}")
    if (not isinstance(value, dict) or value.get("sha") != oid
            or value.get("encoding") != "base64" or not isinstance(value.get("content"), str)
            or type(value.get("size")) is not int or not 0 <= value["size"] <= 100_000):
        raise ValueError("native source Git blob unavailable or malformed")
    try:
        raw = base64.b64decode("".join(value["content"].split()), validate=True)
    except ValueError as exc:
        raise ValueError("native source Git blob encoding is invalid") from exc
    if (len(raw) != value["size"]
            or hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != oid):
        raise ValueError("native source Git blob identity differs")
    return raw


def _macos_proof_source(api, run, sha, receipt):
    """Bind the workflow event to its exact Runtime parent without trusting its log."""
    event = run.get("head_sha")
    branch = run.get("head_branch")
    if (not isinstance(event, str) or not _SHA.fullmatch(event) or event == sha
            or not isinstance(branch, str) or not _MACOS_BRANCH.fullmatch(branch)
            or run.get("event") != "push" or run.get("run_attempt") != 1
            or run.get("conclusion") != "success" or run.get("path") != _MACOS_WORKFLOW
            or not isinstance(run.get("repository"), dict) or run["repository"].get("full_name") != REPO
            or not isinstance(run.get("head_repository"), dict) or run["head_repository"].get("full_name") != REPO
            or _field(receipt, "event-commit") != event):
        raise ValueError("native macOS proof-ref event is not the selected one-time hosted route")
    _, source_tree = _git_commit(api, REPO, sha)
    event_commit, event_tree = _git_commit(api, REPO, event)
    if ([parent.get("sha") for parent in event_commit["parents"] if isinstance(parent, dict)] != [sha]
            or len(event_commit["parents"]) != 1
            or not isinstance(run.get("head_commit"), dict) or run["head_commit"].get("id") != event
            or run["head_commit"].get("tree_id") != event_tree):
        raise ValueError("native macOS workflow event must have the exact single source parent")
    source_entries = _git_tree(api, REPO, source_tree)
    event_entries = _git_tree(api, REPO, event_tree)
    workflow = event_entries.pop(_MACOS_WORKFLOW, None)
    if (_MACOS_WORKFLOW in source_entries or source_entries != event_entries
            or not workflow or workflow[:2] != ("100644", "blob")):
        raise ValueError("native macOS workflow event must add only the proof workflow")
    pin = source_entries.get("tests/astrid-agent.pin")
    if not pin or pin[:2] != ("100644", "blob"):
        raise ValueError("native macOS source lacks its Agent pin")
    pin_raw = _git_blob(api, REPO, pin[2])
    if not re.fullmatch(rb"[0-9a-f]{40}\n?", pin_raw):
        raise ValueError("native macOS Agent pin is invalid")
    agent = pin_raw.decode("ascii").strip()
    _, agent_tree = _git_commit(api, "banodoco/astrid-agent", agent)
    template = _git_blob(api, REPO, _MACOS_TEMPLATE_BLOB)
    if hashlib.sha256(template).hexdigest() != _MACOS_TEMPLATE_SHA256:
        raise ValueError("native macOS trusted proof template differs")
    replacements = (
        (b"proof/38/02-macos-card-v2", branch.encode(), 3),
        (b"e040fb405e311aef07e0a6a7ec3c0b7a89aa69fe", sha.encode(), 1),
        (b"0012d05bff55ddb9466b4e2f0155dc9843c209d3", source_tree.encode(), 1),
        (b"0e1543e0da2215db9cb3320cfd1083174c3c62a9", agent.encode(), 1),
        (b"f5744c903c3d681518510204d8e2e3e96825144d", agent_tree.encode(), 1),
    )
    # Do substitutions against the original template only; do not allow
    # replacement bytes to become a later replacement's input.
    for original, _, count in replacements:
        if template.count(original) != count:
            raise ValueError("native macOS trusted template slots differ")
    slots = {original: replacement for original, replacement, _ in replacements}
    expected = re.sub(b"|".join(re.escape(key) for key in slots),
                      lambda match: slots[match.group(0)], template)
    if _git_blob(api, REPO, workflow[2]) != expected:
        raise ValueError("native macOS proof workflow is not the trusted exact template")
    return {"event": event, "branch": branch, "source": sha, "source_tree": source_tree,
            "agent": agent, "agent_tree": agent_tree}


def _successful_step(job, name):
    steps = [s for s in job["steps"] if isinstance(s, dict) and s.get("name") == name]
    if len(steps) != 1 or steps[0].get("status") != "completed" or steps[0].get("conclusion") != "success":
        raise ValueError(f"native macOS proof step missing or unsuccessful: {name}")
    start, stop = _time(steps[0].get("started_at")), _time(steps[0].get("completed_at"))
    if not _time(job["started_at"]) <= start <= stop <= _time(job["completed_at"]):
        raise ValueError("native macOS proof step outside its job")
    return start, stop


def _macos_step_output(lines, job, name, signature, *, neutral=False):
    """Separate runner-displayed script from output, and tie it to the API step."""
    lower, upper = _successful_step(job, name)
    starts = [i for i, (_, text) in enumerate(lines) if text.startswith("##[group]Run ")]
    matching = []
    for start, stop in zip(starts, starts[1:] + [len(lines)]):
        if not lower <= lines[start][0] <= upper:
            continue
        end = next((i for i in range(start + 1, stop) if lines[i][1] == "##[endgroup]"), None)
        if end is None:
            continue
        header = [text for _, text in lines[start + 1:end]]
        if not any(signature in text for text in header):
            continue
        shell = [i for i, text in enumerate(header) if _POSIX_SHELL.fullmatch(text)]
        if len(shell) != 1:
            raise ValueError("native macOS proof step shell differs")
        if neutral and not _neutral_pytest_env(header[shell[0] + 1:]):
            raise ValueError("native macOS proof pytest environment differs")
        matching.append([text for at, text in lines[end + 1:stop] if lower <= at <= upper])
    if len(matching) != 1:
        raise ValueError(f"native macOS proof log step is missing or ambiguous: {name}")
    return matching[0]


def _one_output(output, prefix):
    matches = [line[len(prefix):] for line in output if line.startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(f"native macOS proof needs one output: {prefix}")
    return matches[0]


def _literal(value):
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError) as exc:
        raise ValueError("native macOS accounting output is malformed") from exc


def _macos_proof_nodes(lines, job, source, receipt, claims, api, run_id):
    """Account for full node IDs from the trusted recorder and raw pytest log."""
    if job.get("name") != "macos-card":
        raise ValueError("native macOS proof job name differs")
    runtime = _macos_step_output(lines, job, "Verify proof-only commit and detach exact Runtime",
                                 "git diff --name-status")
    for prefix, expected in (("workflow-event-head=", source["event"]),
                             ("Runtime: ", source["source"]),
                             ("Runtime tree: ", source["source_tree"]),
                             ("Agent pin: ", source["agent"])):
        if _one_output(runtime, prefix) != expected:
            raise ValueError("native macOS actual Runtime checkout differs")
    event = _macos_step_output(lines, job, "Verify genuine proof-ref creation event",
                               'assert actual["created"] is True')
    blocks = [i for i, line in enumerate(event) if line == "{"]
    if len(blocks) != 1:
        raise ValueError("native macOS actual event payload is missing")
    end = next((i for i in range(blocks[0] + 1, len(event)) if event[i] == "}"), None)
    try:
        actual = json.loads("\n".join(event[blocks[0]:end + 1])) if end is not None else None
    except ValueError as exc:
        raise ValueError("native macOS actual event payload is malformed") from exc
    if actual != {"event": "push", "repository": REPO, "ref": "refs/heads/" + source["branch"],
                  "created": True, "deleted": False, "after": source["event"], "before": "0" * 40}:
        raise ValueError("native macOS actual creation event differs")
    agent = _macos_step_output(lines, job, "Checkout exact recorded Agent",
                               'checkout --detach --quiet FETCH_HEAD')
    if (_one_output(agent, "Agent: ") != source["agent"]
            or _one_output(agent, "Agent tree: ") != source["agent_tree"]):
        raise ValueError("native macOS actual Agent checkout differs")
    install = _macos_step_output(lines, job, "Install same editable source pair as CI unit", "python -m pip check")
    if _one_output(install, "pip check exit=") != "0 tee exit=0":
        raise ValueError("native macOS pip check did not succeed")
    for name in ("Verify interpreter and isolated import origins",
                 "Prepare temporary read-only pytest nodeid recorder",
                 "Verify tracked checkout integrity after tests",
                 "Upload raw evidence even on failure"):
        _successful_step(job, name)
    selftest = _macos_step_output(lines, job, "Verify exact nodeid accounting before card tests",
                                  "accounting-control.log")
    if _one_output(selftest, "ACCOUNTING SELFTEST: ") != (
            "class + parameter ids, skip not credited, duplicate and missing node negatives PASS"):
        raise ValueError("native macOS recorder negative controls did not pass")
    collection = _macos_step_output(lines, job, "Collect exact card files (all marks)",
                                    '"$PROOF_DIR/collection.log"', neutral=True)
    run = _macos_step_output(lines, job, "Run exact card files serially (all marks)",
                             '--junitxml="$PROOF_DIR/card.xml"', neutral=True)
    summary = _macos_step_output(lines, job, "Account for exact collection, report nodeids and raw JUnit",
                                 'test -f "$PROOF_DIR/card-proof.py"')
    if (_one_output(collection, "collection pytest exit=") != "0 tee exit=0"
            or _one_output(run, "card pytest exit=") != "0 tee exit=0"
            or _one_output(summary, "Collection exit: ") != "0 pytest exit: 0"):
        raise ValueError("native macOS actual pytest exits differ")
    files = FILES["38-02"]
    collected = [line for line in collection if line.startswith("tests/") and "::" in line]
    if (not collected or len(collected) != len(set(collected))
            or any(not any(node.startswith(path + "::") for path in files) for node in collected)):
        raise ValueError("native macOS collection has duplicate, missing or out-of-scope nodes")
    count_lines = [line for line in collection if re.fullmatch(r"[1-9]\d* tests? collected in [\d.]+s", line)]
    if len(count_lines) != 1 or int(count_lines[0].split()[0]) != len(collected):
        raise ValueError("native macOS collection count differs from exact nodes")
    passed = [line.removeprefix("PASSED ") for line in run if line.startswith("PASSED ")]
    if len(passed) != len(set(passed)) or any(node not in collected for node in passed):
        raise ValueError("native macOS passing nodes are duplicate or outside collection")
    skips = {}
    for line in summary:
        if not line.startswith("NOT A PASS: "):
            continue
        node, sep, detail = line.removeprefix("NOT A PASS: ").partition(" skipped ")
        if not sep or node not in _MACOS_OS_SKIPS or node in skips:
            raise ValueError("native macOS proof has an unapproved or duplicate nonpassing node")
        reports = _literal(detail)
        if (not isinstance(reports, list) or len(reports) != 2
                or any(not isinstance(r, dict) or r.get("nodeid") != node
                       or r.get("wasxfail") is not None for r in reports)
                or [(r.get("when"), r.get("outcome")) for r in reports] !=
                   [("setup", "skipped"), ("teardown", "passed")]
                or not isinstance(reports[0].get("detail"), str)
                or _MACOS_SKIP_REASON not in reports[0]["detail"]):
            raise ValueError("native macOS OS-specific skip reason/phase differs")
        skips[node] = reports
    if set(skips) != _MACOS_OS_SKIPS or set(passed) & set(skips) or set(collected) != set(passed) | set(skips):
        raise ValueError("native macOS exact pass/OS-skip partition differs")
    receipt_skips = shlex.split(_field(receipt, "os-skips"))
    if (len(receipt_skips) != len(set(receipt_skips)) or set(receipt_skips) != set(skips)
            or any(node not in claims for node in skips)):
        raise ValueError("native macOS declared OS skips must remain in receipt and claims left")
    if any(re.match(r"^(FAILED|ERROR|XFAIL|XPASS|DESELECTED)\b|^##\[error\]", line, re.I) for line in run):
        raise ValueError("native macOS proof contains a failed/deselected result")
    skipped_summaries = [line for line in run if line.startswith("SKIPPED ")]
    if (len(skipped_summaries) != len(skips)
            or any(_MACOS_SKIP_REASON not in line for line in skipped_summaries)):
        raise ValueError("native macOS raw pytest skip summary differs")
    total = [line for line in run if re.fullmatch(
        rf"=+\s*{len(passed)} passed, {len(skips)} skipped in [\d.]+s\s*=+", line)]
    if len(total) != 1:
        raise ValueError("native macOS raw pytest final count differs")
    count_text, sep, per_file_text = _one_output(summary, "Exact nodeid counts: ").partition(" per file: ")
    expected_counts = {"passed": len(passed), "skipped": len(skips)}
    per_file = {}
    for path in files:
        p = sum(node.startswith(path + "::") for node in passed)
        k = sum(node.startswith(path + "::") for node in skips)
        if p == 0:
            raise ValueError("native macOS card file lacks passing nodes")
        per_file[path] = {"collected": p + k, "reported": p + k,
                          "outcomes": {"passed": p, **({"skipped": k} if k else {})}}
    if not sep or _literal(count_text) != expected_counts or _literal(per_file_text) != per_file:
        raise ValueError("native macOS recorder outcome counts differ")
    comparisons = _literal(_one_output(summary, "Nodeid comparisons: "))
    empty = {"missing": [], "unexpected": [], "duplicate_expected": [], "duplicate_actual": []}
    if comparisons != {key: empty for key in ("execution_collection", "started", "finished",
                                                "setup", "teardown", "call")}:
        raise ValueError("native macOS recorder nodeid accounting is incomplete")
    junit = _literal(_one_output(summary, "JUnit: "))
    if (not isinstance(junit, dict) or junit.get("testcases") != len(collected)
            or junit.get("case_tags") != {"skipped": len(skips)}
            or not isinstance(junit.get("suites"), list) or len(junit["suites"]) != 1
            or not isinstance(junit["suites"][0], dict)
            or any(junit["suites"][0].get(k) != str(v) for k, v in
                   {"tests": len(collected), "errors": 0, "failures": 0, "skipped": len(skips)}.items())):
        raise ValueError("native macOS JUnit counts differ from nodeid evidence")
    if _one_output(summary, "All collected nodes accounted for; ") != "skipped nodes still require applicability disposition.":
        raise ValueError("native macOS full accounting receipt is missing")

    artifacts = api("GET", f"/repos/{REPO}/actions/runs/{run_id}/artifacts")
    rows = artifacts.get("artifacts") if isinstance(artifacts, dict) else None
    if not isinstance(rows, list) or len(rows) != 1 or artifacts.get("total_count") != 1:
        raise ValueError("native macOS raw proof artifact is missing or ambiguous")
    artifact = rows[0]
    name = f"p38-02-macos-card-{run_id}-1"
    if (not isinstance(artifact, dict) or artifact.get("name") != name
            or artifact.get("expired") is not False
            or type(artifact.get("id")) is not int or artifact["id"] <= 0
            or type(artifact.get("size_in_bytes")) is not int or artifact["size_in_bytes"] <= 0
            or not isinstance(artifact.get("digest"), str)):
        raise ValueError("native macOS raw proof artifact metadata differs")
    digest = artifact["digest"]
    upload = [text for _, text in lines if text.startswith("SHA256 digest of uploaded artifact zip is ")]
    if (not re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
            or upload != ["SHA256 digest of uploaded artifact zip is " + digest.removeprefix("sha256:")]):
        raise ValueError("native macOS artifact digest differs from the job")
    return set(passed), set(files)


def verify_native_proof(*, card, sha, receipt, claims, api, read_log=None, approved_retained=None):
    """Return the canonical job URL or raise ValueError; never launch a job.

    ``api(method, endpoint)`` returns decoded GitHub JSON. ``read_log(repo,
    job_id)`` optionally supplies the decoded exact job log; by default it is
    fetched via ``gh api``. The receipt is the board proof document also
    checked by the caller's normal focused-proof machinery. For 38-03,
    ``approved_retained`` is the exact node independently approved on the
    merged tree by the caller's review-evidence validation.
    """
    if card not in FILES or not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise ValueError("native proof is only defined for exact 38-02/03 SHAs")
    if (not isinstance(claims, str) or not claims.strip() or "\n" in claims or "\r" in claims
            or _field(receipt, "claims left") != claims):
        raise ValueError("native receipt claims must match READY-PROOF and closure")
    if (_field(receipt, "job-order") != ANCHOR_URL or
            _field(receipt, "job-order-created-at") != ANCHOR_TIME):
        raise ValueError("native job-order receipt differs from the authorized attestation")
    anchor = api("GET", "/repos/banodoco/astrid-dev/issues/comments/7409002271")
    if (not isinstance(anchor, dict) or anchor.get("id") != 7409002271
            or anchor.get("issue_url") != "https://api.github.com/repos/banodoco/astrid-dev/issues/2696"
            or not isinstance(anchor.get("user"), dict)
            or anchor["user"].get("login") != "AstridPseudon"
            or anchor.get("created_at") != ANCHOR_TIME
            or "with the owner's go" not in (anchor.get("body") or "")
            or "Push and hosted-CI hold lifted" not in (anchor.get("body") or "")):
        raise ValueError("native job-order attestation is missing or altered")
    job_url = _field(receipt, "job")
    match = _JOB.fullmatch(job_url)
    if not match or _field(receipt, "commit") != sha or _field(receipt, "result") != "PASS":
        raise ValueError("native receipt needs exact Runtime job URL, SHA and PASS")
    run_id, job_id = map(int, match.groups())
    run_path = f"/repos/{REPO}/actions/runs/{run_id}"
    job_path = f"/repos/{REPO}/actions/jobs/{job_id}"
    run, job = api("GET", run_path), api("GET", job_path)
    if (not isinstance(run, dict) or run.get("id") != run_id or run.get("status") != "completed"
            or run.get("conclusion") not in {"success", "failure"}
            or type(run.get("run_attempt")) is not int or run["run_attempt"] < 1
            or _time(run.get("created_at")) <= _time(ANCHOR_TIME)
            or _time(run.get("run_started_at")) <= _time(ANCHOR_TIME)):
        raise ValueError("native run is not an exact post-order completed run")
    event_sha = run.get("head_sha")
    proof_source = None
    if event_sha != sha:
        if card != "38-02":
            raise ValueError("native run is not an exact post-order completed run")
        proof_source = _macos_proof_source(api, run, sha, receipt)
    labels = job.get("labels") if isinstance(job, dict) else None
    platform = "macos" if card == "38-02" else "windows"
    if (not isinstance(job, dict) or job.get("id") != job_id or job.get("run_id") != run_id
            or job.get("run_attempt") != run["run_attempt"] or job.get("head_sha") != event_sha
            or job.get("status") != "completed" or job.get("conclusion") != "success"
            or _time(job.get("started_at")) <= _time(ANCHOR_TIME)
            or _time(job["started_at"]) < _time(run["run_started_at"])
            or _time(job.get("completed_at")) < _time(job["started_at"])
            or job.get("runner_group_name") != "GitHub Actions"
            or not isinstance(job.get("runner_name"), str)
            or not re.fullmatch(r"GitHub Actions [0-9]+", job["runner_name"])
            or not isinstance(labels, list) or not all(isinstance(x, str) for x in labels)
            or any(x.casefold() == "self-hosted" for x in labels)
            or not any(re.fullmatch(platform + r"-[a-zA-Z0-9._-]+", x, re.I) for x in labels)
            or not isinstance(job.get("steps"), list)):
        raise ValueError("native proof requires the exact successful GitHub-hosted platform job")
    lines = _parse_lines((read_log or _read_github_log)(REPO, job_id))
    image, version, os_name, os_version = _setup(lines, card, job)
    if (_field(receipt, "runner-image") != f"{image} {version}" or
            _field(receipt, "runner-os") != f"{os_name} {os_version}" or
            _field(receipt, "job-name") != job.get("name")):
        raise ValueError("native receipt image, OS or job does not match the same job")
    try:
        selectors = shlex.split(_field(receipt, "selectors"))
    except ValueError as exc:
        raise ValueError("native receipt selectors are malformed") from exc
    required = list(FILES[card])
    retained = None
    if card == "38-03":
        retained = _field(receipt, "retained-handle")
        if (not isinstance(approved_retained, str) or not _NODE.fullmatch(approved_retained)
                or approved_retained != retained):
            raise ValueError("native Windows retained-handle test must match independent exact-tree approval")
        if (not _NODE.fullmatch(retained) or not retained.startswith("tests/test_windows_")
                or not re.search(r"handle|authority", retained, re.I)
                or not re.search(r"retain|outlive|lifetime|preserv|adopt", retained, re.I)):
            raise ValueError("native Windows proof needs a named retained-handle lifetime test")
        required.append(retained)
    elif approved_retained is not None:
        raise ValueError("native retained-handle approval applies only to 38-03")
    if len(selectors) != len(set(selectors)) or set(selectors) != set(required):
        raise ValueError("native receipt must name exactly the required selectors")
    if proof_source is None:
        passed, full_files = _proof_nodes(lines, job, sha, card, retained)
    else:
        passed, full_files = _macos_proof_nodes(lines, job, proof_source, receipt, claims, api, run_id)
    if not set(FILES[card]).issubset(full_files):
        raise ValueError("native job must execute each required file without node narrowing")
    for selector in required:
        if not any(node == selector or node.startswith(selector + "::") or
                   ("::" in selector and node.startswith(selector + "[")) for node in passed):
            raise ValueError(f"native job lacks an executed passing selector: {selector}")
    current_run, current_job = api("GET", run_path), api("GET", job_path)
    if (not isinstance(current_run, dict) or not isinstance(current_job, dict)
            or any(current_run.get(k) != run.get(k) for k in ("id", "status", "conclusion", "head_sha", "run_attempt", "created_at", "run_started_at"))
            or any(current_job.get(k) != job.get(k) for k in ("id", "run_id", "run_attempt", "head_sha", "status", "conclusion", "started_at", "completed_at", "name", "runner_name", "runner_group_name", "labels", "steps"))):
        raise ValueError("native job or run changed while proof was read")
    if proof_source is not None and _macos_proof_source(api, current_run, sha, receipt) != proof_source:
        raise ValueError("native macOS proof source changed while proof was read")
    return job_url
