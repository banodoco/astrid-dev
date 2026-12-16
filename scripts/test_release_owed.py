"""Offline R17 regressions. None of these fixtures may read a board."""
from datetime import datetime, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from otto.templates import read_task_rows
import otto_dev
import task_flow


def tasks(body):
    return read_task_rows(
        "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
        "| --- | --- | --- | --- | --- | --- |\n" + body)


class HandoffTest(unittest.TestCase):
    def test_capacity_and_candidates_match_dispatch(self):
        rows = tasks("| A-1 two repos | X | none | A and R | test | [ ] |\n")
        ctx = SimpleNamespace(number="38", lane=True, posts=[], rows=rows)
        states = [{"holder": "core-B-1-e1", "card": "B-1", "state": "active"},
                  {"holder": "core-C-1-1", "card": "C-1", "state": "blocked, reply waiting"}]
        with patch.object(otto_dev, "_dev_lane_limits", return_value=([38], 4, 4, "every two-repository card")), \
             patch.object(otto_dev, "_dev_split_active_plans", return_value=([38], [])), \
             patch.object(otto_dev, "_dev_plan_holders", return_value=(ctx, states)) as holders, \
             patch.object(otto_dev, "_dev_role_ids", return_value=set()), \
             patch.object(otto_dev, "_dev_board", return_value=1), \
             patch.object(otto_dev, "_dev_card_repositories", return_value=["A", "R"]), \
             patch.object(otto_dev, "_dev_open_reservation", return_value=False), \
             patch.object(otto_dev, "_dev_task_ready_lines", return_value=["READY A-1"]) as reads, \
             patch.object(otto_dev, "_dev_context", side_effect=AssertionError("second holder lookup")):
            lane = task_flow.lane_flow(None, "core", "", datetime.now(timezone.utc), 1)
        holders.assert_called_once()
        self.assertIs(ctx.posts, reads.call_args.args[1].posts)
        self.assertEqual((lane["open"], lane["ember"], lane["free"], lane["ready"]), (0, 1, 4, 1))
        self.assertEqual(lane["states"], states)
        self.assertIn("ember running 1", " ".join(task_flow.render_lane(lane, None, 1)))

        lane["ready"] = lane["plans"][38]["ready"] = 0
        self.assertIn("blocked, reply waiting 1", " ".join(task_flow.render_lane(lane, None, 1)))
        pulse = " ".join(task_flow.render_pulse([lane], datetime.now(timezone.utc), 1))
        self.assertIn("RESUME WAITING: C-1", pulse)
        self.assertNotIn("EMPTY QUEUE", pulse)

    def test_missing_data_and_other_release(self):
        from release_owed import signals
        self.assertIn("missing", next(signals(17, "active", [], None)))
        rows = tasks("| B-1 On release/18/main | X | none | A | test | [ ] waiting on landing |\n")
        self.assertEqual(list(signals(17, "active", [], rows)), [])

    def test_closed_plan_with_open_product_half(self):
        from release_owed import signals
        rows = [dict(repo="Dev", state="merged", cut="aaa"), dict(repo="Agent", state="open", cut="bbb"),
                dict(repo="App", state="open", cut="not yet cut")]
        result = list(signals(17, "done", rows, []))
        self.assertEqual(len(result), 1)
        self.assertIn("Agent", result[0])
        self.assertNotIn("Dev", result[0])
        self.assertIn("uncut", result[0])
        self.assertFalse(list(signals(17, "done", rows[:1], [])))

    def test_open_landing_after_accepted_repair(self):
        from release_owed import signals
        rows = tasks("| 38-L6 Fix failures | X | none | code | tests | [x] merged abc |\n"
                     "| 38-L Land phase one on `release/17/main` | S | 38-L1, 38-L6 | A | tests | [ ] waiting |\n"
                     "| B-1 Land phase on `release/18/main` | S | none | A | tests | [ ] |\n"
                     "| C-1 Land on `release/17/main` | S | none | A | tests | [x] merged |\n")
        result = list(signals(17, "active", [], rows))
        self.assertEqual(len(result), 1)
        self.assertIn("38-L6", result[0])
        self.assertNotIn("READY", result[0])
        self.assertFalse(list(signals(17, "cancelled", [], rows)))

    def test_open_dependency_is_a_wait(self):
        from release_owed import signals
        rows = tasks("| 87-05 Verify render | X | none | A | test | [ ] waiting on Plan 38's landing on release/17/main |\n")
        self.assertIn("WAIT", next(signals(17, "active", [], rows)))
