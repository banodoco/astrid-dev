import tempfile
import unittest
from pathlib import Path

import release_carry as rc

PAGE = """# Release {n} — T

**Release:** {n}
**State:** {state}

## Included plans

{plans}

## Branches

x

## Publication

Not pinned.
"""
TASKS = ("| Task | Depends on | Progress |\n| --- | --- | --- |\n"
         "| A-1 First | none | {a} |\n| A-2 Second | A-1 | {b} |\n")
MOVE = "Release 17 (owner, 30 Nov 2026; continue astrid-agent#688) — half done"


def cell(text):
    return rc.MARKER.match(text)


class GrammarTest(unittest.TestCase):
    def test_equivalent_project_component_preserves_release_plan_folders(self):
        from test_workspace import assert_id_probe
        assert_id_probe(self, r"""
from release_carry import plan_folders
text = ("## Included plans\n\n- [Plan 40](../plans/40-alpha/plan.md)\n"
        "- [Plan 114](../plans/114-beta/plan.md)\n"
        "- [Invalid](../plans/4-invalid/plan.md)\n")
assert plan_folders(text) == ["114-beta", "40-alpha"]
""")

    def test_accepts_who_date_continue_and_checkbox(self):
        for text in (MOVE, "[ ] Release 17 (Lead, 30 November 2026) — x", "[x] Release 17 (release lead, 1 Dec 2026) —  ",
                     "Release 17 (owner, 30 Nov 2026; continue task/68/68-U1 c5091cbf) — left: tests"):
            self.assertTrue(cell(text), text)
        self.assertEqual(cell("Release 17 (owner, 30 Nov 2026; continue fresh) — x").group(4), "fresh")
        self.assertEqual(rc._cont("fresh"), "fresh start")
        self.assertEqual(cell(MOVE).groups()[1:4], ("owner", "30 Nov 2026", "astrid-agent#688"))

    def test_rejects_bare_conditional_and_dateless(self):
        for text in ("Release 17", "Release 17 unless D3 accepts", "Release 17 (owner) — x", "Release 17 (30 Nov 2026) — x",
                     "Release 17 (owner, 30/11/2026) — x", "Release 17 (owner, 30 Nov 2026) x"):
            self.assertFalse(cell(text), text)
        self.assertIsNone(rc.MOVED.match("proposed: Release 17 if D3 accepts one pass"))


class RepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "releases").mkdir()
        self.addCleanup(self.tmp.cleanup)

    def page(self, n, plans, state="Draft"):
        text = PAGE.format(n=n, state=state, plans="\n".join(plans))
        (self.root / "releases" / f"{n}.md").write_text(text, encoding="utf-8")

    def plan(self, folder, a="[ ]", b="[ ]"):
        d = self.root / "plans" / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / "tasks.md").write_text(TASKS.format(a=a, b=b), encoding="utf-8")

    def line(self, number, folder, summary="does a thing"):
        return f"- [Plan {number}](../plans/{folder}/plan.md) — {summary}"

    def fixture(self):
        self.page(16, [self.line("01", "01-a"), self.line("02", "02-b")])
        self.page(17, [self.line("03", "03-c", "(from Release 16, owner, 28 Nov 2026) moved whole")])
        self.plan("01-a", a=MOVE)
        self.plan("02-b")
        self.plan("03-c")

    def test_generates_both_tables(self):
        self.fixture()
        sixteen, seventeen = rc.report(self.root, 16), rc.report(self.root, 17)
        self.assertIn("| [Plan 01](../plans/01-a/plan.md) | `A-1` | Release 17 | owner, 30 Nov 2026 | `A-1`: astrid-agent#688 |", sixteen)
        self.assertIn("whole plan | Release 17 | owner, 28 Nov 2026", sixteen)
        # The record's own state text stays in the Progress cell; a page changes when work moves.
        self.assertNotIn("| State |", sixteen)
        self.assertNotIn("half done", sixteen)
        self.assertIn("| Release 16 |", seventeen.split("**Moved in:**")[1])
        self.assertIn("Plan 03", seventeen.split("**Moved in:**")[1])
        self.assertTrue(seventeen.split("**Moved in:**")[0].strip().endswith("None."))
        self.assertEqual(rc.errors(self.root), [])

    def test_regeneration_is_idempotent(self):
        self.fixture()
        once = rc.page(self.root, 16)
        (self.root / "releases" / "16.md").write_text(once, encoding="utf-8")
        self.assertEqual(rc.page(self.root, 16), once)
        self.assertEqual(once.count(rc.START), 1)
        self.assertLess(once.index(rc.END), once.index("## Branches"))

    def test_published_page_is_untouched_and_not_checked(self):
        self.fixture()
        self.page(16, [self.line("01", "01-a")], state="Final")
        self.assertEqual(list(rc.open_pages(self.root)), [17])
        import views
        self.assertEqual([v.target for v in views.release_carry_views(self.root)], ["releases/17.md"])
        before = (self.root / "releases" / "16.md").read_text(encoding="utf-8")
        self.assertNotIn(rc.START, before)

    def test_bad_markers_and_own_release(self):
        self.fixture()
        self.plan("01-a", a="Release 17", b="Release 16 (owner, 30 Nov 2026) — x")
        found = rc.errors(self.root)
        self.assertEqual(len(found), 2)
        self.assertIn("row A-1: Progress \"Release 17\" is not a complete move record", found[0])
        self.assertIn("row A-2: Progress starts \"Release 16\", the plan's own release; drop the prefix", found[1])

    def test_conditional_move_is_not_a_marker(self):
        self.fixture()
        self.plan("01-a", a="proposed: Release 17 if D3 accepts one pass")
        self.assertEqual(rc.errors(self.root), [])

    def test_plan_in_two_open_releases(self):
        self.fixture()
        self.page(17, [self.line("02", "02-b"), self.line("03", "03-c")])
        found = rc.errors(self.root)
        self.assertEqual(len(found), 1)
        self.assertIn("Plan 02 is linked from 2 unpublished releases", found[0])

    def test_plan_line_needs_who_and_date(self):
        self.fixture()
        self.page(17, [self.line("03", "03-c", "(from Release 16) moved")])
        self.assertIn("has no who and date", rc.errors(self.root)[0])
        self.page(17, [self.line("03", "03-c", "(from Release 17, owner, 28 Nov 2026) moved")])
        self.assertIn("own release", rc.errors(self.root)[0])

    def test_whole_plan_continue_ref_is_shown(self):
        self.fixture()
        self.page(17, [self.line("03", "03-c", "(from Release 16, owner, 28 Nov 2026; continue release/16/plan-03 4a2bad18) moved")])
        self.assertEqual(rc.errors(self.root), [])
        self.assertIn("| owner, 28 Nov 2026 | release/16/plan-03 4a2bad18 |", rc.report(self.root, 17))

    def test_fresh_renders_as_fresh_start_and_missing_stays_dash(self):
        self.fixture()
        self.page(17, [self.line("03", "03-c", "(from Release 16, owner, 28 Nov 2026; continue fresh) moved"),
                       self.line("04", "04-d", "(from Release 16, owner, 28 Nov 2026) moved")])
        self.assertEqual(rc.errors(self.root), [])
        out = rc.report(self.root, 17)
        self.assertIn("| owner, 28 Nov 2026 | fresh start |", out)
        self.assertIn("| owner, 28 Nov 2026 | — |", out)

    def test_rows_line_may_sit_in_next_release_while_source_is_open(self):
        self.fixture()
        self.page(17, [self.line("01", "01-a", "(rows from Release 16: A-1, A-2) rest of it")])
        self.assertEqual(rc.errors(self.root), [])
        self.assertEqual(rc.homes(self.root)["01-a"], [16])

    def test_rows_line_with_another_claim_or_bad_shape(self):
        self.fixture()
        self.page(18, [self.line("01", "01-a", "(from Release 16, owner, 28 Nov 2026) whole")])
        self.page(17, [self.line("01", "01-a", "(rows from Release 16: A-1) rest")])
        self.assertTrue(any("may carry no other claim" in e for e in rc.errors(self.root)))
        (self.root / "releases" / "18.md").unlink()
        self.page(17, [self.line("01", "01-a", "(rows from Release 16: Z-9) rest")])
        self.assertIn("rows Z-9 are not in", rc.errors(self.root)[0])
        self.page(17, [self.line("01", "01-a", "(rows from Release 16) rest")])
        self.assertIn("is incomplete", rc.errors(self.root)[0])

    def test_stale_section_is_a_view_error(self):
        import views
        self.fixture()
        carry = views.release_carry_views(self.root)
        views._otto_views.sync(self.root, carry)
        self.assertEqual([m for v in carry for m in views.check_view(v, self.root)], [])
        self.plan("02-b", a="Release 17 (Lead, 1 Dec 2026) — new")
        self.assertEqual(len([m for v in carry for m in views.check_view(v, self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
