"""Exercise the actual release status reader and explicit snapshot lifecycle."""
import contextlib
import io
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from release_status import (expired_holds_section, expired_release_holds, progress, report,
                            run, snapshot, validate_change)


BRIEF = """# Release 15 — Fixture

**Release:** 15
**State:** Draft

## Included plans

- [Plan 40](../plans/40-example/plan.md) — Example

## Branches

| Repository | Branch | Role | Cut at | State |
| --- | --- | --- | --- | --- |
| astrid-agent | release/15/plan-40 | plan 40 | abc | merged |

## Publication

Not pinned.
"""
PLAN = """# Example

**Project:** Example
**Goal:** A goal
**Status:** queued
**Owner:** Unassigned
**Estimate:** 2
**Waiting on:** A manager
"""
TASKS = """# Tasks

| Task / outcome | Route | Progress |
| --- | --- | --- |
| T1 example | N | [x] merge |
| T2 example | X | [ ] pending |
| T3 example | N | Release 16 |

| Other | Progress |
| --- | --- |
| Not a card | [x] |
"""


class ReleaseStatusTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "releases/15.md"
        self.path.parent.mkdir()
        self.path.write_text(BRIEF, encoding="utf-8")
        self.plan = self.root / "plans/40-example"
        self.plan.mkdir(parents=True)
        (self.plan / "plan.md").write_text(PLAN, encoding="utf-8")
        (self.plan / "tasks.md").write_text(TASKS, encoding="utf-8")

    def invoke(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return run(self.root, 15, **kwargs)

    def test_progress_only_task_tables(self):
        self.assertEqual(progress(TASKS), ({"ticked": 1, "open": 1, "other": 1}, ["T2", "T3"]))
        self.assertEqual(progress("no table"), (None, []))

    def test_progress_includes_owned_continuations_without_counting_other_tables(self):
        text = TASKS + """
| Task / owner | Depends on | Outcome and focused proof | Progress |
| --- | --- | --- | --- |
| P1-C1 Definitions / Plan 38 manager | 38 | Proof | [ ] |
| P1-S Recovery / Plan 116 manager | 93 | Proof | [ ] |

| Task / owner | Notes | Progress |
| --- | --- | --- |
| Info | example | [ ] |
"""
        self.assertEqual(progress(text), (
            {"ticked": 1, "open": 3, "other": 1}, ["T2", "T3", "P1-C1", "P1-S"]
        ))

    def test_progress_uses_otto_rows_with_legacy_final_cell_counts(self):
        text = (
            "| Task / outcome | Route | Focused proof | Progress |\n"
            "| --- | --- | --- | --- |\n"
            "| T1 example | N | `grep a\\|b` | [X] evidence |\n"
            "| **T2** example | X | proof | [ ] pending |\n\n"
            "| Task / outcome | Progress |\n"
            "| --- | --- |\n"
            "| T2 duplicate | Release 16 |\n"
            "| Build: descriptive row | pending |\n\n"
            "| Unit | Progress |\n"
            "| --- | --- |\n"
            "| U1 not a report card | [x] |\n\n"
            "```md\n"
            "| Task / outcome | Progress |\n"
            "| --- | --- |\n"
            "| FAKE fenced | [ ] |\n"
            "```\n"
        )
        self.assertEqual(progress(text),
                         ({"ticked": 1, "open": 1, "other": 2}, ["T2", "T2", "Build:"]))
        self.assertEqual(progress("| Task / outcome | Progress |\n| --- | --- |\n"),
                         ({"ticked": 0, "open": 0, "other": 0}, []))

    def test_queued_merged_and_partial_work_are_not_done(self):
        body = report(self.root, 15, BRIEF)
        self.assertIn("queued | Unassigned | 1 / 1 / 1 | merged", body)
        self.assertIn("reconcile queued status", body)
        self.assertIn("T2, T3", body)
        self.assertIn("review whole-plan versus release-slice", body)
        self.assertNotIn("| done |", body)

    def test_no_snapshot_while_draft_and_one_write_at_final(self):
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.path.read_text(), BRIEF)
        self.assertEqual(self.invoke(check=True), 0)
        with self.assertRaisesRegex(ValueError, "Draft"):
            self.invoke(refresh=True)
        self.assertEqual(self.path.read_text(), BRIEF)
        # The one write happens as the page goes Final, and the record is historical after.
        self.path.write_text(BRIEF.replace("**State:** Draft", "**State:** Final"), encoding="utf-8")
        self.assertEqual(self.invoke(refresh=True), 0)
        final = self.path.read_text()
        self.assertIn("## Plan status snapshot", final)
        self.assertEqual(final.replace("## Plan status snapshot\n\n<!-- release-status:start -->\n"
                                       + snapshot(final) + "<!-- release-status:end -->\n\n", ""),
                         BRIEF.replace("**State:** Draft", "**State:** Final"))
        with self.assertRaisesRegex(ValueError, "historical"):
            self.invoke(refresh=True)
        with self.assertRaisesRegex(ValueError, "historical"):
            self.invoke(check=True)
        (self.plan / "plan.md").write_text(PLAN.replace("queued", "active").replace("Unassigned", "Manager"))
        self.assertEqual(self.invoke(), 0)  # read-only: the plan records moved, the page did not
        self.assertEqual(self.path.read_text(), final)

    def test_bad_markers_and_membership(self):
        self.path.write_text(BRIEF + "\n<!-- release-status:start -->\n")
        with self.assertRaisesRegex(ValueError, "markers"):
            self.invoke(refresh=True)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            report(self.root, 15, BRIEF.replace("Plan 40", "Plan 41"))

    def test_pr_gate_allows_only_the_final_snapshot(self):
        self.assertEqual(validate_change(self.root, 15, BRIEF, BRIEF), [])
        # Going Final without the snapshot is refused; a Draft page carrying one is refused too.
        self.assertTrue(validate_change(self.root, 15, BRIEF, BRIEF.replace("Draft", "Final")))
        final_page = BRIEF.replace("**State:** Draft", "**State:** Final")
        self.path.write_text(final_page, encoding="utf-8")
        self.invoke(refresh=True)
        final = self.path.read_text()
        self.assertEqual(validate_change(self.root, 15, BRIEF, final), [])
        self.assertTrue(validate_change(self.root, 15, final, final.replace("| queued |", "| done |")))
        as_draft = final.replace("**State:** Final", "**State:** Draft")
        self.assertTrue(any("Draft" in error for error in validate_change(self.root, 15, BRIEF, as_draft)))
        self.assertTrue(any("Draft" in error for error in validate_change(self.root, 15, as_draft, as_draft)))
        # A Final snapshot is historical: later plan records may not rewrite it.
        (self.plan / "plan.md").write_text(PLAN.replace("queued", "active").replace("Unassigned", "Manager"))
        self.assertEqual(validate_change(self.root, 15, final, final), [])
        self.assertTrue(validate_change(self.root, 15, final, final.replace(snapshot(final),
                                                                          report(self.root, 15, final_page))))

    def test_legacy_final_backfill_without_snapshot(self):
        old = BRIEF.replace("Release 15", "Release 14").replace("**Release:** 15", "**Release:** 14")
        self.assertEqual(validate_change(self.root, 14, old, old.replace("Draft", "Final")), [])

    def test_lane_column_and_no_lane_prompt(self):
        lane = (self.root / "releases/15/briefs")
        lane.mkdir(parents=True)
        (lane / "alpha.md").write_text(
            "# Lane brief — alpha\n\n**Lane:** alpha\n**Releases:** 15\n\n## Plans and order\n\n"
            "| Plan | Release | Starts when | Branches |\n| --- | --- | --- | --- |\n"
            "| [Plan 40](../../../plans/40-example/plan.md) | 15 | Now | astrid-dev `main` |\n",
            encoding="utf-8")
        other = self.root / "plans/41-other"
        other.mkdir()
        (other / "plan.md").write_text(PLAN, encoding="utf-8")
        brief = BRIEF.replace("- [Plan 40](../plans/40-example/plan.md) — Example\n",
                              "- [Plan 40](../plans/40-example/plan.md) — Example\n"
                              "- [Plan 41](../plans/41-other/plan.md) — Other\n")
        body = report(self.root, 15, brief)
        self.assertIn("| [Plan 40](../plans/40-example/plan.md) | alpha | queued |", body)
        self.assertIn("| [Plan 41](../plans/41-other/plan.md) | — | queued |", body)
        self.assertIn("- Plan 41 has no lane: the Lead proposes lanes with the owner "
                      "(agent/roles/leader.md#divide-the-release-into-lanes).", body)
        self.assertNotIn("Plan 40 has no lane", body)
        self.assertEqual(self.invoke(), 0)

    def test_missing_progress_and_partial_landing(self):
        (self.plan / "tasks.md").unlink()
        extra = "| astrid-runtime | release/15/plan-40 | plan 40 | abc | open |\n"
        body = report(self.root, 15, BRIEF.replace("\n## Publication", "\n" + extra + "\n## Publication"))
        self.assertIn("not recorded | partial", body)
        self.assertIn("no readable task Progress table", body)




RELEASE_PAGE = """# Release {number} — Fixture

**Release:** {number}
**State:** {state}
**Kind:** patch
**Cut:** {cut}
"""


def release_page(number, state, cut="not set yet"):
    return RELEASE_PAGE.format(number=number, state=state, cut=cut)


class ReleaseHoldTests(unittest.TestCase):
    """Expired release-bound holds are surfaced read-only, never through the checked snapshot."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "releases").mkdir()
        self.plan = self.root / "plans/91-agent-main-green"
        self.plan.mkdir(parents=True)

    def release(self, number, state, cut="not set yet"):
        (self.root / "releases" / f"{number}.md").write_text(release_page(number, state, cut), encoding="utf-8")

    def tasks(self, text):
        (self.plan / "tasks.md").write_text(text, encoding="utf-8")

    def test_released_release_hold_is_expired(self):
        self.release(17, "Released", "16 Dec 2026 18:53:06 UTC")
        self.tasks("| AG-A2 | held | ci.yml | Release 17's freeze |\n")
        self.assertEqual(expired_release_holds(self.root, [self.plan]),
                         [("91-agent-main-green", 17, "Release 17's freeze")])

    def test_cut_release_expires_a_freeze_token(self):
        self.release(17, "Draft", "16 Dec 2026")
        self.tasks("| AG-A3 | held | Plan 09 | until=release:17:freeze |\n")
        self.assertEqual(expired_release_holds(self.root, [self.plan]),
                         [("91-agent-main-green", 17, "until=release:17:freeze")])

    def test_live_and_independent_holds_are_not_flagged(self):
        self.release(18, "Draft")
        self.release(19, "Draft")
        self.tasks("| AG-A2 | held | ci.yml | Release 18's freeze |\n"
                   "| AG-A3 | held | Plan 09 | until=release:19:released |\n"
                   "| AG-B1 | held | pack_validation.py | H3 confirms it abandoned |\n")
        self.assertEqual(expired_release_holds(self.root, [self.plan]), [])
        self.assertEqual(expired_holds_section(self.root, [self.plan]), "")

    def test_an_uncut_release_freeze_is_not_expired(self):
        self.release(17, "Draft")  # open, no **Cut:** recorded yet
        self.tasks("| AG-A2 | held | ci.yml | Release 17's freeze |\n")
        self.assertEqual(expired_release_holds(self.root, [self.plan]), [])

    def test_run_surfaces_expired_holds_without_touching_the_snapshot(self):
        self.release(17, "Released", "16 Dec 2026 18:53:06 UTC")
        brief = (BRIEF.replace("Release 15", "Release 18").replace("**Release:** 15", "**Release:** 18")
                 .replace("[Plan 40](../plans/40-example/plan.md) — Example",
                          "[Plan 91](../plans/91-agent-main-green/plan.md) — Agent green")
                 .replace("| astrid-agent | release/15/plan-40 | plan 40 | abc | merged |",
                          "| astrid-agent | release/18/plan-91 | plan 91 | abc | merged |"))
        (self.root / "releases/18.md").write_text(brief, encoding="utf-8")
        (self.plan / "plan.md").write_text(PLAN, encoding="utf-8")
        self.tasks("| AG-A2 | held | ci.yml | Release 17's freeze |\n")
        # The checked report (and so every snapshot) never carries the section...
        self.assertNotIn("Expired release-bound holds", report(self.root, 18, brief))
        # ...but the read-only command surfaces it.
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(run(self.root, 18), 0)
        self.assertIn("### Expired release-bound holds", out.getvalue())
        self.assertIn("- 91-agent-main-green: `Release 17's freeze` — Release 17 has passed that event.", out.getvalue())


if __name__ == "__main__":
    unittest.main()


CARDS_PLAN = """# Example

**Project:** Example
**Goal:** A goal
**Status:** {status}
**Owner:** Manager
**Estimate:** 2
**Waiting on:** A manager
"""
CARDS_HEADER = """# Tasks

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
"""


def cards_tasks(*rows):
    return CARDS_HEADER + "".join(f"| {row} |\n" for row in rows)


class ReleaseCardsTests(unittest.TestCase):
    """`release status --cards` with Otto's plan and board reads replaced: no network."""
    LANE = ("# Lane brief — alpha\n\n**Lane:** alpha\n**Releases:** 15\n"
            "**State:** running — one inventory only\n**Go:** owner\n**Orchestrator:** `alpha`\n"
            "**Reviewer:** `rev`\n**Board:** #1\n\n## Plans and order\n\n"
            "| Plan | Release | Starts when | Branches |\n| --- | --- | --- | --- |\n"
            "| [Plan 40](../../../plans/40-example/plan.md) | 15 | Now | demo `main` |\n"
            "| [Plan 41](../../../plans/41-other/plan.md) | 15 | Now | demo `main` |\n\n## Roles\n\n"
            "- **Dispatcher:** `alpha-deployer`. Plans: 40, 41.\n")
    ROWS = {
        "active": [
            "A-1 first | N | — | scope | proof | [x] merged",
            "A-2 second | N | none | scope | proof | [ ]",
            "A-3 third | N | A-2; the owner's go | scope | proof | [ ] waiting on the owner's go",
            "A-4 fourth | N | A-3, A-2 | scope | proof | [ ]",
            "A-5 fifth | N | Plan 41 B-1, A-2 and | scope | proof | [ ]"],
        "queued": [
            "B-1 start | N | [Lane activation](x); checked by hand (Lead, 2026-12-16: go) | s | p | [ ]",
            "B-2 next | N | [Lane activation](x); release resume or | s | p | [ ]",
            "B-3 last | N | Plan 40 A-1 | s | p | [ ] waiting on A-1"],
        "cycle": [
            "C-1 one | N | C-2 | s | p | [ ]",
            "C-2 two | N | C-1 | s | p | [ ]",
            "C-3 three | N | C-1 | s | p | [ ]"],
    }
    VERDICTS = ["READY A-2", "WAITING A-3 on the owner's go", "WAITING A-4 on A-3, A-2",
                "WAITING A-5 on Plan 41 B-1", "1 ready, 0 held, 3 waiting, 0 to check"]

    def setUp(self):
        import release_status
        from unittest import mock

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.brief = BRIEF.replace(
            "## Branches",
            "- [Plan 41](../plans/41-other/plan.md) — Other\n"
            "- [Plan 42](../plans/42-third/plan.md) — Third\n\n## Branches")
        (self.root / "releases").mkdir()
        (self.root / "releases/15/briefs").mkdir(parents=True)
        (self.root / "releases/15/briefs/alpha.md").write_text(self.LANE, encoding="utf-8")
        (self.root / "releases/15.md").write_text(self.brief, encoding="utf-8")
        for number, slug, status in (("40", "example", "active"), ("41", "other", "queued"), ("42", "third", "active")):
            folder = self.root / f"plans/{number}-{slug}"
            folder.mkdir(parents=True)
            (folder / "plan.md").write_text(CARDS_PLAN.format(status=status), encoding="utf-8")
            (folder / "tasks.md").write_text(
                cards_tasks(*self.ROWS[{"40": "active", "41": "queued", "42": "cycle"}[number]]), encoding="utf-8")
        self.workspace = SimpleNamespace(root=self.root, paths={"projects": self.root / "plans"})
        self.contexts = {}

        def context(workspace, folder):
            from otto.templates import read_task_rows
            from otto_dev import _DEV_TASK_HEADER

            if folder not in self.contexts:
                path = self.root / "plans" / folder
                self.contexts[folder] = SimpleNamespace(
                    workspace=workspace, path=path, number=int(folder.split("-")[0]), release=15,
                    repository="example/demo", lane=None, inputs="", run_start="",
                    rows=read_task_rows((path / "tasks.md").read_text(encoding="utf-8"), _DEV_TASK_HEADER))
            return self.contexts[folder]

        def board(ctx):
            if ctx.number == 42:
                raise ValueError("gh api GET issue=9 failed http=none exit=4")
            return []

        def verdicts(workspace, args):
            self.assertEqual(args.posts, [])
            return self.VERDICTS

        for name, replacement in (("_workspace", lambda root: self.workspace), ("_context", context),
                                  ("_board_posts", board), ("_verdicts", verdicts)):
            patcher = mock.patch.object(release_status, name, replacement)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.rs = release_status
        self.data = self.rs.cards_data(self.workspace, self.root, 15, self.brief)
        self.plan = {entry["number"]: entry for entry in self.data["plans"]}

    def test_lane_mode_and_verbatim_state(self):
        self.assertEqual(self.data["lanes"], [{"lane": "alpha", "brief": "releases/15/briefs/alpha.md",
                                               "mode": "dispatcher", "state": "**State:** running — one inventory only",
                                               "plans": [40, 41]}])
        self.assertEqual(self.plan[42]["lane"], "")
        self.assertEqual(self.rs.lane_records(self.root, 15)["alpha"]["plans"], {"40-example": True, "41-other": True})
        direct = self.root / "releases/15/briefs/beta.md"
        direct.write_text(self.LANE.replace("alpha", "beta").replace(
            "- **Dispatcher:** `beta-deployer`. Plans: 40, 41.\n",
            "- **Execution mode:** direct — the orchestrator dispatches itself.\n"), encoding="utf-8")
        # A brief with neither line is a lane of no recorded mode.
        (self.root / "releases/15/briefs/gamma.md").write_text(
            self.LANE.replace("alpha", "gamma").replace("- **Dispatcher:** `gamma-deployer`. Plans: 40, 41.\n", ""),
            encoding="utf-8")
        modes = {name: record["mode"] for name, record in self.rs.lane_records(self.root, 15).items()}
        self.assertEqual(modes, {"alpha": "dispatcher", "beta": "direct", "gamma": "none"})
        self.assertIn("### Lane alpha — dispatcher\nreleases/15/briefs/alpha.md\n**State:** running — one inventory only\n",
                      self.rs.render_cards(self.data))

    def test_inactive_plan_lists_no_card_and_its_unconfirmed_prose(self):
        queued = self.plan[41]
        self.assertEqual([card["card"] for card in queued["cards"]], ["B-2"])
        self.assertEqual(queued["cards"][0]["flags"], ["DECISION-GATE"])
        self.assertIn("[Lane activation]", queued["cards"][0]["prose"])
        body = self.rs.render_cards(self.data)
        self.assertIn("#### Plan 41 — queued — 0 done, 3 not done\n"
                      "PLAN NOT ACTIVE (queued): no card can be listed; needs `plan claim`\n"
                      "DECISION-GATE  B-2 (no verdict: plan not active) — unconfirmed prose: [Lane activation]; release resume or\n",
                      body)

    def test_unclaimed_and_decision_gate_flags(self):
        cards = {card["card"]: card for card in self.plan[40]["cards"]}
        self.assertEqual(cards["A-2"]["flags"], ["UNCLAIMED"])
        self.assertEqual((cards["A-3"]["flags"], cards["A-3"]["prose"]), (["DECISION-GATE"], "the owner's go"))
        self.assertEqual(cards["A-4"]["flags"], [])  # it waits on open cards A-3 and A-2
        self.assertEqual(cards["A-5"]["flags"], [])  # the open cross-plan card B-1 keeps it waiting
        self.assertEqual(cards["A-4"]["reason"], "on A-3, A-2")
        self.assertEqual(self.plan[40]["unlisted"], [])
        self.assertIn("UNCLAIMED  READY A-2\n", self.rs.render_cards(self.data))
        self.assertIn("DECISION-GATE  WAITING A-3 on the owner's go — unconfirmed prose: the owner's go\n",
                      self.rs.render_cards(self.data))

    def test_decision_gate_skips_whole_plan_dependency(self):
        # A whole-plan dependency comes back as (number, None): Otto has checked that plan is done.
        from unittest import mock
        def deps(ctx, row, prose=None, cross_plan=None):
            cross_plan.append(("29", None))
            prose.append("the owner's go")
            return []
        row = SimpleNamespace(task_id="A-9", depends_on="Plan 29; the owner's go", progress="[ ]")
        with mock.patch.object(self.rs, "_dependencies", deps):
            self.assertEqual(self.rs._decision_gate(SimpleNamespace(), row, {}), "the owner's go")

    def test_failed_board_read_is_unknown_not_empty(self):
        self.assertEqual(self.plan[42]["cards"], [])
        self.assertEqual(self.plan[42]["error"], "UNKNOWN: ValueError: gh api GET issue=9 failed http=none exit=4")
        self.assertIn("#### Plan 42 — active — 0 done, 3 not done\n"
                      "UNKNOWN: ValueError: gh api GET issue=9 failed http=none exit=4\n", self.rs.render_cards(self.data))
        self.assertEqual(self.plan[40]["error"], None)

    def test_chokepoints_cross_plan_edges_and_cycle(self):
        ranking = {item["card"]: (item["dependents"], item["direct"]) for item in self.data["chokepoints"]}
        self.assertEqual(ranking["Plan 42 C-1"], (2, 2))
        self.assertEqual(ranking["Plan 42 C-2"], (2, 1))
        self.assertEqual(ranking["Plan 41 B-1"], (1, 1))  # Plan 40 A-5 waits on it across plans
        self.assertEqual(ranking["Plan 40 A-2"], (2, 2))  # A-4, and A-5 after its cross-plan clause
        self.assertNotIn("Plan 40 A-1", ranking)  # done
        self.assertEqual(self.data["cycles"], [["Plan 42 C-1", "Plan 42 C-2", "Plan 42 C-1"]])
        self.assertEqual(self.data["unreadable"], [])
        body = self.rs.render_cards(self.data)
        self.assertIn("Plan 42 C-1: 2 cards wait on it (2 directly)", body)
        self.assertIn("- Plan 42 C-1 -> Plan 42 C-2 -> Plan 42 C-1", body)
        self.assertEqual(self.rs.chokepoints([], set()), ([], []))

    def test_totals_per_lane_and_plan(self):
        self.assertEqual([(p["lane"], p["done"], p["not_done"]) for p in self.data["plans"]],
                         [("alpha", 1, 4), ("alpha", 0, 3), ("", 0, 3)])
        body = self.rs.render_cards(self.data)
        self.assertIn("| alpha | 2 | 1 | 7 | 12% |", body)
        self.assertIn("| (no lane) | 1 | 0 | 3 | 0% |", body)
        self.assertIn("| Release 15 | 3 | 1 | 10 | 9% |", body)
        self.assertIn("| Plan 41 | alpha | queued | 0 | 3 |", body)

    def test_a_card_the_plan_board_closed_counts_done_and_is_never_unlisted(self):
        import otto_dev
        from unittest import mock

        # Plan 42's cards are listed by no verdict here, so they read as unlisted. Closing C-1 on
        # the plan board settles it: counted done, and no longer a card of the queue.
        marker = "<!-- otto:plan:42:task:C-1:merge:proof-only -->"
        post = {"id": "9", "at": None, "kind": "MERGED", "sender": "", "from": "", "to": set(),
                "reply_to": "", "message_id": "", "url": "u",
                "body": f"MERGED C-1 proof-only\n\n{marker}"}

        def board(ctx):
            return [post] if ctx.number == 42 else []

        with mock.patch.object(otto_dev, "_dev_board_reference", lambda ctx: ctx.number), \
                mock.patch.object(self.rs, "_board_posts", board), \
                mock.patch.object(self.rs, "_verdicts", lambda workspace, args: self.VERDICTS):
            data = self.rs.cards_data(self.workspace, self.root, 15, self.brief)
        plan = {entry["number"]: entry for entry in data["plans"]}
        self.assertEqual((plan[42]["done"], plan[42]["not_done"]), (1, 2))
        self.assertNotIn("C-1", plan[42]["unlisted"])
        self.assertIn("C-2", plan[42]["unlisted"])
        # Another plan's board closes nothing here: its own counts are the records' counts.
        self.assertEqual((plan[40]["done"], plan[40]["not_done"]), (1, 4))

    def test_command_prints_cards_and_json_and_refuses_final(self):
        import json

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(run(self.root, 15, cards=True), 0)
        text = out.getvalue()
        self.assertTrue(text.index("[Plan 40](../plans/40-example/plan.md)") < text.index("## Cards") < text.index("### Reconciliation prompts"))
        self.assertIn("### Chokepoints", text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(run(self.root, 15, as_json=True), 0)
        data = json.loads(out.getvalue())
        self.assertEqual([p["number"] for p in data["plans"]], [40, 41, 42])
        self.assertEqual(data["chokepoints"][0]["card"], "Plan 40 A-2")
        self.assertEqual(sorted(data), ["chokepoints", "cycles", "lanes", "plans", "read_at", "release", "title", "unreadable"])
        final = self.brief.replace("**State:** Draft", "**State:** Final")
        (self.root / "releases/15.md").write_text(final, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "historical"):
            run(self.root, 15, cards=True)
