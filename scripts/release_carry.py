"""Release carry-over: one record where the work lives, a generated "Moved in and out" section on each open release page.

Two record shapes share one grammar (`who` is owner, Lead or a role; the date reads `30 Nov 2026`):

    row moves    Progress cell in plans/<plan>/tasks.md starts
                 `Release <M> (<who>, <date>[; continue <ref>]) — <state>`
                 <ref> is a branch and SHA, a PR, or `fresh` (nothing to resume; shown "fresh start")
    plan moves   the plan line on the receiving release page reads
                 `- [Plan N](../plans/<folder>/plan.md) — (from Release <M>, <who>, <date>[; continue <ref>]) <summary>`
    rows picked up  when release M opens after release N is published, the plan line reads
                 `- [Plan N](../plans/<folder>/plan.md) — (rows from Release <N>: <ids>) <summary>`
                 It is not a home: it may sit in M while N is still open, if the plan has no other claim.

A plan belongs to the open release page that links it. A row belongs to its plan's release unless its
Progress cell carries a row marker. Regenerate with `python3 scripts/astrid_dev.py sync`; enforce with the
`release-carry` check. See agent/shared/workstreams/release.md.
"""
from pathlib import Path
import posixpath
import re

from records import PROJECTS, RELEASES
from workspace import get_workspace

from otto.markdown import section_by_heading as section, split_table_row

START = "<!-- release-carry:start -->"
END = "<!-- release-carry:end -->"
HEADING = "## Moved in and out"
FIRST_OPEN_RELEASE = 16  # Release 15 is closed to carry records: its page is never regenerated or checked here

TASK_ID = re.compile(r"^\|\s*([A-Za-z0-9][A-Za-z0-9.]*(?:-[A-Za-z0-9.]+)*)\b")
MONTH = ("Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
         "Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?")
DATE = rf"\d{{1,2}} (?:{MONTH}) \d{{4}}"
PREFIX = r"(?:\[[ x~]\]\s*)?"
# Loose test: does the cell claim to be a move at all?
MOVED = re.compile(rf"^{PREFIX}Release (\d+)\b")
MARKER = re.compile(rf"^{PREFIX}Release (\d+) \(([^,;()]+), ({DATE})(?:; continue ([^()]+?))?\) — (.*)$")
_PROJECT_LINK_ROOT = posixpath.relpath(PROJECTS, RELEASES)
PLAN_LINE = re.compile(rf"^- \[Plan (\d+)\]\({re.escape(_PROJECT_LINK_ROOT)}/([0-9]{{2,}}-[a-z0-9-]+)/plan\.md\) [—-] (.*)$")
FROM_LOOSE = re.compile(r"^\(from Release (\d+)")
FROM_LINE = re.compile(rf"^\(from Release (\d+), ([^,;()]+), ({DATE})(?:; continue ([^()]+?))?\) (\S.*)$")
ROWS_LOOSE = re.compile(r"^\(rows from Release\b")
ROWS_LINE = re.compile(r"^\(rows from Release (\d+): ([^()]+?)\) (\S.*)$")

FRESH = "fresh"  # `; continue fresh`: checked, nothing to resume; rendered "fresh start". A missing continue is "—", not yet checked.

def _cont(ref: str) -> str:
    ref = (ref or "").strip()
    return "fresh start" if ref == FRESH else ref


FIX = ('write "Release <M> (<who>, <D Mon YYYY>[; continue <ref>]) — <state>", '
       'or "proposed: Release <M> if <condition>" for a conditional move')


def plan_rows(path: Path) -> dict[str, tuple[str, str]]:
    """Task id -> (Depends cell, Progress cell) for every table in a tasks.md with a Progress column.

    Only the Progress column counts as a marker, never a separate Release column."""
    rows: dict[str, tuple[str, str]] = {}
    dep = prog = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            dep = prog = None
            continue
        cells = split_table_row(line)
        if "Progress" in cells:
            prog = cells.index("Progress")
            dep = next((i for i, c in enumerate(cells) if c.startswith("Depends")), None)
            continue
        if prog is None or set(line) <= set("|- :") or len(cells) <= prog:
            continue
        hit = TASK_ID.match(line)
        if hit:
            rows.setdefault(hit.group(1), (cells[dep] if dep is not None and dep < len(cells) else "", cells[prog]))
    return rows


def plan_folders(text: str) -> list[str]:
    """Plan folders a release page links, from its Included plans section (the whole text if it has none)."""
    body = section(text, "Included plans") or text
    settings = get_workspace()
    relative = posixpath.relpath(settings.relative_path("projects").as_posix(),
                                settings.relative_path("releases").as_posix())
    component = settings.id_pattern("project", component=True)
    pattern = re.compile(rf"\({re.escape(relative)}/(?P<folder>[^/)\s]+)/plan\.md\)")
    return sorted({match["folder"] for match in pattern.finditer(body)
                   if re.fullmatch(component, match["folder"])})


def release_state(text: str) -> str | None:
    hit = re.search(r"(?m)^\*\*State:\*\*\s*(\S+)\s*$", text.split("\n## ", 1)[0])
    return hit.group(1) if hit else None


def pages(root: Path) -> dict[int, str]:
    return {int(p.stem): p.read_text(encoding="utf-8")
            for p in sorted((root / RELEASES).glob("[0-9]*.md")) if p.stem.isdigit()}


def open_pages(root: Path) -> dict[int, str]:
    """Unpublished release pages: State is not Final or Released, and the page is a live one.

    Releases before FIRST_OPEN_RELEASE are closed or historical and stay Draft, so they are never
    regenerated or checked here."""
    return {n: t for n, t in pages(root).items()
            if release_state(t) not in ("Final", "Released") and n >= FIRST_OPEN_RELEASE}


def plan_lines(text: str) -> list[tuple[str, str, str]]:
    """(number, folder, summary) for each plan line of the Included plans section."""
    body = section(text, "Included plans") or text
    return [m.groups() for line in body.splitlines() if (m := PLAN_LINE.match(line))]


def homes(root: Path) -> dict[str, list[int]]:
    """Plan folder -> the open release pages that link it."""
    out: dict[str, list[int]] = {}
    for n, text in open_pages(root).items():
        picked = {f for _, f, summary in plan_lines(text) if ROWS_LOOSE.match(summary)}
        for folder in plan_folders(text):
            if folder not in picked:
                out.setdefault(folder, []).append(n)
    return out


def _entry(plan, rows, to, frm, who, date, cont, state):
    """One move. rows is a list of row ids, or None for a whole plan; cont/state map row id -> text."""
    return {"plan": plan, "rows": rows, "to": to, "from": frm, "who": who, "date": date, "cont": cont, "state": state}


def moves(root: Path) -> tuple[list[dict], list[str]]:
    """Every valid move in the repository, grouped one entry per (plan, destination), and the problems found.

    A problem is `(kind, file, subject, message)` rendered as a line; see errors()."""
    home = homes(root)
    found: dict[tuple, dict] = {}
    problems: list[str] = []
    candidates = set(home) | {p.parent.name for p in (root / PROJECTS).glob("*/tasks.md")}
    open_numbers = set(open_pages(root))
    for folder in sorted(candidates):
        tasks = root / PROJECTS / folder / "tasks.md"
        if not tasks.exists():
            continue
        own = home.get(folder, [])
        for row, (_, cell) in plan_rows(tasks).items():
            lead = MOVED.match(cell)
            if not lead:
                continue
            target = int(lead.group(1))
            if not own or target not in open_numbers:
                continue  # a plan in no open release page is closed history; a cell naming a closed release is no move
            where = f"{PROJECTS}/{folder}/tasks.md: row {row}"
            if target in own:
                problems.append(f"{where}: Progress starts \"Release {target}\", the plan's own release; drop the prefix")
                continue
            hit = MARKER.match(cell)
            if not hit:
                problems.append(f"{where}: Progress \"{_short(cell, 45)}\" is not a complete move record; {FIX}")
                continue
            _, who, date, cont, state = hit.groups()
            key = (folder, target, who.strip(), date)
            entry = found.setdefault(key, _entry(folder, [], target, own, who.strip(), date, {}, {}))
            entry["rows"].append(row)
            entry["cont"][row] = (cont or "").strip()  # rendered through _cont
            entry["state"][row] = state.strip()
    for n, text in open_pages(root).items():
        for number, folder, summary in plan_lines(text):
            if ROWS_LOOSE.match(summary):
                problems.extend(_picked_up(root, home, n, number, folder, summary))
                continue
            if not FROM_LOOSE.match(summary):
                continue
            where = f"{RELEASES}/{n}.md: Plan {number}"
            hit = FROM_LINE.match(summary)
            if not hit:
                problems.append(f"{where}: the \"(from Release ...)\" note has no who and date; "
                                f"write \"(from Release <M>, <who>, <D Mon YYYY>[; continue <ref>]) <summary>\"")
                continue
            source, who, date, cont, rest = hit.groups()
            if int(source) == n:
                problems.append(f"{where}: \"(from Release {n}\" names the page's own release; remove the note")
                continue
            entry = _entry(folder, None, n, [int(source)], who.strip(), date, {"": (cont or "").strip()}, {"": rest})
            entry["whole"] = True
            found[(folder, n, "plan", date)] = entry
    for folder, owners in sorted(home.items()):
        if len(owners) > 1:
            problems.append(f"{', '.join(f'{RELEASES}/{n}.md' for n in owners)}: Plan {folder.split('-')[0]} is linked "
                            f"from {len(owners)} unpublished releases; keep it in the receiving one with a "
                            f"\"(from Release <M>, <who>, <date>)\" plan line")
    return list(found.values()), problems


def _picked_up(root: Path, home: dict[str, list[int]], n: int, number: str, folder: str, summary: str) -> list[str]:
    """Problems with one "(rows from Release <N>: <ids>)" plan line of release page n."""
    where = f"{RELEASES}/{n}.md: Plan {number}"
    hit = ROWS_LINE.match(summary)
    if not hit:
        return [f"{where}: the \"(rows from Release ...)\" note is incomplete; "
                f"write \"(rows from Release <N>: <ids>) <summary>\""]
    source, ids = int(hit.group(1)), re.split(r"[,\s]+", hit.group(2).strip())
    if source == n:
        return [f"{where}: \"(rows from Release {n}\" names the page's own release; remove the note"]
    problems = []
    others = [m for m in home.get(folder, []) if m != source]
    if others:
        problems.append(f"{where}: lists rows from Release {source} but is also linked from "
                        f"{', '.join(f'{RELEASES}/{m}.md' for m in others)}; a picked-up plan may carry no other claim")
    tasks = root / PROJECTS / folder / "tasks.md"
    known = plan_rows(tasks) if tasks.exists() else {}
    missing = [i for i in ids if i not in known]
    if missing:
        problems.append(f"{where}: rows {', '.join(missing)} are not in {PROJECTS}/{folder}/tasks.md")
    return problems


def errors(root: Path) -> list[str]:
    """The records to fix, one line each, sorted by file."""
    return sorted(moves(root)[1])


def _short(text: str, limit: int = 140) -> str:
    text = " ".join(text.replace("|", "/").split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " …"


def _line(entry: dict, side: str) -> str:
    """One table line: a plan's moved rows (or whole plan) for one destination."""
    folder = entry["plan"]
    number = folder.split("-")[0]
    link = f"[Plan {number}]({_PROJECT_LINK_ROOT}/{folder}/plan.md)"
    other = f"Release {entry['to']}" if side == "deferred" else ", ".join(f"Release {n}" for n in entry["from"]) or "unlisted"
    if entry["rows"] is None:
        rows, cont, state = "whole plan", _cont(entry["cont"].get("")) or "—", _short(entry["state"][""])
    else:
        rows = ", ".join(f"`{r}`" for r in entry["rows"])
        refs = [f"`{r}`: {_cont(entry['cont'][r])}" for r in entry["rows"] if entry["cont"][r]]
        cont = "; ".join(refs) or "—"
        if len({entry["state"][r] for r in entry["rows"]}) == 1:
            state = _short(entry["state"][entry["rows"][0]])
        else:
            state = "; ".join(f"`{r}`: {_short(entry['state'][r], 60)}" for r in entry["rows"])
    return f"| {link} | {rows} | {other} | {entry['who']}, {entry['date']} | {cont} | {state} |"


def report(root: Path, number: int) -> str:
    """The Moved in and out section body for release `number`: two tables, either may read None."""
    entries, _ = moves(root)
    home = homes(root)
    # Deferred: rows of a plan this page links, or whole plans a later page took from it.
    out_ = [e for e in entries if e["to"] != number
            and number in (e["from"] if e.get("whole") else home.get(e["plan"], []))]
    in_ = [e for e in entries if e["to"] == number]
    head = "| Plan | Rows | {} | Who, date | Continue from | State |\n| --- | --- | --- | --- | --- | --- |"
    parts = []
    for title, side, items in (("Moved out", "deferred", out_), ("Moved in", "carried", in_)):
        label = "To" if side == "deferred" else "From"
        lines = [_line(e, side) for e in sorted(items, key=lambda e: (e["plan"], e["to"]))]
        parts.append(f"**{title}:**\n\n" + (head.format(label) + "\n" + "\n".join(lines) if lines else "None."))
    return "\n\n".join(parts) + "\n"


def refreshed(text: str, body: str) -> str:
    """The page with its Moved in and out section holding `body`, inserted before Branches when new."""
    block = START + "\n" + body + END
    if text.count(START) == 1 and text.count(END) == 1 and text.index(START) < text.index(END):
        before, rest = text.split(START, 1)
        return before + block + rest.split(END, 1)[1]
    if START in text or END in text or re.search(rf"(?m)^{HEADING}\s*$", text):
        raise ValueError("releases page needs exactly one release-carry start and end marker under ## Moved in and out")
    anchor = re.search(r"^## Branches\s*$|^## Publication\s*$", text, re.M)
    if anchor is None:
        raise ValueError("missing Branches/Publication section")
    return text[:anchor.start()] + HEADING + "\n\n" + block + "\n\n" + text[anchor.start():]


def page(root: Path, number: int) -> str:
    """The whole release page with a current Moved in and out section; the render of the declared view."""
    text = (root / RELEASES / f"{number}.md").read_text(encoding="utf-8")
    return refreshed(text, report(root, number))
