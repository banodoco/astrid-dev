"""Read-only release status, with an explicit draft brief snapshot refresh."""
from pathlib import Path
import posixpath
import re

from otto.lifecycle import names
from workspace import get_workspace
from records import is_lane_brief, lane_brief, project_fields, release_brief
from otto.markdown import section_by_heading as section, split_table_row
from otto.templates import _tables, read_task_rows

START = "<!-- release-status:start -->"
END = "<!-- release-status:end -->"
HEADING = "## Plan status snapshot"
# Releases before 15 are historical backfill, not live status snapshots.
SNAPSHOT_FIRST_RELEASE = 15


def progress(text):
    """Count only rows in task tables with a final Progress column.

    A tick is a recorded tick, not proof. Preserve unfamiliar dispositions.
    Task IDs need not be unique across sections, so counts are rows, not tasks.
    """
    counts = {"ticked": 0, "open": 0, "other": 0}
    pending = []
    found = False
    rows = {row.line: row for row in read_task_rows(text)}
    # The shared reader also recognizes Unit and other Progress tables.
    # Its pinned table metadata preserves this report's narrower selection
    # and distinguishes an empty readable table from no task table.
    for header, _, cells_by_line in _tables(text):
        # Owned continuations (Plan 116) are task rows too. Keep this
        # report separate from the dispatcher's exact admission schema.
        owned = tuple(header) == ("Task / owner", "Depends on", "Outcome and focused proof", "Progress")
        if not owned and (header[0] != "Task / outcome" or header[-1] != "Progress"):
            continue
        found = True
        for line, cells in cells_by_line:
            row = rows.get(line)
            if row is None:
                continue
            # Non-ID descriptive rows still count. Keep their old display
            # label, but never treat it as an Otto task identity.
            label = cells[0].strip("*").split() if row.task_id is None else []
            task = row.task_id or (label[0].strip("*\x60") if label else "unnamed row")
            # Legacy task tables can contain literal/escaped pipes in prose
            # or commands. Keep the final-cell counting rule for those rows.
            state = row.progress if row.well_formed else cells[-1]
            if re.match(r"^\[[xX]\](?:\s|$)", state):
                counts["ticked"] += 1
            elif re.match(r"^\[ \](?:\s|$)", state):
                counts["open"] += 1
                pending.append(task)
            else:
                counts["other"] += 1
                pending.append(task)
    return counts if found else None, pending


def landing(text, number):
    rows = []
    for line in section(text, "Branches").splitlines():
        if line.strip().startswith("|"):
            cells = split_table_row(line)
            if len(cells) == 5 and cells[2] == f"plan {number}":
                rows.append((cells[3], cells[4]))
    if not rows:
        return "not recorded"
    if any(state not in ("open", "merged") for _, state in rows):
        return "unknown"
    if all(state == "merged" and cut != "not yet cut" for cut, state in rows):
        return "merged"
    if all(cut == "not yet cut" and state == "open" for cut, state in rows):
        return "not cut"
    if any(state == "merged" for _, state in rows):
        return "partial"
    return "open"


def lanes_for_release(root, number):
    """Map each plan folder in release `number` to its lane, from the lane briefs (contract §1).

    A plan belongs to the lane whose brief lists it with Release `number`. Returns {folder: lane}.
    """
    settings = get_workspace()
    project_root = settings.relative_path("projects")
    lanes = {}
    for path in sorted((root / settings.relative_path("releases")).glob("*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        if not is_lane_brief(text):
            continue
        brief = lane_brief(text, path.relative_to(root).as_posix())
        for plan in brief["plans"]:
            if plan["release"] != number or not plan["path"]:
                continue
            target = Path(plan["path"])
            if not target.is_relative_to(project_root):
                continue
            parts = target.relative_to(project_root).parts
            if len(parts) == 2 and parts[1] == "plan.md" and brief["lane"]:
                lanes.setdefault(parts[0], set()).add(brief["lane"])
    return {folder: ", ".join(sorted(names)) for folder, names in lanes.items()}


def cell(value):
    # Keep repository text as table data, not Markdown/HTML control syntax.
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\n", " ")


def report(root, number, text):
    brief = release_brief(text, root=root)
    if brief["number"] != str(number) or brief["state"] not in ("Draft", "Final"):
        raise ValueError("release number or state does not match brief")
    lanes = lanes_for_release(root, int(number))
    settings = get_workspace()
    project_root = settings.relative_path("projects")
    project_link_root = posixpath.relpath(project_root.as_posix(), settings.relative_path("releases").as_posix())
    lines = [
        "Generated from the current included plan headers, task Progress tables, recorded branch rows and lane briefs.",
        "Counts are task-table rows (ticked / open / other), not percentage complete. Landing is recorded, not live-verified. No state implies qualification or publication.",
        "",
        "| Plan | Lane | Status | Accountable owner (recorded) | Task rows | Recorded landing |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    findings = []
    seen = set()
    for plan in brief["plans"]:
        n, folder = plan["number"], plan["folder"]
        if n in seen or folder.split("-", 1)[0] != n:
            raise ValueError(f"ambiguous release membership for Plan {n}")
        seen.add(n)
        path = root / project_root / folder
        fields = project_fields((path / "plan.md").read_text(encoding="utf-8"))
        status, owner = fields["Status"], fields["Owner"]
        if status not in names():
            raise ValueError(f"Plan {n}: invalid status {status!r}")
        tasks = path / "tasks.md"
        counts, pending = progress(tasks.read_text(encoding="utf-8")) if tasks.is_file() else (None, [])
        branch = landing(text, n)
        row = "not recorded" if counts is None else f"{counts['ticked']} / {counts['open']} / {counts['other']}"
        # Owner values may contain plan-relative links. The plan is linked; keep
        # owner as readable text without misdirected relative links.
        owner_text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", owner)
        lane = lanes.get(folder, "—")
        lines.append(f"| [Plan {n}]({project_link_root}/{folder}/plan.md) | {cell(lane)} | {status} | {cell(owner_text)} | {row} | {branch} |")
        if lane == "—":
            findings.append(f"- Plan {n} has no lane: the Lead proposes lanes with the owner ({settings.relative_path('agent').as_posix()}/roles/leader.md#divide-the-release-into-lanes).")
        flags = []
        if owner.lower().startswith("unassigned") and (status == "active" or branch in ("open", "partial", "merged")):
            flags.append("check accountable owner")
        if status == "queued" and branch in ("partial", "merged"):
            flags.append("reconcile queued status against recorded landing")
        if branch in ("unknown", "not recorded"):
            flags.append("reconcile branch records")
        if counts is None:
            flags.append("no readable task Progress table")
        elif pending:
            ids = ", ".join(cell(v) for v in pending[:8])
            tail = f" (+{len(pending)-8} rows)" if len(pending) > 8 else ""
            flags.append(f"review open/other rows: {ids}{tail}")
        if branch == "merged" and status not in ("done", "cancelled"):
            flags.append("review whole-plan versus release-slice closure and evidence")
        if status == "done" and branch in ("open", "partial", "not cut"):
            flags.append("reconcile done status against release landing")
        if flags:
            findings.append(f"- Plan {n}: " + "; ".join(flags) + ".")
    lines.extend(["", "### Reconciliation prompts", "", *(findings or ["- No mechanical discrepancies found; qualification and scope decisions remain human judgments."])])
    return "\n".join(lines) + "\n"


def snapshot(text):
    if START not in text and END not in text:
        return None
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("invalid plan status snapshot markers")
    if len(re.findall(r"^## Plan status snapshot\s*$", text, re.M)) != 1:
        raise ValueError("snapshot needs one Plan status snapshot section")
    region = section(text, "Plan status snapshot")
    if not region.startswith(START + "\n") or not region.endswith("\n" + END):
        raise ValueError("snapshot markers must enclose the Plan status snapshot section")
    body = region.split(START, 1)[1].split(END, 1)[0]
    return body.strip("\n") + "\n"


def refreshed(text, body):
    old = snapshot(text)
    block = START + "\n" + body + END
    if old is not None:
        before, rest = text.split(START, 1)
        _, after = rest.split(END, 1)
        return before + block + after
    if HEADING in text:
        raise ValueError("existing plan status heading has no snapshot markers")
    anchor = re.search(r"^## Branches\s*$|^## Publication\s*$", text, re.M)
    if anchor is None:
        raise ValueError("missing Branches/Publication section")
    return text[:anchor.start()] + HEADING + "\n\n" + block + "\n\n" + text[anchor.start():]


def validate_change(root: Path, number: int, before: str | None, after: str):
    """Check changed snapshots and the Draft-to-Final gate, not unrelated drift.

    Historical Final snapshots may never be rewritten from later plan records.
    Legacy releases before the feature are not retroactively given a snapshot.
    """
    try:
        previous = snapshot(before or "")
        current = snapshot(after)
        old_state = release_brief(before, strict=False, root=root)["state"] if before else None
        new_state = release_brief(after, strict=False, root=root)["state"]
        if old_state == "Final":
            if previous != current:
                return ["Final plan status snapshot is historical; restore it"]
            return []
        finalizing = new_state == "Final"
        if current is None:
            if previous is not None or (finalizing and number >= SNAPSHOT_FIRST_RELEASE):
                return ["plan status snapshot required; refresh and check it while Draft"]
            return []
        if current == previous and not finalizing:
            return []
        if current != report(root, number, after):
            return ["plan status snapshot is stale or edited; regenerate with release status --refresh while Draft"]
    except (ValueError, OSError) as exc:
        return [str(exc)]
    return []


def run(root: Path, number: int, *, refresh=False, check=False):
    settings = get_workspace()
    if not re.fullmatch(settings.id_pattern("release"), str(number)):
        raise ValueError("invalid release number")
    path = root / settings.relative_path("releases") / f"{number}.md"
    text = path.read_text(encoding="utf-8")
    brief = release_brief(text, root=root)
    if brief["number"] != str(number):
        raise ValueError("release number does not match brief")
    if brief["state"] == "Final":
        if refresh or check:
            raise ValueError("Final release is historical; do not refresh or compare with live plan state")
        print(snapshot(text) or "No recorded plan status snapshot for this historical release.")
        return 0
    body = report(root, number, text)
    if check:
        if snapshot(text) != body:
            print(f"Release {number}: snapshot missing or stale; run release status {number} --refresh")
            return 1
        print(f"Release {number}: recorded snapshot is current (not a qualification verdict)")
    elif refresh:
        if path.is_symlink() or path.parent.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("unsafe release snapshot target")
        updated = refreshed(text, body)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
        print(f"Release {number}: refreshed plan status snapshot")
    else:
        print(f"# Release {number} — {brief['title']}\n\n" + body, end="")
    return 0
