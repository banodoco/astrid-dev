"""One arm at a time. The grader sees solutions only after both arms freeze."""

from collections import Counter
import hashlib
from pathlib import Path
import random
import secrets
import shutil
import subprocess
import time

from . import providers
from .grading import assay, changes, files, heldout, save
from .snapshots import CASES

BUDGET = 45 * 60
MAX_TURNS = 8
RULES = """Offline worker protocol for this task
Leave edits on disk. Keep existing assertions intact except explicitly authorized changes.
The controller runs focused checks on your tree, including changed test files.
You can end a turn with CHECK on its own line for an interim test run.
Include a short handoff with your progress and next step. The controller returns
your files, handoff and visible results in a fresh context. Without CHECK,
a green run ends the task. Fix failures within scope. You have 45 minutes
including checks, up to eight turns and three tries at the same failure.
No publication, external services, helpers or changes outside your assignment.
"""


def coding(task):
    return CASES[task]["kind"] not in ("design", "review")


def brief(task):
    raw = (Path(__file__).parent / "briefs" / (task + ".md")).read_bytes()
    if hashlib.sha256(raw).hexdigest() != CASES[task]["prompt_sha256"]:
        raise ValueError(f"{task} brief drift")
    return (RULES + "\n" if coding(task) else "") + raw.decode()


DEFAULT_MODELS = ("astra", "kimi")


def schedule(tasks, seed, models=DEFAULT_MODELS):
    if (
        not 1 <= len(models) <= 2
        or len(set(models)) != len(models)
        or set(models) - set(providers.SUPPORTED)
    ):
        raise ValueError("Select one or two distinct replay models")
    rng = random.Random(seed)
    pairs = []
    for primary in (True, False):
        group = [t for t in tasks if (coding(t) and t != "R1.3") == primary]
        rng.shuffle(group)
        start = rng.randrange(2)
        for i, task in enumerate(group):
            arms = list(models)
            if (start + i) % 2:
                arms.reverse()
            pairs.append((task, arms))
    rng.shuffle(pairs)
    return pairs


def freeze(base, source, dest):
    # Paths in the patch are a/before/... and b/after/... . Keep only the delta.
    cmd = [
        "git",
        "diff",
        "--no-index",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--binary",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        "--",
        base.name,
        source.name,
    ]
    with dest.open("xb") as stream:
        result = subprocess.run(cmd, cwd=source.parent, stdout=stream)
    if result.returncode not in (0, 1):
        raise RuntimeError("Cannot preserve submission")


def attempt(task, arm, base, out, env, known=None):
    """Never include hidden grade information in this function."""
    readonly = CASES[task]["kind"] == "review"
    source = base.parent / "after"
    shutil.copytree(base, source)
    original = files(base)
    if files(source) != original:
        raise ValueError("Candidate copy mismatch")
    initial = prompt = brief(task)
    failures = Counter()
    records = []
    start = time.monotonic()
    stop = "turn_limit"
    for i in range(1, MAX_TURNS + 1):
        remaining = int(BUDGET - (time.monotonic() - start))
        if remaining <= 0:
            stop = "timeout"
            break
        turn = out / str(i)
        turn.mkdir(parents=True)
        (turn / "prompt.txt").write_text(prompt)
        response = providers.run(arm, source, prompt, turn, remaining, True, readonly)
        if response["timeout"]:
            stop = "timeout"
            break
        if not response["completed"]:
            raise RuntimeError(f"Unverified provider result in {turn}")
        changed = changes(original, source)
        freeze(base, source, turn / "submission.patch")
        reply = response["reply"]
        (turn / "handoff.txt").write_text(reply)
        record = dict(turn=i, changed=changed)
        records.append(record)
        if not coding(task):
            valid = not changed if readonly else changed == [CASES[task]["output"]]
            stop = "manual_review" if valid else "scope_violation"
            break
        extra = tuple(
            f
            for f in changed
            if f.startswith("tests/")
            and Path(f).name.startswith("test_")
            and f.endswith(".py")
            and (source / f).is_file()
        )
        remaining = int(BUDGET - (time.monotonic() - start))
        if remaining <= 0:
            stop = "timeout"
            break
        try:
            result = assay(
                task, source, turn / "visible", env, extra=extra, timeout=remaining
            )
        except TimeoutError:
            stop = "timeout"
            break
        bad = {k for k, v in result["cases"].items() if v != "pass"}
        inherited = bad & set(known or ())
        actionable = bad - inherited
        ok = not result["rc"] or (
            inherited
            and not actionable
            and result["rc"] == 1
            and not result["auxiliary"]
        )
        record.update(visible_ok=bool(ok), baseline_failures=sorted(inherited))
        if time.monotonic() - start > BUDGET:
            stop = "timeout"
            break
        if ok and "CHECK" not in reply.splitlines():
            stop = "visible_green"
            break
        if not ok:
            failures.update(
                actionable
                or [k for k, v in result["auxiliary"].items() if v]
                or [f"check-rc-{result['rc']}"]
            )
            if max(failures.values()) >= 3:
                stop = "repeat_limit"
                break
        prompt = (
            initial
            + "\n\nContinue from your edits. Remaining seconds: "
            + str(int(BUDGET - (time.monotonic() - start)))
            + "\nPrevious handoff\n"
            + reply[-5000:]
            + "\nVisible checks\n"
            + repr(result["selectors"])
            + "\n"
            + (result["feedback"] or "Passed")
            + "\nFailures also present on unchanged source (leave alone): "
            + repr(sorted(inherited))
            + "\nDiagnose repeated failures before editing. Stay within scope."
        )
    summary = dict(
        stop=stop, attempts=records, seconds=round(time.monotonic() - start, 1)
    )
    save(out / "summary.json", summary)
    return summary


def pair(task, arms, base, out, env, delta, expected, known):
    summaries = {}
    for arm in arms:
        root = out / arm
        root.mkdir()
        try:
            summaries[arm] = attempt(task, arm, base, root, env, known)
        finally:
            candidate = base.parent / "after"
            if candidate.exists():
                shutil.rmtree(candidate)
    if coding(task):
        for arm, result in summaries.items():
            attempts = result["attempts"]
            if not attempts:
                continue
            for i in sorted({1, len(attempts)}):
                root = out / arm / str(i)
                grade = heldout(
                    task,
                    base,
                    root / "submission.patch",
                    root / "heldout",
                    env,
                    delta,
                    expected,
                )
                attempts[i - 1]["historical_match"] = grade["matches_reference"]
    # Randomize review IDs independently of the order in the run manifest.
    key = {}
    for arm, result in summaries.items():
        label = secrets.token_hex(6)
        key[label] = arm
        for phase, n in (("first", 1), ("last", len(result["attempts"]))):
            if not result["attempts"]:
                continue
            dst = out / "blind" / label / phase
            dst.mkdir(parents=True)
            for name in ("submission.patch", "handoff.txt"):
                shutil.copyfile(out / arm / str(n) / name, dst / name)
    save(out / "private-key.json", key)
    save(out / "pair.json", summaries)
