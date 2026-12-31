"""`task flow`: one read-only throughput view per dispatcher lane.

Everything comes from the typed mailbox posts already on each plan board (GitHub's own
`created_at`, the header and the otto markers) and from the plan rows `task ready` reads. No new
record is written or needed. `flow_stats` is pure: posts and a clock in, numbers out.
"""
import re
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

WORKING = ("unstarted", "active", "resume admitted")
IDLE_HELD = ("blocked", "stale", "nudged", "blocked, reply waiting")
WAITING_REPLY = ("blocked, reply waiting", "resume waiting")
PROOF = ("proof", "resume waiting")
_MERGED = re.compile(r"(?m)^MERGED (\S+)")
# A `chat: <route>:<id>` token anywhere in a post body ("…start: chat: x:<id>", "chat: https://…").
_CHAT_LINK = re.compile(r"https://chatgpt\.com/c/[A-Za-z0-9-]+")
_CHAT_TOKEN = re.compile(r"\bchat:[ \t]*[A-Za-z][A-Za-z0-9+.-]*:\S+")
_ACCOUNT_CAP = re.compile(r"\*\*ChatGPT account:\*\*.*?\bat most (\d+) open writers", re.I)


def flow_stats(posts, plan, orchestrators, now, hours=24, pushes=None, done=(), *, states=None):
    """Counts, last events and durations for one plan board's posts, as of `now`.

    Only cards with a RESERVATION on the board count. `starts` and the other counters cover the
    last `hours`; `last_start` and `last_accept` look at the whole board. Durations are minutes:
    claim to the card's first READY-PROOF and last READY-PROOF to MERGED (cards accepted in the
    window), and how long each READY-PROOF posted in the window waited for an answer (a MERGED,
    RELEASE, orchestrator RESUME or a reply from someone else; still unanswered counts to `now`)."""
    from otto_dev import _dev_card_answer, _dev_holder_states, _dev_post_ids

    since = now - timedelta(hours=hours)

    def inside(at):
        return at is not None and since <= at <= now

    marker = re.compile(rf"(?m)^<!-- otto:plan:{plan}:task:(\S+?):holder:(\S+) -->$")
    tracked, proofs = {}, []
    out = {"started": 0, "proofs": 0, "accepted": 0, "released": 0, "blocked": 0, "answered": 0,
           "last_start": None, "last_accept": None, "claim_to_proof": [], "proof_to_merge": [],
           "proof_waits": [], "events": [], "start_at": {}}

    def event(at, card, what):
        if inside(at):
            out["events"].append({"at": at, "card": card, "what": what})

    def answer(entry, at):
        for proof in entry["proofs"]:
            if proof["answered"] is None:
                proof["answered"] = at

    for post in posts:
        body, kind, at = post["body"], post["kind"], post["at"]
        found = marker.search(body)
        if found and kind == "STATUS":
            tracked[found[1]] = {"holder": found[2], "claim": at, "ids": _dev_post_ids(post),
                                 "claimant": post["sender"], "started": False, "proofs": [], "stops": set()}
            out["start_at"].pop(found[1], None)  # A fresh claim starts unstarted.
            event(at, found[1], f"claimed by {found[2]}")
            continue
        if kind in ("RELEASE", "MERGED"):
            for card in [c for c in tracked if _dev_card_answer(kind, c).search(body)]:
                entry = tracked.pop(card)
                answer(entry, at)
                if kind == "RELEASE":
                    out["released"] += inside(at)
                    event(at, card, "released")
                    continue
                event(at, card, "merged")
                out["last_accept"] = {"at": at, "card": card, "holder": entry["holder"]}
                if inside(at):
                    out["accepted"] += 1
                    if entry["proofs"] and entry["claim"] and at:
                        first, last = entry["proofs"][0]["at"], entry["proofs"][-1]["at"]
                        if first:
                            out["claim_to_proof"].append((first - entry["claim"]).total_seconds() / 60)
                        if last:
                            out["proof_to_merge"].append((at - last).total_seconds() / 60)
            continue
        starts = _report_starts(post, tracked, orchestrators) if kind == "ACK" else set()
        for card, entry in tracked.items():
            if card in starts:
                # The start ACK names the chat; a dispatcher posts it, or (in a manager lane) the chat.
                entry["started"] = True
                out["last_start"] = {"at": at, "card": card, "holder": entry["holder"]}
                out["started"] += inside(at)
                out["start_at"][card] = at
                event(at, card, "started")
            elif post["sender"] == entry["holder"]:
                if kind == "READY-PROOF":
                    proof = {"at": at, "ids": _dev_post_ids(post), "answered": None}
                    entry["proofs"].append(proof)
                    proofs.append(proof)
                    out["proofs"] += inside(at)
                    entry["stops"] |= proof["ids"]
                    event(at, card, "READY-PROOF")
                elif kind == "BLOCKED":
                    out["blocked"] += inside(at)
                    entry["stops"] |= _dev_post_ids(post)
                    event(at, card, "BLOCKED")
            elif ((kind == "RESUME" and entry["holder"] in post["to"] and post["sender"] in orchestrators)
                  or any(post["reply_to"] in proof["ids"] for proof in entry["proofs"])
                  or (kind in ("RULING", "ANSWER") and post["reply_to"] in entry["stops"])):
                answer(entry, at)
                if post["sender"] in orchestrators and kind in ("RESUME", "RULING", "ANSWER"):
                    out["answered"] += inside(at)
                    event(at, card, f"{kind} from the orchestrator")
    out["proof_waits"] = [((proof["answered"] or now) - proof["at"]).total_seconds() / 60
                          for proof in proofs if proof["at"] and inside(proof["at"])]
    # A card whose row on main is closed holds no writer, whatever the board says.
    out["states"] = _report_states(
        states if states is not None else _dev_holder_states(posts, plan, orchestrators, now, pushes, done),
        out["start_at"], now, pushes)
    # A proof still waiting at the end of the window can predate the window.
    # Retain historical timings for flow, but only flag current, unanswered stops.
    pending = {state.get("ref") for state in out["states"] if state["state"] == "proof"}
    out["open_proof_waits"] = [(now - proof["at"]).total_seconds() / 60 for proof in proofs
                               if proof["at"] and proof["answered"] is None and proof["ids"] & pending]
    return out


# Typed handoff deltas, projected from posts the read already holds (no new request).
_VERDICT_LINE = re.compile(r"(?mi)^(?:\*\*)?(?:verdict:[ \t]*)?(?:\*\*)?(ACCEPT|HOLD)(?:\*\*)?[ \t]*[.!]?[ \t]*$")
_FIELD = r"(?m)^{name}:[ \t]*(\S.*?)[ \t]*$"


def _typed(post, name):
    """A `name: value` line of the post's own body (after its header), or empty."""
    found = re.search(_FIELD.format(name=name), post["body"].partition("\n\n")[2].replace("`", ""))
    return found[1] if found else ""


def _verdict(post):
    """`ACCEPT` or `HOLD` only when the post types it: an ACCEPT or HOLD post, or a REVIEW whose first
    body line or `Verdict:` line is exactly the verdict. Prose never decides."""
    if post["kind"] in ("ACCEPT", "HOLD"):
        return post["kind"]
    if post["kind"] != "REVIEW":
        return ""
    found = _VERDICT_LINE.search(post["body"].partition("\n\n")[2])
    return found[1].upper() if found else ""


def project_handoffs(posts, plan, *, since=None, workspace=""):
    """Typed handoff receipts (`board_progress.HANDOFF`'s fields) from one plan board's posts.

    Only a card with a RESERVATION on this board has receipts: the reservation closes its `dispatch`
    handoff; the holder's READY-PROOF opens a `decision` (a draft opens one only with an explicit `handoff:`
    line); the first typed ACCEPT or HOLD replying to a proof closes it; a typed `pause:` field of a BLOCKED
    post opens that card's pause. Times are the posts' own provider times, `ref` their own URL, and a post
    without a URL yields no receipt rather than an invented one. A reply chain is the reservation's comment id;
    nothing here reads prose for a time, a card or a verdict. `since` keeps receipts at or after it.
    """
    from otto_dev import _dev_post_ids

    marker = re.compile(rf"(?m)^<!-- otto:plan:{plan}:task:(\S+?):holder:(\S+) -->$")
    held, found = {}, []

    def add(post, card, stage, phase, **extra):
        if not post.get("url") or post["at"] is None:
            return
        found.append(dict(dict(
            task=f"task:{plan}/{card}", stage=stage, phase=phase, at=post["at"].strftime("%Y-%m-%dT%H:%M:%SZ"),
            ref=post["url"], actor=post["from"] or post["sender"], run="", chain=held[card]["chain"], head="",
            pause="", after="", deadline="", qualifies=True, verified=True, workspace=workspace), **extra))

    for post in posts:
        reserved = marker.search(post["body"])
        if reserved and post["kind"] == "STATUS":
            held[reserved[1]] = {"holder": reserved[2], "chain": post["id"], "ids": _dev_post_ids(post),
                                 "proofs": set()}
            add(post, reserved[1], "dispatch", "close")
            continue
        for card, entry in held.items():
            if post["sender"] == entry["holder"] and post["kind"] == "READY-PROOF":
                entry["proofs"] |= _dev_post_ids(post)
                add(post, card, "decision", "open", **{"head": _typed(post, "head")})
                if _typed(post, "draft") and not _typed(post, "handoff"):
                    found[-1]["qualifies"] = False
            elif post["sender"] == entry["holder"] and post["kind"] == "BLOCKED" and _typed(post, "pause") in (
                    "dependency", "authorization", "custody", "deferral", "gpu", "review"):
                add(post, card, "decision" if entry["proofs"] else "dispatch", "pause", pause=_typed(post, "pause"))
            elif post["reply_to"] in entry["proofs"] and _verdict(post):
                add(post, card, "decision", "close")
    return [item for item in found if since is None or item["at"] >= since.strftime("%Y-%m-%dT%H:%M:%SZ")]


def _span(seconds):
    hours, rest = divmod(int(seconds), 3600)
    return f"{hours}:{rest // 60:02d}:{rest % 60:02d}"


def _moment(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def handoff_clocks(receipts, now=None):
    """Per task and stage, what the reported receipts prove, as `(task, stage, text)` rows.

    A closed handoff reads `<h:mm:ss>` from its opening (its `after` where a conditional order stated one) to
    its exit; an open one reads `open <h:mm:ss>` to `now` when given. Anything else is `unknown` and says what
    is missing: a half pair, an unverified or unqualified opening, or a receipt the board did not project is
    never turned into a number. These are reported projections, not an independent verification."""
    rows = []
    for task in sorted({item["task"] for item in receipts}):
        for stage in ("dispatch", "decision"):
            mine = [item for item in receipts if item["task"] == task and item["stage"] == stage]
            opens = sorted((i for i in mine if i["phase"] == "open" and i["qualifies"]), key=lambda i: i["at"])
            exits = sorted((i for i in mine if i["phase"] == "close"), key=lambda i: i["at"])
            if not opens and not exits:
                continue
            opened = next((i for i in opens if i["verified"]), None)
            exit_ = next((i for i in exits if i["verified"]
                          and (opened is None or i["at"] >= (opened["after"] or opened["at"]))
                          and not (opened and i["chain"] and opened["chain"] and i["chain"] != opened["chain"])), None)
            if opened is None:
                text = "unknown (no verified opening projected)"
            else:
                start = _moment(opened["after"] or opened["at"])
                if exit_ is not None:
                    text = (f"{_span((_moment(exit_['at']) - start).total_seconds())} "
                            f"({'released' if opened['after'] else 'opened'} {opened['after'] or opened['at']} "
                            f"-> exit {exit_['at']})")
                elif now is not None:
                    text = f"open {_span(max(0, (now - start).total_seconds()))} (no exit projected)"
                else:
                    text = "unknown (no exit projected)"
            rows.append((task, stage, text))
    return rows


def _strict_start(post, entry):
    """The start ACK admission reads: a reply to the card's RESERVATION naming its chat on a
    `chat:` line or as a ChatGPT link."""
    return (post["reply_to"] in entry["ids"]
            and bool(re.search(r"(?m)^chat:", post["body"]) or _CHAT_LINK.search(post["body"])))


def _from_lane(post, entry, orchestrators):
    """Whether the lane wrote this post: the card's holder, whoever posted its RESERVATION (the
    lane's dispatcher) or a lane orchestrator. A Claude Cloud dispatcher or orchestrator posts under its
    raw session ID with its name in `from` (#2696: dependable-orchestrator claimed QJ-1 by name and
    acknowledged its start from its session), so `from` counts when it names one of those."""
    from otto_dev import _dev_posted_by

    lane = set(orchestrators) | {entry["claimant"]}
    return _dev_posted_by(post, entry["holder"], orchestrators) or post["sender"] in lane or post.get("from") in lane


def _names(text, word):
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text) is not None


def _report_starts(post, tracked, orchestrators):
    """The unstarted cards an ACK starts, for this read-only report only.

    The strict start (`_strict_start`) is tried first. Failing that, an ACK from the lane whose
    message carries a `chat: <route>:<id>` token anywhere, even with no reply_to, starts the card
    it names; with no card named, the one unstarted card of the holder it names (#2696: dependable's
    start ACKs carry `reply_to: none`; h3 writes "…start: chat: x:<id>" mid-line). Admission,
    `task claim`, `task accept` and the dispatcher relay keep reading only the strict form
    (`_dev_holder_states`)."""
    waiting = {card: entry for card, entry in tracked.items() if not entry["started"]}
    strict = {card for card, entry in waiting.items() if _strict_start(post, entry)}
    if strict:
        return strict
    text = post["body"].partition("\n\n")[2]
    if not _CHAT_TOKEN.search(text):
        return set()
    lane = {card: entry for card, entry in waiting.items() if _from_lane(post, entry, orchestrators)}
    named = {card for card in lane if _names(text, card)}
    if named:
        return named
    by_holder = {card for card, entry in lane.items() if _names(text, entry["holder"])}
    return by_holder if len(by_holder) == 1 else set()


def _report_states(states, start_at, now, pushes=None):
    """Holder states as this report shows them: a card the shared reader calls unstarted, but
    whose start `_report_starts` found, shows active (stale after an hour with no start, board
    activity or push to its task branch). Both are open states, so the lane's open count and free
    slots do not change."""
    from otto_dev import _DEV_STALE_MINUTES

    shown = []
    for state in states:
        at = start_at.get(state["card"])
        if state["state"] == "unstarted" and at is not None:
            last = max(filter(None, [at, state.get("at"), (pushes or {}).get(state["card"])]))
            stale = now and (now - last).total_seconds() > _DEV_STALE_MINUTES * 60
            state = dict(state, state="stale" if stale else "active")
        shown.append(state)
    return shown


def _group(states, names):
    return sum(state["state"] in names for state in states)


def _minutes(value):
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _ago(event, now):
    if not event or not event["at"]:
        return "none"
    return f"{_minutes((now - event['at']).total_seconds() / 60)} min ago ({event['card']} by {event['holder']})"


def _median(values):
    return _minutes(statistics.median(values)) if values else "n/a"


def _ready_candidates(workspace, number, ctx, held_cards, line, hand=None):
    """The READY cards of plan `number` that `task ready --free` would offer: not held, not a
    two-repository card the Dispatcher line leaves out, with no open RESERVATION on the board.
    With `hand`, a list, the cards waiting only on a prose condition the orchestrator has not
    confirmed are appended to it, so an empty queue can name them."""
    from otto_dev import (_DEV_EVERY_TWO_REPOSITORY, _dev_board, _dev_card_repositories,
                          _dev_open_reservation, _dev_task_ready_lines)

    cards = []
    for ready in _dev_task_ready_lines(workspace, SimpleNamespace(plan=str(number), posts=ctx.posts)):
        unconfirmed = re.match(r"CHECK (\S+): check by hand: ", ready)
        if unconfirmed and hand is not None and (number, unconfirmed[1]) not in held_cards:
            hand.append(unconfirmed[1])
        card = re.fullmatch(r"READY (\S+)", ready)
        if not card or (number, card[1]) in held_cards:
            continue
        row = next(r for r in ctx.rows if r.task_id == card[1])
        repositories = _dev_card_repositories(row)
        if len(repositories) > 1 and not (_DEV_EVERY_TWO_REPOSITORY.search(line)
                                          or re.search(rf"\b{re.escape(card[1])}\b", line)):
            continue
        if not _dev_open_reservation(ctx, _dev_board(ctx), card[1]):
            cards.append(card[1])
    return cards


def lane_flow(workspace, name, text, now, hours):
    """Numbers for one lane brief: per plan from `flow_stats`, plus ready cards and cap."""
    from otto_dev import (_DEV_OPEN_STATES, _DevBoardError, _dev_is_ember_holder, _dev_lane_limits,
                          _dev_plan_holders, _dev_role_ids)

    plans, cap, _per_tick, line = _dev_lane_limits(text)
    per_plan, lane = {}, {"states": [], "ready": 0, "started": 0, "proofs": 0, "accepted": 0, "released": 0,
                          "claim_to_proof": [], "proof_to_merge": [], "proof_waits": [],
                          "last_start": None, "last_accept": None}
    lane["blocked"] = lane["answered"] = 0
    # A listed plan not yet activated has no board: skipped, and flagged once for its owner.
    from otto_dev import _dev_split_active_plans
    plans, lane["inactive"] = _dev_split_active_plans(workspace, plans)
    for number in plans:
        # Share admission's holder reader. It checks pushes only for outstanding
        # reservations, recognizes Lead replies and supplies the same board snapshot.
        try:
            ctx, states = _dev_plan_holders(workspace, number, now)
        except _DevBoardError as error:
            # One plan's unresolved board must not blank the report: that plan is shown
            # uncounted, with the reason, and the lane's other plans still count.
            stats = flow_stats([], number, set(), now, hours, states=[])
            per_plan[number] = dict(stats, ready=0, board_error=str(error))
            continue
        orchestrators = _dev_role_ids(workspace, ctx, "orchestrator")
        if not ctx.lane:
            orchestrators = orchestrators | _dev_role_ids(workspace, ctx, "manager")
        stats = flow_stats(ctx.posts, ctx.number, orchestrators, now, hours, getattr(ctx, "pushes", None),
                           states=states)
        lane.setdefault("handoffs", []).extend(project_handoffs(ctx.posts, ctx.number))
        held = {(number, state["card"]) for state in stats["states"]}
        hand = []
        stats["ready"] = len(_ready_candidates(workspace, number, ctx, held, line, hand))
        lane.setdefault("hand", []).extend(hand)
        per_plan[number] = stats
        lane["states"] += stats["states"]
        lane["ready"] += stats["ready"]
        for key in ("started", "proofs", "accepted", "released", "blocked", "answered"):
            lane[key] += stats[key]
        for key in ("claim_to_proof", "proof_to_merge", "proof_waits"):
            lane[key] += stats[key]
        for key in ("last_start", "last_accept"):
            if stats[key] and (not lane[key] or (stats[key]["at"] and stats[key]["at"] > lane[key]["at"])):
                lane[key] = stats[key]
    lane.update(name=name, cap=cap, plans=per_plan)
    # Open writers as admission counts them (`_DEV_OPEN_STATES`): a blocked chat waits on an answer
    # and holds no slot.
    writers = [state for state in lane["states"] if state["state"] in _DEV_OPEN_STATES]
    lane["ember"] = sum(_dev_is_ember_holder(state["holder"]) for state in writers)
    lane["open"] = len(writers) - lane["ember"]
    # No cap (None): every ready card could start, so free slots reach the ready count.
    lane["free"] = lane["ready"] if cap is None else max(0, cap - lane["open"])
    return lane


def _counts(states):
    return (f"working {_group(states, WORKING)}, idle-held {_group(states, IDLE_HELD)}, "
            f"proof {_group(states, PROOF)}")


def render_lane(lane, now, hours):
    flag = "  IDLE SLOTS" if lane["free"] > 0 and lane["ready"] > 0 else ""
    per_plan = ", ".join(f"{plan}: {'?' if stats.get('board_error') else stats['ready']}"
                         for plan, stats in lane["plans"].items())
    lines = [f"lane {lane['name']}",
             f"  working {_group(lane['states'], WORKING)} (unstarted {_group(lane['states'], ('unstarted',))}, "
             f"active {_group(lane['states'], ('active',))}, "
             f"resume admitted {_group(lane['states'], ('resume admitted',))}); "
             f"idle-held {_group(lane['states'], IDLE_HELD)} (blocked {_group(lane['states'], ('blocked',))}, "
             f"blocked, reply waiting {_group(lane['states'], ('blocked, reply waiting',))}, "
             f"stale {_group(lane['states'], ('stale',))}, nudged {_group(lane['states'], ('nudged',))}); "
             f"proof {_group(lane['states'], PROOF)} (proof {_group(lane['states'], ('proof',))}, "
             f"resume waiting {_group(lane['states'], ('resume waiting',))}); "
             f"cap {lane['cap'] if lane['cap'] is not None else 'no cap'}",
             f"  ready {lane['ready']} ({per_plan}); free now {lane['free']}{flag}",
             f"  last start {_ago(lane['last_start'], now)}; last accept {_ago(lane['last_accept'], now)}",
             f"  last {hours}h: started {lane['started']}, proofs {lane['proofs']}, "
             f"accepted {lane['accepted']}, released {lane['released']}",
             f"  median minutes: claim to READY-PROOF {_median(lane['claim_to_proof'])}, "
             f"READY-PROOF to MERGED {_median(lane['proof_to_merge'])}, "
             f"READY-PROOF to answer or now {_median(lane['proof_waits'])}"]
    for plan, stats in lane["plans"].items():
        if stats.get("board_error"):
            lines.append(f"  plan {plan}: board unresolved, not counted ({stats['board_error']})")
            continue
        lines.append(f"  plan {plan}: {_counts(stats['states'])}, ready {stats['ready']}, started {stats['started']}, "
                     f"proofs {stats['proofs']}, accepted {stats['accepted']}, released {stats['released']}")
    if lane.get("ember"):
        lines.append(f"  ember running {lane['ember']} (outside ChatGPT cap)")
    # Receipts the plan boards already hold, in the STATUS delta format: reported, not independently verified.
    since = now - timedelta(hours=hours) if now is not None else None
    fresh = [item for item in lane.get("handoffs", ()) if since is None or _moment(item["at"]) >= since]
    if fresh:
        from board_progress import render_handoff

        lines.append("  handoffs (reported projection, not independently verified; the order is yours to add):")
        lines += [f"    {task} {stage}: {text}" for task, stage, text in handoff_clocks(lane["handoffs"], now)]
        lines += [f"    {render_handoff(**item)}" for item in fresh]
    return lines


def current_release(workspace):
    """The lowest Draft release page newer than the newest Final one (else the newest page)."""
    from workspace import get_workspace

    folder = workspace.root / get_workspace().relative_path("releases")
    state = {}
    for page in folder.glob("*.md"):
        if page.stem.isdigit():
            found = re.search(r"(?m)^\*\*State:\*\*\s*(\w+)", page.read_text(encoding="utf-8"))
            state[int(page.stem)] = found[1].lower() if found else ""
    if not state:
        raise ValueError("no release pages found")
    final = max((n for n, s in state.items() if s in ("final", "released")), default=0)
    return min((n for n, s in state.items() if s == "draft" and n > final), default=max(state))


def _dispatcher_briefs(workspace):
    """Yield each dispatcher brief once, with all releases listed in its header."""
    from workspace import get_workspace

    folder = get_workspace().relative_path("releases").as_posix()
    for path in sorted(workspace.root.glob(f"{folder}/*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        header = re.search(r"(?m)^\*\*Releases:\*\*\s*(.*)$", text)
        numbers = re.findall(r"\d+", header[1]) if header else []
        if numbers and re.search(r"(?m)^[-*]\s+\*\*(?:Deployer|Dispatcher):\*\*", text):
            yield path.relative_to(workspace.root), text, numbers


_deployer_briefs = _dispatcher_briefs


def lane_briefs(workspace, release):
    """Root-relative lane briefs that list `release` in their Releases header and have a Dispatcher line."""
    return [(path, text) for path, text, numbers in _dispatcher_briefs(workspace) if str(release) in numbers]


def account_cap(workspace, release):
    """The release page's `**ChatGPT account:**` open-writer cap, or None."""
    from workspace import get_workspace

    page = workspace.root / get_workspace().relative_path("releases") / f"{release}.md"
    found = _ACCOUNT_CAP.search(page.read_text(encoding="utf-8")) if page.is_file() else None
    return int(found[1]) if found else None


def task_flow_lines(workspace, args):
    # Share one read-once scope with every nested task-ready query.
    from otto_dev import _dev_reads_once

    with _dev_reads_once():
        return _task_flow_lines(workspace, args)


def _task_flow_lines(workspace, args):
    now = getattr(args, "now", None) or datetime.now(timezone.utc)
    hours = getattr(args, "hours", None) or 24
    release = getattr(args, "release", None) or current_release(workspace)
    if getattr(args, "lane", None):
        from otto_dev import _dev_read
        from workspace import get_workspace

        path = Path(args.lane)
        if not (workspace.root / path).is_file():
            folder = get_workspace().relative_path("releases").as_posix()
            found = sorted(workspace.root.glob(f"{folder}/*/briefs/{args.lane}.md"))
            if len(found) != 1:
                raise ValueError(f"lane brief {args.lane!r} not found")
            path = found[0].relative_to(workspace.root)
        briefs = [(path, _dev_read(workspace, path))]
    else:
        briefs = lane_briefs(workspace, release)
        if not briefs:
            raise ValueError(f"no lane brief with a Dispatcher line lists release {release}")
    lines, lanes = [], []
    for path, text in briefs:
        lane = lane_flow(workspace, path.stem, text, now, hours)
        lanes.append(lane)
        lines += render_lane(lane, now, hours)
    opens = sum(lane["open"] for lane in lanes)
    total = (f"total: {len(lanes)} lane(s), open {opens}, ready {sum(lane['ready'] for lane in lanes)}, "
             f"started {sum(lane['started'] for lane in lanes)}, accepted {sum(lane['accepted'] for lane in lanes)} "
             f"in {hours}h")
    cap = account_cap(workspace, release)
    if cap is not None:
        total += f"; account cap {cap}, account open {opens}"
    return lines + [total]


# `task pulse`: what happened in a window, at release, lane and plan level, with red flags.
PULSE_KEYS = ("started", "proofs", "accepted", "blocked", "answered", "released")
PROOF_OVERDUE, BLOCK_OVERDUE = 60, 60


def _pulse_counts(item):
    return ", ".join(f"{key} {item[key]}" for key in PULSE_KEYS)


def lane_flags(lane, hours):
    """The lane's red flags: each names a fault to find this hour, not a number to admire, and
    ends with who clears it and how (Lead, 8 Dec 2026: flags without an owner repeated for hours)."""
    # Synthetic lane reports can omit per-plan stats.
    plans = {"plans": {}, **lane}["plans"]
    flags = []
    if lane.get("inactive"):
        from otto_dev import _dev_inactive_plan_flag
        flags.append(_dev_inactive_plan_flag(lane["inactive"]))
        if not plans:
            return flags
    for plan, stats in plans.items():
        if stats.get("board_error"):
            flags.append(f"BOARD UNRESOLVED: plan {plan} ({stats['board_error']}) — orchestrator: record "
                         "exactly one board link for it, or remove it from the lane")
    if lane["cap"] is not None and lane["open"] > lane["cap"]:
        flags.append(f"OVER CAP: {lane['open']} open of {lane['cap']} — orchestrator: reconcile holders and confirm stopped writers before release")
    if lane["free"] > 0 and lane["ready"] > 0 and lane["started"] == 0:
        flags.append(f"IDLE SLOTS: {lane['free']} free and {lane['ready']} ready, but nothing started in {hours}h "
                     "— orchestrator: check authority, holds and last pass, then escalate repeated failures")
    held = len(lane["states"])
    if held and lane["accepted"] == 0:
        flags.append(f"NO CLOSE: {held} held, none accepted in {hours}h — orchestrator: answer every proof "
                     "and BLOCKED this tick (steps 2 and 3)")
    waiting = [wait for stats in plans.values()
               for wait in stats.get("open_proof_waits", []) if wait > PROOF_OVERDUE]
    if waiting:
        flags.append(f"PROOF WAITING: {len(waiting)} READY-PROOF(s) unanswered over {PROOF_OVERDUE} min "
                     "— orchestrator: inspect each proof and use the lane’s recovery procedure")
    stale = [state["card"] for state in lane["states"] if state["state"] in ("stale", "nudged")]
    if stale:
        flags.append(f"SILENT CHATS: {', '.join(stale)} — orchestrator: verify holder liveness and preserve work before any replacement")
    pending = [state["card"] for state in lane["states"] if state["state"] in WAITING_REPLY]
    if pending:
        flags.append(f"RESUME WAITING: {', '.join(pending)} — orchestrator: verify delivery or reconcile one-shot holders "
                     "before a retry")
    elif lane["ready"] == 0 and lane["free"] > 0:
        hand = lane.get("hand") or []
        flags.append("EMPTY QUEUE: no READY card for a free slot"
                     + (f"; waiting only on a hand check: {', '.join(hand)}" if hand else "")
                     + " — orchestrator: card check (step 4)"
                     + ("; rewrite each prose condition into card ids, or confirm it with "
                        "`checked by hand (...)` in its Depends cell" if hand else ""))
    return flags


def _pulse_cards(plans):
    """Summarize distinct plan/card IDs before truncating the event log for display."""
    starts, accepted, missing = [], [], []
    for plan, stats in plans.items():
        if stats.get("board_error"):
            missing.append(str(plan))
            continue
        for event in stats["events"]:
            card = f"{plan}/{event['card']}"
            if event["what"] == "started":
                starts.append(card)
            elif event["what"] == "merged":
                accepted.append(card)

    def label(cards):
        return f"{len(cards)} ({', '.join(cards)})" if cards else "0"

    unique = dict.fromkeys(starts)
    coverage = f"partial, unknown plans {', '.join(missing)}" if missing else "active plans"
    return (f"  distinct cards ({coverage}): started {label(unique)}, "
            f"repeat starts {len(starts) - len(unique)}, accepted {label(dict.fromkeys(accepted))}")


def render_pulse(lanes, now, hours, cap=None, events=12, lead_flags=()):
    """Release, then each lane, then each plan: counts for the window, flags, and the plan's events."""
    def at(value):
        return value.strftime("%H:%M") if value else "--:--"

    total = {key: sum(lane[key] for lane in lanes) for key in PULSE_KEYS}
    opens = sum(lane["open"] for lane in lanes)
    since = now - timedelta(hours=hours)
    lines = [f"pulse {at(since)}-{at(now)}Z ({hours}h)",
             f"release: {_pulse_counts(total)}; open {opens}" + (f" of {cap}" if cap is not None else "")
             + f", ready {sum(lane['ready'] for lane in lanes)}"]
    flagged = [(lane["name"], flag) for lane in lanes for flag in lane_flags(lane, hours)]
    if cap is not None and opens > cap:
        lines.append(f"  FLAG over the account cap: {opens} open of {cap}")
    lines += [f"  FLAG {name}: {flag}" for name, flag in flagged]
    lines += [f"  FLAG Lead: {flag}" for flag in lead_flags]
    for lane in lanes:
        lines.append(f"lane {lane['name']}: {_pulse_counts(lane)}; open {lane['open']} of "
                     f"{lane['cap'] if lane['cap'] is not None else 'no cap'}, "
                     f"ready {lane['ready']}; median proof to merge {_median(lane['proof_to_merge'])} min")
        lines.append(_pulse_cards(lane["plans"]))
        if lane.get("ember"):
            lines.append(f"  ember running {lane['ember']} (outside ChatGPT cap)")
        for plan, stats in lane["plans"].items():
            if stats.get("board_error"):
                lines.append(f"  plan {plan}: board unresolved, not counted ({stats['board_error']})")
                continue
            held = ", ".join(f"{state['card']} {state['state']}" for state in stats["states"]) or "none"
            lines.append(f"  plan {plan}: {_pulse_counts(stats)}; ready {stats['ready']}; held: {held}")
            happened = sorted(stats["events"], key=lambda item: item["at"])
            for item in happened[-events:]:
                lines.append(f"    {at(item['at'])} {item['card']} {item['what']}")
            if len(happened) > events:
                lines.append(f"    ({len(happened) - events} earlier)")
    return lines


def task_pulse_lines(workspace, args):
    # Pulse reads the same lane evidence as flow, under one read-once scope.
    from otto_dev import _dev_reads_once

    with _dev_reads_once():
        return _task_pulse_lines(workspace, args)


def _task_pulse_lines(workspace, args):
    now = getattr(args, "now", None) or datetime.now(timezone.utc)
    hours = getattr(args, "hours", None) or 3
    requested = getattr(args, "release", None)
    release = requested if requested is not None else current_release(workspace)
    lane = getattr(args, "lane", None)
    if lane:
        matches = [(path, text, numbers) for path, text, numbers in _dispatcher_briefs(workspace)
                   if lane in (path.stem, path.as_posix()) and (requested is None or str(requested) in numbers)]
        if not matches:
            scope = f" for release {requested}" if requested is not None else ""
            raise ValueError(f"lane brief {lane!r} with a Dispatcher line not found{scope}")
        if len(matches) > 1:
            raise ValueError(f"ambiguous lane {lane!r}. Use a root-relative brief path")
        path, text, numbers = matches[0]
        # Continuing lanes keep the current release's cap when listed, otherwise use their first release.
        if str(release) not in numbers:
            release = numbers[0]
        briefs = [(path, text)]
    else:
        briefs = lane_briefs(workspace, release)
        if not briefs:
            raise ValueError(f"no lane brief with a Dispatcher line lists release {release}")
    lanes = [lane_flow(workspace, path.stem, text, now, hours) for path, text in briefs]
    lead_flags = []
    if not lane:
        # The Lead's own obligations: release contributions unplaced or waiting on its by-id gate.
        import release_contributions
        try:
            lead_flags = release_contributions.flags(release_contributions.collect(int(release), workspace.root, now), now)
        except Exception as exc:  # an unreadable list must show, never pass as "no contributions"
            lead_flags = [f"CONTRIBUTIONS UNREAD: {exc}"]
    return render_pulse(lanes, now, hours, account_cap(workspace, release), lead_flags=lead_flags)
