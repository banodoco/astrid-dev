"""Offline inspection for a release Lead. No admission, board, git or remote calls.

Run python3 scripts/release_owed.py 17 [--lane core]. These are prompts to
verify release records, never permission to merge or evidence of live ancestry.
"""
import argparse
from pathlib import Path
import re

from otto.templates import read_task_rows
from records import project_fields, release_brief
from release_branches import release_rows
from release_status import lanes_for_release
from workspace import get_workspace


def signals(number, status, branches, rows):
    """Report unmerged records and explicit landing work, including waiting consumers."""
    if status == "cancelled":
        return
    if status == "done":
        checks = [r["repo"] + (" (recorded uncut)" if r["cut"] == "not yet cut" else "")
                  for r in branches if r["state"] != "merged"]
        if checks and all(r["cut"] == "not yet cut" for r in branches):
            yield "UNCUT only — check for independent delivery or placeholders"
        elif checks:
            yield "RECONCILE done plan vs open records: " + ", ".join(checks)
        elif not branches:
            yield "CHECK done plan has no recorded branches"
    if rows is None:
        yield "CHECK missing tasks.md"
        return
    ticked = {r.task_id for r in rows if r.task_id and re.match(r"^\[[xX]\]", r.progress)}
    for row in rows:
        if not row.task_id or not re.match(r"^\[ \]", row.progress):
            continue
        label = f"{row.task_id} (tasks.md:{row.line})"
        if re.match(r"^Land\b", row.outcome, re.I) and f"release/{number}/main" in row.outcome:
            deps = re.findall(r"[\w.-]+", row.depends_on)
            done = [d for d in deps if d in ticked]
            yield f"INTEGRATION {label}" + ("; ticked inputs: " + ", ".join(done) if done else "")
        elif (re.search(r"^\[ \] (?:waiting|blocked).*?\blanding\b", row.progress, re.I)
              and not re.search(rf"release/(?!{number}/)\d+/main", row.outcome + " " + row.progress)):
            yield f"WAIT {label} — {row.progress[4:].split(';')[0][:115]}"


def report(root, number, lane=None):
    settings = get_workspace()
    text = (root / settings.relative_path("releases") / f"{number}.md").read_text(encoding="utf-8")
    page = release_brief(text, root=root)
    if page["number"] != str(number):
        raise ValueError("release number does not match master")
    branches = release_rows(text, number)
    lanes = lanes_for_release(root, number)
    if lane and not any(lane in v.split(", ") for v in lanes.values()):
        raise ValueError(f"unknown lane for this release: {lane}")
    for plan in page["plans"]:
        n, folder = plan["number"], plan["folder"]
        name = lanes.get(folder, "independent")
        if lane and lane not in name.split(", "):
            continue
        path = root / settings.relative_path("projects") / folder
        status = project_fields((path / "plan.md").read_text(encoding="utf-8"))["Status"]
        plans = [b for b in branches if b["role"] == f"plan {n}"]
        tasks = path / "tasks.md"
        rows = read_task_rows(tasks.read_text(encoding="utf-8")) if tasks.is_file() else None
        for message in signals(number, status, plans, rows):
            yield f"{name} / {n} / {message}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=int)
    parser.add_argument("--lane")
    args = parser.parse_args()
    try:
        lines = list(report(Path(__file__).resolve().parents[1], args.release, args.lane))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print("Local records only. Verify each against current heads. A tick does not establish integration.")
    print("\n".join(lines) or "No matching record signals. Check open PRs and boards separately.")
