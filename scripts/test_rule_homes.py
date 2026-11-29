import tempfile
import unittest
from pathlib import Path

import rule_homes

ROOT = Path(__file__).resolve().parents[1]


class RuleHomesTests(unittest.TestCase):
    def test_real_tree_passes(self):
        self.assertEqual(rule_homes.errors(ROOT), [])

    def test_a_blank_protocol_section_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "templates/release").mkdir(parents=True)
            (root / "agent").mkdir()
            text = (ROOT / rule_homes.LANE_TEMPLATE).read_text(encoding="utf-8")
            proof = next(l for l in text.splitlines() if l.startswith("- **Proof.**"))
            text = text.replace(proof, "- **Proof.** <Who runs the focused proof and what counts as evidence.>")
            (root / rule_homes.LANE_TEMPLATE).write_text(text, encoding="utf-8")
            (root / rule_homes.README).write_text("| Rule | Home |\n", encoding="utf-8")
            found = rule_homes.errors(root)
            self.assertEqual(len(found), 1)
            self.assertIn("'Proof.'", found[0])

    def test_missing_index_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "agent").mkdir()
            (root / rule_homes.README).write_text("Link, don't restate.\n", encoding="utf-8")
            self.assertEqual(len(rule_homes.errors(root)), 1)


class LayoutTests(unittest.TestCase):
    def test_real_tree_has_only_roles_and_workstreams(self):
        self.assertEqual(rule_homes.layout_errors(ROOT), [])

    def test_a_loose_folder_fails_and_an_owner_folder_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "agent/guides/x").mkdir(parents=True)
            (root / "agent/guides/x/README.md").write_text("x", encoding="utf-8")
            (root / "agent/shared/workstreams/w").mkdir(parents=True)
            (root / "agent/shared/workstreams/w.md").write_text("w", encoding="utf-8")
            (root / "agent/shared/workstreams/w/tool.sh").write_text("t", encoding="utf-8")
            found = rule_homes.layout_errors(root)
            self.assertEqual(len(found), 1)
            self.assertIn("agent/guides/x/README.md", found[0])


if __name__ == "__main__":
    unittest.main()
