"""Dev's check-in adapter and read-only supervision of existing board receipts.

Otto owns the wire format. A reported result is a claim for a supervisor to
verify. Only the original task's events can establish its observed state.
"""
from __future__ import annotations

import os
import random
import re
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from otto.checkin import (blocker_identities, lint_checkin, parse_checkin,
                          parse_evidence, render_checkin)
from otto.comms import GATE_REFERENCE

HEADER = re.compile(r"^check-in:.*$", re.M)
NEXT = re.compile(r"( \| next=)(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)$")
UTC = r"\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?Z"
URL = r"https://[a-zA-Z0-9][a-zA-Z0-9.-]*/[^\s|]+"
LOOP = re.compile(
    rf"^LOOP: (\S+) \| (PENDING|VERIFIED_MOVING|RE_STALLED) \| owner=([^|\n]+?) "
    rf"\| receipt=({URL}) \| expect=([^|]+)@({UTC})$")
# Keep LOOP compatible with other readers. Retain the original deadline and
# explanation across board rollover or a lookback shorter than the commitment.
REVISION = re.compile(rf"^revised: (\S+) ({UTC}) (\S.*)$")
RESOLUTION = re.compile(rf"^resolved: (\S+) ({URL})$")
STAGES = {"diagnosed", "ready", "started", "implemented", "tested", "accepted", "integrated", "shipped"}


def instant(value):
    if not re.fullmatch(UTC, value):
        raise ValueError(f"expected a UTC timestamp ending in Z, got {value!r}")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def minute(value):
    return "none" if value == "none" else instant(value).strftime("%Y-%m-%dT%H:%MZ")


def report_line(text):
    """Repair only a seconds-bearing next instant. Never edit prose or evidence."""
    lines = HEADER.findall(text)
    if len(lines) != 1:
        raise ValueError("use exactly one check-in line")
    line = NEXT.sub(lambda m: m[1] + minute(m[2]), lines[0])
    fields = parse_checkin(line)
    if not fields:
        raise ValueError("invalid check-in line, use --slot, --state, --next and numeric --ack IDs")
    if fields["next"]:
        instant(fields["next"])
    return fields, line


def receipts(text):
    """Return one attributable result per task, stage and artifact."""
    evidence = parse_evidence(text)
    refs = set()
    for item in evidence["did-ref"]:
        parts = item.split()
        if len(parts) != 3 or parts[1] not in STAGES or not re.fullmatch(URL, parts[2]):
            raise ValueError("expected did-ref: <task> <stage> <https URL>")
        refs.add(tuple(parts))
    if len(refs) != len(evidence["did-ref"]):
        raise ValueError("duplicate did-ref for the same task, stage and artifact")
    if any(not GATE_REFERENCE.fullmatch(gate) for gate in evidence["gate"]):
        raise ValueError("gate: requires owner/repo#number, use ask: for other blockers")
    return refs


def prepare(text, *, slot=None, state=None, next_at=None, ack=None):
    """Generate a routine STATUS, or check an already composed one."""
    text = text.replace("\r\n", "\n").strip("\n")
    refs = receipts(text)
    blockers = blocker_identities(text)
    if len(set(blockers)) != len(blockers):
        raise ValueError("duplicate gate or ask")
    if slot is not None:
        if HEADER.search(text) or not state or not next_at or not re.fullmatch(r"[^\s|]+", slot):
            raise ValueError("supply --slot, --state and --next together without a hand-written check-in line")
        if ack is not None and not re.fullmatch(r"none|\d+(?:,\d+)*", ack):
            raise ValueError("--ack requires comma-separated numeric comment IDs or none")
        line = render_checkin(state=state, slot=slot, did=len(refs), blocked=len(blockers),
                              ack=[] if ack in (None, "none") else ack.split(","), next_at=minute(next_at))
        text = f"{line}\n{text}"
    fields, line = report_line(text)
    if not text.startswith("check-in:"):
        raise ValueError("put the terminal check-in line first, before any CLAIM or prose")
    text = line + text[len(text.splitlines()[0]):]
    problems = lint_checkin(text)
    if fields["did"] != len(refs):
        problems.append("did must equal distinct did-ref entries")
    if fields["blocked"] != len(blockers):
        problems.append("blocked must equal distinct gate and ask entries")
    if fields["state"] == "blocked" and not blockers:
        problems.append("name the gate or ask behind a blocked check-in")
    if fields["state"] == "idle" and refs:
        problems.append("idle cannot claim new work")
    if len(set(fields["ack"])) != len(fields["ack"]) or 0 in fields["ack"]:
        problems.append("use distinct positive comment IDs for ack")
    labels = re.findall(r"^(RIGHT|WRONG|NOW|LAST):[ \t]+\S", text, re.M)
    if labels != ["RIGHT", "WRONG", "NOW", "LAST"]:
        problems.append("supply RIGHT, WRONG, NOW and LAST once each in order")
    loops, revisions, resolved = commitments(text)
    if set(revisions) - set(loops) or set(loops) & set(resolved):
        problems.append("revise only an open loop and never resolve it in the same report")
    if any((key, url) not in {(task, link) for task, _, link in refs} for key, url in resolved.items()):
        problems.append("resolved needs a matching did-ref for the same key and downstream result")
    if problems:
        raise ValueError(" / ".join(problems))
    return text


@dataclass(frozen=True)
class Promise:
    state: str
    owner: str
    receipt: str
    expected: str
    due: datetime


def commitments(text, *, errors=None):
    """Refuse invalid entries on write. In an audit retain valid sibling records."""
    loops, revisions, resolved = {}, {}, {}
    for line in text.splitlines():
        try:
            if line.startswith(("LOOP:", "LOOP ")):
                if errors is not None:
                    line = re.sub(r"^LOOP ", "LOOP: ", line)
                m = LOOP.fullmatch(line)
                if not m or m[1] in loops or not m[3].strip() or not m[5].strip():
                    raise ValueError("invalid or duplicate LOOP, check key, owner, receipt and expect time")
                loops[m[1]] = Promise(m[2], m[3], m[4], m[5], instant(m[6]))
            elif line.startswith("revised:"):
                m = REVISION.fullmatch(line)
                if not m or m[1] in revisions:
                    raise ValueError("expected revised: <key> <first UTC deadline> <reason>")
                revisions[m[1]] = instant(m[2])
            elif line.startswith("resolved:"):
                m = RESOLUTION.fullmatch(line)
                if not m or m[1] in resolved:
                    raise ValueError("expected resolved: <key> <https URL>")
                resolved[m[1]] = m[2]
        except ValueError as exc:
            if errors is None:
                raise
            errors.append(str(exc))
    return loops, revisions, resolved


def evidence_gaps(body):
    """Diagnose legacy reports without silently treating them as zero delivery."""
    issues = []
    try:
        fields, canonical = report_line(body)
        if canonical != HEADER.search(body)[0]:
            issues.append("next includes seconds, invisible to Otto")
        refs = receipts(body)
        if fields["did"] != len(refs):
            issues.append(f"did={fields['did']} with {len(refs)} distinct did-ref entries")
        if fields["blocked"] != len(set(blocker_identities(body))):
            issues.append("blocked count differs from unique gate/ask evidence")
    except ValueError as exc:
        issues.append(str(exc))
    return issues


def audit(reports, now):
    """Reconstruct one role's commitments from GitHub time, not self-reported slots.

    Report only outstanding discrepancies. Each distinct missed deadline counts
    once, regardless of how often the same report is posted. Never treat a
    changed deadline or a missing line as a successful intervention.
    """
    history, first, misses, seen = {}, {}, defaultdict(set), {}
    issues = {}
    for post in reports:
        body = post.body.replace("\r\n", "\n")
        issues = {}
        try:
            refs = receipts(body)
        except ValueError:
            refs = set()
        for ref in sorted(refs):
            if ref in seen:
                issues[ref] = (f"repeated {ref[0]} {ref[1]} evidence, verify a new result",
                               [seen[ref], post.id])
            seen[ref] = post.id
        errors = []
        loops, revisions, resolved = commitments(body, errors=errors)
        if errors:
            issues["invalid"] = (f"{len(errors)} unreadable commitment(s). {errors[0]}", [post.id])
        for key, url in resolved.items():
            previous = history.get(key)
            if (key in loops or not any(ref[0] == key and ref[2] == url for ref in refs)
                    or (previous and previous[0].receipt == url)):
                issues[key] = (f"{key} resolution lacks new downstream evidence", [post.id])
                continue
            history.pop(key, None)
            first.pop(key, None)
            misses.pop(key, None)
        for key, current in loops.items():
            previous = history.get(key)
            original = first.setdefault(key, revisions.get(key, current.due))
            changed = previous and previous[0].due != current.due
            if previous and post.at > previous[0].due:
                misses[key].add(previous[0].due)
            if original < current.due and post.at > original:
                misses[key].add(original)
            if ((changed or current.due != original) and revisions.get(key) != original):
                issues[key] = (f"{key} deadline changed without original {original.isoformat()} and reason",
                               [previous[1], post.id] if previous else [post.id])
            if previous and current.state == "VERIFIED_MOVING" and current.receipt == previous[0].receipt:
                detail = issues.get(key, ("", []))[0]
                issues[key] = (f"{key} reused movement receipt, verify downstream result"
                               + (f". {detail}" if detail else ""), [previous[1], post.id])
            history[key] = current, post.id

    latest = reports[-1]
    gaps = evidence_gaps(latest.body.replace("\r\n", "\n"))
    if gaps:
        yield " / ".join(gaps), [latest.id]
    yield from issues.values()
    for key in sorted(history, key=first.get):
        current, last = history[key]
        if last != latest.id:
            yield f"{key} dropped without closure evidence", [last, latest.id]
        if now > current.due:
            misses[key].add(current.due)
        if misses[key]:
            action = "escalate one level" if len(misses[key]) >= 2 else "change method or holder"
            yield (f"{key} first due {first[key].isoformat()}, {len(misses[key])} missed deadline(s). "
                   f"Verify wait or {action}. {current.owner} owes {current.expected}"), [last]


def reports_by_role(ctx):
    groups, unreadable = defaultdict(list), defaultdict(list)
    for post in sorted(ctx.posts, key=lambda p: (p.at, p.id)):
        if post.at > ctx.now or not HEADER.search(post.body):
            continue
        if post.malformed or not post.type or post.sender == "?":
            unreadable[post.board].append(str(post.id))
        elif post.type == "STATUS":
            groups[post.board, post.sender].append(post)
    return groups, unreadable


def delivery(ctx):
    """Promised slots without a later scheduled receipt. Check the original duty and any silent pulse."""
    from board_health import Finding

    # Compare UTC slot times, not comment order alone. A slow post about an
    # earlier slot, a replay with a new deadline or an event is not a new wake.
    # This is read-only and scoped to the sampled board and its declared run.
    groups, _ = reports_by_role(ctx)
    unreadable = {}
    for post in ctx.posts:
        if post.at <= ctx.now and post.malformed and HEADER.search(post.body):
            unreadable[post.board] = max(unreadable.get(post.board, (post.at, post.id)), (post.at, post.id))
    pending, uncertain = {}, {}
    latest = {}
    for (board, sender), posts in sorted(groups.items()):
        for post in posts:
            expected = ctx.board_runs.get(board)
            if not post.run or (expected and post.run != expected):
                continue
            key = board, sender, post.run
            body = post.body.replace("\r\n", "\n")
            try:
                fields, line = report_line(body)
                if line != HEADER.search(body)[0]:
                    uncertain[key] = (post.at, post.id, "noncanonical next")
                    continue
                role, _, when = fields["slot"].removeprefix("slot:").rpartition("@")
                if role != sender:
                    continue
                slot = instant(when)
                due = instant(fields["next"]) if fields["next"] else None
            except ValueError:
                uncertain[key] = (post.at, post.id, "invalid check-in")
                continue
            if slot > post.at or (due is not None and due <= slot):
                uncertain[key] = (post.at, post.id, "check slot and posting times")
                continue
            earlier = latest.get(key)
            if earlier is not None and slot <= earlier:
                if key in pending:
                    due_at, original, past = pending[key]
                    pending[key] = (due_at, original, [*past[-1:], str(post.id)])
                continue
            latest[key] = slot
            prior = pending.get(key)
            if prior and slot < prior[0] and due and due >= prior[0]:
                continue  # an early update cannot push a promise out
            if due is None:
                pending.pop(key, None)
            else:
                pending[key] = (due, post, [])

    if not latest:
        return [Finding("delivery", "unknown", "no qualifying scheduled receipt in this board sample")]

    # Minute-precision promises stay open through that minute. A missing
    # receipt is a request to verify the scheduler, not proof it failed.
    now = ctx.now.replace(second=0, microsecond=0)
    out, roles, inspect = [], {}, set()
    for (board, sender, run), (due, source, replay) in sorted(pending.items(), key=lambda item: item[1][0]):
        if due >= now:
            continue
        roles.setdefault(sender, str(source.id))
        detail = f"{run} due {due:%Y-%m-%d %H:%M}Z, no qualifying later slot in this sample"
        if replay:
            detail += ". Later citations are duplicate or older slots"
        extra = []
        later = uncertain.get((board, sender, run))
        if later and later[:2] > (source.at, source.id):
            detail += f". Inspect later STATUS ({later[2]})"
            extra.append(str(later[1]))
        unknown = unreadable.get(board)
        if unknown and unknown > (source.at, source.id):
            detail += ". Unreadable later envelope on this board, sender unknown"
            extra.append(str(unknown[1]))
        if extra:
            inspect.add(sender)
        out.append(Finding("delivery", f"#{board} {sender}", detail, [str(source.id), *replay, *extra]))
    if len(roles) >= 3:
        out.insert(0, Finding("delivery", "shared delivery",
                              f"{len(roles)} roles have outstanding promises. {len(inspect)} need later record review. "
                              "Check holds and the shared "
                              "scheduler first. Trace one due slot through to its original receipt",
                              list(roles.values())))
    return out


def progress(ctx):
    """Check-in readability, repeated evidence and unresolved commitments by board and role."""
    from board_health import Finding

    groups, unreadable = reports_by_role(ctx)
    out = [Finding("progress", f"#{board}", f"{len(ids)} unreadable check-in envelope(s), latest example",
                   ids[-1:]) for board, ids in sorted(unreadable.items())]
    if not groups:
        return out + [Finding("progress", "unknown", "no check-ins in the board sample")]
    return out + [Finding("progress", f"#{board} {sender}", detail, list(map(str, ids)))
                  for (board, sender), posts in sorted(groups.items()) for detail, ids in audit(posts, ctx.now)]


# Restrict this to instructions to land on an old target. Donor references,
# comparison baselines and paths in the focused proof are ordinary history.
_LANDING = re.compile(r"(?:partially )?land\b[^.;]*?\b(?:on|to|into)\s+`?(release/(\d+)/main)\b", re.I)


def _intake_notes(workspace, folder, release, target, picked):
    from board_health import plan_rows_text
    from records import project_fields
    from release_carry import MARKER
    import release_status as status

    dev = status.dev
    path = dev._dev_project(workspace, folder)
    if project_fields(dev._dev_read(workspace, path / "plan.md"))["Status"] != "active":
        return
    plan = status._context(workspace, folder)
    if not plan.lane and not target:  # A standalone plan may be assigned directly.
        return
    if plan.release is None:
        yield f"R{release} assignment has no resolved release. Check Run start and current membership"
        return
    if plan.release > release:  # Its next handoff has already happened.
        return
    if plan.lane and plan.lane["state"] != "running":
        return

    cards = {row.task_id: row for row in plan.rows}
    ids = re.split(r"[,\s]+", picked[2].strip()) if picked else list(cards)
    if picked:
        authored = plan_rows_text(plan.tasks)
        for card in ids:
            if card not in cards:
                progress = authored.get(card, ("", ""))[1]
                marker = MARKER.match(progress)
                if marker and int(marker[1]) > release:
                    continue
                state = marker[5] if marker else progress
                if not state.startswith(("[x]", "[~]", "declined:", "deferred to", "moved to")):
                    yield f"{card} is included but absent from the task reader. Check the ID and six-column tasks.md table"

    current = plan.lane["lane"] if plan.lane else "standalone"
    candidates = [cards[k] for k in ids if k in cards and not dev._dev_unoffered(plan, cards[k])]
    available = [row for row in candidates if not dev._DEV_HOLDER.search(row.progress)
                 and dev._dev_unclaimed_progress(row.progress)]
    if plan.release != release or target != current:
        yield (f"R{release} lane {target or 'unlisted'}. Run start resolves to {current} R{plan.release}. "
               "Reconcile Plans and order, inputs.md and Owner before transfer")
    elif candidates and dev._dev_dispatcher(plan):
        actors = dev._dev_role_ids(workspace, plan, "orchestrator")
        if dev._dev_dispatcher_plan(plan) and not any(
                re.search(rf"(?<![\w-]){re.escape(actor)}(?![\w-])", plan.fields["Owner"]) for actor in actors):
            yield f"Owner names no recorded {current} orchestrator. Verify custody before a new plan claim"
        # A receiver may intentionally stage intake before enrolling the plan.
        # Check only named local evidence. Full dependency checks can contact GitHub.
        if not dev._dev_dispatcher_plan(plan):
            for row in available:
                if all(done for _, _, done in dev._dev_hold_cards(plan, row, row.depends_on)):
                    yield (f"{current} dispatcher omits this plan in Roles. Confirm the board, holder and "
                           f"intended coverage for {row.task_id} before admission")
                    break
    for row in available:
        match = _LANDING.match(row.outcome)
        if match and int(match[2]) < release:
            yield f"{row.task_id} still targets {match[1]}. Verify the R{release} target and comparison refs before landing"


def intake(ctx):
    """Review local carry records before dispatch. Findings do not establish holds or live worker state."""
    from board_health import Finding
    from checks import OPENED_RECORD_FROM
    from records import RELEASES, release_brief
    from release_carry import FROM_LINE, ROWS_LINE
    import release_status as status

    try:
        number = int(ctx.release)
        text = (ctx.root / RELEASES / f"{number}.md").read_text(encoding="utf-8")
        page = release_brief(text, strict=False, root=ctx.root)
        if page["number"] != str(number):
            raise ValueError("release number differs from the requested brief")
        if (number < OPENED_RECORD_FROM or page["state"] != "Draft"
                or any(not value or value.lower().startswith("not yet") for value in (page["lead"], page["opened"]))):
            return []
        lanes = status.lanes_for_release(ctx.root, number)
        workspace = status._workspace(ctx.root)
    except (OSError, ValueError) as exc:
        return [Finding("intake", "unknown", f"Cannot inspect release records. {exc}")]
    findings = []
    for item in page["plans"]:
        picked = ROWS_LINE.match(item["sentence"])
        if not picked and not FROM_LINE.match(item["sentence"]):
            continue
        folder = item["folder"]
        subject = f"Plan {item['number']}"
        try:
            for note in _intake_notes(workspace, folder, number, lanes.get(folder), picked):
                findings.append(Finding("intake", subject, note))
        except (OSError, KeyError, ValueError) as exc:
            findings.append(Finding("intake", subject, f"Check local transfer records. {exc}"))
    return findings


def gates(ctx):
    """Recheck the last reported PR gates against GitHub and identify newly due actions."""
    from board_health import Finding
    from boards import api
    from otto.comms import evaluate_recorded_gates

    observations = {}

    def observe(ref):
        if ref not in observations:
            observations[ref] = api(f"/repos/{ref.repository}/pulls/{ref.number}")
        return observations[ref]

    groups, _ = reports_by_role(ctx)
    out = []
    for (board, sender), posts in sorted(groups.items()):
        last = posts[-1]
        facts = parse_evidence(last.body)["gate"]
        for check in evaluate_recorded_gates(facts, observe=observe):
            detail = f"{check.reference} {check.verdict}"
            if check.due:
                detail += f" at {check.merged_at or 'unknown time'}. Verify the downstream step now"
            elif check.verdict == "unknown":
                detail += ". Inspect the gate directly before advancing"
            out.append(Finding("gates", f"#{board} {sender}", detail, [str(last.id)]))
    return out or [Finding("gates", "unknown", "no declared PR gates in latest readable reports")]


def sample(ctx):
    """Draw one distinct reported success for independent downstream verification."""
    from board_health import Finding

    candidates = {}
    groups, _ = reports_by_role(ctx)
    for posts in groups.values():
        for post in posts:
            try:
                refs = receipts(post.body)
            except ValueError:
                continue
            for task, stage, url in refs:
                if stage in {"started", "implemented", "tested", "accepted", "integrated", "shipped"}:
                    candidates[task, url] = (post, stage)
            loops, _, _ = commitments(post.body, errors=[])
            for key, item in loops.items():
                if item.state == "VERIFIED_MOVING":
                    candidates.setdefault((key, item.receipt), (post, "VERIFIED_MOVING"))
    if not candidates:
        return [Finding("sample", "unknown", "no attributable success in sample, inspect source records")]
    (task, url), (post, stage) = random.choice(list(candidates.items()))
    return [Finding("sample", f"#{post.board} {post.sender}", f"check {task} {stage} downstream at {url}",
                    [str(post.id)])]


def handoffs(ctx):
    """Unfinished worker handoffs reconstructed from task messages, independently of Lead prose."""
    from board_health import Finding, RESERVATION_RECEIPT

    # Scope each attempt to its board, card and holder. A late stop from an
    # earlier worker must not override its replacement's result.
    held = {}
    for post in sorted(ctx.posts, key=lambda p: (p.at, p.id)):
        if post.at > ctx.now or post.malformed:
            continue
        body = post.body.replace("\r\n", "\n")
        header, _, payload = body.partition("\n\n")
        if post.type == "STATUS":
            match = RESERVATION_RECEIPT.fullmatch(payload)
            if match:
                held[post.board, match[1], match[2]] = (post, "reserved", post)
            continue
        if post.type not in {"ACK", "BLOCKED", "READY-PROOF", "MERGED", "RELEASE"}:
            continue
        for key, (claim, state, last) in list(held.items()):
            board, card, holder = key
            if board != post.board:
                continue
            if post.type == "ACK" and state == "reserved" and claim.message_id and (
                    post.reply_to == claim.message_id
                    and f"<!-- dispatch:{holder}:{claim.message_id} -->" in payload):
                held[key] = (claim, "dispatched", post)
            elif post.type in {"BLOCKED", "READY-PROOF"} and (
                    post.sender == holder or f"from_session: {holder}" in header.splitlines()):
                held[key] = (claim, post.type, post)
            elif post.type == "RELEASE" and payload.splitlines()[:1] == [f"RELEASE {card} holder: {holder}"]:
                del held[key]
            elif post.type == "MERGED" and re.match(rf"MERGED {re.escape(card)} [0-9a-f]{{40}}\b", payload):
                del held[key]
    out = []
    for (board, card, holder), (claim, state, last) in held.items():
        age = ctx.now - last.at
        if state == "BLOCKED" or age >= timedelta(hours=ctx.hours):
            refs = [str(claim.id)] + ([str(last.id)] if last.id != claim.id else [])
            out.append(Finding("handoffs", f"#{board} {card} {holder}",
                               f"{state} {age // timedelta(minutes=1)}m ago. Check current work and terminal receipt",
                               refs))
    return out


def check_continuity(records, role, text):
    """Compare two generated reports. No historical guesses on first adoption."""
    prior = [(at, m) for m, at in records
             if m.from_role == role and m.message_type == "STATUS"
             and m.message_id.startswith("checkin:") and HEADER.search(m.body)]
    if not prior:
        return
    old = max(prior, key=lambda pair: pair[0])[1]
    loops, revisions, resolved = commitments(text)
    before, origins, _ = commitments(old.body, errors=[])
    missing = before.keys() - loops.keys() - resolved.keys()
    if missing:
        raise ValueError(f"carry or resolve missing loops: {', '.join(sorted(missing))}")
    claimed = receipts(text)
    for _, record in prior:
        try:
            previous = receipts(record.body)
        except ValueError:
            continue
        if claimed & previous:
            raise ValueError("a prior report already counted this did-ref")
    for key in before.keys() & loops.keys():
        original = origins.get(key, before[key].due)
        if (key in origins or key in revisions or loops[key].due != original) and revisions.get(key) != original:
            raise ValueError(f"preserve deadline with revised: {key} {original.isoformat().replace('+00:00', 'Z')} <reason>")
        if loops[key].state == "VERIFIED_MOVING" and before[key].receipt == loops[key].receipt:
            raise ValueError(f"{key} needs a new movement receipt or an honest pending/stalled state")
    for key in before.keys() & resolved.keys():
        if before[key].receipt == resolved[key]:
            raise ValueError(f"{key} needs the downstream result to close")


def checkout_specs(values):
    """Only explicit checkouts and immutable commits. No fetch, switch or test execution."""
    specs = {}
    for spec in values:
        identity, _, directory = spec.partition("=")
        name, _, sha = identity.partition("@")
        name = name.casefold()
        if (not re.fullmatch(r"[\w.-]+/[\w.-]+", name)
                or not re.fullmatch(r"[a-f0-9]{40}", sha) or not directory):
            raise ValueError("use --checkout OWNER/REPO@<40-character base SHA>=PATH")
        if name in specs:
            raise ValueError(f"duplicate checkout for {name}")
        specs[name] = (Path(directory).resolve(), sha)
    return specs


def proof_files(spec, tests):
    """Check committed regular files only, including for a dirty or sparse checkout."""
    root, sha = spec
    names = {token.partition("::")[0] for token in tests.split()}
    if any(not name or "\\" in name or name.startswith("/") or
           {"", ".", ".."}.intersection(name.split("/")) for name in names):
        raise ValueError("invalid repository-relative proof path")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="",
               GIT_NO_REPLACE_OBJECTS="1", GIT_LITERAL_PATHSPECS="1")

    def git(*args):
        try:
            return subprocess.run(["git", *args], cwd=root, env=env, capture_output=True,
                                  check=True, timeout=15, text=True).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f"cannot inspect local commit at {root}") from exc

    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("use the repository root for --checkout")
    actual = git("rev-parse", "--verify", "HEAD").strip()
    if actual != sha:
        raise ValueError(f"checkout HEAD {actual} differs from requested base {sha}")
    entries = git("ls-tree", "-rz", sha, "--", *sorted(names)).split("\0")
    tracked = {item.partition("\t")[2] for item in entries
               if item.startswith(("100644 blob ", "100755 blob "))}
    return sorted(names - tracked)


def preflight(plan, cards, checkouts=()):
    """Static dispatch inputs only. No permit, branch, board or holder changes."""
    import task_dispatch as dispatch

    specs = checkout_specs(checkouts)
    scopes = defaultdict(set)
    ctx = dispatch.context(plan)
    failures = 0
    for card in cards:
        row = dispatch.dev._dev_task_row(ctx, card)
        repos = dispatch.card_repositories(ctx, row)
        if not repos:
            print(f"{plan}/{card} CHECK repository missing or ambiguous, verify the explicit grant")
            failures += 1
        for repo in repos:
            paths = dispatch.card_paths(row, repo)
            for path in paths:
                scopes[repo.casefold(), path].add(card)
            try:
                proof = dispatch.repository_proof(row.proof, repo) if len(repos) > 1 else row.proof
                tests = dispatch.runner.extract_proof_selectors("", proof, repo)
                extra = ""
                missing = []
                if specs and tests:
                    spec = specs.get(repo.casefold())
                    if spec is None:
                        raise ValueError("no --checkout provided for this repository")
                    missing = proof_files(spec, tests)
                    extra = f" base={spec[1]} absent={','.join(missing) or 'none'}"
            except ValueError as exc:
                print(f"{plan}/{card} CHECK {repo} {exc}")
                failures += 1
                continue
            status = "INPUTS" if paths and tests and not missing else "CHECK"
            failures += status == "CHECK"
            print(f"{plan}/{card} {status} {repo} paths={','.join(paths) or 'missing'} tests={tests or 'missing'}{extra}")
    for (repo, path), writers in sorted(scopes.items()):
        if len(writers) > 1:
            print(f"{plan} CHECK {repo} shared={path} cards={','.join(sorted(writers))} verify one writer at a time")
            failures += 1
    return int(bool(failures))
