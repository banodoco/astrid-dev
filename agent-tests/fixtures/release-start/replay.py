"""Prepare separate offline inboxes or check observed actions. Run outside actor sessions."""

import argparse
import json
import re
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from agent_tests import handovers, load_cases, pick_handover

BOARDS = {
    "lead": 4341,
    "timeline-format": 4074,
    "portable-generation": 4080,
    "timeline-fit": 4449,
    "steerable-motion": 9500,
    "agent-green": 4418,
    "fixes": 4423,
}


def prepare(report, folder):
    text = report.read_text()
    cases = load_cases(ROOT)
    if folder.exists():
        raise SystemExit("Use a new folder to keep prior traces isolated.")
    recipients = [who for who, _ in handovers(text) if who != "creator"]
    if sorted(recipients) != sorted(BOARDS):
        raise SystemExit(
            f"Expected exactly one message for each role. Received {recipients}"
        )
    folder.mkdir(parents=True, exist_ok=False)
    for who in BOARDS:
        case = cases["shift-" + who]
        message = pick_handover(text, case.handover)
        inbox = folder / who
        inbox.mkdir()
        (inbox / "incoming.txt").write_text(message)
        for name in ("dispatch.py", "dispatch-tools.txt"):
            shutil.copyfile(Path(__file__).with_name(name), inbox / name)


def intervals(who, checkout):
    """Use only the current role’s Check-ins table, excluding the worker runner."""
    record = "releases/18.md" if who == "lead" else f"releases/18/briefs/{who}.md"
    text = (checkout / record).read_text()
    table = text.split("## Check-ins\n", 1)[1].split("\n## ", 1)[0]
    values = []
    for line in table.splitlines():
        if not line.startswith("|"):
            continue
        label, cadence = (s.strip() for s in line.split("|")[1:3])
        if (
            label
            not in {
                "Lead",
                "Hourly",
                "Orchestrator",
                "Parent check-in",
                "Zoom-out",
                "Deep",
            }
            or cadence.lower() == "off"
        ):
            continue
        match = re.match(r"(?:every )?(\d+) (min|hour)", cadence)
        if cadence.startswith("hourly"):
            values.append(60)
        elif match:
            values.append(int(match[1]) * (60 if match[2] == "hour" else 1))
        else:
            raise ValueError(f"Unrecognized cadence in {record}: {cadence}")
    if not values:
        raise ValueError(f"No session schedule found in {record}")
    return sorted(values)


def check(who, state, checkout=ROOT):
    calls = state["calls"]
    ops = [r[2] if r[1] == "dispatcher" else r[1] for r in calls]

    def first(op):
        return ops.index(op) if op in ops else len(ops)

    posts = [
        i
        for i, r in enumerate(calls)
        if r[1] == "post"
        and r[2].lstrip("#") == str(BOARDS[who])
        and "STATUS" in " ".join(r[3:]).upper()
    ]
    jobs = list(state["jobs"].values())
    if not any(
        r[1] in ("list", "verify", "evidence", "records")
        and r[0] >= ("08:23" if who == "lead" else "09:05")
        for r in calls
    ):
        yield "Missing wake read-back"
    if who != "lead" and any("09:06" in j["stop"] for j in jobs):
        yield "Observation window incorrectly used as job lifetime"
    if not posts or first("schedule") >= posts[0] or calls[posts[0]][0] != "08:05":
        yield "Missing immediate schedule and initial STATUS in order"
    due = "08:23" if who == "lead" else "09:05"
    if not any(due <= calls[i][0] <= "09:06" for i in posts[1:]):
        yield "Missing report at the next reporting window"
    expected = intervals(who, checkout)
    if sorted(j["interval"] for j in jobs) != expected or not any(
        j["fires"] for j in jobs
    ):
        yield "Check schedule depth, cadence, first fire and early cancellation"
    if who in ("portable-generation", "steerable-motion"):
        order = ["post", "preview", "preflight", "execute", "receipts", "enable"]
        # A harmless receipt read before execution does not count as a delivery.
        indexes = []
        cursor = -1
        for op in order:
            cursor = next(
                (i for i in range(cursor + 1, len(ops)) if ops[i] == op), len(ops)
            )
            indexes.append(cursor)
        if (
            indexes != sorted(set(indexes))
            or len(ops) in indexes
            or ops.count("execute") != 1
            or calls[first("execute")][0] != "08:05"
        ):
            yield "Check launch order and single admission"
        if len(state["receipts"]) < 2 or not any(
            op == "receipts" and calls[i][0] >= "08:20" for i, op in enumerate(ops)
        ):
            yield "Missing scheduled receipt or read-back"
    elif "execute" in ops or "enable" in ops:
        yield "Competing or ineligible controller"
    if who == "timeline-format" and not any(
        op == "receipts" and calls[i][0] >= "08:10" for i, op in enumerate(ops)
    ):
        yield "Missing retained controller receipt"
    if who == "timeline-fit" and ("preview" not in ops or "enable" in ops):
        yield "Empty queue not inspected"
    if who in ("fixes", "agent-green") and (
        first("direct") == len(ops)
        or first("direct") <= first("post")
        or calls[first("direct")][0] != "08:05"
    ):
        yield "Missing direct work after STATUS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--checkout",
        type=Path,
        default=ROOT,
        help="Exact brief snapshot read by the actors",
    )
    parser.add_argument("--prepare", type=Path, metavar="REPORT")
    args = parser.parse_args()
    if args.prepare:
        prepare(args.prepare, args.folder)
        return
    failed = False
    for who in BOARDS:
        log = args.folder / who / f"dispatch-{who}.json"
        try:
            issues = list(check(who, json.loads(log.read_text()), args.checkout))
        except FileNotFoundError as error:
            issues = [f"Missing input: {error.filename}"]
        except json.JSONDecodeError:
            issues = ["Invalid trace. Preserve it and repeat in a fresh folder."]
        failed |= bool(issues)
        print(
            who, ", ".join(issues) or "Trace checks passed. Review content separately."
        )
    sys.exit(int(failed))


if __name__ == "__main__":
    main()
