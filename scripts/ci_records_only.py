"""Records-only fast path for Documentation integrity (owner go-ahead, 8 Dec 2026).

A pull request whose merge changes only `plans/<plan>/tasks.md` files skips the full
unittest census. It still runs workspace-validation and vision-consumer-contract, and this
script's `compare`: `task ready` on each changed plan, at main and at the merge, read
without the board. The PR fails on any ERROR the merge adds; a CHECK line it adds is
reported as a warning. Every push to main still runs the full census.

This is astrid-dev's interim answer; Otto's change-aware validation plan (CI-5S, CI-5T)
owns the general one.

    python3 scripts/ci_records_only.py classify <base> <head>   # prints records_only=, plans=
    python3 scripts/ci_records_only.py ready <plan>             # task ready lines, no board
    python3 scripts/ci_records_only.py compare <base-root> <head-root> <plan>...
"""
import fnmatch
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path


def records_plans(paths, projects):
    """The changed plans' numbers when every path is a plan's tasks.md under the declared
    projects folder (otto.toml paths.projects); None otherwise."""
    records = re.compile(re.escape(projects) + r"/(\d+)-[^/]+/tasks\.md")
    plans = []
    for path in paths:
        match = records.fullmatch(path)
        if not match:
            return None
        plans.append(match[1])
    return sorted(set(plans), key=int) or None


def added_faults(base_lines, head_lines):
    """(errors, checks) the head adds over the base."""
    added = [line for line in head_lines if line not in set(base_lines)]
    return ([line for line in added if line.startswith("ERROR")],
            [line for line in added if line.startswith("CHECK")])


def _roots(revision):
    """Workspace roots from otto.toml at `revision`: the decision reads the base's declaration."""
    text = subprocess.check_output(["git", "show", f"{revision}:otto.toml"], text=True)
    return tomllib.loads(text)["paths"]


def shadow_allowed(paths, policy, roots):
    """Only data edits may use the candidate shadow reporter. Run from the base."""
    prefixes = ("docs/",) + tuple(root + "/" for root in roots)
    return bool(paths and policy) and all(
        path.endswith(".md") and path.startswith(prefixes)
        and not any(fnmatch.fnmatchcase(path, rule) for rule in policy)
        for path in paths)


def _changed(base, head):
    out = subprocess.check_output(["git", "diff", "--name-only", "--no-renames", "-z", base, head], text=True)
    return [line for line in out.split("\0") if line]


def _ready(plan):
    from types import SimpleNamespace
    sys.path.insert(0, str(Path.cwd() / "scripts"))
    from otto.config import load_workspace
    from otto_dev import _dev_task_ready_lines

    try:
        workspace = load_workspace(Path.cwd(), validate_registrations=False)
        lines = _dev_task_ready_lines(workspace, SimpleNamespace(
            plan=plan, held=False, lane=None, free=None, posts=[]))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        lines = [f"ERROR {exc}"]
    print("\n".join(lines))


def _ready_at(root, plan):
    result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "ready", plan],
                            cwd=root, capture_output=True, text=True)
    lines = result.stdout.splitlines()
    if result.returncode:
        lines.append(f"ERROR task ready exited {result.returncode}: {result.stderr.strip()[-300:]}")
    return lines


def main(argv):
    if len(argv) == 3 and argv[0] == "classify":
        paths = _changed(argv[1], argv[2])
        policy = json.loads(subprocess.check_output(
            ["git", "show", f"{argv[1]}:scripts/ci_selection_groups.json"]))["policy_inputs"]
        roots = _roots(argv[1])
        data_roots = (roots["projects"], roots["releases"], roots["vision"], roots["gaps"],
                      roots["agent"], roots["templates"], roots["pack_templates"])
        allowed = shadow_allowed(paths, policy, data_roots)
        print(f"shadow_allowed={'true' if allowed else 'false'}")
        plans = records_plans(paths, roots["projects"]) if allowed else None
        print(f"records_only={'true' if plans else 'false'}")
        print(f"plans={' '.join(plans or [])}")
        return 0
    if len(argv) == 2 and argv[0] == "ready":
        _ready(argv[1])
        return 0
    if len(argv) >= 4 and argv[0] == "compare":
        failed = False
        for plan in argv[3:]:
            errors, checks = added_faults(_ready_at(argv[1], plan), _ready_at(argv[2], plan))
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
