#!/usr/bin/env python3
"""Health signals for a release: counts the Lead reads each check-in instead of remembering.

Each signal is one function over a Context (the release's board posts and its plan records)
that returns Findings. Add a signal by writing one function and listing it in SIGNALS.
Read-only: it never posts, edits or merges.

    python3 scripts/boards.py health 16 [--hours 2] [--only quiet,unanswered] [--json]
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from otto.boards import BoardFormatError, REQUIRED_HEADER_FIELDS, parse_message

from workspace import ROOT, get_workspace
from board_progress import gates, handoffs, intake, progress, sample

# A TOOL-FAULT asks the Lead to fix a tool: H3's RS1.7 fault (#2696 7527975335) went unanswered for two hours.
ASKS = {"REQUEST", "BLOCKED", "READY-PROOF", "TOOL-FAULT"}
PROOF_ANSWERS = {"RESUME", "MERGED", "RULING"}  # what answers a READY-PROOF: never a FLAG or STATUS
NAME = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)+"
HOURLY = re.compile(r"(lead|orchestrator|manager|dispatcher|deployer|qualifier)$")
RESERVATION_RECEIPT = re.compile(
    r"RESERVATION (\S+) holder: (\S+)\r?\n\r?\n"
    r"<!-- otto:plan:\d+:task:\1:holder:\2 -->\s*"
)
FROM_SESSION = re.compile(r"(?m)^from_session:[ \t]*(\S+)")
ID = re.compile(r"\b\d{10}\b")
REVIEW_STOP = re.compile(r"(?:\d{2}-)?(?:RS\d*|R\d*)")  # a plan's review rows: RS1, 38-RS, R
UNIT = re.compile(r"\b(?:(?<!-)\d{2}-[A-Z]{1,3}\d*[a-z]?(?!\.\d)|LM-\d+[a-z]?|\d{2}-\d{2}[A-Z]?|U\d+[a-z]?|R\d+\.\d+|CC-\d+(?:\.\d+)?[a-z]?)\b")


@dataclass
class Post:
    id: int
    board: int
    at: datetime
    sender: str
    to: str
    type: str
    reply_to: str
    message_id: str
    body: str
    malformed: str = ""  # why a header-shaped post did not parse; empty otherwise
    run: str = ""
    sender_session: str = ""
    target_session: str = ""


@dataclass
class Finding:
    signal: str
    subject: str
    detail: str
    refs: list[str] = field(default_factory=list)


@dataclass
class Context:
    release: str
    now: datetime
    posts: list[Post]
    root: Path = ROOT
    hours: float = 2.0
    flags_since: datetime | None = None
    closed_since: datetime | None = None
    lead_names: tuple[str, ...] = ()
    issues: list[dict] | None = None
    board_runs: dict[int, str] = field(default_factory=dict)


def parse(comment: dict, board: int) -> Post:
    """Read canonical mailboxes through Otto and retain Dev's older first-line posts.

    Classification is for read-only health signals, never authorization. A refused
    canonical header is unclassified, not reinterpreted as a first-line message.
    """
    body = comment.get("body") or ""
    first = next((line for line in body.splitlines() if line.strip()), "")
    config = get_workspace().config
    sender, to, kind, reply_to, message_id, malformed = "?", "", "", "", "", ""
    run, sender_session, target_session = "", "", ""
    if first.partition(":")[0] in (*REQUIRED_HEADER_FIELDS, "from_session", "to_session"):
        text = body.lstrip("\r\n")
        # Old mailbox posts could leave message_id blank. Keep that legacy
        # input readable for health counts, without inventing a reply identity.
        separator = re.search(r"\r?\n\r?\n", text)
        legacy_no_id = False
        if separator:
            header = text[:separator.start()]
            # The compatibility case predates paired session routing. Do not
            # repair a modern session mailbox's missing required identity.
            if not re.search(r"(?m)^(?:from_session|to_session):", header):
                header, count = re.subn(r"(?m)^message_id:[ \t]*(?=\r?$)",
                                        "message_id: legacy-no-id", header)
                if count == 1:
                    legacy_no_id = True
                    text = header + text[separator.start():]
        try:
            message = parse_message(text, extra_types=config.board_type_extensions)
        except BoardFormatError as exc:
            malformed = str(exc)  # Keep the raw comment, but do not infer a type or sender.
        else:
            sender, to, kind = message.from_role, message.to_role, message.message_type
            reply_to = message.reply_to or "none"
            message_id = "" if legacy_no_id else message.message_id
            run = message.run
            sender_session = message.from_session or ""
            target_session = message.to_session or ""
    else:
        # Legacy human shorthand has no mailbox header. Only match complete
        # declared type tokens, so an unknown FOO-PROOF is not a PROOF.
        types = "|".join(map(re.escape, sorted(config.board_types, key=len, reverse=True)))
        hit = re.search(r"(?<![\w-])(" + types + r")(?![\w-])", first)
        kind = hit.group(1) if hit else ""
        hit = re.search(r"\bto:\s*(" + NAME + r")", first) or re.search(r"\b(?:REQUEST|BLOCKED)\s+(" + NAME + r"):", first)
        to = hit.group(1) if hit else ""
        signed = re.search(r"^Signed:\s*(" + NAME + r")", body, re.M)
        names = [n for n in re.findall(NAME, first.split("to:")[0]) if n != to]
        sender = signed.group(1) if signed else (names[0] if names else "?")
    return Post(int(comment.get("id") or 0), board, datetime.fromisoformat(comment["created_at"].replace("Z", "+00:00")),
                sender, to, kind, reply_to, message_id, body, malformed, run, sender_session, target_session)


def routing(ctx: Context) -> list[Finding]:
    """Check declared runs and surface inconsistent destinations for human verification.

    A STATUS is an observation of a session, never authority to redirect a message.
    No claim is made for absent headers, broadcasts or ambiguous multi-holder roles.
    """
    latest, sessions = {}, defaultdict(dict)
    for post in sorted(ctx.posts, key=lambda p: (p.at, p.id)):
        if post.at > ctx.now or not post.run or post.malformed:
            continue
        if post.type == "STATUS" and post.sender_session not in ("", "all", "none"):
            sessions[post.sender][post.sender_session] = post.id
        latest[post.board, post.sender, post.to] = post
    out = []
    for (board, sender, to), post in sorted(latest.items()):
        discrepancies, refs = [], [str(post.id)]
        expected = ctx.board_runs.get(board)
        if expected and post.run != expected:
            discrepancies.append(f"sent on {post.run}, root declares {expected}")
        observed = sessions.get(to, {})
        target = post.target_session
        if (to not in ("all", "none") and target not in ("", "all", "none")
                and len(observed) == 1 and target not in observed):
            session, source = next(iter(observed.items()))
            discrepancies.append(f"addressed to {target}, STATUS observed from {session}. Verify current recipient")
            refs.append(str(source))
        if discrepancies:
            out.append(Finding("routing", f"#{board} {sender} to {to}", ". ".join(discrepancies), refs))
    return out


def _release_briefs(root: Path, release: str) -> list[Path]:
    """The briefs a release record links (a lane may live under an earlier release's folder, such as
    releases/16/briefs/h3.md for Release 17) plus any brief in the release's own briefs folder."""
    releases = root / get_workspace().relative_path("releases")
    paths = set()
    record = releases / f"{release}.md"
    if record.is_file():
        for target in re.findall(r"\]\(([^)\s#]*briefs/[^)\s#]+\.md)\)", record.read_text(encoding="utf-8")):
            paths.add((releases / target).resolve())
    folder = releases / release / "briefs"
    if folder.is_dir():
        paths |= {path.resolve() for path in folder.glob("*.md")}
    return sorted(path for path in paths if path.is_file())


def _brief_lines(root: Path, release: str, label: str) -> list[str]:
    """The text after `- **<label>:**` on each lane brief line of a release's briefs. The Dispatcher
    label also matches the pre-rename Deployer label, so older briefs still read."""
    prefixes = (f"- **{label}:**", "- **Deployer:**") if label == "Dispatcher" else (f"- **{label}:**",)
    out = []
    for path in _release_briefs(root, release):
        for line in path.read_text(encoding="utf-8").splitlines():
            out += [line[len(prefix):] for prefix in prefixes if line.startswith(prefix)]
    return out


def stopped_managers(root: Path, release: str) -> set[str]:
    """Plan managers a lane brief's `**Stopped plan managers:**` line records as stopped (their threads kept, paused)."""
    names: set[str] = set()
    for text in _brief_lines(root, release, "Stopped plan managers"):
        names.update(re.findall(NAME, re.split(r"\s(?:hand over|stop on|stopped)\b", text)[0]))
    return names


def dispatchers(root: Path, release: str) -> set[str]:
    """Each lane brief's `**Dispatcher:**` session (older briefs: `**Deployer:**`, still read),
    the first backticked name on its line."""
    out = set()
    for text in _brief_lines(root, release, "Dispatcher"):
        hit = re.search(r"`(" + NAME + r")`", text)
        if hit:
            out.add(hit[1])
    return out


deployers = dispatchers


def duty_sessions(root: Path, release: str) -> dict[str, str]:
    """Session id -> signed duty name for lane roles, so a bare role post is not a second session."""
    out: dict[str, str] = {}
    for path in _release_briefs(root, release):
        for line in path.read_text(encoding="utf-8").splitlines():
            signs = re.search(r"Signs `(" + NAME + r")`", line)
            session = re.search(r"\bsession `([^`]+)`", line)
            if signs and session:
                out[session[1]] = signs[1]
    return out


def _proof_answer(post: Post, dispatcher_names: set[str]) -> bool:
    """Whether a post answers a READY-PROOF: a RESUME, MERGED or RULING from the orchestrator, a manager or the
    Lead; a brief's dispatcher counts for MERGED only."""
    if post.type not in PROOF_ANSWERS:
        return False
    name = _duty_name(post)
    if name in dispatcher_names:
        return post.type == "MERGED"
    return bool(re.search(r"(?:^|-)(?:lead|orchestrator|manager)$", name))


def _proof_card_marker(ask: Post) -> str | None:
    """The merge marker prefix of the card a READY-PROOF names (`task/<plan>/<card>`), or None."""
    named = re.search(r"\btask/(\d+)/([A-Za-z0-9][A-Za-z0-9.-]*)", ask.body)
    return f"<!-- otto:plan:{named[1]}:task:{named[2]}:merge:" if named else None


def _answered(ask: Post, later: list[Post], dispatcher_names: set[str] = frozenset()) -> Post | None:
    keys = {str(ask.id)} | ({ask.message_id} if ask.message_id else set())
    merged = _proof_card_marker(ask) if ask.type == "READY-PROOF" else None
    for post in later:
        # An asker's own addendum or reminder answers nothing (#2696 7486851585 hid for 2.5 h). Two
        # READY-PROOF exceptions, both a disposition rather than an addendum: the close of a card the
        # orchestrator held itself (#3455), its own MERGED (H3 CS-J, #2822 7502304471); and the Lead's
        # own RULING on its own proof (#3176). A self STATUS, FLAG or RESUME still answers nothing;
        # `_proof_answer` keeps the sender and dispatcher restrictions.
        if post.sender == ask.sender and not (ask.type == "READY-PROOF" and post.type in {"MERGED", "RULING"}):
            continue
        if ask.type == "READY-PROOF" and not _proof_answer(post, dispatcher_names):
            continue
        if post.reply_to in keys or any(k in post.body for k in keys if k):
            return post
        # A close's MERGED for the same card answers its proof, even when the close named no READY-PROOF.
        # Card ids compare without case: a branch may spell them lower case (`task/94/94-l2`).
        if merged and post.type == "MERGED" and merged.casefold() in post.body.casefold():
            return post
    return None


SUPERSEDERS = {"BLOCKED", "REQUEST"}
CARD_TOKEN = re.compile(r"(?<![\w.#-])([A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)(?![\w-])")
CARD_END = re.compile(r"(?m)^<!-- otto:plan:(\d+):task:(\S+?):(?:merge|release):")
CARD_END_LINE = re.compile(r"(?m)^(?:MERGED|RELEASE) (\S+)")


def _superseded(ask: Post, later: list[Post]) -> Post | None:
    """The same sender's later BLOCKED or REQUEST to the same recipient on the same board: the newest ask is
    the live one (Lead, 8 Dec 2026; five dependable-deployer BLOCKEDs on #3192 stayed listed after newer ones).
    A STATUS never supersedes: a dispatcher posts one every tick, which would drop a live ask before it is listed."""
    for post in later:
        if (post.board == ask.board and post.type in SUPERSEDERS and post.to == ask.to
                and _duty_name(post) == _duty_name(ask)):
            return post
    return None


def _ended(post: Post) -> set[str]:
    """Card ids (casefolded, bare and `<plan>-<id>`) a MERGED or RELEASE post closes or releases."""
    if post.type not in {"MERGED", "RELEASE"}:
        return set()
    out = set()
    for plan, card in CARD_END.findall(post.body):
        out |= {card.casefold(), f"{plan}-{card}".casefold()}
    out |= {card.casefold() for card in CARD_END_LINE.findall(post.body)}
    return out


def known_cards(ctx: Context) -> set[str]:
    """Card ids (casefolded) of the release's plans: tasks.md ids, bare and `<plan>-<id>`, plus every card a
    board marker names (`<!-- otto:plan:<N>:task:<card>:...`)."""
    out: set[str] = set()
    try:
        paths = included_plans(ctx.root, ctx.release)
    except (OSError, ValueError):
        paths = []
    for path in paths:
        number = path.parent.name.split("-")[0]
        for card in plan_rows(path):
            out |= {card.casefold(), f"{number}-{card}".casefold()}
    for p in ctx.posts:
        for plan, card in re.findall(r"<!-- otto:plan:(\d+):task:([^\s:]+):", p.body):
            out |= {card.casefold(), f"{plan}-{card}".casefold()}
    return out


def _cards_named(ask: Post, known: set[str]) -> set[str]:
    """The cards an ask names: tokens of its body (past the mailbox header) that are known card ids. A token
    needs a letter and a digit or hyphen, so a word or a number is never a card."""
    text = ask.body.split("\n\n", 1)[1] if ask.message_id or ask.reply_to else ask.body
    return {t.casefold() for t in CARD_TOKEN.findall(text)
            if t.casefold() in known and re.search(r"[A-Za-z]", t) and re.search(r"[\d-]", t)}


def accepted_cards(ctx: Context) -> set[str]:
    """Cards natively accepted into a release task record, bare and `<plan>-<id>`."""
    out: set[str] = set()
    try:
        paths = included_plans(ctx.root, ctx.release)
    except (OSError, ValueError):
        paths = []
    for path in paths:
        number = path.parent.name.split("-")[0]
        for card, (_, progress) in plan_rows(path).items():
            if _done(progress):
                out |= {card.casefold(), f"{number}-{card}".casefold()}
    return out


def _cards_ended(ask: Post, later: list[Post], known: set[str], accepted: set[str]) -> bool:
    """Every named card was closed on a board or natively accepted in its task record."""
    named = _cards_named(ask, known)
    if not named:
        return False
    ended = set().union(*(_ended(post) for post in later))
    return named <= ended | accepted


def _proof_accepted(ask: Post, known: set[str], accepted: set[str]) -> bool:
    """The proof's exact plan/card is ticked in the task records; a same-named card in another plan is not enough."""
    named = re.search(r"\btask/(\d+)/([A-Za-z0-9][A-Za-z0-9.-]*)", ask.body)
    if named:
        return f"{named[1]}-{named[2]}".casefold() in accepted
    cards = _cards_named(ask, known)
    return bool(cards) and cards <= accepted


# --- signals: each takes the Context and returns Findings ---------------------------------------

def _duty_name(p: Post, session_names: dict[str, str] | None = None) -> str:
    """The session with the duty behind a post. A post signed with a bare role ("from: manager") names its
    session in from_session; a post whose header did not parse names its session on its `Signed:` line."""
    session = FROM_SESSION.search(p.body)
    if session and session_names and session[1] in session_names:
        return session_names[session[1]]
    if session and HOURLY.search(session[1]):
        return session[1]
    if p.sender == "?" or p.sender in {"lead", "orchestrator", "manager", "qualifier"}:
        signed = re.search(r"(?m)^Signed:\s*(" + NAME + r")", p.body)
        if signed and HOURLY.search(signed[1]):
            return signed[1]
    return p.sender


# A role in the release's Lane slots table checks in every 30 minutes; two missed slots is quiet.
SLOT_QUIET_HOURS = 65 / 60


def slot_roles(root: Path, release: str) -> set[str]:
    """The backticked roles in `releases/<release>.md`'s `### Lane slots` table."""
    page = root / get_workspace().relative_path("releases") / f"{release}.md"
    if not page.is_file():
        return set()
    section = page.read_text(encoding="utf-8").partition("### Lane slots")[2].split("\n## ", 1)[0].split("\n### ", 1)[0]
    return set(re.findall(r"^\| `(" + NAME + r")` \|", section, re.M))


def quiet(ctx: Context) -> list[Finding]:
    """A session with an hourly duty that has not posted for more than two hours, or, for a role in
    the Lane slots table, for two of its 30-minute slots (owner, 8 Dec 2026: the core and dependable
    dispatchers sat silent for three hours before this fired). One silent for over 12 hours is taken as
    stood down; `boards.py roster` shows it."""
    slotted = slot_roles(ctx.root, ctx.release)
    session_names = duty_sessions(ctx.root, ctx.release)
    last: dict[str, Post] = {}
    for p in ctx.posts:
        name = _duty_name(p, session_names)
        if HOURLY.search(name):
            last[name] = p
    stopped = stopped_managers(ctx.root, ctx.release)
    out = []
    for name, p in sorted(last.items()):
        age = (ctx.now - p.at).total_seconds() / 3600
        if (SLOT_QUIET_HOURS if name in slotted else 2) < age <= 12 and name not in stopped:
            out.append(Finding("quiet", name, f"last post {age:.1f} h ago on #{p.board}", [str(p.id)]))
    return out


LEAD_ASK_HOURS = 72


def _addressed_to_lead(ask: Post, lead_names) -> bool:
    return any(name in lead_names for name in re.split(r"[,\s]+", ask.to or "") if name)


def unanswered(ctx: Context) -> list[Finding]:
    """A REQUEST or BLOCKED from the last 12 hours, older than an hour, that no later post answers or supersedes.
    An ask addressed to the Lead is listed at any age: the Lead sweeps every 30 minutes, and H3's RS1.1 REQUEST
    (#3149, 16:45 on 8 Dec 2026) was 22 minutes old at the :07 sweep and 52 at the :37, so neither showed it.
    Answered: a later post replies to it or cites it by id. Superseded (REQUEST and BLOCKED only): the same sender
    later posts the same recipient on the same board another BLOCKED or REQUEST (only the newest stays listed; a
    STATUS does not supersede); or every card it names has since been closed, merged, released or natively accepted
    in its task record. A READY-PROOF needs a RESUME, MERGED or RULING from the orchestrator, a manager or the Lead
    (a brief's dispatcher, MERGED only), unless that native acceptance already closed the named card. An ask addressed to the Lead is answered only by the
    Lead, and stays listed for 72 hours: another session's reply (Plan 122's manager on the 2084 bring-in, #2696
    7484286673) does not place it. A lane may answer in its mailbox: check there before chasing."""
    out = []
    dispatcher_names = dispatchers(ctx.root, ctx.release)
    known = accepted = None
    for i, ask in enumerate(ctx.posts):
        if ask.type not in ASKS:
            continue
        to_lead = _addressed_to_lead(ask, ctx.lead_names)
        age = (ctx.now - ask.at).total_seconds() / 60
        if age < (0 if to_lead else 60) or age > (LEAD_ASK_HOURS if to_lead else 12) * 60:
            continue
        later = ctx.posts[i + 1:]
        if ask.type != "READY-PROOF" and _superseded(ask, later):
            continue
        known = known_cards(ctx) if known is None else known
        accepted = accepted_cards(ctx) if accepted is None else accepted
        if ask.type == "READY-PROOF":
            if _proof_accepted(ask, known, accepted):
                continue
        elif _cards_ended(ask, later, known, accepted):
            continue
        if to_lead:
            later = [post for post in later if post.sender in ctx.lead_names or _duty_name(post) in ctx.lead_names]
        if not _answered(ask, later, dispatcher_names):
            to = ask.to or "?"
            lead = " (the Lead)" if to_lead else ""
            out.append(Finding("unanswered", f"{ask.sender} -> {to}{lead}", f"{ask.type} open {age:.0f} min on #{ask.board}",
                               [str(ask.id)]))
    return out


def load(ctx: Context) -> list[Finding]:
    """Questions sent up per sender per clock hour, in the window; eight or more points at a rule
    that sends every small decision up a level (flags workstream, step 5)."""
    since = ctx.now - timedelta(hours=ctx.hours)
    per = Counter((p.sender, p.at.strftime("%H:00")) for p in ctx.posts if p.type in ASKS and p.at >= since)
    return [Finding("load", sender, f"{n} REQUEST/BLOCKED in the {hour}Z hour") for (sender, hour), n in sorted(per.items()) if n >= 8]


def _machine_reservation_receipt(body: str) -> bool:
    """The exact autogenerated RESERVATION payload, not a STATUS discussing one."""
    separator = re.search(r"\r?\n\r?\n", body)
    return bool(separator and RESERVATION_RECEIPT.fullmatch(body[separator.end():]))


def flags_line(ctx: Context) -> list[Finding]:
    """An hourly STATUS without the `flags:` line (flags workstream, Counts), since the rule began."""
    since = max(ctx.flags_since or ctx.now, ctx.now - timedelta(hours=ctx.hours)) if ctx.flags_since else None
    if since is None:
        return []
    missing = defaultdict(list)
    for p in ctx.posts:
        if p.type == "STATUS" and HOURLY.search(p.sender) and p.at >= since and not re.search(r"(?mi)^\s*flags:", p.body):
            if _machine_reservation_receipt(p.body):
                continue
            missing[p.sender].append(str(p.id))
    return [Finding("flags-line", s, f"{len(ids)} STATUS without a flags: line", ids[-3:]) for s, ids in sorted(missing.items())]


def routes(root: Path, release: str) -> dict[str, str]:
    """Task or unit id -> route, from every tasks.md table with a Route column; ids also keyed
    `<plan number>-<id>` (66-U4) as the boards name them."""
    out: dict[str, str] = {}
    for path in included_plans(root, release):
        number = path.parent.name.split("-")[0]
        text = path.read_text(encoding="utf-8")
        rows = {row.line: row for row in read_task_rows(text)}
        for header, _, cells_by_line in _tables(text):
            if "Route" not in header:
                continue
            col = header.index("Route")
            for line, cells in cells_by_line:
                row = rows.get(line)
                if row is not None and row.task_id is not None and len(cells) > col:
                    out.setdefault(row.task_id, row.route)
                    out.setdefault(f"{number}-{row.task_id}", row.route)
    return out


def merged_without_accept(ctx: Context) -> list[Finding]:
    """A MERGED post in the window for a review stop (`RS<n>` or `R`) that no earlier ACCEPT post names. Each
    needs one, posted by its reviewer ([review workstream](../agent/roles/manager/review.md)). A unit's route
    never calls for a review, so only review stops are checked."""
    since = ctx.now - timedelta(hours=ctx.hours)
    route = routes(ctx.root, ctx.release)
    accepted: set[str] = set()
    out = []
    for p in ctx.posts:
        if p.type in {"ACCEPT", "REVIEW"} and "ACCEPT" in p.body[:600]:
            accepted.update(UNIT.findall(p.body[:600]))
        if p.type == "MERGED" and p.at >= since:
            units = {u for u in UNIT.findall(p.body[:400]) if REVIEW_STOP.fullmatch(u)}
            if units and not units & accepted:
                where = "cited only inside the MERGED note" if "ACCEPT" in p.body else "none found"
                out.append(Finding("merged-without-accept", ", ".join(sorted(units)), f"merged on #{p.board}; reviewer's ACCEPT post: {where}",
                                   [str(p.id)]))
    return out


def closed_line(ctx: Context) -> list[Finding]:
    """A MERGED post without the `closed:` line ([close a task](../agent/shared/workstreams/close-task.md)),
    since the rule began."""
    if ctx.closed_since is None:
        return []
    return [Finding("closed-line", p.sender, f"MERGED on #{p.board} without a closed: line", [str(p.id)])
            for p in ctx.posts if p.type == "MERGED" and p.at >= ctx.closed_since and not re.search(r"(?mi)^\s*closed:", p.body)]


# A full `from:` name beats `from_session`, which may be a copied or opaque id.
SIGNER = (re.compile(r"(?m)^Signed:[ \t]*(\S+)"), re.compile(r"(?m)^from:[ \t]*(\S+)"), FROM_SESSION)
BARE_ROLES = {"lead", "orchestrator", "manager", "qualifier"}


def _malformed_reason(p: Post) -> str:
    """A short, fixable name for why a header-shaped post did not parse."""
    if "\\n" in p.body.split("\n", 1)[0]:
        return r"literal \n"
    field = re.search(r"field '([^']+)'", p.malformed)
    kind = re.search(r"type '([^']*)'", p.malformed)
    if p.malformed.startswith("unknown board message type") and kind:
        return f"undeclared type {kind[1]}"
    if p.malformed.startswith("missing board header field") and field:
        return f"missing {field[1]}"
    if p.malformed.startswith("unknown board header field") and field:
        return f"extra field {field[1]}:"
    if p.malformed.startswith("invalid board header field") and field:
        return f"empty or multi-line {field[1]}"
    if p.malformed.startswith("duplicate board header field") and field:
        return f"duplicate {field[1]}"
    if p.malformed.startswith("missing blank line"):
        return "no blank line after header"
    if p.malformed.startswith("malformed board header line"):
        return "non-header line in header"
    return p.malformed


def _malformed_sender(p: Post) -> str:
    """The session to tell: `_duty_name` where it can; else Signed:, a non-role from:, from_session (through literal \n)."""
    name = _duty_name(p)
    if name != "?" and name not in BARE_ROLES:
        return name
    text = p.body.replace("\\n", "\n")
    return next((m[1] for rx in SIGNER if (m := rx.search(text)) and m[1] not in BARE_ROLES), name)


def malformed_header(ctx: Context) -> list[Finding]:
    """Senders of posts in the window whose first line starts like a mailbox header but does not parse, with
    the count and reasons. `boards.py post` builds a header that parses."""
    since = ctx.now - timedelta(hours=ctx.hours)
    by: dict[str, list[Post]] = defaultdict(list)
    for p in ctx.posts:
        if p.malformed and p.at >= since:
            by[_malformed_sender(p)].append(p)
    out = []
    for name, posts in sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        reasons = Counter(_malformed_reason(p) for p in posts)
        boards = ", ".join(f"#{b}" for b in sorted({p.board for p in posts}))
        why = "; ".join(f"{r} x{n}" for r, n in sorted(reasons.items(), key=lambda rn: (-rn[1], rn[0])))
        out.append(Finding("malformed-header", name, f"{len(posts)} on {boards}: {why}", [str(p.id) for p in posts[:2]]))
    return out


# Otto 0.2.0's TaskRow does not expose its source header. Reuse its
# table metadata for the report-specific column selection, not a local parser.
from otto.templates import _tables, read_task_rows
from release_carry import MOVED, plan_folders


def plan_rows(path: Path) -> dict[str, tuple[str, str]]:
    """Task ID -> (dependency text, Progress), keeping the first authored row.

    Otto owns row identity and Markdown table parsing. The table metadata
    preserves the older Depends column spelling and Progress-only selection.
    """
    return plan_rows_text(path.read_text(encoding="utf-8"))


def plan_rows_text(text: str) -> dict[str, tuple[str, str]]:
    """`plan_rows` over a tasks.md text, such as an earlier revision's."""
    rows = {row.line: row for row in read_task_rows(text)}
    out: dict[str, tuple[str, str]] = {}
    for header, _, cells_by_line in _tables(text):
        if "Progress" not in header:
            continue
        prog = header.index("Progress")
        dep = next((i for i, name in enumerate(header) if name.startswith("Depends")), None)
        for line, cells in cells_by_line:
            row = rows.get(line)
            if row is None or row.task_id is None or len(cells) <= prog:
                continue
            # Legacy tables can name this column "Depends" instead of "Depends on".
            depends = row.depends_on
            if dep is not None and header[dep] != "Depends on" and dep < len(cells):
                depends = cells[dep]
            out.setdefault(row.task_id, (depends, row.progress))
    return out


def included_plans(root: Path, release: str) -> list[Path]:
    settings = get_workspace()
    if not re.fullmatch(settings.id_pattern("release"), release):
        raise ValueError("invalid release number")
    text = (root / settings.relative_path("releases") / f"{release}.md").read_text(encoding="utf-8")
    projects = root / settings.relative_path("projects")
    return [projects / n / "tasks.md" for n in plan_folders(text) if (projects / n / "tasks.md").exists()]


def moved_dependency(ctx: Context) -> list[Finding]:
    """A row still in this release that depends, directly or through another row, on a row marked
    for a later release (its Progress cell starts `Release <M>`). Moving a row changes the graph."""
    out = []
    for path in included_plans(ctx.root, ctx.release):
        rows = plan_rows(path)
        # A ticked row's later-release placement is historical, not an open dependency.
        later = {i for i, (_, prog) in rows.items()
                 if not re.match(r"^\s*\[x\](?:\s|$)", prog, re.I)
                 and (m := MOVED.match(prog)) and int(m.group(1)) > int(ctx.release)}
        if not later:
            continue
        names = {i: re.compile(r"(?<![\w.-])" + re.escape(i) + r"(?![\w.-])") for i in rows}
        needs = {i: {j for j in rows if j != i and names[j].search(dep)} for i, (dep, _) in rows.items()}
        for i in sorted(rows):
            if i in later:
                continue
            seen, stack, path_to = set(), [i], {}
            hit = None
            while stack and not hit:
                cur = stack.pop()
                for j in needs.get(cur, ()):
                    if j in seen:
                        continue
                    seen.add(j)
                    path_to[j] = cur
                    if j in later:
                        hit = j
                        break
                    stack.append(j)
            if hit:
                chain, cur = [hit], hit
                while path_to.get(cur) and path_to[cur] != i:
                    cur = path_to[cur]
                    chain.append(cur)
                via = f" via {' -> '.join(reversed(chain[1:]))}" if len(chain) > 1 else ""
                out.append(Finding("moved-dependency", f"{path.parent.name} {i}", f"depends on {hit}, marked Release {MOVED.match(rows[hit][1]).group(1)}{via}",
                                   [path.relative_to(ctx.root).as_posix()]))
    return out


SILENCE_HOURS = 3.0
OUTPUT_HOURS = 24.0


def silence(ctx: Context) -> list[Finding]:
    """Every gap of three hours or more between one hourly-duty session's posts in the collected window,
    including ones that have since ended (`quiet` sees only the current gap). When three or more sessions
    were silent at the same moment, one host or scheduler is the likelier cause: look there first."""
    by: dict[str, list[Post]] = defaultdict(list)
    for p in ctx.posts:
        name = _duty_name(p)
        if HOURLY.search(name):
            by[name].append(p)
    gaps = []
    for name, posts in sorted(by.items()):
        for a, b in zip(posts, posts[1:]):
            hours = (b.at - a.at).total_seconds() / 3600
            if hours >= SILENCE_HOURS:
                gaps.append((name, a, b))
    out = [Finding("silence", name, f"silent {(b.at - a.at).total_seconds() / 3600:.1f} h, {a.at:%d %H:%M}Z to {b.at:%d %H:%M}Z",
                   [str(a.id), str(b.id)]) for name, a, b in gaps]
    best: set[str] = set()
    for _, a, _ in gaps:
        moment = a.at + timedelta(minutes=1)
        together = {n for n, x, y in gaps if x.at < moment < y.at}
        if len(together) > len(best):
            best, at = together, moment
    if len(best) >= 3:
        out.append(Finding("silence", f"{len(best)} sessions at once", f"all silent at {at:%d %H:%M}Z: one host or scheduler?",
                           sorted(best)))
    return out


DONE = re.compile(r"^\s*(?:Release \d+ \([^)]*\)\s*[—-]\s*)?\[x\]")


def _done(progress: str) -> bool:
    """Ticked done: `[x] ...`, also after a carried row's `Release <N> (...) — ` prefix."""
    return bool(DONE.match(progress))


def _settled_on_board(ctx: Context, folder: str, cutoff) -> tuple[frozenset, frozenset]:
    """(cards the plan's board closed in the window, cards it closed at all) for one plan.

    `task close` and `task accept` record a close on the plan board, which is where every reader
    takes it from: the row's tick reaches `tasks.md` with whatever records PR touches it next, so a
    plan's output cannot wait for the tick. A plan whose records name no board link settles nothing
    here and sends no request; a board that cannot be read settles nothing, as before."""
    import otto_dev as dev
    from otto.config import load_workspace
    from types import SimpleNamespace

    try:
        plan = dev._dev_context(load_workspace(ctx.root, validate_registrations=False),
                                SimpleNamespace(plan=folder))
        if dev._dev_board_reference(plan) is None:
            return frozenset(), frozenset()
        posts = dev._dev_plan_posts(plan)
        closures = dev._dev_board_closures(posts, plan.number)
        closing_post = {closure["id"]: card for card, closure in closures.items()}
        recent = frozenset(card for post in posts if post.get("at") and post["at"] >= cutoff
                           and (card := closing_post.get(post["id"])))
        return recent, frozenset(closures)
    except (ValueError, OSError, RuntimeError):
        return frozenset(), frozenset()


def _ticked(ctx: Context, hours: float) -> list[tuple[str, str, list[str], list[str]]] | None:
    """For every active included plan: (folder, tasks.md path, IDs ticked done in the last `hours`, IDs still
    open for this release), read from git on the local checkout (pull main first), plus the cards the plan's
    board closed in the same window. None when history is too short."""
    import subprocess
    cutoff = ctx.now - timedelta(hours=hours)
    since = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")
    git = ["git", "-C", str(ctx.root)]
    old_rev = subprocess.run(git + ["rev-list", "-1", f"--before={since}", "HEAD"], capture_output=True, text=True).stdout.strip()
    if not old_rev:
        return None
    out = []
    for path in included_plans(ctx.root, ctx.release):
        plan = path.parent / "plan.md"
        status = re.search(r"(?m)^\*\*Status:\*\*\s*(\w+)", plan.read_text(encoding="utf-8")) if plan.exists() else None
        if status and status.group(1).lower() != "active":
            continue  # queued, cancelled or done plans owe no output
        rows = plan_rows(path)
        rel = path.relative_to(ctx.root).as_posix()
        shown = subprocess.run(git + ["show", f"{old_rev}:{rel}"], capture_output=True, text=True)
        before = plan_rows_text(shown.stdout) if shown.returncode == 0 else {}
        done_before = {i for i, (_, prog) in before.items() if _done(prog)}
        recent, closed = _settled_on_board(ctx, path.parent.name, cutoff)
        ticked = sorted({i for i, (_, prog) in rows.items() if _done(prog) and i not in done_before}
                        | {card for card in recent if card not in done_before})
        later = {i for i, (_, prog) in rows.items() if (m := MOVED.match(prog)) and int(m.group(1)) > int(ctx.release)}
        open_rows = [i for i, (_, prog) in rows.items()
                     if not _done(prog) and i not in later and i not in closed]
        out.append((path.parent.name, rel, ticked, open_rows))
    return out


def output(ctx: Context) -> list[Finding]:
    """Cards ticked done in the window (--hours), per active plan, and the total: the zoom-out's first number."""
    plans = _ticked(ctx, ctx.hours)
    if plans is None:
        return []
    out = [Finding("output", name, (f"done {', '.join(ticked)}" if ticked else "none done") + f"; {len(open_rows)} open", [rel])
           for name, rel, ticked, open_rows in plans]
    done = sum(len(t) for _, _, t, _ in plans)
    out.append(Finding("output", "total", f"{done} cards done in {ctx.hours:g} h across {len(plans)} active plans; "
                       f"{sum(1 for _, _, t, _ in plans if t)} plans moved", []))
    return out


def no_output(ctx: Context) -> list[Finding]:
    """An active included plan with open rows that ticked none done in the last 24 hours, read from git on
    the local checkout (pull main first), and a card its board closed in that window is output too. Other
    posts, proofs and holds on its board are activity, not output."""
    return [Finding("no-output", name, f"no row ticked done in {OUTPUT_HOURS:.0f} h; {len(open_rows)} open", [rel])
            for name, rel, ticked, open_rows in _ticked(ctx, OUTPUT_HOURS) or [] if open_rows and not ticked]


UNTRIAGED_HOURS = 24.0
TRIAGED_LABELS = frozenset({"backlog", "planned", "claimed"})
UNTRIAGED_REF_LIMIT = 10


def open_issues(root: Path = ROOT) -> list[dict]:
    """All open non-PR, non-board issues in the planning repository."""
    from boards import api, planning_repository
    repository = planning_repository(root)
    issues: list[dict] = []
    page = 1
    while True:
        chunk = api(f"/repos/{repository}/issues?state=open&per_page=100&page={page}")
        if not isinstance(chunk, list):
            raise ValueError(f"expected issue list on page {page}, got {type(chunk).__name__}")
        for item in chunk:
            if not isinstance(item, dict):
                raise ValueError(f"expected issue object on page {page}, got {type(item).__name__}")
            if "pull_request" in item:
                continue
            if str(item.get("title") or "").lower().startswith("board:"):
                continue
            issues.append(item)
        if len(chunk) < 100:
            return issues
        page += 1


def _issue_labels(issue: dict) -> set[str]:
    labels = issue.get("labels") or []
    out: set[str] = set()
    for label in labels:
        name = label.get("name") if isinstance(label, dict) else str(label)
        if name:
            out.add(str(name).strip().lower())
    return out


def _age_label(hours: float) -> str:
    return f"{hours:.0f} h" if hours < 48 else f"{hours / 24:.0f} d"


def _issue_refs(items: list[tuple[datetime, int]]) -> list[str]:
    ordered = sorted(items, key=lambda pair: (pair[0], pair[1]), reverse=True)
    refs = [f"#{number}" for _, number in ordered[:UNTRIAGED_REF_LIMIT]]
    if len(ordered) > UNTRIAGED_REF_LIMIT:
        refs.append(f"+{len(ordered) - UNTRIAGED_REF_LIMIT} more")
    return refs


def untriaged(ctx: Context) -> list[Finding]:
    """Open issues older than 24 h without backlog, planned or claimed (pending ideas counted separately; read errors report unknown)."""
    try:
        raw = ctx.issues if ctx.issues is not None else open_issues(ctx.root)
        cutoff = timedelta(hours=UNTRIAGED_HOURS)
        regular: list[tuple[datetime, int]] = []
        ideas: list[tuple[datetime, int]] = []
        for item in raw:
            if not isinstance(item, dict):
                raise ValueError(f"expected issue object, got {type(item).__name__}")
            if "pull_request" in item:
                continue
            if str(item.get("title") or "").lower().startswith("board:"):
                continue
            created_raw = item.get("created_at")
            if not isinstance(created_raw, str) or not created_raw:
                raise ValueError(f"issue #{item.get('number', '?')} missing created_at")
            created_at = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
            if (ctx.now - created_at) <= cutoff:
                continue
            labels = _issue_labels(item)
            if labels & TRIAGED_LABELS:
                continue
            number = int(item["number"])
            if "idea" in labels:
                ideas.append((created_at, number))
            else:
                regular.append((created_at, number))
    except Exception as exc:
        return [Finding("untriaged", "unknown", f"failed to read open issues: {exc}")]
    out: list[Finding] = []
    if regular:
        oldest_h = max((ctx.now - dt).total_seconds() / 3600 for dt, _ in regular)
        out.append(Finding(
            "untriaged", "issues",
            f"{len(regular)} open issue(s) >24 h without backlog/planned/claimed (oldest {_age_label(oldest_h)})",
            _issue_refs(regular),
        ))
    if ideas:
        oldest_h = max((ctx.now - dt).total_seconds() / 3600 for dt, _ in ideas)
        out.append(Finding(
            "untriaged", "pending-ideas",
            f"{len(ideas)} open idea(s) >24 h without backlog/planned/claimed (oldest {_age_label(oldest_h)})",
            _issue_refs(ideas),
        ))
    return out


SIGNALS: dict[str, Callable[[Context], list[Finding]]] = {
    "routing": routing,
    "handoffs": handoffs,
    "progress": progress,
    "sample": sample,
    "gates": gates,
    "intake": intake,
    "quiet": quiet,
    "unanswered": unanswered,
    "load": load,
    "flags-line": flags_line,
    "merged-without-accept": merged_without_accept,
    "closed-line": closed_line,
    "malformed-header": malformed_header,
    "moved-dependency": moved_dependency,
    "silence": silence,
    "output": output,
    "no-output": no_output,
    "untriaged": untriaged,
}
BOARD_SIGNALS = {"quiet", "unanswered", "load", "flags-line", "merged-without-accept", "closed-line", "malformed-header",
                 "silence", "progress", "handoffs", "sample", "gates", "routing"}
# Independent review, live PR reads and local intake reconciliation are opt-in.
REVIEW_SIGNALS = {"sample", "gates", "intake"}


def run(ctx: Context, only: list[str] | None = None) -> list[Finding]:
    found = []
    for name, fn in SIGNALS.items():
        if (name in only if only else name not in REVIEW_SIGNALS):
            found += fn(ctx)
    return found


def health_boards(release: str, root: Path = ROOT) -> list[dict]:
    """The release's open boards and each lane's dispatcher board (`board: lane <lane> dispatcher`;
    boards titled before the rename, `... deployer`, still found), where a dispatcher posts its tick
    STATUS and, on standby, its hourly `standby` STATUS."""
    from boards import INITIATIVE_BOARD_PATTERN, find_boards, lane_names, search_boards
    found = find_boards(release, root)
    if str(release).strip().lower() != "initiative":
        found = [board for board in found if not INITIATIVE_BOARD_PATTERN.match(board.get("title") or "")]
    for lane in lane_names(release, root):
        for suffix in ("dispatcher", "deployer"):
            found += search_boards(f"board: lane {lane} {suffix}",
                                   re.compile(rf"^board: lane {re.escape(lane)} {suffix}$"), root=root)
    return sorted({board["number"]: board for board in found}.values(), key=lambda board: board["number"])


def collect(release: str, root: Path = ROOT, days: float = 1.0, *, boards: list[dict] | None = None) -> list[Post]:
    """Every post on the release's open boards and its lanes' dispatcher boards in the last `days`, oldest first."""
    from boards import api, planning_repository
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    posts = []
    repository = planning_repository(root)
    if boards is None:
        boards = health_boards(release, root)
    for board in boards:
        page = 1
        while True:
            chunk = api(f"/repos/{repository}/issues/{board['number']}/comments?since={since}&per_page=100&page={page}")
            posts += [parse(c, board["number"]) for c in chunk]
            if len(chunk) < 100:
                break
            page += 1
    return sorted(posts, key=lambda p: (p.at, p.id))


def release_number(release: str) -> str:
    """`16` for `16`, `release-16` or `r16`."""
    return re.sub(r"^(?:release-|r)", "", str(release).strip())


def lead_names(release: str) -> tuple[str, ...]:
    """The Lead's names for `16`, `release-16` or `r16`: `release-<N>-lead`, as it signs, plus `h3-lead`;
    for `initiative`: `astrid-initiative-lead`."""
    num = release_number(release)
    if num.lower() == "initiative":
        return ("astrid-initiative-lead",)
    return (f"release-{num}-lead", "h3-lead")

def render(findings: list[Finding]) -> str:
    if not findings:
        return "health: no findings"
    lines, order = [], list(SIGNALS)
    for name in order:
        group = [f for f in findings if f.signal == name]
        if group:
            lines.append(f"{name} ({len(group)}): {SIGNALS[name].__doc__.strip().splitlines()[0]}")
            if name == "progress":
                # Show the oldest miss first without burying a quiet lane in
                # hundreds of findings from a single large release report.
                subjects = {}
                for item in group:
                    subjects.setdefault(item.subject, []).append(item)
                group = []
                for subject, items in subjects.items():
                    items.sort(key=lambda f: "missed deadline" not in f.detail)
                    group += items[:3]
                    if len(items) > 3:
                        group.append(Finding(name, subject, f"{len(items) - 3} more findings, use --json for all"))
            lines += [f"  - {f.subject}: {f.detail}" + (f" [{', '.join(f.refs)}]" if f.refs else "") for f in group]
    return "\n".join(lines)


def main(args) -> int:
    only = [s.strip() for s in args.only.split(",")] if args.only else None
    unknown = set(only or ()) - set(SIGNALS)
    if unknown:
        print(f"unknown signal(s): {', '.join(sorted(unknown))}; choose from {', '.join(SIGNALS)}")
        return 2
    args.release = release_number(args.release)
    needs_boards = not only or bool(set(only) & BOARD_SIGNALS)
    boards = health_boards(args.release) if needs_boards else []
    if needs_boards and not boards:
        # Reading no board finds nothing to report; that must never pass as "no findings"
        # (`health release-17` read zero boards all of 7 Dec 2026).
        print(f"health: no boards found for release {args.release}; nothing was checked")
        return 1
    # Three days, so an ask to the Lead stays visible until the Lead answers it (LEAD_ASK_HOURS).
    posts = collect(args.release, days=LEAD_ASK_HOURS / 24, boards=boards) if needs_boards else []
    flags_since = datetime.fromisoformat(args.flags_since.replace("Z", "+00:00")) if args.flags_since else None
    closed_since = datetime.fromisoformat(args.closed_since.replace("Z", "+00:00")) if getattr(args, "closed_since", None) else None
    ctx = Context(args.release, datetime.now(timezone.utc), posts, ROOT, args.hours, flags_since, closed_since,
                  lead_names(args.release))
    from boards import declared_run
    ctx.board_runs = {board["number"]: declared_run(board) for board in boards}
    found = run(ctx, only)
    print(json.dumps([asdict(f) for f in found], indent=2) if args.json else render(found))
    if any(f.signal == "untriaged" and f.subject == "unknown" for f in found):
        return 1
    return 0
