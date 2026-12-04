"""Verify the one-job native proof for the two authorized Plan 38 continuations.

This reader adds no authority to run a job or to claim/close a task.  The caller
must also apply the ordinary close, scope, reservation and review checks.
"""
from datetime import datetime, timezone
import re
import shlex
import base64
import hashlib

ANCHOR_URL = "https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409002271"
ANCHOR_TIME = "2026-12-04T10:38:41Z"
REPO = "banodoco/astrid-runtime"
FILES = {
    "38-02": ("tests/test_process_binding_provider.py", "tests/test_role_custody_authority.py",
              "tests/test_local_worker_handoff.py"),
    "38-03": ("tests/test_process_binding_provider.py", "tests/test_platform_signaling.py",
              "tests/test_windows_runtime_launch.py"),
}
# Independently reviewed at Runtime 35fac241: the provider file imports the
# declared mark and applies it to exactly these three nodes; the registry
# makes it a skip on every non-Linux platform. Reverify exact source bytes at
# the tested commit, not merely a historical branch or a reason string.
_LINUX_ONLY_SOURCE = {
    "tests/test_process_binding_provider.py": "570946bdf028380968572b2b0afc41a6bf1c7797c5e69ba8c2bdaddeb72bf390",
    "tests/lanes.py": "edb5854804bf11674ec42ef3348641ff43ce7ed8562e85f24e8404879f7dafc1",
}
_LINUX_ONLY = {
    "tests/test_process_binding_provider.py::test_linux_observation_token_details_and_identity_parity": 35,
    "tests/test_process_binding_provider.py::test_token_observation_never_opens_signal_authority": 156,
    "tests/test_process_binding_provider.py::test_owned_child_signal_requires_matching_retained_incarnation": 172,
}
_LINUX_SKIP_REASON = "[declared:linux-tree-custody] Linux waitid WNOWAIT process-group custody"


def _verify_linux_only_source(sha, api):
    for path, digest in _LINUX_ONLY_SOURCE.items():
        data = api("GET", f"/repos/{REPO}/contents/{path}?ref={sha}")
        if (not isinstance(data, dict) or data.get("path") != path
                or data.get("encoding") != "base64" or not isinstance(data.get("content"), str)):
            raise ValueError("cannot verify Linux-only applicability at the tested SHA")
        try:
            source = base64.b64decode("".join(data["content"].split()), validate=True)
        except (ValueError, TypeError) as exc:
            raise ValueError("cannot decode Linux-only applicability source") from exc
        if hashlib.sha256(source).hexdigest() != digest:
            raise ValueError("Linux-only applicability differs from the independently reviewed source")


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


def _verify_inventory_sources(sha, api, hashes):
    if not isinstance(hashes, dict) or set(hashes) != set(FILES["38-02"]):
        raise ValueError("macOS reviewed inventory must identify all three exact source files")
    for path, digest in hashes.items():
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("macOS inventory source hash is malformed")
        data = api("GET", f"/repos/{REPO}/contents/{path}?ref={sha}")
        if (not isinstance(data, dict) or data.get("path") != path
                or data.get("encoding") != "base64" or not isinstance(data.get("content"), str)):
            raise ValueError("cannot verify reviewed inventory source at tested SHA")
        try:
            content = base64.b64decode("".join(data["content"].split()), validate=True)
        except (ValueError, TypeError) as exc:
            raise ValueError("cannot decode reviewed inventory source") from exc
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("macOS inventory reviewed source differs from tested SHA")


def _summary_pass_node(line):
    if not line.startswith("PASSED tests/"):
        return None
    text = line.removeprefix("PASSED ")
    depth = 0
    for i, char in enumerate(text):
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth < 0:
                return None
        elif depth == 0 and text[i:i + 3] == " - ":
            return text[:i]
    return text if depth == 0 else None


def _proof_nodes(lines, job, sha, card, retained):
    seen_nodes = set()
    linux_skips = set()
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
        if card == "38-02" and (shlex.split(command).count("-v") + 2 * shlex.split(command).count("-vv") - shlex.split(command).count("-q")) < 1:
            raise ValueError("macOS proof needs verbose per-node results")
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
        if re.search(r"(?im)^DESELECTED(?:\s|$)|\b[1-9]\d* deselected\b", joined):
            raise ValueError("native deselections are not permitted")
        if not summary:
            continue
        if card == "38-02":
            # Verbose progress provides each skipped node identity, while -rA
            # supplies per-node passes and file/line/reason skip summaries.
            progress = re.findall(r"(?m)^(tests/[^\r\n]+::[^\r\n]+?)[ \t]+(PASSED|SKIPPED)(?:[ \t]+\([^\r\n]*\))?(?:[ \t]+\[[^\]\r\n]+\])?[ \t]*$", joined)
            if not progress:
                raise ValueError("macOS proof lacks verbose node-level results")
            nodes = [node for node, _ in progress]
            if len(nodes) != len(set(nodes)) or seen_nodes.intersection(nodes):
                raise ValueError("macOS proof has duplicate node results")
            seen_nodes.update(nodes)
            pass_nodes = [node for node, result in progress if result == "PASSED"]
            skips = {node for node, result in progress if result == "SKIPPED"}
            short_pass = [_summary_pass_node(line) for line in output if line.startswith("PASSED ")]
            if any(node is None for node in short_pass):
                raise ValueError("macOS passing result has malformed node identity")
            short_skip = re.findall(r"(?m)^SKIPPED \[([1-9]\d*)\] (tests/[^\s:]+\.py):(\d+): (.+)$", joined)
            match_counts = re.fullmatch(r"=*\s*([1-9]\d*) passed(?:, (\d+) skipped)?(?:, \d+ warnings?)? in [\d.]+s(?: \([^)]+\))?\s*=*", summary[0])
            summaries = re.findall(r"(?m)^=*\s*[1-9]\d* passed(?:, \d+ skipped)?(?:, \d+ warnings?)? in [\d.]+s(?: \([^)]+\))?\s*=*$", joined)
            collected = re.findall(r"(?m)^(?:collecting \.\.\. )?collected ([1-9]\d*) items?(?: / [^\r\n]+)?\s*$", joined)
            if (not match_counts or len(summaries) != 1 or len(collected) != 1
                    or int(collected[0]) != len(nodes)
                    or len(short_pass) != len(set(short_pass))
                    or set(short_pass) != set(pass_nodes) or int(match_counts[1]) != len(pass_nodes)
                    or int(match_counts[2] or 0) != len(skips)):
                raise ValueError("macOS node results do not match the pytest summary")
            expected_skips = set(_LINUX_ONLY) if FILES[card][0] in selectors else set()
            expected_short = {(str(1), FILES[card][0], str(_LINUX_ONLY[node]), _LINUX_SKIP_REASON)
                              for node in expected_skips}
            if (skips != expected_skips or len(short_skip) != len(expected_short)
                    or set(short_skip) != expected_short):
                raise ValueError("macOS skips differ from the three reviewed Linux-only nodes")
            if any(not any(node == sel or node.startswith(sel + "::") or
                           ("::" in sel and node.startswith(sel + "[")) for sel in selectors)
                   for node in nodes):
                raise ValueError("macOS result was not selected by this test step")
            linux_skips.update(skips)
        elif (re.search(r"(?im)^SKIPPED(?:\s|$)", joined)
              or re.search(r"\b[1-9]\d* skipped\b", joined, re.I)):
            raise ValueError("native skipped checks require an authoritative supported disposition")
        full_files.update(selector for selector in selectors if "::" not in selector)
        for text in output:
            if card == "38-02":
                node = _summary_pass_node(text)
                if node is None:
                    continue
            else:
                match = re.match(r"^PASSED (tests/[^\s]+)", text)
                if not match:
                    continue
                node = match[1]
            # Do not credit a node that the displayed command did not select.
            if not any(node == sel or node.startswith(sel + "::") or
                       ("::" in sel and node.startswith(sel + "[")) for sel in selectors):
                continue
            proved.add(node)
    return proved, full_files, linux_skips, seen_nodes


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


def _require_verified_macos_evidence_route():
    """No supported evidence route yet authenticates reviewer or executed bytes.

    Shared-account board session labels are routing data, not authentication.
    A checkout log and remote source hashes alone do not prove that the bytes
    executed in a later step were unchanged. Keep 38-02 closed until an
    authorized, independently verified evidence route establishes both facts.
    """
    raise ValueError("38-02 native proof requires a supported independently verified reviewer "
                     "assignment and execution-time source provenance")


def verify_native_proof(*, card, sha, receipt, claims, api, read_log=None, approved_retained=None, approved_inventory=None):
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
    if card == "38-02":
        _require_verified_macos_evidence_route()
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
            or run.get("conclusion") not in {"success", "failure"} or run.get("head_sha") != sha
            or type(run.get("run_attempt")) is not int or run["run_attempt"] < 1
            or _time(run.get("created_at")) <= _time(ANCHOR_TIME)
            or _time(run.get("run_started_at")) <= _time(ANCHOR_TIME)):
        raise ValueError("native run is not an exact post-order completed run")
    labels = job.get("labels") if isinstance(job, dict) else None
    platform = "macos" if card == "38-02" else "windows"
    if (not isinstance(job, dict) or job.get("id") != job_id or job.get("run_id") != run_id
            or job.get("run_attempt") != run["run_attempt"] or job.get("head_sha") != sha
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
    passed, full_files, linux_skips, observed_nodes = _proof_nodes(lines, job, sha, card, retained)
    if card == "38-02":
        if not isinstance(approved_inventory, dict):
            raise ValueError("macOS proof requires the independently source-reviewed exact-SHA inventory")
        expected_nodes = approved_inventory.get("nodes")
        if (not isinstance(expected_nodes, (list, tuple)) or not expected_nodes
                or any(not isinstance(node, str) or not re.fullmatch(r"tests/[^\r\n]+\.py::[^\r\n]+", node)
                       or not any(node.startswith(path + "::") for path in FILES[card])
                       for node in expected_nodes)
                or len(expected_nodes) != len(set(expected_nodes))
                or set(expected_nodes) != observed_nodes):
            raise ValueError("macOS node results differ from the independently source-reviewed exact-SHA inventory")
        _verify_inventory_sources(sha, api, approved_inventory.get("source_hashes"))
        if linux_skips != set(_LINUX_ONLY):
            raise ValueError("macOS job lacks the three reviewed Linux-only skip results")
        _verify_linux_only_source(sha, api)
        listed = re.findall(r"(?m)^linux-only: (\S+)$", receipt)
        if len(listed) != len(_LINUX_ONLY) or set(listed) != set(_LINUX_ONLY):
            raise ValueError("receipt must record the three exact Linux-only nodes")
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
    return job_url
