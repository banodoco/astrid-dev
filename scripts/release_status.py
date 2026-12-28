"""Read-only release status, with an explicit draft brief snapshot refresh."""
from datetime import datetime, timezone
import json
from pathlib import Path
import posixpath
import re
from types import SimpleNamespace

from otto.packs.delivery.lifecycle import names
from workspace import get_workspace
from records import is_lane_brief, lane_brief, lane_direct_mode, lane_dispatcher, project_fields, release_brief
from otto.markdown import section_by_heading as section, split_table_row
from otto.templates import _tables, read_task_rows

START = "<!-- release-status:start -->"
END = "<!-- release-status:end -->"
HEADING = "## Plan status snapshot"
# Releases before 15 are historical backfill, not live status snapshots.
SNAPSHOT_FIRST_RELEASE = 15
VERDICTS = ("READY", "HELD", "WAITING", "CHECK", "REVIEW")
UNCLAIMED, DECISION_GATE = "UNCLAIMED", "DECISION-GATE"
CHOKEPOINTS_SHOWN = 15
INACTIVE = "PLAN NOT ACTIVE ({status}): no card can be listed{next}"
_DEV_COUNTS = re.compile(r"^\d+ ready, \d+ held, \d+ waiting, \d+ to check$")
_LANE_STATE = re.compile(r"(?m)^\*\*State:\*\*[^\n]*$")

# Otto's plan reader, as this module's single seam to it: a test replaces these reads.
import otto_dev as dev


def _workspace(root):
    from otto.config import load_workspace

    return load_workspace(root, validate_registrations=False)


def _context(workspace, folder):
    return dev._dev_context(workspace, SimpleNamespace(plan=folder))


def _board_posts(ctx):
    """The plan board's posts. Unlike `otto_dev._dev_plan_posts`, a board that cannot be read
    raises, so the plan is reported UNKNOWN instead of being read as an empty board."""
    return dev._dev_board_posts(dev._dev_comments(ctx, dev._dev_board(ctx)))


def _board_closed(workspace, folder):
    """The cards this plan's board shows closed by `task close` or `task accept`.

    Those commands record the close on the plan board (a MERGED post carrying the tool's marker),
    which is where every reader takes it from: the row's tick reaches `tasks.md` with whatever
    records PR touches it next, and no session is asked to open one for it. A plan whose records
    name no board link closes nothing here and sends no request; a board that cannot be read reads
    as nothing closed, exactly as the page count reads today."""
    try:
        ctx = _context(workspace, folder)
        if dev._dev_board_reference(ctx) is None:
            return frozenset()
        return frozenset(dev._dev_board_closures(_board_posts(ctx), ctx.number))
    except (ValueError, OSError, RuntimeError):
        return frozenset()


def _verdicts(workspace, args):
    return dev._dev_task_ready_run(workspace, args)


def _dependencies(ctx, row, ignored=None, *, cross_plan=None):
    return dev._dev_dependencies(ctx, row, ignored, cross_plan=cross_plan)


def progress(text, closed=frozenset()):
    """Count only rows in task tables with a final Progress column.

    A tick is a recorded tick, not proof. Preserve unfamiliar dispositions.
    Task IDs need not be unique across sections, so counts are rows, not tasks.
    `closed` names the cards the plan's board shows closed (`_board_closed`): they count as done
    whether or not their tick has reached this text yet.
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
            if task in closed:
                counts["ticked"] += 1
            elif re.match(r"^\[[xX]\](?:\s|$)", state):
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


def lane_records(root, number):
    """Each lane brief that lists a plan with Release `number`, keyed by its lane name: the
    root-relative brief path, mode (`direct`, `dispatcher` or `none`), its State line verbatim and
    the plan folders it lists for this release."""
    settings = get_workspace()
    project_root = settings.relative_path("projects")
    lanes = {}
    for path in sorted((root / settings.relative_path("releases")).glob("*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        if not is_lane_brief(text):
            continue
        brief = lane_brief(text, path.relative_to(root).as_posix())
        if not brief["lane"]:
            continue
        state = _LANE_STATE.search(text.split("\n## ", 1)[0])
        record = lanes.setdefault(brief["lane"], {
            "lane": brief["lane"], "brief": path.relative_to(root).as_posix(),
            "mode": "direct" if lane_direct_mode(text) else ("dispatcher" if lane_dispatcher(text) else "none"),
            "state": state[0].strip() if state else None, "plans": {}})
        for plan in brief["plans"]:
            if plan["release"] != number or not plan["path"]:
                continue
            target = Path(plan["path"])
            if not target.is_relative_to(project_root):
                continue
            parts = target.relative_to(project_root).parts
            if len(parts) == 2 and parts[1] == "plan.md":
                record["plans"][parts[0]] = True
    return lanes


def cell(value):
    # Keep repository text as table data, not Markdown/HTML control syntax.
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\n", " ")


# A release-bound hold: a card held until a release's freeze or release. Two recorded forms, the
# machine token `until=release:<N>:freeze|released` and the prose `Release <N>'s freeze`.
HOLD_TOKEN = re.compile(r"until=release:(\d+):(freeze|released)\b")
HOLD_FREEZE = re.compile(r"Release (\d+)'s freeze\b")


def _release_event(root, number):
    """(`State`, cut) for `releases/<number>.md`: its **State:** value, and whether its **Cut:** is
    recorded (a value other than "not set yet"). A release with no page is `(None, False)`."""
    path = root / get_workspace().relative_path("releases") / f"{number}.md"
    if not path.is_file():
        return None, False
    header = path.read_text(encoding="utf-8").split("\n## ", 1)[0]

    def field(label):
        match = re.search(rf"(?m)^\*\*{label}:\*\*\s*(.+?)\s*$", header)
        return match.group(1) if match else None

    cut = field("Cut")
    return field("State"), bool(cut) and cut.casefold() != "not set yet"


def expired_release_holds(root, plan_paths):
    """The holds a plan still records until a release event that has already happened.

    A `until=release:<N>:released` token or a `Release <N>'s freeze` phrase is expired once
    `releases/<N>.md` is **State:** Released; an `until=release:<N>:freeze` token also expires once
    that release is cut (**Cut:** recorded). Returns `(plan, release, hold)` tuples, one per expired
    hold, sorted. A hold naming a live release, or no release at all, is never returned."""
    holds = set()
    for path in plan_paths:
        path = Path(path)
        tasks = path / "tasks.md" if path.is_dir() else path
        if not tasks.is_file():
            continue
        text = tasks.read_text(encoding="utf-8")
        candidates = {(int(n), kind, f"until=release:{n}:{kind}") for n, kind in HOLD_TOKEN.findall(text)}
        candidates |= {(int(n), "freeze", f"Release {n}'s freeze") for n in HOLD_FREEZE.findall(text)}
        for number, kind, phrase in candidates:
            state, cut = _release_event(root, number)
            if state == "Released" or (kind == "freeze" and cut):
                holds.add((tasks.parent.name, number, phrase))
    return sorted(holds, key=lambda item: (item[0], item[1], item[2]))


def expired_holds_section(root, plan_paths):
    """A read-only report of expired release-bound holds, or `""` when there are none.

    Kept out of `report`, whose snapshot `check` compares, so surfacing a stale hold never fails a
    historical plan nor changes a live snapshot."""
    holds = expired_release_holds(root, plan_paths)
    if not holds:
        return ""
    lines = ["", "### Expired release-bound holds", "",
             "A hold naming a release event that has already happened no longer holds its rows: release them, or record what still gates them.",
             ""]
    lines += [f"- {plan}: `{phrase}` — Release {number} has passed that event." for plan, number, phrase in holds]
    return "\n".join(lines) + "\n"


def report(root, number, text):
    lines, findings = plan_table(root, number, text)
    return "\n".join(lines + ["", "### Reconciliation prompts", "",
                              *(findings or ["- No mechanical discrepancies found; qualification and scope decisions remain human judgments."])]) + "\n"


def plan_table(root, number, text):
    """The per-plan table and reconciliation findings of release `number`."""
    brief = release_brief(text, root=root)
    if brief["number"] != str(number) or brief["state"] not in ("Draft", "Final", "Released"):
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
    return lines, findings


def _label(node):
    plan, card = node
    return f"Plan {plan} {card}" if card else f"Plan {plan}"


def _edges(ctx, entry, done):
    """Wait-for edges (dependent, dependency) between (plan, card) nodes, one per dependency
    Otto's parser finds for each not-done card of the plan. A closed card, here or in another
    plan, is recorded in `done`. A Depends cell the parser refuses keeps the edges read up to its
    refusal and is reported under the plan, never dropped; a cell naming an open cross-plan card
    is complete once that card's edge is collected."""
    edges = []
    for row in ctx.rows:
        node = (ctx.number, row.task_id)
        if dev._dev_closed(row, ctx):
            done.add(node)
            continue
        external, local = [], []
        try:
            local = list(_dependencies(ctx, row, cross_plan=external))
        except dev._DevWaiting:
            pass
        except (ValueError, OSError, RuntimeError) as exc:
            entry["unreadable"].append(f"{_label(node)}: {exc}")
        edges.extend((node, (ctx.number, other.task_id)) for other in local)
        for number, other in external:
            if other is None:  # a whole plan, which Otto has checked is done
                continue
            target = (int(number), other.task_id)
            edges.append((node, target))
            if other.progress.startswith("[x]"):
                done.add(target)
    return edges


def _tokens(clauses):
    return [piece.strip("[](){}.,;:\"'`") for clause in clauses for piece in clause.split()]


def _decision_gate(ctx, row, open_ids):
    """The unconfirmed prose a card waits on and nothing else, or None. Two cells can hold it:
    the Depends cell (Plan 17 R18-0's "Lane activation") and a hold recorded in the Progress cell
    ("[ ] waiting on R18-0 and Lead acceptance of ...", Plan 141 EX-1). Otto's parser reads each;
    its words that are not card ids are prose, confirmed only by a `checked by hand` mark. A text
    that still names an open card of this release (`open_ids`, by id) makes the card wait on that
    card, not on a decision."""
    hold = dev._DEV_RECORDED_HOLD.search(row.progress)
    gates = []
    for depends in (row.depends_on, hold[2] if hold else None):
        if not depends:
            continue
        prose, external, local = [], [], []
        try:
            local = list(_dependencies(ctx, SimpleNamespace(task_id=row.task_id, depends_on=depends),
                                       prose, cross_plan=external))
        except dev._DevWaiting:
            pass  # the open cross-plan card is in `external`
        except (ValueError, OSError, RuntimeError):
            pass  # the prose read before the refusal is all there is; the verdict shows the refusal
        open_cards = [other for other in local if not dev._dev_closed(other, ctx)]
        open_cards += [other for _, other in external
                       if other is not None and not other.progress.startswith("[x]")]
        if open_cards or dev._DEV_HAND_CHECKED.search(depends):
            continue
        for clause in prose:
            tokens = _tokens([clause])
            if dev._DEV_HAND_CHECKED.search(clause) or not set(tokens) - {"and", "or"}:
                continue
            if not any(open_ids.get(token) for token in tokens):
                gates.append(clause)
    return "; ".join(gates) or None


def _active_cards(workspace, ctx, entry, open_ids, closed=frozenset()):
    """Otto's verdict and reason for each card it lists, with the flags; UNKNOWN on any failure.

    `closed` are the cards this plan's board shows closed: they are not cards of the queue, so they
    are listed nowhere, not even as unlisted."""
    try:
        posts = _board_posts(ctx)
        lines = _verdicts(workspace, SimpleNamespace(plan=entry["folder"], posts=posts))
        entry["cards"], listed = _verdict_cards(ctx, lines, open_ids)
        entry["unlisted"] = [row.task_id for row in ctx.rows
                             if row.task_id not in listed and row.task_id not in closed
                             and not dev._dev_closed(row, ctx)
                             and not dev._DEV_REVIEW.fullmatch(row.task_id)
                             and not row.progress.startswith(("[~]", "declined: "))
                             and not re.match(r"(?:moved|deferred) to\b", row.progress, re.I)
                             and row.progress != "Open"]
    except Exception as exc:  # reported for this plan; never read as an empty board
        entry["error"] = f"UNKNOWN: {type(exc).__name__}: {exc}"


def _verdict_cards(ctx, lines, open_ids):
    """(`cards`, `listed ids`) from Otto's `KIND <card> <reason>` lines. The card is the known
    plan id each line leads with; a line of another shape is kept raw."""
    ids = sorted({row.task_id for row in ctx.rows}, key=lambda card: (-len(card), card))
    rows = {row.task_id: row for row in ctx.rows}
    cards, listed = [], set()
    for line in lines:
        if _DEV_COUNTS.fullmatch(line):
            continue
        kind, _, text = line.partition(" ")
        card = next((card for card in ids if text == card or text.startswith((card + " ", card + ":"))), None)
        if card is None or kind not in VERDICTS:
            cards.append({"card": None, "verdict": None, "reason": line, "flags": [], "prose": None})
            continue
        listed.add(card)
        flags = [UNCLAIMED] if kind == "READY" else []  # Otto answers HELD whenever any holder exists
        prose = _decision_gate(ctx, rows[card], open_ids) if kind in ("WAITING", "CHECK") else None
        if prose:
            flags.append(DECISION_GATE)
        cards.append({"card": card, "verdict": kind, "flags": flags, "prose": prose,
                      "reason": text[len(card):].strip().lstrip(":").strip()})
    return cards, listed


def chokepoints(edges, done):
    """(`ranking`, `cycles`) over the cards of `edges` that are not in `done`. `ranking` lists,
    most waited-on first, each card with the number of not-done cards that transitively depend
    on it (paths stop at done cards) and how many do so directly. `cycles` holds each group of
    not-done cards that wait on one another."""
    dependents = {}
    for dependent, dependency in edges:
        dependents.setdefault(dependency, set()).add(dependent)
    open_nodes = {node for edge in edges for node in edge} - done
    reach = {}
    for node in open_nodes:
        seen, stack = set(), [node]
        while stack:
            for other in dependents.get(stack.pop(), ()):
                if other not in done and other not in seen:
                    seen.add(other)
                    stack.append(other)
        reach[node] = seen
    ranking = [{"card": _label(node), "dependents": len(reach[node] - {node}),
                "direct": sum(other not in done for other in dependents.get(node, ()))}
               for node in sorted(open_nodes, key=lambda node: (-len(reach[node] - {node}), node))]
    ranking = [item for item in ranking if item["dependents"]]
    cyclic = {node for node in open_nodes if node in reach[node]}
    cycles = []
    while cyclic:
        start = min(cyclic)
        group = {node for node in cyclic if start in reach[node]} - {start}
        cyclic -= group | {start}
        path, current = [start], start
        while True:
            current = min((other for other in dependents.get(current, ()) if other in group and other not in path), default=None)
            if current is None:
                break
            path.append(current)
        cycles.append([ _label(node) for node in path] + [_label(start)])
    return ranking, cycles


def cards_data(workspace, root, number, text):
    """What `release status --cards` reports for Draft release `number`: its lanes, each included
    plan's Status and cards with Otto's verdicts, chokepoints, cycles and totals."""
    brief = release_brief(text, root=root)
    if brief["number"] != str(number) or brief["state"] not in ("Draft", "Final", "Released"):
        raise ValueError("release number or state does not match brief")
    lanes = lane_records(root, number)
    settings = get_workspace()
    project_root = settings.relative_path("projects")
    order, plans, contexts, pending_rows = [], [], {}, {}
    for plan in brief["plans"]:
        folder, n = plan["folder"], plan["number"]
        if folder.split("-", 1)[0] != n or any(item["folder"] == folder for item in plans):
            raise ValueError(f"ambiguous release membership for Plan {n}")
        members = sorted(name for name, lane in lanes.items() if folder in lane["plans"])
        if members and members[0] not in order:
            order.append(members[0])
        path = root / project_root / folder
        fields = project_fields((path / "plan.md").read_text(encoding="utf-8"))
        status = fields["Status"]
        if status not in names():
            raise ValueError(f"Plan {n}: invalid status {status!r}")
        tasks = path / "tasks.md"
        counts, pending = progress(tasks.read_text(encoding="utf-8")) if tasks.is_file() else (None, [])
        pending_rows[folder] = pending
        entry = {"number": int(n), "folder": folder, "lane": members[0] if members else "", "status": status,
                 "done": counts["ticked"] if counts else 0,
                 "not_done": counts["open"] + counts["other"] if counts else 0,
                 "error": None, "cards": [], "unlisted": [], "unreadable": []}
        plans.append(entry)
        try:
            contexts[folder] = _context(workspace, folder)
        except (ValueError, OSError, RuntimeError) as exc:
            entry["error"] = f"UNKNOWN: {type(exc).__name__}: {exc}"
    # A card the plan's board shows closed is done, whether or not its tick has reached tasks.md:
    # `task close` and `task accept` record the close on the board, and the records PR that ticks
    # the row lands whenever it lands. Each plan's board is read once, with the pages below.
    closures = {}
    with dev._dev_reads_once():
        for entry in plans:
            folder = entry["folder"]
            if folder not in contexts:
                continue
            closures[folder] = _board_closed(workspace, folder)
            settled = [card for card in pending_rows.get(folder, ()) if card in closures[folder]]
            entry["done"] += len(settled)
            entry["not_done"] -= len(settled)
    # Every card id of the release, and whether a row of that id is still open.
    open_ids = {}
    for folder, ctx in contexts.items():
        for row in ctx.rows:
            settled = dev._dev_closed(row, ctx) or row.task_id in closures.get(folder, ())
            open_ids[row.task_id] = open_ids.get(row.task_id, False) or not settled
    edges, done, active = [], set(), []
    for entry in plans:
        ctx = contexts.get(entry["folder"])
        if ctx is None:
            continue
        edges.extend(_edges(ctx, entry, done))
        if entry["status"] == "active":
            active.append(entry)
        else:
            # Otto gives no verdict to a plan that is not active; its unconfirmed prose is still local.
            for row in ctx.rows:
                prose = None if dev._dev_closed(row, ctx) else _decision_gate(ctx, row, open_ids)
                if prose:
                    entry["cards"].append({"card": row.task_id, "verdict": None,
                                           "flags": [DECISION_GATE], "prose": prose, "reason": ""})
    # Each plan's board and cards are read together; an identical GET is sent once per run.
    with dev._dev_reads_once():
        for outcome in dev._dev_concurrently(
                lambda entry: _active_cards(workspace, contexts[entry["folder"]], entry, open_ids,
                                            closures.get(entry["folder"], frozenset())), active):
            outcome.result()
    ranking, cycles = chokepoints(edges, done)
    return {"release": number, "title": brief["title"],
            "read_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "lanes": [dict(lanes[name], plans=[item["number"] for item in plans if item["lane"] == name])
                      for name in order],
            "plans": plans, "chokepoints": ranking, "cycles": cycles,
            "unreadable": [line for item in plans for line in item["unreadable"]]}


def _percent(done, total):
    return f"{round(100 * done / total)}%" if total else "—"


def _plan_lines(entry):
    lines = [f"#### Plan {entry['number']} — {entry['status']} — {entry['done']} done, {entry['not_done']} not done"]
    if entry["error"]:
        return lines + [entry["error"], ""]
    if entry["status"] != "active":
        remedy = "; needs `plan claim`" if entry["status"] == "queued" else ""
        lines.append(INACTIVE.format(status=entry["status"], next=remedy))
    for card in entry["cards"]:
        if card["card"] is None:
            lines.append(f"UNPARSED {card['reason']}")
            continue
        line = f"{card['verdict']} {card['card']} {card['reason']}".rstrip()
        if card["verdict"] is None:
            line = f"{card['card']} (no verdict: plan not active)"
        for flag in card["flags"]:
            line = f"{flag}  {line}"
            if flag == DECISION_GATE:
                line += f" — unconfirmed prose: {card['prose']}"
        lines.append(line)
    lines.extend(f"NO VERDICT {card}" for card in entry["unlisted"])
    lines.extend(f"DEPENDENCY NOT READ {line}" for line in entry["unreadable"])
    return lines + [""]


def render_cards(data):
    plans = data["plans"]
    lines = [
        "## Cards", "",
        f"Otto's `task ready` verdict for every card it lists in each active plan, read live at {data['read_at']}. "
        "UNCLAIMED marks a READY card no holder has. DECISION-GATE marks a card that waits on prose nobody has "
        "marked `checked by hand`, in its Depends cell or in a hold recorded in its Progress cell. NO VERDICT "
        "marks a not-done row Otto neither closes nor lists (routed, moved or carried rows are left out). "
        "A plan whose records or board cannot be read is UNKNOWN.", "",
    ]
    for lane in data["lanes"]:
        lines.extend([f"### Lane {lane['lane']} — {lane['mode']}", lane["brief"],
                      f"{lane['state'] or '**State:** (no State line)'}", ""])
        for entry in (item for item in plans if item["lane"] == lane["lane"]):
            lines.extend(_plan_lines(entry))
    if any(item["lane"] == "" for item in plans):
        lines.extend(["### No lane", ""])
        for entry in (item for item in plans if item["lane"] == ""):
            lines.extend(_plan_lines(entry))
    lines.extend(["### Chokepoints", "",
                  "Not-done cards by how many not-done cards transitively wait on them (every plan of the release).", ""])
    lines.extend(f"{item['card']}: {item['dependents']} cards wait on it ({item['direct']} directly)"
                 for item in data["chokepoints"][:CHOKEPOINTS_SHOWN])
    if len(data["chokepoints"]) > CHOKEPOINTS_SHOWN:
        lines.append(f"… {len(data['chokepoints']) - CHOKEPOINTS_SHOWN} more cards with dependents (all in --json)")
    if not data["chokepoints"]:
        lines.append("None: no not-done card is a dependency of another.")
    if data["cycles"]:
        lines.extend(["", "Cycles (each card waits on the next):"])
        lines.extend(f"- {' -> '.join(cycle)}" for cycle in data["cycles"])
    if data["unreadable"]:
        lines.extend(["", "Depends cells the parser refused (edges before the refusal are counted):"])
        lines.extend(f"- {line}" for line in data["unreadable"])
    lines.extend(["", "### Totals", "", "| Lane | Plans | Done | Not done | Percent done |",
                  "| --- | --- | --- | --- | --- |"])
    for lane in data["lanes"] + [{"lane": ""}]:
        members = [item for item in plans if item["lane"] == lane["lane"]]
        if not members:
            continue
        done, not_done = (sum(item[key] for item in members) for key in ("done", "not_done"))
        lines.append(f"| {lane['lane'] or '(no lane)'} | {len(members)} | {done} | {not_done} | "
                     f"{_percent(done, done + not_done)} |")
    done, not_done = (sum(item[key] for item in plans) for key in ("done", "not_done"))
    lines.append(f"| Release {data['release']} | {len(plans)} | {done} | {not_done} | {_percent(done, done + not_done)} |")
    lines.extend(["", "| Plan | Lane | Status | Done | Not done |", "| --- | --- | --- | --- | --- |"])
    lines.extend(f"| Plan {item['number']} | {item['lane'] or '—'} | {item['status']} | {item['done']} | {item['not_done']} |"
                 for item in plans)
    return "\n".join(lines) + "\n"


def print_cards(root, number, text, brief, *, as_json=False):
    data = cards_data(_workspace(root), root, number, text)
    if as_json:
        print(json.dumps(data, indent=1, ensure_ascii=False))
        return 0
    lines, findings = plan_table(root, number, text)
    print(f"# Release {number} — {brief['title']}\n\n" + "\n".join(lines) + "\n\n" + render_cards(data)
          + "\n### Reconciliation prompts\n\n"
          + "\n".join(findings or ["- No mechanical discrepancies found; qualification and scope decisions remain human judgments."]))
    return 0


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
    """Check the one snapshot write, as the page goes Final, and never a rewrite of a Final page.

    A Draft release records no plan status snapshot: its plan state is in the plan records and on
    the boards, and a snapshot refreshed at every check-in is why a page that should change only
    when work moves was rewritten far more often than the work did. The snapshot is written once,
    by `release status <N> --refresh` in the PR that sets State Final, and is historical after.
    Legacy releases before the feature are not retroactively given one.
    """
    try:
        previous = snapshot(before or "")
        current = snapshot(after)
        old_state = release_brief(before, strict=False, root=root)["state"] if before else None
        new_state = release_brief(after, strict=False, root=root)["state"]
        if old_state in ("Final", "Released"):
            if previous != current:
                return ["Final plan status snapshot is historical; restore it"]
            return []
        if new_state not in ("Final", "Released"):
            if current is not None:
                return ["a Draft release records no plan status snapshot; it is written once, as the "
                        "page goes Final (release status <N> --refresh)"]
            return []
        if current is None:
            if number >= SNAPSHOT_FIRST_RELEASE:
                return ["plan status snapshot required at Final; run release status <N> --refresh in "
                        "this PR"]
            return []
        if current != report(root, number, after):
            return ["plan status snapshot is stale or edited; regenerate with release status --refresh"]
    except (ValueError, OSError) as exc:
        return [str(exc)]
    return []


def run(root: Path, number: int, *, refresh=False, check=False, cards=False, as_json=False):
    settings = get_workspace()
    if not re.fullmatch(settings.id_pattern("release"), str(number)):
        raise ValueError("invalid release number")
    path = root / settings.relative_path("releases") / f"{number}.md"
    text = path.read_text(encoding="utf-8")
    brief = release_brief(text, root=root)
    if brief["number"] != str(number):
        raise ValueError("release number does not match brief")
    if brief["state"] in ("Final", "Released"):
        if cards or as_json or check:
            raise ValueError("Final release is historical; do not refresh or compare with live plan state")
        if not refresh:
            print(snapshot(text) or "No recorded plan status snapshot for this historical release.")
            return 0
        # The one write: the snapshot is recorded as the page goes Final, and never rewritten after.
        if snapshot(text) is not None:
            raise ValueError("Final release is historical; its plan status snapshot is recorded")
        if path.is_symlink() or path.parent.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("unsafe release snapshot target")
        path.write_text(refreshed(text, report(root, number, text)), encoding="utf-8")
        print(f"Release {number}: recorded the plan status snapshot at Final")
        return 0
    if cards or as_json:
        return print_cards(root, number, text, brief, as_json=as_json)
    if refresh or check:
        # Nothing to write or compare while Draft: the section is created at Finalization.
        if snapshot(text) is not None:
            raise ValueError("a Draft release records no plan status snapshot; it is written once, as "
                             "the page goes Final")
        if refresh:
            raise ValueError(f"release {number} is Draft; its plan status snapshot is written once, as "
                             "the page goes Final: set State Final and run release status <N> --refresh "
                             "in the same reviewed PR")
        print(f"Release {number}: no plan status snapshot while Draft, as declared")
        return 0
    print(f"# Release {number} — {brief['title']}\n\n" + report(root, number, text), end="")
    project_root = settings.relative_path("projects")
    section = expired_holds_section(root, [root / project_root / plan["folder"] for plan in brief["plans"]])
    if section:
        print(section, end="")
    return 0
