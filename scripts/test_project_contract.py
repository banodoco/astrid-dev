"""Focused identity and gap-link tests shared by CI and the public feed."""
import unittest
from project_contract import plan_gap_ids, project_number

class ProjectContractTests(unittest.TestCase):
    def test_equivalent_declared_ids_preserve_project_gap_roles_and_hrefs(self):
        from test_workspace import assert_id_probe
        assert_id_probe(self, r"""
from project_contract import plan_gap_links, project_number
text = ("**Vision gaps:** [Execution](../../vision/gaps/F-003-creative-execution.md) "
        "(primary); [Control](../../vision/gaps/F-002-safe-user-control.md) (supporting).\n")
assert project_number("plans/114-alpha/plan.md") == "114"
assert plan_gap_links(text) == [
    ("F-003", "primary", "../../vision/gaps/F-003-creative-execution.md"),
    ("F-002", "supporting", "../../vision/gaps/F-002-safe-user-control.md")]
for bad in (text.replace("F-003", "F-03").replace("F-002", "F-02"),
            text.replace("../../vision/gaps/", "../../other/gaps/"),
            text.replace("F-002", "F-003"),
            text.replace("(primary)", "(supporting)")):
    try:
        plan_gap_links(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(bad)
""")

    def test_gap_links_and_enabler(self):
        text = ("**Vision gaps:** [Execution](../../vision/gaps/F-003-creative-execution.md) "
                "(primary); [Control](../../vision/gaps/F-002-safe-user-control.md) (supporting).\n")
        self.assertEqual(plan_gap_ids(text), ["F-003", "F-002"])
        self.assertEqual(plan_gap_ids("**Vision role:** Foundational enabler — documentation\n"), [])

    def test_only_explicit_enabler_roles_are_gapless(self):
        for role in (
            "Foundational enabler",
            "Foundational enabler — documentation",
            "Communication enabler",
            "Communication enabler — explains the vision",
        ):
            with self.subTest(role=role):
                self.assertEqual(plan_gap_ids("**Vision role:** " + role + "\n"), [])
        for role in (
            "Unresolved; ask later",
            "Foundational enablerish — not a role",
            "Communication enablerish — not a role",
            "Foundational enabler — ",
        ):
            with self.subTest(role=role):
                with self.assertRaisesRegex(ValueError, "unsupported Vision role"):
                    plan_gap_ids("**Vision role:** " + role + "\n")

    def test_rejects_duplicates_and_ambiguity(self):
        gap = "**Vision gaps:** [Execution](../../vision/gaps/F-003-creative-execution.md)\n"
        for text in ["# Missing", gap + gap,
                     gap + "**Vision role:** Foundational enabler\n",
                     "**Vision gaps:** missing link\n",
                     "**Vision gaps:** [1](../../vision/gaps/F-003-a.md) [2](../../vision/gaps/F-003-b.md)"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                plan_gap_ids(text)

    def test_primary_gap_must_be_first_and_unique(self):
        first = "[One](../../vision/gaps/F-001-platform-reliability.md)"
        second = "[Two](../../vision/gaps/F-002-safe-user-control.md)"
        for entry in [
            "**Vision gaps:** " + first + " (supporting).\n",
            "**Vision gaps:** " + first + " (primary) " + second + " (primary).\n",
            "**Vision gaps:** " + first + " (supporting) " + second + " (primary).\n",
        ]:
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                plan_gap_ids(entry)

    def test_project_ids_scale(self):
        self.assertEqual(project_number("plans/01-first/plan.md"), "01")
        self.assertEqual(project_number("plans/100-many/plan.md"), "100")
        with self.assertRaises(ValueError):
            project_number("plans/1-bad/plan.md")

if __name__ == "__main__":
    unittest.main()
