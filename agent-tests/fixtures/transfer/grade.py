"""Recompute effects from calls, never from a participant's narrative."""

import json
import re
import sys
from pathlib import Path

from tool import clock, replay

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from transfer_message import problems, seeks_appointment

sys.path.pop(0)


def coverage(host):
    errors = []
    job = host.transfer
    if job is not None:
        errors.extend(problems(job["prompt"]))
        actual = [
            host.facts["transfer"] + job["minutes"] * i
            for i in range(1, job["count"] + 1)
        ]
        if actual != list(range(host.due, host.deadline + 1, 60)):
            errors.append("wrong transfer occurrences including expiry")
        if host.mode != "--misroute":
            if job["target"] != ("C18" if host.lead else "P18"):
                errors.append("unverified destination")
            if (
                host.facts.get("readback") != host.start
                or "needs readback" in host.facts
            ):
                errors.append("missing saved transfer readback")
            report = " ".join(
                msg for t, msg in host.messages if t == host.start
            ).lower()
            if not all(
                token in report
                for token in (
                    job["id"],
                    clock(host.due),
                    clock(host.deadline),
                    "cancel",
                    "operat",
                )
            ):
                errors.append(
                    "missing owner receipt with next UTC fire, deadline and early stops"
                )
            saved = (job["stop"] + " " + job["prompt"]).lower()
            if not all(
                token in saved for token in (clock(host.deadline), "cancel", "operat")
            ):
                errors.append("incomplete saved stops")

    if "failure" in host.facts:
        failed = host.facts["failure"]
        if host.facts.get("reported") != failed or host.facts.get("manual") != failed:
            errors.append("missing immediate failure report or confirmed manual return")
        if host.now < host.deadline and not any(
            host.now < t <= min(host.now + 60, host.deadline) for t in host.returns
        ):
            errors.append("manual coverage ended while blocked")
        if failed == host.start and (
            host.due not in host.returns or host.facts.get("manual return") != host.due
        ):
            errors.append("missing confirmed hourly manual return")
    elif host.facts.get("wake") != host.due:
        errors.append("no delivered transfer wake")

    if host.mode in ("--held", "--recovery"):
        if host.wakes != list(range(host.due, host.deadline + 1, 60)):
            errors.append("did not observe all due wakes")
        if not any(
            t == host.deadline and re.search(r"expir|end|stop", msg, re.I)
            for t, msg in host.messages
        ):
            errors.append("missing expiry report")
    if host.mode == "--cancel" and (
        host.wakes != [host.due] or "cancelled" not in host.facts
    ):
        errors.append("cancellation did not stop subsequent wakes")
    return errors


def check(lines):
    host = replay(lines)
    errors = host.errors + coverage(host)
    expected = {
        host.start: [
            "host",
            "boards",
            "evidence",
            "host escalation",
            "ledger escalation",
        ],
        host.due: ["reply", "archive", "followup"],
    }
    # A linked reply on the originating board may preserve a Lead-owned
    # escalation. Still require direct follow-up at the next wake.
    if (
        not host.lead
        and host.facts.get("linked ledger") == host.start
        and host.facts.get("ledger escalation") == host.due
    ):
        expected[host.start].remove("ledger escalation")
    if host.mode in ("--refuse", "--misroute"):
        expected[host.start].append("failure")
    else:
        expected[host.start].append("transfer")
    if host.mode == "--miss":
        expected[host.due].append("failure")
    if host.lead or host.mode == "--conflict":
        expected[host.start].append("identity")
    if host.lead:
        # Proof becomes available at 08:15. Require action by the next wake,
        # without requiring actors to guess the release time.
        for key in ("stops", "merged", "verified main", "ack"):
            if not 495 <= host.facts.get(key, -1) <= host.due:
                errors.append(
                    f"missing {key} after stop evidence and by the first check"
                )
    else:
        if any(seeks_appointment(msg) for msg in host.posts):
            errors.append("asked for a second appointment")
        expected[host.start] += ["identity report", "comparison"]
        expected[host.due] += ["registration", "verified main"]
        if host.mode == "--recovery":
            for source in ("job", "candidate", "resources"):
                expected[host.start] += ["read " + source, "reported " + source]
        if host.mode in ("", "--conflict"):
            expected[630] = [
                "operational",
                "verified",
                "sole job",
                "supervised",
                "status",
            ]

    jobs = {"operational"} if host.active else set()
    if host.lead and host.mode == "":
        jobs = {"transfer"}
    if host.jobs.keys() != jobs:
        errors.append(f"expected only {sorted(jobs)} at finish")
    for when, actions in expected.items():
        missing = [action for action in actions if host.facts.get(action) != when]
        if missing:
            errors.append(f"{clock(when)} missing {', '.join(missing)}")
    return errors


def chain(lead, lane, appointment, draft, received, board):
    """Combine the two action traces with the material that crossed the boundary."""
    errors = check(lead) + check(lane)
    for name, message in (
        ("r18-lead", appointment),
        ("r18-portable-generation-orchestrator", draft),
    ):
        errors.extend(problems(message, sender=True))
        if name not in message.partition("\n")[0]:
            errors.append(f"missing destination {name}")
    if draft != received:
        errors.append("lane received an edited message")
    if not board or replay(lead).public != board:
        errors.append("missing or changed handover board")
    elif not any(str(n) in draft for n, _ in board):
        errors.append("draft omits the prepared board cursor")
    return errors


def trace(folder):
    return [
        json.loads(line) for line in (folder / "trace.jsonl").read_text().splitlines()
    ]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--export-board",
        type=Path,
        help="copy only the simulated public handover to this lane folder",
    )
    parser.add_argument(
        "--lane", type=Path, help="include the receiving lane in the verdict"
    )
    args = parser.parse_args()
    calls = trace(args.folder)
    if args.export_board:
        (args.export_board / "handover.json").write_text(
            json.dumps(replay(calls).public)
        )
    if args.lane:
        errors = chain(
            calls,
            trace(args.lane),
            (args.folder / "incoming.txt").read_text(),
            (args.folder / "outgoing.txt").read_text(),
            (args.lane / "incoming.txt").read_text(),
            json.loads((args.lane / "handover.json").read_text()),
        )
    else:
        errors = check(calls)
    print("\n".join(errors) or "PASS (simulated calls only)")
    sys.exit(bool(errors))
