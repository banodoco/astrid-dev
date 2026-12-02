"""Focused WF-3 transition tests; authored records in a disposable tree."""
from pathlib import Path
import re
import shutil
import tempfile
from types import SimpleNamespace
import unittest

from otto.transitions import run_transition
from otto_dev import register_dev_transitions
from workspace import get_workspace


ROOT = Path(__file__).resolve().parents[1]
TASKS = """# Tasks — Demo
**Test inventory:** scripts/test_demo.py

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |
| R Review rounds (at most 1 round) | S | all other tasks | read-only | Inspect candidate and focused proof | rounds used: 0 of 1 |
"""
INPUTS = """# Inputs — Demo

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Owner approved the demo in https://github.com/example/demo/issues/1
**Prior art:** Existing example implementation at https://github.com/example/demo/blob/main/demo.py
**Approach:** Reuse the implementation rather than create a separate framework.
**Challenge:** Not needed — A small bounded change.
**Proof and limits:** The demo renders on the supplied scratch fixture; other machines are not proved.
**Review rounds:** R at most 1 round, agreed by the owner; total 1.
**Accountable:** manager-demo

## Owner decisions

None.

## Source identities

The pinned source and destination are recorded.

## References

[Tasks](tasks.md)
"""


class DevPlanningTransitionsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        settings = get_workspace()
        self.projects = self.root / settings.relative_path("projects")
        self.templates = self.root / settings.relative_path("templates")
        self.projects.mkdir(parents=True)
        self.templates.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(settings.paths["templates"], self.templates)
        (self.projects / "index.md").write_text(
            "# Plans\n\n<!-- plan-catalog:start -->\n<!-- plan-catalog:end -->\n",
            encoding="utf-8")
        (self.projects / "priority.md").write_text("# Priority\n\n## Order\n\n",
                                                   encoding="utf-8")
        self.workspace = SimpleNamespace(
            root=self.root, paths={"projects": self.projects, "templates": self.templates})
        self.transitions = {t.name: t for t in register_dev_transitions(self.workspace)}

    def invoke(self, name, dry_run=False, **args):
        return run_transition(self.workspace, self.transitions[name],
                              SimpleNamespace(**args), dry_run=dry_run)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def create(self):
        receipt = self.invoke("plan-new", slug="demo")
        self.assertTrue(receipt.ok, receipt.render())
        return self.projects / "01-demo"

    def define(self):
        folder = self.create()
        plan = folder / "plan.md"
        text = plan.read_text(encoding="utf-8")
        text = text.replace("Pending — define the creator outcome", "Show the demo.")
        text = text.replace("Pending — agree scope and readiness", "—")
        text = text.replace("**Vision gaps:** Pending — select the actual gap or record an enabler reason",
                            "**Vision role:** Foundational enabler — supplies a shared demo fixture.")
        plan.write_text(text, encoding="utf-8")
        (folder / "inputs.md").write_text(INPUTS, encoding="utf-8")
        (folder / "tasks.md").write_text(TASKS, encoding="utf-8")
        return folder

    def test_scaffold_dry_run_and_repeat(self):
        before = self.snapshot()
        dry = self.invoke("plan-new", slug="demo", dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(len(dry.planned_changes), 4)
        self.assertEqual(self.snapshot(), before)
        folder = self.create()
        self.assertEqual({p.name for p in folder.iterdir()}, {"plan.md", "inputs.md", "tasks.md"})
        self.assertIn("**Status:** queued", (folder / "plan.md").read_text(encoding="utf-8"))
        self.assertIn("[Plan 01](01-demo/plan.md)",
                      (self.projects / "index.md").read_text(encoding="utf-8"))
        before = self.snapshot()
        repeat = self.invoke("plan-new", slug="demo")
        self.assertEqual(repeat.status, "no-op", repeat.render())
        self.assertEqual(self.snapshot(), before)

    def test_slug_collision_does_not_replace_an_edited_plan(self):
        folder = self.create()
        with (folder / "inputs.md").open("a", encoding="utf-8") as handle:
            handle.write("\nA real decision.\n")
        before = self.snapshot()
        receipt = self.invoke("plan-new", slug="demo")
        self.assertIn("slug already in use", receipt.render())
        self.assertFalse(receipt.ok)
        self.assertEqual(self.snapshot(), before)

    def test_ready_records_checklist_and_date_without_status_change(self):
        folder = self.define()
        before = self.snapshot()
        dry = self.invoke("plan-ready", plan="01", dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(len(dry.planned_changes), 1)
        self.assertEqual(self.snapshot(), before)
        receipt = self.invoke("plan-ready", plan="01")
        self.assertTrue(receipt.ok, receipt.render())
        self.assertEqual(len(receipt.changed), 1)
        text = (folder / "inputs.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^\*\*Readiness:\*\* \d{4}-\d\d-\d\d — \[x\] ")
        self.assertIn("agreed review budget", text)
        self.assertIn("task inventory and focused proofs", text)
        self.assertIn("Run start or Accountable", text)
        self.assertIn("**Status:** queued", (folder / "plan.md").read_text(encoding="utf-8"))
        after = self.snapshot()
        self.assertEqual({key for key in after if after[key] != before[key]},
                         {str(folder.relative_to(self.root) / "inputs.md")})
        repeated = self.invoke("plan-ready", plan="01-demo")
        self.assertEqual(repeated.status, "no-op", repeated.render())
        self.assertEqual(self.snapshot(), after)

    def test_readiness_refuses_each_missing_item_before_any_effect(self):
        folder = self.define()
        cases = (
            ("inputs.md", INPUTS.replace("Existing example implementation", "Pending — investigate"),
             "Pending"),
            ("inputs.md", INPUTS.replace("https://github.com/example/demo/blob/main/demo.py", ""),
             "Prior art"),
            ("inputs.md", INPUTS.replace("Accepted — Owner approved", "Pending — owner considering"),
             "Scope decision"),
            ("inputs.md", INPUTS.replace("Not needed — A small bounded change.", "Unknown"),
             "Challenge"),
            ("inputs.md", INPUTS.replace("R at most 1 round, agreed by the owner; total 1.",
                                         "Pending — Next: owner confirms."),
             "Review rounds"),
            ("tasks.md", TASKS.replace("rounds used: 0 of 1", "rounds used: 2 of 1"),
             "rounds used: 0 of 1"),
            ("tasks.md", TASKS.replace("**Test inventory:** scripts/test_demo.py", ""),
             "Test inventory"),
            ("tasks.md", TASKS.replace("python3 -m unittest test_demo", "—"),
             "focused proof"),
            ("inputs.md", INPUTS.replace("**Accountable:** manager-demo", ""),
             "Run start or Accountable"),
        )
        for filename, text, diagnostic in cases:
            path = folder / filename
            original = path.read_text(encoding="utf-8")
            try:
                path.write_text(text, encoding="utf-8")
                before = self.snapshot()
                for dry_run in (True, False):
                    with self.subTest(diagnostic=diagnostic, dry_run=dry_run):
                        result = self.invoke("plan-ready", plan="01", dry_run=dry_run)
                        self.assertFalse(result.ok, result.render())
                        self.assertIn(diagnostic, result.render())
                        self.assertEqual(result.changed, ())
                        self.assertEqual(result.posted, ())
                        self.assertEqual(self.snapshot(), before)
            finally:
                path.write_text(original, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
