"""`task flow`: one read-only throughput view per deployer lane.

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
IDLE_HELD = ("blocked", "stale", "nudged")
PROOF = ("proof", "resume waiting")
_MERGED = re.compile(r"(?m)^MERGED (\S+)")
_ACCOUNT_CAP = re.compile(r"\*\*ChatGPT account:\*\*.*?\bat most (\d+) open writers", re.I)


def flow_stats(posts, plan, orchestrators, now, hours=24, pushes=None):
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
    out = {"started": 0, "proofs": 0, "accepted": 0, "released": 0, "last_start": None,
           "last_accept": None, "claim_to_proof": [], "proof_to_merge": [], "proof_waits": []}

    def answer(entry, at):
        for proof in entry["proofs"]:
            if proof["answered"] is None:
                proof["answered"] = at

    for post in posts:
        body, kind, at = post["body"], post["kind"], post["at"]
        found = marker.search(body)
        if found and kind == "STATUS":
            tracked[found[1]] = {"holder": found[2], "claim": at, "ids": _dev_post_ids(post),
                                 "started": False, "proofs": []}
            continue
        if kind in ("RELEASE", "MERGED"):
            for card in [c for c in tracked if _dev_card_answer(kind, c).search(body)]:
                entry = tracked.pop(card)
                answer(entry, at)
                if kind == "RELEASE":
                    out["released"] += inside(at)
                    continue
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
        for card, entry in tracked.items():
            if post["sender"] == entry["holder"]:
                if kind == "READY-PROOF":
                    proof = {"at": at, "ids": _dev_post_ids(post), "answered": None}
                    entry["proofs"].append(proof)
                    proofs.append(proof)
                    out["proofs"] += inside(at)
            elif (kind == "ACK" and not entry["started"] and post["reply_to"] in entry["ids"]
                  and (re.search(r"(?m)^chat:", body) or re.search(r"https://chatgpt\.com/c/[A-Za-z0-9-]+", body))):
                entry["started"] = True
                out["last_start"] = {"at": at, "card": card, "holder": entry["holder"]}
                out["started"] += inside(at)
            elif ((kind == "RESUME" and entry["holder"] in post["to"] and post["sender"] in orchestrators)
                  or any(post["reply_to"] in proof["ids"] for proof in entry["proofs"])):
                answer(entry, at)
    out["proof_waits"] = [((proof["answered"] or now) - proof["at"]).total_seconds() / 60
                          for proof in proofs if proof["at"] and inside(proof["at"])]
    out["states"] = _dev_holder_states(posts, plan, orchestrators, now, pushes)
    return out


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


def _ready_candidates(workspace, number, ctx, held_cards, line):
    """The READY cards of plan `number` that `task ready --free` would offer: not held, not a
    two-repository card the Deployer line leaves out, with no open RESERVATION on the board."""
    from otto_dev import (_DEV_REPOSITORIES, _dev_board, _dev_open_reservation, _dev_task_ready_lines)

    cards = []
    for ready in _dev_task_ready_lines(workspace, SimpleNamespace(plan=str(number))):
        card = re.fullmatch(r"READY (\S+)", ready)
        if not card or (number, card[1]) in held_cards:
            continue
        row = next(r for r in ctx.rows if r.task_id == card[1])
        repositories = set(_DEV_REPOSITORIES.findall(f"{row.outcome} {row.scope}"))
        if len(repositories) > 1 and not re.search(rf"\b{re.escape(card[1])}\b", line):
            continue
        if not _dev_open_reservation(ctx, _dev_board(ctx), card[1]):
            cards.append(card[1])
    return cards


def lane_flow(workspace, name, text, now, hours):
    """Numbers for one lane brief: per plan from `flow_stats`, plus ready cards and cap."""
    from otto_dev import (_dev_board, _dev_board_posts, _dev_branch_push, _dev_comments,
                          _dev_context, _dev_lane_limits, _dev_push_repositories, _dev_role_ids)

    plans, cap, _per_tick, line = _dev_lane_limits(text)
    per_plan, lane = {}, {"states": [], "ready": 0, "started": 0, "proofs": 0, "accepted": 0, "released": 0,
                          "claim_to_proof": [], "proof_to_merge": [], "proof_waits": [],
                          "last_start": None, "last_accept": None}
    for number in plans:
        ctx = _dev_context(workspace, SimpleNamespace(plan=str(number)))
        board = _dev_board(ctx)
        orchestrators = _dev_role_ids(workspace, ctx, "orchestrator")
        if not ctx.lane:
            orchestrators = orchestrators | _dev_role_ids(workspace, ctx, "manager")
        posts = _dev_board_posts(_dev_comments(ctx, board))
        reserved = {m[1] for post in posts if post["kind"] == "STATUS"
                    for m in [re.search(rf"(?m)^<!-- otto:plan:{ctx.number}:task:(\S+?):holder:\S+ -->$",
                                        post["body"])] if m}
        repositories = _dev_push_repositories(ctx)
        pushes = {card: push for card in reserved if (push := _dev_branch_push(ctx, card, repositories))}
        stats = flow_stats(posts, ctx.number, orchestrators, now, hours, pushes)
        held = {(number, state["card"]) for state in stats["states"]}
        stats["ready"] = len(_ready_candidates(workspace, number, ctx, held, line))
        per_plan[number] = stats
        lane["states"] += stats["states"]
        lane["ready"] += stats["ready"]
        for key in ("started", "proofs", "accepted", "released"):
            lane[key] += stats[key]
        for key in ("claim_to_proof", "proof_to_merge", "proof_waits"):
            lane[key] += stats[key]
        for key in ("last_start", "last_accept"):
            if stats[key] and (not lane[key] or (stats[key]["at"] and stats[key]["at"] > lane[key]["at"])):
                lane[key] = stats[key]
    lane.update(name=name, cap=cap, plans=per_plan)
    # Open writers as admission counts them (`_DEV_OPEN_STATES`): a blocked chat waits on an answer
    # and holds no slot.
    from otto_dev import _DEV_OPEN_STATES
    lane["open"] = sum(state["state"] in _DEV_OPEN_STATES for state in lane["states"])
    lane["free"] = max(0, cap - lane["open"])
    return lane


def _counts(states):
    return (f"working {_group(states, WORKING)}, idle-held {_group(states, IDLE_HELD)}, "
            f"proof {_group(states, PROOF)}")


def render_lane(lane, now, hours):
    flag = "  IDLE SLOTS" if lane["free"] > 0 and lane["ready"] > 0 else ""
    per_plan = ", ".join(f"{plan}: {stats['ready']}" for plan, stats in lane["plans"].items())
    lines = [f"lane {lane['name']}",
             f"  working {_group(lane['states'], WORKING)} (unstarted {_group(lane['states'], ('unstarted',))}, "
             f"active {_group(lane['states'], ('active',))}, "
             f"resume admitted {_group(lane['states'], ('resume admitted',))}); "
             f"idle-held {_group(lane['states'], IDLE_HELD)} (blocked {_group(lane['states'], ('blocked',))}, "
             f"stale {_group(lane['states'], ('stale',))}, nudged {_group(lane['states'], ('nudged',))}); "
             f"proof {_group(lane['states'], PROOF)} (proof {_group(lane['states'], ('proof',))}, "
             f"resume waiting {_group(lane['states'], ('resume waiting',))}); cap {lane['cap']}",
             f"  ready {lane['ready']} ({per_plan}); free now {lane['free']}{flag}",
             f"  last start {_ago(lane['last_start'], now)}; last accept {_ago(lane['last_accept'], now)}",
             f"  last {hours}h: started {lane['started']}, proofs {lane['proofs']}, "
             f"accepted {lane['accepted']}, released {lane['released']}",
             f"  median minutes: claim to READY-PROOF {_median(lane['claim_to_proof'])}, "
             f"READY-PROOF to MERGED {_median(lane['proof_to_merge'])}, "
             f"READY-PROOF unanswered {_median(lane['proof_waits'])}"]
    for plan, stats in lane["plans"].items():
        lines.append(f"  plan {plan}: {_counts(stats['states'])}, ready {stats['ready']}, started {stats['started']}, "
                     f"proofs {stats['proofs']}, accepted {stats['accepted']}, released {stats['released']}")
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
    final = max((n for n, s in state.items() if s == "final"), default=0)
    return min((n for n, s in state.items() if s == "draft" and n > final), default=max(state))


def lane_briefs(workspace, release):
    """Root-relative lane briefs that list `release` in their Releases header and have a Deployer line."""
    from workspace import get_workspace

    folder = get_workspace().relative_path("releases").as_posix()
    found = []
    for path in sorted(workspace.root.glob(f"{folder}/*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        header = re.search(r"(?m)^\*\*Releases:\*\*\s*(.*)$", text)
        numbers = re.findall(r"\d+", header[1]) if header else []
        if str(release) in numbers and re.search(r"(?m)^[-*]\s+\*\*Deployer:\*\*", text):
            found.append((path.relative_to(workspace.root), text))
    return found


def account_cap(workspace, release):
    """The release page's `**ChatGPT account:**` open-writer cap, or None."""
    from workspace import get_workspace

    page = workspace.root / get_workspace().relative_path("releases") / f"{release}.md"
    found = _ACCOUNT_CAP.search(page.read_text(encoding="utf-8")) if page.is_file() else None
    return int(found[1]) if found else None


def task_flow_lines(workspace, args):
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
            raise ValueError(f"no lane brief with a Deployer line lists release {release}")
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
