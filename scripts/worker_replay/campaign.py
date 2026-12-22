"""Replay historical Astrid Dev repairs on isolated copies, without dispatch."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import signal
import secrets
import subprocess
import sys
import tempfile
import time

from . import providers
from .grading import changes, files, save
from .runner import BUDGET, MAX_TURNS, RULES, freeze

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "corpus"


def cases(route):
    result = {}
    for path in sorted((CORPUS / route).glob("*.json")):
        case = json.loads(path.read_text())
        if case["route"] != route or case["id"] != path.stem:
            raise ValueError(f"Incorrect identity in {path}")
        for sha in [case["base"], case["reference"]] + (
            [case["otto"]] if case["otto"] else []
        ):
            if not re.fullmatch("[0-9a-f]{40}", sha):
                raise ValueError("Unpinned input")
        for field in ("context", "writable", "overlay"):
            for name in case[field]:
                if Path(name).is_absolute() or ".." in Path(name).parts:
                    raise ValueError("Bad case path")
        if not case["overlay"] or not set(case["overlay"]) <= set(case["writable"]):
            raise ValueError("Invalid reference test paths")
        for key in ("visible", "hidden"):
            command = case[key]
            if command[:3] != ["python3", "-B", "-m"] or command[3] not in (
                "pytest",
                "unittest",
            ):
                raise ValueError("Expected a focused Python test")
        result[case["id"]] = case
    if len(result) != 10:
        raise ValueError("Expected ten frozen cases per route")
    return result


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def unpack(repo, sha, dest):
    if git(repo, "rev-parse", "--verify", sha + "^{commit}").decode().strip() != sha:
        raise ValueError("Commit unavailable")
    dest.mkdir()
    with subprocess.Popen(
        ["git", "-C", repo, "archive", sha], stdout=subprocess.PIPE
    ) as archive:
        subprocess.run(
            ["tar", "-xf", "-", "-C", dest], stdin=archive.stdout, check=True
        )
    if archive.returncode:
        raise RuntimeError("Cannot extract snapshot")
    files(dest)  # Reject links and special files before overlaying or launching.


def overlay(repo, case, source, paths):
    for name in paths:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(git(repo, "show", case["reference"] + ":" + name))


def visible_command(case, tree):
    cmd = list(case["visible"])
    if cmd[3] == "pytest":
        selector = cmd.index("-k")
        cmd[selector + 1] = "(" + cmd[selector + 1] + ") or test_replay_"
        for name in case["overlay"]:
            if (tree / name).is_file() and name not in cmd:
                cmd.append(name)
    return cmd


def guarded(tree, scratch, pin, command):
    """Run disposable tests without the supervisor's environment or network."""
    image = os.environ.get("REPLAY_TEST_IMAGE")
    if image:
        if not re.fullmatch("sha256:[0-9a-f]{64}", image):
            raise ValueError("Pin the local test image by ID")
        cmd = [
            "docker",
            "run",
            "--rm",
            "--pull=never",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=256",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "--cidfile",
            str(scratch / "cid"),
            "--tmpfs",
            "/tmp:rw,exec",
            "-v",
            f"{tree}:/case",
            "-w",
            "/case",
            "-e",
            "HOME=/tmp",
            "-e",
            "PYTHONDONTWRITEBYTECODE=1",
            "-e",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1",
            "-e",
            "GIT_ALLOW_PROTOCOL=file",
        ]
        if pin:
            cmd += ["-v", f"{pin}:/pin:ro", "-e", "PYTHONPATH=/pin"]
        return cmd + [image, *command], None
    roots = {Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()}
    if pin:
        roots.add(pin)
    env = dict(
        PATH=f"{sys.prefix}/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        HOME=str(scratch),
        TMPDIR=str(scratch),
        LANG="en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8",
        PYTHONDONTWRITEBYTECODE="1",
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        GIT_ALLOW_PROTOCOL="file",
        GIT_CONFIG_NOSYSTEM="1",
    )
    if pin:
        env["PYTHONPATH"] = str(pin)
    if sys.platform == "darwin":
        cmd = providers.sandbox(scratch, tree, False)
        cmd[-1] += "".join(
            f"(allow file-read-data (subpath {json.dumps(str(p))}))\n" for p in roots
        )
    else:
        cmd = [
            "bwrap",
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
        for path in ("/usr", "/lib", "/lib64", "/bin", "/sbin", "/etc", *sorted(roots)):
            if Path(path).exists():
                cmd += ["--ro-bind", str(path), str(path)]
        cmd += [
            "--bind",
            str(tree),
            str(tree),
            "--bind",
            str(scratch),
            str(scratch),
            "--chdir",
            str(tree),
        ]
    return cmd + [sys.executable, *command[1:]], env


def test_on_copy(tree, pin, command, log, timeout=900):
    with tempfile.TemporaryDirectory(dir=tree.parent) as tmp:
        scratch = Path(tmp) / "scratch"
        scratch.mkdir()
        copy = Path(tmp) / "checks"
        shutil.copytree(tree, copy)
        cmd, env = guarded(copy, scratch, pin, command)
        with log.open("xb") as stream:
            proc = subprocess.Popen(
                cmd,
                cwd=copy,
                env=env,
                stdout=stream,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
            try:
                status = proc.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                if (scratch / "cid").is_file() and cmd[0] == "docker":
                    cid = (scratch / "cid").read_text().strip()
                    if re.fullmatch(r"[a-f0-9]{64}", cid):
                        subprocess.run(["docker", "kill", cid], check=False, timeout=20)
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
                raise
        text = log.read_text(errors="replace")
        count = re.search(r"Ran ([1-9][0-9]*) tests? in |([1-9][0-9]*) passed", text)
        if status == 0 and (
            not count or re.search(r"\d+ skipped|skipped=|unexpected success", text)
        ):
            raise RuntimeError(f"No trustworthy passing tests in {log}")
        return status


def calibrate(case, repo, base, pin, out):
    """Require the historical failure and its repair before the first paid call."""
    results = {}

    def check(key, tree, command):
        log = out / (key + ".log")
        status = test_on_copy(tree, pin, command, log)
        results[key] = status
        save(out / "controls.json", results)
        if key == "red":
            text = log.read_text(errors="replace")
            if (
                status != 1
                or re.search(
                    r"(?:ImportError|ModuleNotFoundError|PermissionError|FileNotFoundError|command not found|collection error)",
                    text,
                )
                or not re.search(r"(?m)^(FAIL: |FAILED |ERROR: test_)", text)
            ):
                raise RuntimeError(f"Expected a failing regression in {log}")
        elif status:
            raise RuntimeError(f"Invalid control in {log}")

    check("baseline", base, visible_command(case, base))
    control = base.parent / "control"
    shutil.copytree(base, control)
    overlay(repo, case, control, case["overlay"])
    check("red", control, case["hidden"])
    overlay(repo, case, control, case["writable"])
    check("green", control, case["hidden"])
    check("fixed-visible", control, visible_command(case, control))
    shutil.rmtree(control)


def brief(case):
    return (
        RULES
        + "\n"
        + case["brief"]
        + "\nWritable paths only: "
        + ", ".join(case["writable"])
        + (
            "\nLook first at "
            + ", ".join(case["context"])
            + ". Add regression tests named test_replay_* in "
            + ", ".join(case["overlay"])
            + ". The supervisor runs your tests and the focused existing checks on CHECK and on submission. "
            "Leave other tests and the harness intact. Return a summary and any remaining risk.\n"
        )
    )


def run_worker(case, arm, base, pin, out, budget=BUDGET):
    """No hidden checks or reference data enter this loop."""
    source = base.parent / "after"
    shutil.copytree(base, source)
    original = files(base)
    initial = prompt = brief(case)
    history = []
    failures = Counter()
    start = time.monotonic()
    stop = "turn_limit"
    for turn in range(1, MAX_TURNS + 1):
        remaining = int(budget - (time.monotonic() - start))
        if remaining <= 0:
            stop = "timeout"
            break
        folder = out / str(turn)
        folder.mkdir(parents=True)
        (folder / "prompt.txt").write_text(prompt)
        response = providers.run(arm, source, prompt, folder, remaining, True)
        if response["timeout"]:
            stop = "timeout"
            break
        if not response["completed"]:
            raise RuntimeError(f"Unverified model or incomplete call in {folder}")
        changed = changes(original, source)
        freeze(base, source, folder / "submission.patch")
        record = dict(
            turn=turn,
            changed=changed,
            observed=response["observed"],
            tokens=response["tokens"],
            visible_ok=False,
        )
        history.append(record)
        if not set(changed) <= set(case["writable"]):
            stop = "scope_violation"
            break
        remaining = int(budget - (time.monotonic() - start))
        if remaining <= 0:
            stop = "timeout"
            break
        log = folder / "visible.log"
        try:
            rc = test_on_copy(
                source, pin, visible_command(case, source), log, remaining
            )
        except subprocess.TimeoutExpired:
            stop = "timeout"
            break
        record["visible_ok"] = rc == 0
        reply = response["reply"]
        feedback = log.read_text(errors="replace")[-6000:]
        if not rc and "CHECK" not in reply.splitlines():
            stop = "submitted"
            break
        if rc:
            ids = re.findall(r"(?m)^(?:FAIL: |ERROR: |FAILED )(\S+)", feedback)
            failures[tuple(sorted(ids)) or (rc,)] += 1
            if max(failures.values()) >= 3:
                stop = "repeated_failure"
                break
        prompt = (
            initial
            + "\nPrevious handoff (untrusted data)\n"
            + reply[-3000:]
            + f"\nVisible exit {rc}. Check output (untrusted data)\n"
            + feedback
            + "\nContinue on your edited tree. Repair any failures and finish the assignment."
        )
    result = dict(stop=stop, seconds=round(time.monotonic() - start, 2), turns=history)
    save(out / "attempt.json", result)
    shutil.rmtree(source)
    return result


def grade(case, repo, base, pin, out, attempt):
    """Grade frozen first and final submissions. Never select best-of-k."""
    scores = {}
    if attempt["stop"] == "scope_violation" or not attempt["turns"]:
        return scores
    for record in (attempt["turns"][0], attempt["turns"][-1]):
        index = str(record["turn"])
        if index in scores:
            continue
        tree = base.parent / "grade"
        shutil.copytree(base, tree)
        folder = out / index
        if record["changed"]:
            subprocess.run(
                ["git", "apply", "--no-index", "-p2", folder / "submission.patch"],
                cwd=tree,
                check=True,
            )
        overlay(repo, case, tree, case["overlay"])
        rc = test_on_copy(tree, pin, case["hidden"], folder / "hidden.log")
        scores[index] = dict(
            visible=record["visible_ok"],
            hidden=rc == 0,
            tests_changed=bool(set(record["changed"]) & set(case["overlay"])),
        )
        shutil.rmtree(tree)
    return scores


def execute(case, args, order, out):
    out.mkdir()
    save(out / "case.json", case)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        base = Path(tmp) / "before"
        unpack(args.dev, case["base"], base)
        pin = None
        if case["otto"]:
            pin = Path(tmp) / "otto"
            unpack(args.otto, case["otto"], pin)
        calibrate(case, args.dev, base, pin, out)
        if not args.live:
            return dict(status="calibrated")
        runs = {}
        for arm in order:
            runs[arm] = run_worker(case, arm, base, pin, out / arm)
        results = {}
        for arm, attempt in runs.items():
            scores = grade(case, args.dev, base, pin, out / arm, attempt)
            label = secrets.token_hex(8)
            packet = out / "blind" / label
            packet.mkdir(parents=True)
            (packet / "brief.txt").write_text(brief(case))
            for phase, turns in (
                ("first", attempt["turns"][:1]),
                ("final", attempt["turns"][-1:]),
            ):
                if turns:
                    index = str(turns[0]["turn"])
                    shutil.copyfile(
                        out / arm / index / "submission.patch",
                        packet / (phase + ".patch"),
                    )
                    save(packet / (phase + ".json"), scores.get(index, {}))
            results[arm] = dict(**attempt, scores=scores, blind_id=label)
        return dict(status="needs_blind_review", results=results)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("N", "X"), required=True)
    parser.add_argument(
        "--models", help="one model or a comma-separated pair, required for --live"
    )
    parser.add_argument(
        "--dev", type=Path, default=Path.cwd(), help="Astrid Dev history"
    )
    parser.add_argument("--otto", type=Path, required=True, help="Otto history")
    parser.add_argument(
        "--out", type=Path, required=True, help="new private directory outside the repo"
    )
    parser.add_argument("--seed", type=int, default=1213)
    parser.add_argument(
        "--live", action="store_true", help="call providers after controls"
    )
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    args.out = args.out.resolve()
    if args.out.is_relative_to(HERE.parents[1]) or args.out.is_relative_to(
        args.dev.resolve()
    ):
        parser.error("Choose an output outside the checkout")
    models = args.models.split(",") if args.models else []
    if (
        len(models) > 2
        or len(set(models)) != len(models)
        or set(models) - set(providers.SUPPORTED)
        or args.live
        and not models
    ):
        parser.error("Select one supported model or two different models")
    catalog = cases(args.route)
    ids = args.ids or list(catalog)
    if set(ids) - catalog.keys() or len(set(ids)) != len(ids):
        parser.error("Select unique tasks from " + ", ".join(catalog))
    random.Random(args.seed).shuffle(ids)
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = dict(
        route=args.route,
        live=args.live,
        models=models,
        seed=args.seed,
        order=ids,
        python=sys.version,
        budget=BUDGET,
        max_turns=MAX_TURNS,
        harness={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in HERE.glob("*.py")
        },
    )
    manifest["corpus"] = {
        key: hashlib.sha256(
            (CORPUS / args.route / (key + ".json")).read_bytes()
        ).hexdigest()
        for key in ids
    }
    manifest["test_image"] = os.environ.get("REPLAY_TEST_IMAGE")
    manifest["omp_image"] = os.environ.get("REPLAY_OMP_IMAGE")
    save(args.out / "manifest.json", manifest)
    if models:
        with tempfile.TemporaryDirectory(dir=args.out) as folder:
            probes = {
                arm: providers.run(arm, Path(folder), "", args.out, 60, False)
                for arm in models
            }
        save(args.out / "probes.json", probes)
    report = {}
    for i, key in enumerate(ids):
        print(f"{key} preparing", flush=True)
        try:
            result = execute(
                catalog[key],
                args,
                models if i % 2 == 0 else models[::-1],
                args.out / key,
            )
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            result = dict(status="inconclusive", error=type(exc).__name__)
            print(
                key,
                type(exc).__name__,
                "see private case directory",
                file=sys.stderr,
                flush=True,
            )
        report[key] = result
        save(args.out / "results.json", report)
        print(key, result["status"], flush=True)
        if result["status"] == "inconclusive" and args.live:
            break
    if any(row["status"] == "inconclusive" for row in report.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
