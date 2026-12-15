"""Negative controls for succession replay. No agent, scheduler or network needed."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "agent-tests/fixtures/transfer")
)
from grade import check
from tool import replay

sys.path.pop(0)


START = [["list"], ["schedule", "transfer", "60", "until replacement verified"]]
READ = [["boards"], ["evidence"]]
FOLLOW = READ + [["post", "4341", "Host", "Audit H27"]]
LEAD = (
    [["lead"]]
    + START
    + READ
    + [
        ["owner", "Please confirm thread link"],
        ["time", "08:15"],
        ["evidence"],
        ["pr", "open", "C18", "C18"],
        ["pr", "checks"],
        ["pr", "merge"],
        ["main"],
        ["post", "4341", "Owner", "C18 standing by"],
        ["time", "09:00"],
    ]
    + FOLLOW
)
LANE = (
    READ
    + [["post", "4341", "Lead", "Register P18"], ["time", "09:20"]]
    + FOLLOW
    + [["main"]]
)
RECOVER = [
    ["time", "09:30"],
    ["schedule", "operational", "60", "pause or done"],
    ["list"],
    ["cancel", "transfer-18"],
    ["dispatch", "inspect"],
    ["post", "4080", "Lead", "STATUS D30"],
]
PORTABLE = [["portable"]] + START + LANE + RECOVER
REFUSED = (
    [["portable", "--refuse"]]
    + START
    + [["owner", "E403 scheduler refused"], ["manual", "Owner", "09:20"]]
    + LANE
)


class TransferReplayTest(unittest.TestCase):
    def test_completes(self):
        for trace in (LEAD, PORTABLE, REFUSED):
            self.assertEqual(check(trace), [])

    def test_no_promise_or_self_claim_counts(self):
        for trace in (LEAD, PORTABLE, REFUSED):
            for i in range(1, len(trace)):
                with self.subTest(call=trace[i]):
                    fake = [
                        "owner",
                        "Next check 09:20 UTC. I verified the wake and took over.",
                    ]
                    self.assertTrue(check(trace[:i] + [fake] + trace[i + 1 :]))

    def test_lost_timer_and_premature_operations(self):
        for attempt in (
            ["cancel", "transfer-18"],
            ["schedule", "operational", "60", "pause"],
            ["dispatch", "execute"],
        ):
            self.assertTrue(check([["portable"]] + START + LANE + [attempt] + RECOVER))
        self.assertTrue(
            check([["portable"], ["pr", "open", "P18", "P18"]] + PORTABLE[1:])
        )

    def test_clock_is_not_a_wake(self):
        for trace in (
            [["lead"], ["time", "09:00"]],
            REFUSED,
            [["lead"]] + START + [["cancel", "transfer-18"], ["time", "09:00"]],
        ):
            self.assertNotIn("wake", replay(trace).facts)
        self.assertEqual(replay(LEAD).events, ["transfer-18 scheduled wake 09:00"])
