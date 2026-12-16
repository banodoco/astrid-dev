import unittest
from pathlib import Path

from ci_records_only import added_faults, records_plans, shadow_allowed


class RecordsOnlyClassifierTests(unittest.TestCase):
    def test_shadow_refuses_controls_and_mixed_changes(self):
        policy = ["docs/control/**", "scripts/ci_selection.py"]
        ordinary = ["plans/145-demo/tasks.md"]
        self.assertTrue(shadow_allowed(ordinary, policy, ["plans"]))
        self.assertFalse(shadow_allowed(ordinary, [], ["plans"]))
        self.assertFalse(shadow_allowed(ordinary, policy, ["work"]))
        self.assertTrue(shadow_allowed(["work/145-demo/tasks.md"], policy, ["work"]))
        for path in ("scripts/ci_selection.py", "docs/control/x.md", "env/install.sh",
                     "scripts/ci_records_only.py", ".github/workflows/docs.yml",
                     "scripts/ci_selection_groups.json", "agent/tool.py"):
            self.assertFalse(shadow_allowed(ordinary + [path], policy, ["plans", "agent"]), path)

    def test_only_plan_task_lists_are_records(self):
        self.assertEqual(records_plans(["plans/128-pack-renderers-assembled/tasks.md"], "plans"), ["128"])
        self.assertEqual(records_plans(["plans/38-one-process-identity/tasks.md",
                                        "plans/09-x/tasks.md",
                                        "plans/38-one-process-identity/tasks.md"], "plans"), ["09", "38"])

    def test_anything_else_takes_the_full_census(self):
        for paths in ([],
                      ["plans/128-x/tasks.md", "scripts/otto_dev.py"],
                      ["plans/128-x/README.md"],
                      ["plans/128-x/evidence/tasks.md"],
                      ["plans/tasks.md"],
                      [".github/workflows/docs.yml"],
                      ["releases/17.md"]):
            with self.subTest(paths=paths):
                self.assertIsNone(records_plans(paths, "plans"))

    def test_the_declared_projects_folder_decides(self):
        self.assertEqual(records_plans(["work/7-x/tasks.md"], "work"), ["7"])
        self.assertIsNone(records_plans(["plans/7-x/tasks.md"], "work"))

    def test_only_faults_the_change_adds_count(self):
        base = ["READY A", "CHECK P1: old", "ERROR plan has no recorded release placement"]
        head = ["READY A", "CHECK P1: old", "CHECK CR-3b: new",
                "ERROR plan has no recorded release placement", "ERROR bad row"]
        self.assertEqual(added_faults(base, head), (["ERROR bad row"], ["CHECK CR-3b: new"]))
        self.assertEqual(added_faults(head, base), ([], []))


class RecordsOnlyWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = (Path(__file__).resolve().parents[1] /
                         ".github/workflows/docs.yml").read_text(encoding="utf-8")

    def test_shards_skip_only_on_a_records_only_pull_request(self):
        tests = self.workflow.split("  documentation-tests:\n", 1)[1].split("    strategy:", 1)[0]
        self.assertIn("needs: classify", tests)
        self.assertIn("if: needs.classify.outputs.records_only != 'true'", tests)
        classify = self.workflow.split("  classify:\n", 1)[1].split("  documentation-tests:\n", 1)[0]
        self.assertIn("if: github.event_name == 'pull_request'", classify)
        # The decision comes from main's copy of the classifier, not the candidate's.
        self.assertIn("git show HEAD^1:scripts/ci_records_only.py", classify)
        self.assertIn('"$RUNNER_TEMP/classify.py" classify HEAD^1 HEAD', classify)
        self.assertIn("records_only=false", classify)

    def test_the_aggregate_accepts_skipped_shards_only_for_records(self):
        aggregate = self.workflow.split("  documentation:\n", 1)[1].split("  refresh-generated:\n", 1)[0]
        self.assertIn("needs: [classify, workspace-validation, documentation-tests, vision-consumer-contract]",
                      aggregate)
        self.assertIn('"$RECORDS_ONLY" = true ] && [ "$TEST_RESULT" = skipped', aggregate)
        self.assertIn("scripts/ci_records_only.py compare", aggregate)
        self.assertEqual(aggregate.count("if: needs.classify.outputs.records_only != 'true'"), 2)


if __name__ == "__main__":
    unittest.main()
