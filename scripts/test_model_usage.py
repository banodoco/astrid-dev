"""Model provenance is recorded during work, not invented during review."""
import json
import tempfile
import unittest
from pathlib import Path
from model_usage import agent_tree, append_record, make_record, read_records, summarize


class ModelUseTests(unittest.TestCase):
    def test_live_append_and_summary(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            item = make_record("N", "implementation", "task-1", "self-reported",
                               model_id="<id>", provider="<provider>", effort="high")
            append_record(root, item)
            rows = read_records(root)
            self.assertEqual(len(rows), 1)
            summary = summarize(rows)
            self.assertIn("Routes used: N for implementation (1 invocation(s))", summary)
            self.assertNotIn("<id>", summary)
            self.assertNotIn("override", summary)
            self.assertIn("Not recorded", summarize([]))
            self.assertEqual((root / "model-usage.jsonl").read_text().count("\n"), 1)

    def test_summary_is_accepted_by_completion_receipt_validator(self):
        from check_completion import assess_completion
        summary = summarize([make_record("N", "implementation", "task-1", "self-reported")])
        self.assertTrue(summary.startswith("Routes used: N for implementation"))
        plan = ("# Result\n\n**Vision role:** Foundational enabler — "
                "not a directly linked gap.\n")
        receipt = (
            "## Completion assessment — Plan 20\n"
            "Evidence: https://github.com/banodoco/astrid-dev/pull/15\n"
            "Completion: Yes — The accepted deliverable was independently checked.\n"
            "Implementation PRs: None — Research-only deliverable with no product code.\n"
            "Integrated candidate: None — No code was changed in this project.\n"
            "Unproven: Remaining environments are explicitly out of scope.\n"
            "Gap impact: None — This enabler has no directly attributed outcome.\n"
            + summary + "\n"
        )
        self.assertEqual(assess_completion("20-example/plan.md", plan, receipt), [])

    def test_verified_claim_requires_receipt(self):
        with self.assertRaisesRegex(ValueError, "requires a source"):
            make_record("S", "review", "task", "runtime-observed")
        self.assertEqual(make_record("S", "review", "task", "runtime-observed",
                                     receipt="run/actual.json")["basis"], "runtime-observed")

    def test_route_is_required_and_checked(self):
        with self.assertRaises(ValueError):
            make_record("Q", "research", "task", "self-reported")
        with self.assertRaises(ValueError):
            make_record("N", "research", "", "self-reported")
        self.assertEqual(make_record("T", "implementation", "copy pass", "self-reported")["route"], "T")

    def test_override_is_summarized_only_when_present(self):
        summary = summarize([
            make_record("X", "review", "t1", "self-reported", override="<name>"),
            make_record("N", "implementation", "t2", "self-reported"),
            make_record("N", "implementation", "t3", "self-reported")])
        self.assertIn("N for implementation (2 invocation(s))", summary)
        self.assertIn("X for review (1 invocation(s), override: <name>)", summary)
        self.assertEqual(summary.count("override"), 1)

    def test_old_record_without_route_is_summarized_safely(self):
        old = {"provider": "p", "model_id": "m", "role": "review", "task": "t",
               "basis": "self-reported"}
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "model-usage.jsonl").write_text(json.dumps(old) + "\n")
            summary = summarize(read_records(Path(t)))
        self.assertIn("route not recorded for review", summary)
        self.assertNotIn("m/", summary)

    def test_private_tree_handles_late_parent_siblings_and_a_model_change(self):
        def use(agent, parent, model=""):
            return make_record("N", "testing", "card", "self-reported", agent_id=agent,
                               parent_id=parent, model_id=model)

        child = use("child-1", "worker-a", "one")
        rows = [child, use("child-2", "worker-a"), use("child-1", "worker-a", "two")]
        self.assertIn("worker-a (parent record missing)", agent_tree(rows))
        rows += [use("worker-a", "", "root-model"), use("nested", "child-2"), use("", "")]
        tree = agent_tree(rows)
        self.assertNotIn("missing", tree)
        self.assertIn("worker-a\n", tree)
        self.assertEqual(tree.count("  child-1\n"), 1)
        self.assertIn("  child-2\n", tree)
        self.assertIn("    nested\n", tree)
        self.assertIn("unknown/one  self-reported", tree)
        self.assertIn("unknown/two  self-reported", tree)
        self.assertIn("unknown/unknown", tree)
        self.assertIn("without an agent ID: 1", tree)
        self.assertEqual(summarize(rows), summarize([use("", "")] * len(rows)))

    def test_parent_links_are_unambiguous(self):
        def use(agent, parent):
            return make_record("X", "research", "task", "self-reported", agent_id=agent,
                               parent_id=parent)

        for agent, parent in [("", "parent"), ("me", "me"), ("a\nb", "")]:
            with self.assertRaises(ValueError):
                use(agent, parent)
        with self.assertRaisesRegex(ValueError, "conflicting parents"):
            agent_tree([use("child", "first"), use("child", "second")])
        with self.assertRaisesRegex(ValueError, "cycle"):
            agent_tree([use("a", "b"), use("b", "a")])
        with self.assertRaises(ValueError):
            make_record("N", "testing", "task", "runtime-observed", receipt="   ")

    def test_bad_source_is_reported(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "model-usage.jsonl").write_text("nonsense\n")
            with self.assertRaisesRegex(ValueError, "malformed"):
                read_records(Path(t))


if __name__ == "__main__":
    unittest.main()
