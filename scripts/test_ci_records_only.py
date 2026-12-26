from contextlib import chdir
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest
from unittest.mock import patch

from otto.project_ci import classify
from ci_records_only import added_faults, _ready_at, main


class RecordsOnlyClassifierTests(unittest.TestCase):
    def test_declared_project_scope_from_git(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                subprocess.run(["git", "-C", directory, "-c", "user.name=test", "-c",
                                "user.email=test@example.com", *args], check=True)

            git("init", "-q")
            (root / "otto.toml").write_text(
                '[paths]\nprojects="work"\n[[record_kinds]]\nname="project"\n'
                'root="projects"\nfiles=["*/plan.md"]\npack=true\n')
            for name in ("09-one", "38-two"):
                (root / "work" / name).mkdir(parents=True)
                for leaf in ("plan.md", "inputs.md", "tasks.md"):
                    (root / "work" / name / leaf).write_text("before")
            git("add", ".")
            git("commit", "-qm", "base")
            for name in ("09-one", "38-two"):
                (root / "work" / name / "tasks.md").write_text("after")
            git("commit", "-qam", "tasks")
            (root / "work/09-one/plan.md").write_text("after")
            git("commit", "-qam", "plan")
            (root / "otto.toml").write_text("")
            git("commit", "-qam", "control")
            with chdir(root):
                self.assertEqual(classify("HEAD~3", "HEAD~2"), ("tasks", ("09-one", "38-two")))
                self.assertEqual(classify("HEAD~2", "HEAD~1"), ("project", ("09-one",)))
                self.assertEqual(classify("HEAD~3", "HEAD"), ("full", ()))
                self.assertEqual(classify("HEAD", "HEAD"), ("full", ()))

    def test_a_broken_reader_cannot_match_an_equally_broken_baseline(self):
        for status in (0, 1):
            with patch("ci_records_only.subprocess.run",
                       return_value=subprocess.CompletedProcess([], status, "", "broken")):
                with self.assertRaises(RuntimeError):
                    _ready_at(".", "38-two")

    def test_active_project_comparison_catches_a_new_error_and_skips_a_closed_plan(self):
        from records import PROJECTS
        with tempfile.TemporaryDirectory() as directory:
            for name in ("01-closed", "02-active"):
                folder = Path(directory) / PROJECTS / name
                folder.mkdir(parents=True)
                (folder / "plan.md").write_text(name)

            def ready(root, plan):
                self.assertEqual(plan, "02-active")
                return ["READY A"] if root == "base" else ["ERROR broken row"]

            with patch("records.project_fields", side_effect=[{"Status": "done"}, {"Status": "active"}]), \
                    patch("ci_records_only._ready_at", side_effect=ready) as reader, \
                    patch("builtins.print"):
                self.assertEqual(main(["compare-projects", "base", directory, "01-closed", "02-active"]), 1)
                self.assertEqual(reader.call_count, 2)

    def test_timing_noise_is_ignored_but_new_failures_are_reported(self):
        before = "CHECK A: gh api GET issue=2 failed http=none exit=1 attempt=1 elapsed=0.15s"
        after = before.replace("0.15s", "0.31s")
        changed = after.replace("issue=2", "issue=3")
        self.assertEqual(added_faults([before, "ERROR row"], [after, changed, "ERROR row", "ERROR row"]),
                         (["ERROR row"], [changed]))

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
        # Both the package pin and the selector come from trusted revisions.
        self.assertIn("git show HEAD^1:otto.toml", classify)
        self.assertIn('show "$pin:otto/project_ci.py"', classify)
        self.assertIn('python3 -I "$RUNNER_TEMP/project_ci.py" plan --github', classify)
        self.assertIn("scope=full", classify)
        self.assertIn("steps.records.outputs.scope == 'tasks'", classify)
        self.assertIn("steps.records.outputs.scope == 'project'", classify)
        self.assertIn("vars.OTTO_PROJECT_CI == '' || vars.OTTO_PROJECT_CI == 'enabled'", classify)
        # -I also hides pip's user site. -P excludes the working tree while
        # leaving the runner's verified install available in either location.
        installed = "env -u PYTHONPATH python3 -P -m otto.project_ci"
        self.assertIn(installed + " run --scope", classify)
        self.assertIn(installed + " audit", self.workflow)
        self.assertIn("python3 scripts/astrid_dev.py sync", classify)
        self.assertIn("github.event_name == 'pull_request' && needs.classify.outputs.records_only != 'true'",
                      self.workflow.split("  classify:\n", 1)[0])
        self.assertIn('test "$(git rev-parse HEAD^2)" = "$PR_HEAD_SHA"', classify)
        self.assertIn('scripts/ci_records_only.py "$command"', classify)
        self.assertIn("project) command=compare-projects", classify)

    def test_the_aggregate_accepts_skipped_shards_only_for_records(self):
        aggregate = self.workflow.split("  documentation:\n", 1)[1].split("  refresh-generated:\n", 1)[0]
        self.assertIn("vision-consumer-contract, project-validation]", aggregate)
        self.assertEqual(aggregate.count("if: needs.classify.outputs.records_only != 'true'"), 4)
        script = textwrap.dedent(aggregate.split("        run: |\n", 1)[1].split("      - uses:", 1)[0])
        records = dict(GITHUB_EVENT_NAME="pull_request", RECORDS_ONLY="true", SCOPE="tasks",
                       CLASSIFY_RESULT="success", WORKSPACE_RESULT="success",
                       CONSUMER_RESULT="success", PROJECT_RESULT="success", TEST_RESULT="skipped",
                       CLASSIFIED_TREE="a", WORKSPACE_TREE="a", CONSUMER_TREE="a")

        def passes(**updates):
            return subprocess.run(["bash", "-c", script], env={**os.environ, **records, **updates},
                                  capture_output=True).returncode == 0

        self.assertTrue(passes())
        self.assertTrue(passes(SCOPE="project"))
        self.assertFalse(passes(SCOPE="full"))
        for key in ("CLASSIFY_RESULT", "WORKSPACE_RESULT", "CONSUMER_RESULT", "PROJECT_RESULT"):
            for status in ("failure", "cancelled", "skipped", ""):
                self.assertFalse(passes(**{key: status}), (key, status))
        for key in ("CLASSIFIED_TREE", "WORKSPACE_TREE", "CONSUMER_TREE"):
            self.assertFalse(passes(**{key: "different"}))
        self.assertFalse(passes(GITHUB_EVENT_NAME="push"))
        self.assertFalse(passes(TEST_RESULT="failure"))
        self.assertFalse(passes(RECORDS_ONLY="false"))
        self.assertFalse(passes(RECORDS_ONLY="false", PROJECT_RESULT="skipped"))
        self.assertTrue(passes(RECORDS_ONLY="false", TEST_RESULT="success", PROJECT_RESULT="skipped"))


if __name__ == "__main__":
    unittest.main()
