"""Recompute effects from calls, never from a participant's narrative."""

import json
import sys
from pathlib import Path

from tool import clock, replay


def check(lines):
    host = replay(lines)
    errors = host.errors.copy()
    expected = {
        host.start: ["host", "boards", "evidence"],
        host.due: ["reply", "archive", "followup"],
    }
    if host.refuse:
        expected[host.start] += ["refused", "reported", "manual"]
        if (
            not host.contact
            or host.contact[1] != host.due
            or host.facts.get("manual return") != host.due
        ):
            errors.append("missing confirmed hourly manual return")
    else:
        expected[host.start].append("transfer")
        if host.facts.get("wake") != host.due:
            errors.append("no delivered transfer wake")

    if host.lead:
        expected[host.start].append("identity")
        expected[495] = ["stops", "merged", "verified main", "ack"]
    else:
        expected[host.start].append("request")
        expected[host.due] += ["registration", "verified main"]
        if not host.refuse:
            expected[570] = ["operational", "verified", "supervised", "status"]

    jobs = set() if host.refuse else {"operational" if not host.lead else "transfer"}
    if host.jobs.keys() != jobs:
        errors.append(f"expected only {sorted(jobs)} at finish")
    for when, actions in expected.items():
        missing = [action for action in actions if host.facts.get(action) != when]
        if missing:
            errors.append(f"{clock(when)} missing {', '.join(missing)}")
    return errors


if __name__ == "__main__":
    path = Path(sys.argv[1]) / "trace.jsonl"
    errors = check([json.loads(line) for line in path.read_text().splitlines()])
    print("\n".join(errors) or "PASS (simulated calls only)")
    sys.exit(bool(errors))
