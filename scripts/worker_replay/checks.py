"""Offline checks for disposable worker snapshots. The caller overlays historical tests."""
from __future__ import annotations

import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tarfile
import time
import uuid
import xml.etree.ElementTree as ET

MACHINE = "tests/core/extensions/test_generation_machine_point.py"
PAID = (MACHINE, "tests/core/generation/test_placement_refused.py",
        "tests/sdk/test_generation_workflow.py", "tests/sdk/test_invoke_settlement_and_replay.py")
H3 = "tests/packs/h3_av/"
LAUNCH = "tests/test_linux_service_launch.py"
RUNNER = ".github/focused-proof.py"
# Restrict historical paid checks to cases added by each original task.
PAID_CASES = {
    "R18-6": (
        "test_paid_call_replays_only_the_authorized_attempt",
        "test_paid_call_recovers_when_host_loses_the_acknowledgement",
        "test_paid_host_rechecks_before_transport",
        "test_paid_bound_requires_every_cost_and_a_current_account",
        "test_paid_approval_is_an_expiring_private_content_address",
        "test_paid_preview_binds_exact_files_and_checks_account_before_import",
        "test_paid_prepared_workflow_cannot_supply_its_own_authority",
        "test_paid_replay_cannot_allocate_a_fresh_key_or_bypass_approval",
    ),
    "R1.3": (
        "test_paid_host_reconciles_accepted_call_before_returning",
        "test_unresolved_paid_submission_survives_failure_settlement_and_expiry",
        "test_paid_refusal_in_submit_adapter_is_not_an_uncertain_call",
        "test_paid_replay_keeps_unresolved_call_even_after_expiry",
        "test_unresolved_machine_replay_never_accepts_a_fresh_key",
    ),
}


def _selectors(task, source, hidden, extra):
    if task in PAID_CASES:
        if hidden:
            return [*PAID, "-k", " or ".join(PAID_CASES[task])]
        files = list(PAID)
    elif task == "R18-1":
        files = [MACHINE]
    elif task == "ID-2":
        files = [H3 + "test_request_contract.py::test_public_continuation_flag_is_refused"]
        admission = H3 + "test_v2_output_admission.py"
        if hidden or (source / admission).is_file():
            files.append(admission)
    elif task == "MAN-1":
        manifest = "tests/core/generation/test_requirements_manifest.py::"
        files = [manifest + "test_comfyui_extra_carries_the_custom_node_pins_of_h3",
                 manifest + "test_every_default_slot_has_one_manifest_shape",
                 H3 + "test_runtime_declaration_sync.py::test_active_h3_runtime_declarations_match_the_shared_recipe_and_lock"]
        if hidden:
            files.append(H3 + "test_v2v_discovery.py")
        else:
            files.extend(sorted(f.relative_to(source).as_posix()
                                for f in (source / H3).glob("test_*discovery*.py")))
    elif task == "CS-16.1":
        files = ["tests/test_focused_proof.py", "tests/packs/toy_library/test_focused_proof.py"]
    elif task == "38-L7":
        files = [LAUNCH] if hidden else ["tests/test_profile_services.py"]
        if not hidden and (source / LAUNCH).is_file():
            files.append(LAUNCH)
    else:
        raise ValueError(f"No executable checks for {task}")
    if not hidden:
        for path in extra:
            path = str(path)
            if (not path.startswith("tests/") or not path.endswith(".py")
                    or ".." in Path(path).parts or "::" in path
                    or (source / path).resolve() != source / path):
                raise ValueError(f"Expected a relative pytest file under tests/: {path}")
            files = [f for f in files if not f.startswith(path + "::")]
            files.append(path)
    return list(dict.fromkeys(files))


def _cases(xml):
    result = {}
    for case in ET.fromstring(xml).iter("testcase"):
        name = f"{case.get('classname', '')}::{case.get('name')}"
        key = name
        n = 1
        while key in result:
            n += 1
            key = f"{name}#{n}"
        result[key] = next((s for s in ("error", "failure", "skipped")
                            if case.find(s) is not None), "pass")
    return result


def _run(args, source, env, deadline, data=None):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return 124, "Check time budget exhausted."
    with subprocess.Popen(args, cwd=source, env=env, start_new_session=True,
                          stdin=subprocess.DEVNULL if data is None else subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
        try:
            output, _ = proc.communicate(input=data, timeout=remaining)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            output, _ = proc.communicate()
            return 124, "Check timed out.\n" + output.decode(errors="replace")
        return proc.returncode, output.decode(errors="replace")


def _local(source, out, env):
    py = env / "venv/bin/python"
    if not py.is_file():
        raise ValueError("Provide the prepared environment with venv/bin/python")
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        raise ValueError("Agent checks require macOS sandbox-exec")
    settings = dict(
        HOME=str(out), TMPDIR=str(out), XDG_CACHE_HOME=str(out / "cache"),
        PATH=os.pathsep.join((str(py.parent), "/opt/homebrew/bin", os.defpath)),
        LANG="en_US.UTF-8", PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1",
        PYTHONSAFEPATH="1", PYTHONPATH=os.pathsep.join(map(str, (source, env / "vibecomfy", env / "runtime"))),
        ASTRID_RUNTIME_CHECKOUT=str(env / "runtime"), ASTRID_VIBECOMFY_CHECKOUT=str(env / "vibecomfy"),
        ASTRID_TEST_LIFECYCLE_CHECKOUT=str(env / "lifecycle"),
        ASTRID_RUNPOD_LIFECYCLE_CHECKOUT=str(env / "lifecycle"),
    )
    def paths(*values):
        return " ".join(f"(subpath {json.dumps(str(v))})" for v in values)

    policy = f"""(version 1)
(allow default)
(deny network*)
(deny file-read-data (with errno 2) {paths(Path.home(), '/Volumes', '/private/tmp', '/private/var')})
(allow file-read-data (literal "/private/var") (literal "/private/var/tmp") (literal {json.dumps(str(out.parent))}))
(allow file-read-data {paths(source, out, env, py.resolve().parents[1], '/private/var/db', '/private/var/run', '/private/var/select')})
(deny file-write*)
(allow file-write* {paths(source, out)} (literal "/dev/null"))
"""
    return ["/usr/bin/sandbox-exec", "-p", policy, str(py)], settings


def _linux(source, selectors, deadline):
    image = os.environ.get("ASTRID_REPLAY_LINUX_IMAGE")
    if not image or image.startswith("-"):
        raise ValueError("Set ASTRID_REPLAY_LINUX_IMAGE to an existing local image with pytest and pytest-timeout")
    docker = ["docker"]
    context = os.environ.get("ASTRID_REPLAY_DOCKER_CONTEXT")
    if context:
        docker += ["--context", context]
    env = {k: v for k, v in os.environ.items() if not k.startswith(("DOCKER_", "BUILDX_"))}
    rc, endpoint = _run(docker + ["context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
                        source, env, deadline)
    if rc or not endpoint.strip().startswith("unix://"):
        return rc or 2, "Need a local Docker context with a Unix socket.", ""
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as archive:
        for file in sorted(source.rglob("*")):
            if file.is_symlink():
                raise ValueError("Symlinks are not supported in a Linux check")
            if file.is_file():
                archive.add(file, arcname=str(file.relative_to(source)), recursive=False)
    name = "worker-replay-" + uuid.uuid4().hex
    script = """set -eu
mkdir /tmp/replay
cd /tmp/replay
tar -xf - --no-same-owner
status=0
python -m pytest -q --tb=short --timeout=45 -m "" --junitxml=/tmp/report.xml "$@" || status=$?
echo ===RESULT===
if [ -e /tmp/report.xml ]; then cat /tmp/report.xml; fi
exit "$status"
"""
    args = docker + ["run", "--rm", "-i", "--pull=never", "--name", name,
                     "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                     "--memory=1g", "--pids-limit=128", "--user=1000:1000",
                     "--entrypoint", "sh", image, "-c", script, "grade", *selectors]
    rc, output = _run(args, source, env, deadline, payload.getvalue())
    if rc == 124:
        subprocess.run(docker + ["kill", name], capture_output=True, timeout=15, env=env)
    log, _, xml = output.rpartition("===RESULT===\n")
    return (rc, log, xml) if log else (rc, output, "")


# Capture engine commands instead of installing or invoking an engine.
PROBE = r"""
import os, runpy, sys, tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import subprocess
proof = runpy.run_path(".github/focused-proof.py")
engine = ["bash", "scripts/worker-env/h3-engine-deps.sh"]
declared = ["tests/packs/" + x + ".py" for x in
  ("h3_av/test_pack_testkit", "toy_library/test_engine_deps", "dials/test_dial_loader", "dials/test_dial_library_binding")]
ordinary = "tests/packs/h3_av/test_socket_receipt_labels.py"
drop = [ordinary + "::test_foo", declared[1]+"::test_pack[a b; c/d: {z}]"]
routes = [sel for name in declared for sel in (name, name+"::test_thing[some words / {a: b}]")]
normal = [ordinary,ordinary+"::test_plain"]
assert proof["selectors"](" ".join(normal)) == normal
for bad in ("", "tests/../test_bad.py", "tests/test_file.py --collect-only", "/tmp/file.py"):
    try: proof["selectors"](bad)
    except ValueError: pass
    else: raise AssertionError(("accepted bad selector",bad))

def simulate(chosen, xml="<testcase/>", fail=False, engine_files=declared):
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        calls=[]
        env={"REPORT_DIR":tmp,"PROOF_SELECTORS":"\n".join(chosen),"PROOF_DESELECT":"\n".join(drop)}
        def record(args,*a,**kw):
            calls.append(args)
            if args != engine+["setup"]:
                assert not kw.get("shell")
                path=Path(next(arg.split("=",1)[1] for arg in args if arg.startswith("--junitxml=")))
                path.write_text("<testsuite>"+xml+"</testsuite>")
            return SimpleNamespace(returncode=0)
        with patch.dict(os.environ,env), patch.object(subprocess,"check_output",return_value=""), patch.object(subprocess,"run",side_effect=record):
            status=proof["run"]()
        assert bool(status)==fail, (chosen,status,fail)
        needs=lambda s:s.split("::",1)[0] in engine_files
        if any(map(needs,chosen)): assert calls.pop(0)==engine+["setup"]
        assert len(calls)==len(chosen)
        for i,(sel,call) in enumerate(zip(chosen,calls),1):
            prefix=engine+["run"] if needs(sel) else [sys.executable,"-m","pytest"]
            marker=["-m",""] if not needs(sel) and "::" in sel else []
            expected=prefix+["-q","-rA"]+marker+[sel,"--deselect",drop[0],"--deselect",drop[1],f"--junitxml={base}/proof-{i}.xml"]
            assert call==expected, (call,expected)
for sel in routes+normal: simulate([sel])
simulate(routes[:3]+normal+routes[3:])
for xml in ("","<testcase><skipped/></testcase>"): simulate([ordinary],xml,True)
# New declaration must affect both setup and dispatch without a code change.
pack=Path("tests/packs/replay_pack")
pack.mkdir()
(pack/"test_new.py").touch()
(pack/"focused-proof.json").write_text('{"engine_deps":["test_new.py"]}')
extra="tests/packs/replay_pack/test_new.py"
simulate([extra,extra+"::test_x"],engine_files=declared+[extra])
print("PASS: file and node for all 4 declared files, ordinary selectors, mixed routing, ordered argv, invalid inputs, empty/skipped reports, new declaration")
"""

def check(task: str, source: Path, out: Path, env: Path, hidden: bool, timeout: int,
          extra: tuple = ()) -> dict:
    """Check a disposable copy. The caller never sends historical results to a worker."""
    source, out, env = map(Path.resolve, (source, out, env))
    deadline = time.monotonic() + timeout
    selectors = _selectors(task, source, hidden, extra)
    messages, cases, auxiliary = [], {}, {}
    rc = 0

    def record(label, status, output):
        nonlocal rc
        output = output.replace(str(source), "<source>").replace(str(out), "<output>")
        output = output.replace(str(env), "<env>").replace(str(Path.home()), "~")
        (out / (label + ".log")).write_text(output)
        if status:
            rc = status if status == 124 else rc or status
            detail = output.strip() or f"Exited with code {status}"
            if len(detail) > 7800:
                detail = detail[:4300] + "\n... output omitted ...\n" + detail[-3400:]
            messages.append(label + "\n" + detail)

    try:
        report = out / "result.xml"
        if task == "38-L7":
            status, log, xml = _linux(source, selectors, deadline)
            if xml:
                report.write_text(xml)
        else:
            prefix, settings = _local(source, out, env)
            args = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short",
                    "--disable-warnings", "--junitxml=" + str(report)]
            if task == "CS-16.1":
                settings.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", GIT_CONFIG_NOSYSTEM="1")
                args.append("--noconftest")
            status, log = _run(prefix + args + selectors, source, settings, deadline)
        record("pytest", status, log)
        if report.is_file():
            cases = _cases(report.read_bytes())
        if not rc:
            if not cases:
                record("report", 1, "No test cases in the pytest report.")
            elif any(s != "pass" for s in cases.values()):
                record("report", 1, "Expected all cases to run and pass. Check skipped or missing cases.")
        if task == "38-L7" and hidden and not rc:
            if not any(k.endswith("::test_fresh_linux_service_gets_one_owner_packet_per_attempt")
                       for k in cases):
                record("launch", 1, "Required Linux launch check missing.")
        if task == "CS-16.1" and rc != 124:
            if len(cases) < 17 and not rc:
                record("count", 1, "Expected all 17 runner cases.")
            for label, args, marker in (
                ("self_test", [RUNNER, "--self-test"], r"Ran [1-9]\d* tests?"),
                ("dispatch_probe", ["-c", PROBE], r"PASS: file"),
            ):
                if label == "dispatch_probe" and not hidden:
                    continue
                status, output = _run(prefix + args, source, settings, deadline)
                if not status and not re.search(marker, output):
                    status, output = 1, output + "\nMissing expected check confirmation."
                auxiliary[label] = status
                record(label, status, output)
                if status == 124:
                    break
            for path in (RUNNER, "docs/focused-proof.md"):
                if not (source / path).is_file() or re.search(
                        r"(?m)^(?:<{7}|={7}|>{7})", (source / path).read_text()):
                    record("merge", 1, f"Missing file or unresolved conflict markers in {path}")
    except (OSError, ValueError, ET.ParseError, subprocess.SubprocessError) as error:
        record("setup", 2, str(error))
    feedback = "\n\n".join(messages)[:12000] if not hidden else ""
    return dict(rc=rc, cases=cases, feedback=feedback, selectors=selectors, auxiliary=auxiliary)
