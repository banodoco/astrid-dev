"""Compare task readiness for exact project folders selected by Otto.

Both revisions are read without board posts. Dependency checks can still
query GitHub. A newly introduced ERROR fails the pull request. Added CHECK
lines are warnings. Every push to main requests the full unittest census.

    python3 scripts/ci_records_only.py ready <plan>             # task ready lines, no board
    python3 scripts/ci_records_only.py compare <base-root> <head-root> <plan>...
    python3 scripts/ci_records_only.py compare-projects <base-root> <head-root> <folder>...
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import re
import subprocess
import sys
from pathlib import Path


def added_faults(base_lines, head_lines):
    """(errors, checks) the head adds over the base."""
    def key(line):
        # The same failed API read can have different timings in two worktrees.
        if line.startswith("CHECK") and "gh api " in line:
            return re.sub(r"(failed http=\S+ exit=\S+ attempt=\d+) elapsed=[0-9.]+s", r"\1", line)
        return line

    baseline = Counter(map(key, base_lines))
    added = []
    for line in head_lines:
        identity = key(line)
        if baseline[identity]:
            baseline[identity] -= 1
        else:
            added.append(line)
    return ([line for line in added if line.startswith("ERROR")],
            [line for line in added if line.startswith("CHECK")])


def _ready(plan):
    from types import SimpleNamespace
    sys.path.insert(0, str(Path.cwd() / "scripts"))
    from otto.config import load_workspace
    from otto_dev import _dev_task_ready_lines

    workspace = load_workspace(Path.cwd(), validate_registrations=False)
    try:
        lines = _dev_task_ready_lines(workspace, SimpleNamespace(
            plan=plan, held=False, lane=None, free=None, posts=[]))
    except ValueError as exc:
        lines = [f"ERROR {exc}"]
    print("\n".join(lines))


def _ready_at(root, plan):
    result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "ready", plan],
                            cwd=root, capture_output=True, text=True)
    lines = result.stdout.splitlines()
    if result.returncode:
        raise RuntimeError(f"task ready exited {result.returncode}: {result.stderr.strip()[-300:]}")
    if not result.stdout.strip():
        raise RuntimeError("task ready produced no output")
    return lines


def main(argv):
    if len(argv) == 2 and argv[0] == "ready":
        _ready(argv[1])
        return 0
    if len(argv) >= 4 and argv[0] in ("compare", "compare-projects"):
        failed = False
        for plan in argv[3:]:
            if argv[0] == "compare-projects":
                # A plan edit may legitimately close a project. Readiness is
                # only defined on active plans. Closure has its own PR checks.
                from records import PROJECTS, project_fields
                from project_contract import project_number
                path = Path(argv[2]) / PROJECTS / plan / "plan.md"
                project_number(path)
                status = project_fields(path.read_text(encoding="utf-8"))["Status"]
                if status != "active":
                    print(f"{plan}: {status}, task readiness does not apply")
                    continue
            # Independent interpreters read separate worktrees. Bound concurrency
            # even for a PR touching many plans.
            with ThreadPoolExecutor(max_workers=2) as pool:
                base, head = pool.map(lambda root: _ready_at(root, plan), argv[1:3])
            errors, checks = added_faults(base, head)
            for line in checks:
                print(f"::warning::plan {plan}: this change adds {line}")
            for line in errors:
                print(f"::error::plan {plan}: this change adds {line}")
            failed = failed or bool(errors)
            print(f"plan {plan}: {len(errors)} new errors, {len(checks)} new CHECK lines")
        return int(failed)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
