"""STALE_WAIT (`_dev_stale_wait`): a recorded hold whose condition already holds.

`task ready` reports it as a CHECK for the orchestrator or the Lead to clear or restate, and never
rewrites a records file; the row is still not a card to claim. Three shapes matter here, all taken
from live rows: a closed cross-plan card (Plan 130 AOT-1 on `129/OCD-12`), a closed local card
(Plan 133 M9 on `M7a`) and a release that has already happened (Plan 30 UR-15 on Release 17).
"""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import otto_dev as dev

TABLE_HEADER = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                "| --- | --- | --- | --- | --- | --- |\n")


def table(*rows):
    """A well-formed task table: `(card, depends on, progress)` per row."""
    return TABLE_HEADER + "".join(
        f"| {card} Write the one thing the card names | N | {depends} | astrid-dev row | focused proof | "
        f"{progress} |\n"
        for card, depends, progress in sorted(rows))


class StaleWaitTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "plans").mkdir()
        (self.root / "releases").mkdir()
        # The workspace shape `_dev_read`/`_dev_project`/`_dev_release_released` read.
        self.workspace = SimpleNamespace(
            root=self.root,
            paths={"projects": self.root / "plans", "releases": self.root / "releases"})

    def plan(self, folder, rows):
        directory = self.root / "plans" / folder
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "plan.md").write_text("# Plan\n", encoding="utf-8")
        (directory / "tasks.md").write_text(table(*rows), encoding="utf-8")

    def release(self, number, state):
        (self.root / "releases" / f"{number}.md").write_text(
            f"# Release {number}\n\n**State:** {state}\n", encoding="utf-8")

    def context(self, folder, release):
        rows = dev._dev_rows((self.root / "plans" / folder / "tasks.md").read_text(encoding="utf-8"))
        return SimpleNamespace(workspace=self.workspace, repository="banodoco/astrid-dev",
                               number=int(folder.split("-", 1)[0]), release=release, rows=rows)

    def row(self, ctx, card):
        return next(row for row in ctx.rows if row.task_id == card)

    def test_a_closed_cross_plan_card_makes_the_hold_stale(self):
        # Plan 130 AOT-1: `[ ] waiting on 129/OCD-12 and exact product baseline`, OCD-12 `[x]`.
        self.plan("129-open-creative-documents",
                  [("OCD-12", "R", "[x] proof-only, nothing pushed; accepted receipt #4084 7667473469")])
        self.plan("130-adopt-open-timeline-format",
                  [("AOT-1", "Plan 129 OCD-12; exact product baseline",
                    "[ ] waiting on 129/OCD-12 and exact product baseline")])
        ctx = self.context("130-adopt-open-timeline-format", release=19)
        flag = dev._dev_stale_wait(self.row(ctx, "AOT-1"), ctx)
        self.assertEqual(
            flag,
            "AOT-1: STALE_WAIT on Plan 129 OCD-12 — closed, so the recorded hold no longer gates it; "
            "orchestrator or Lead: clear the hold or restate what still gates the card")

    def test_a_closed_local_card_makes_the_hold_stale(self):
        # Plan 133 M9: `[ ] waiting on M7a and Lead/orchestrator scheduling (non-gating for R18 R)`.
        self.plan("133-modal-execution",
                  [("M7a", "M7", "[x] merged banodoco/astrid-agent#834 at 038cbf6a (R154)"),
                   ("M9", "M7a", "[ ] waiting on M7a and Lead/orchestrator scheduling (non-gating for R18 R)")])
        ctx = self.context("133-modal-execution", release=18)
        self.assertIn("M9: STALE_WAIT on M7a — closed", dev._dev_stale_wait(self.row(ctx, "M9"), ctx))

    def test_a_bare_id_abroad_resolves_through_the_depends_cell(self):
        # Plan 67 CS-13: the hold names `CS-17`; the Depends cell places it in Plan 116 (CS-17 `[x]`).
        self.plan("116-h3-optional-steering-extras",
                  [("CS-17", "none", "[x] merged a7633d24"), ("CS-14", "none", "[x] merged e81011d4")])
        self.plan("67-h3-community-steering",
                  [("CS-9", "CS-1", "[x] merged 99ac52ad"),
                   ("CS-13", "CS-9, Plan 116 CS-12 (merged); Plan 116 CS-14 unless cut, "
                             "which depends on Plan 116 CS-17",
                    "[ ] waiting on CS-9 and the CS-14/CS-17 outcome")])
        ctx = self.context("67-h3-community-steering", release=18)
        self.assertIn("CS-13: STALE_WAIT on CS-9, Plan 116 CS-14, Plan 116 CS-17 — closed",
                      dev._dev_stale_wait(self.row(ctx, "CS-13"), ctx))

    def test_an_open_card_keeps_the_hold_waiting(self):
        self.plan("133-modal-execution",
                  [("M7a", "M7", "[ ] Round 1/1 under way"),
                   ("M9", "M7a", "[ ] waiting on M7a and Lead/orchestrator scheduling (non-gating for R18 R)")])
        ctx = self.context("133-modal-execution", release=18)
        row = self.row(ctx, "M9")
        self.assertIsNone(dev._dev_stale_wait(row, ctx))
        self.assertEqual(dev._dev_recorded_wait(row, ctx),
                         "M9 on M7a and Lead/orchestrator scheduling (non-gating for R18 R)")
        self.assertTrue(dev._dev_unoffered(ctx, row))

    def test_one_open_card_among_closed_ones_keeps_the_hold(self):
        self.plan("133-modal-execution",
                  [("M7a", "M7", "[x] merged banodoco/astrid-agent#834"),
                   ("M7b", "M7a", "[ ] waiting on the sealed manifest"),
                   ("M9", "M7a, M7b", "[ ] waiting on M7a and M7b")])
        ctx = self.context("133-modal-execution", release=18)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "M9"), ctx))

    def test_a_prose_name_is_not_a_card(self):
        self.plan("35-one-home-for-user-state",
                  [("S35-4c", "Plan 36 design; S35-4a",
                    "[ ] waiting on Plan 36 design; owned by Plan 90 TR-1")])
        ctx = self.context("35-one-home-for-user-state", release=18)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "S35-4c"), ctx))

    def test_a_closed_review_row_is_never_the_card_a_hold_names(self):
        self.plan("130-adopt-open-timeline-format",
                  [("R", "AOT-6", "[x] rounds used: 2 of 2; reviewer: r; verdict: ACCEPT #4084"),
                   ("AOT-7", "R", "[ ] waiting on R")])
        ctx = self.context("130-adopt-open-timeline-format", release=19)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "AOT-7"), ctx))

    def test_a_past_release_makes_the_hold_stale(self):
        # Plan 30 UR-15: `[ ] waiting on Release 17 cut, …`, this plan on Release 18.
        self.plan("30-update-everywhere",
                  [("UR-15", "Plan 29", "[ ] waiting on Release 17 cut, original S4608 recovery "
                                         "and Ubuntu 22.04 proof approval")])
        ctx = self.context("30-update-everywhere", release=18)
        self.assertEqual(
            dev._dev_stale_wait(self.row(ctx, "UR-15"), ctx),
            "UR-15: STALE_WAIT on Release 17 — this plan is on Release 18, so the recorded hold no "
            "longer gates it; orchestrator or Lead: clear the hold or restate what still gates the card")

    def test_a_released_page_makes_a_same_number_hold_stale(self):
        self.release(17, "Released")
        self.plan("30-update-everywhere",
                  [("UR-15", "none", "[ ] waiting on Release 17: carried (records PR re-claim)")])
        ctx = self.context("30-update-everywhere", release=17)
        self.assertIn("UR-15: STALE_WAIT on Release 17 — releases/17.md records State: Released",
                      dev._dev_stale_wait(self.row(ctx, "UR-15"), ctx))

    def test_an_in_progress_release_keeps_the_hold_waiting(self):
        # Plan 102's rows wait on Release 20; Release 19 is the release in progress.
        for number, state in ((19, "Draft"), (20, "Draft")):
            self.release(number, state)
        self.plan("102-one-timeline-engine",
                  [("TE-2", "TE-1", "[ ] waiting on Release 20"),
                   ("TE-5", "TE-4", "[ ] waiting on Release 19: the lane's first card")])
        ctx = self.context("102-one-timeline-engine", release=19)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "TE-5"), ctx))
        self.assertEqual(dev._dev_recorded_wait(self.row(ctx, "TE-5"), ctx),
                         "TE-5 on Release 19: the lane's first card")
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "TE-2"), ctx))
        self.assertEqual(dev._dev_recorded_wait(self.row(ctx, "TE-2"), ctx), "TE-2 on Release 20")

    def test_a_missing_release_page_is_not_released(self):
        self.plan("102-one-timeline-engine", [("TE-5", "none", "[ ] waiting on Release 19")])
        ctx = self.context("102-one-timeline-engine", release=19)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "TE-5"), ctx))

    def test_a_blocked_hold_is_not_a_stale_wait(self):
        # `[ ] blocked: <reason>` names a cause, not a card: only the orchestrator reads it.
        self.plan("66-h3-composable-core",
                  [("FM-1", "none", "[ ] blocked: LAND-1 already landed in #811; no further attempt")])
        ctx = self.context("66-h3-composable-core", release=18)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "FM-1"), ctx))

    def test_an_unclosed_local_row_stays_waiting(self):
        self.plan("130-adopt-open-timeline-format",
                  [("AOT-2", "AOT-1", "[ ] open"), ("AOT-3", "AOT-2", "[ ] waiting on AOT-2")])
        ctx = self.context("130-adopt-open-timeline-format", release=19)
        self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "AOT-3"), ctx))

    def test_the_card_id_must_be_named_whole(self):
        # `AOT-25` is another card, `AOT-2.5` a sub-card, and `AOT-2.` closes its sentence.
        for text in ("[ ] waiting on AOT-25", "[ ] waiting on AOT-2.5"):
            with self.subTest(text=text):
                self.plan("130-adopt-open-timeline-format",
                          [("AOT-2", "none", "[x] merged 1"),
                           ("AOT-3", "AOT-2", text)])
                ctx = self.context("130-adopt-open-timeline-format", release=19)
                self.assertIsNone(dev._dev_stale_wait(self.row(ctx, "AOT-3"), ctx))
        self.plan("130-adopt-open-timeline-format",
                  [("AOT-2", "none", "[x] merged 1"),
                   ("AOT-3", "AOT-2", "[ ] waiting on AOT-2. rounds used: 0 of 1")])
        ctx = self.context("130-adopt-open-timeline-format", release=19)
        self.assertIn("AOT-3: STALE_WAIT on AOT-2 — closed",
                      dev._dev_stale_wait(self.row(ctx, "AOT-3"), ctx))


if __name__ == "__main__":
    unittest.main()
