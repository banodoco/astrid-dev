"""Pin the PK-7 independent-author trial: the recorded session and the record must agree.

The trial itself needs the installed product, so it is replayed by
``independent_author/run_trial.py`` against an approved local test install and
its transcript is committed beside this test. This test is stdlib-only: it
re-reads that transcript and the record and fails if either stops showing the
outcomes PK-7 claims — a changed palette, recovery from a bad API version, a
diagnosed identical key, an actionable refusal for the absent colour service, a
disabled adapter, clean removal and an unchanged host digest.
"""

from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRANSCRIPT = HERE / "independent_author" / "transcript.json"
RECORD = HERE / "independent-author.md"

STEPS = [
    ("setup", "Empty workspace, two hosts with a palette point each"),
    ("discover", "Discover the caption host's palette point"),
    ("scaffold", "Scaffold a novel contribution with the CLI"),
    ("author", "Author the novel contribution, the toolkit and the chart adapter"),
    ("public-interfaces", "Scan the author's own code for private astrid.core imports"),
    ("bad-api", "Deliberate bad API version, then recovery"),
    ("caller", "Author a public caller and an optional colour service"),
    ("relationships", "Follow the relationships in both directions"),
    ("identical-keys", "Diagnose one contribution key declared for two points"),
    ("swatch", "Run the swatch command for both hosts"),
    ("absent-service", "Ask for the optional colour service with it withheld"),
    ("disable", "Disable the optional chart adapter in the project config"),
    ("lifecycle", "Install, update, rollback and removal through the real transaction"),
]


class IndependentAuthorTrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.transcript = json.loads(TRANSCRIPT.read_text(encoding="utf-8"))
        cls.steps = {step["step"]: step for step in cls.transcript["steps"]}
        cls.record = RECORD.read_text(encoding="utf-8")
        cls.record_flat = re.sub(r"\s+", " ", cls.record.lower())

    def test_transcript_covers_every_step_in_order_without_failure(self) -> None:
        self.assertEqual([(s["step"], s["title"]) for s in self.transcript["steps"]], STEPS)
        self.assertEqual(self.transcript["failures"], [], "the trial recorded a failing check")

    def test_discovery_publishes_the_point_contract(self) -> None:
        output = self.steps["discover"]["cli"]["output"]
        self.assertIn("owner: caption_tool", output)
        self.assertIn("api: 1..2", output)
        self.assertIn("effects: none, read", output)
        self.assertIn("docs/packs/workflow-authoring.md#start-here", output)

    def test_the_authors_own_code_imports_no_private_astrid_core_module(self) -> None:
        step = self.steps["public-interfaces"]
        self.assertTrue(step["files_scanned"], "the author wrote no Python to scan")
        self.assertEqual(step["violations"], [])
        for path, modules in step["files_scanned"].items():
            for module in modules:
                self.assertFalse(module == "astrid.core" or module.startswith("astrid.core."),
                                 f"{path} imports private module {module}")
        self.assertEqual(step["astrid_imports"], [])

    def test_scaffold_writes_a_contribution_and_declares_the_owner(self) -> None:
        step = self.steps["scaffold"]
        self.assertIn("caption_tool.palette/caption_palette.yaml", step["contribution"])
        self.assertIn("caption_tool", step["manifest_text"])
        self.assertEqual(step["cli"]["exit"], 0)

    def test_bad_api_version_is_refused_then_recovers(self) -> None:
        step = self.steps["bad-api"]
        refused = step["refused"]["output"]
        self.assertIn("api 7", refused)
        self.assertIn("supports 1..2", refused)
        self.assertIn("fix: set api to a supported version (1..2)", refused)
        self.assertIn("valid:", step["recovered"]["output"])

    def test_the_caller_declares_both_calls_and_both_hosts_list_their_palette(self) -> None:
        step = self.steps["relationships"]
        caption = [edge for edge in step["caption_tool_extended_by"]
                   if edge["contribution"] == "chroma_caption.caption_palette"]
        chart = [edge for edge in step["chart_tool_extended_by"]
                 if edge["contribution"] == "chroma_chart.chart_palette"]
        self.assertEqual([edge["state"] for edge in caption], ["active"])
        self.assertEqual([edge["state"] for edge in chart], ["active"])
        self.assertEqual(sorted(step["caption_call_requires"]), ["caption_tool", "chroma"])
        self.assertEqual(sorted(call["operation"] for call in step["caption_call_calls"]),
                         ["palette.lookup", "palette.render"])
        self.assertEqual(step["problems"], [])

    def test_identical_keys_are_diagnosed_with_both_paths_and_a_fix(self) -> None:
        problems = [problem for problem in self.steps["identical-keys"]["problems"]
                    if problem["kind"] == "repeated_key"]
        self.assertEqual(len(problems), 1)
        problem = problems[0]
        self.assertIn("caption_tool.palette", problem["error"])
        self.assertIn("chart_tool.palette", problem["error"])
        self.assertIn("rename one contribution file", problem["fix"])

    def test_the_swatch_command_runs_for_both_hosts_with_different_output(self) -> None:
        outputs = self.steps["swatch"]["outputs"]
        self.assertEqual(sorted(outputs), ["caption", "chart"])
        for palette, observed in outputs.items():
            self.assertTrue(observed["digest"], f"{palette} produced no swatch")
            self.assertEqual(observed["receipt"]["kind"], "chroma_swatch")
        self.assertNotEqual(outputs["caption"]["digest"], outputs["chart"]["digest"])

    def test_the_absent_colour_service_is_refused_actionably(self) -> None:
        step = self.steps["absent-service"]
        self.assertEqual(step["answer"]["installed"], False)
        self.assertNotEqual(step["answer"]["status"], "ok")
        self.assertTrue(step["answer"]["remedies"])
        self.assertIn("colorsvc", step["answer"]["remedies"][0]["reason"])
        self.assertTrue(step["answer"]["remedies"][0]["fix"])
        self.assertIn("chroma_caption.caption_palette", step["contributions_still_usable"]["caption_tool.palette"])
        self.assertIn("chroma_chart.chart_palette", step["contributions_still_usable"]["chart_tool.palette"])

    def test_disabling_the_adapter_is_reported_and_reversible(self) -> None:
        step = self.steps["disable"]
        self.assertEqual([problem["id"] for problem in step["disabled"]],
                         ["chroma_chart.chart_palette"])
        self.assertEqual([edge["state"] for edge in step["chart_tool_extended_by"]], ["disabled"])
        self.assertEqual([edge["state"] for edge in step["caption_tool_extended_by"]], ["active"])

    def test_lifecycle_changes_declarations_and_removes_cleanly(self) -> None:
        step = self.steps["lifecycle"]
        self.assertEqual(sorted(step["installed"]),
                         ["caption_tool", "chart_tool", "chroma", "chroma_caption", "chroma_chart"])
        before = step["before"]["chroma_caption.caption_palette"]["declared"]
        after = step["after_update"]["chroma_caption.caption_palette"]["declared"]
        self.assertNotEqual(before["colors"], after["colors"], "the host output did not change")
        self.assertEqual(step["after_rollback"], step["before"], "rollback did not restore the output")
        self.assertEqual(list(step["after_removal"]), ["chroma_caption.caption_palette"])
        swatch = step["swatch"]
        self.assertTrue(swatch["before"]["digest"], "no rendered swatch before the update")
        self.assertNotEqual(swatch["before"]["digest"], swatch["after_update"]["digest"],
                            "the rendered swatch did not change on update")
        self.assertEqual(swatch["before"]["digest"], swatch["after_rollback"]["digest"],
                         "rollback did not restore the rendered swatch")
        self.assertEqual(swatch["before"]["receipt"]["inputs"]["colors"],
                         swatch["after_rollback"]["receipt"]["inputs"]["colors"])
        self.assertNotEqual(swatch["before"]["receipt"]["inputs"]["colors"],
                            swatch["after_update"]["receipt"]["inputs"]["colors"])
        self.assertTrue(swatch["after_removal"]["ok"])
        self.assertEqual(step["host_digest"]["before"], step["host_digest"]["after_removal"])

    def test_the_record_names_the_transcript_digest(self) -> None:
        digest = hashlib.sha256(TRANSCRIPT.read_bytes()).hexdigest()
        self.assertIn(f"sha256:{digest}", self.record)

    def test_the_record_names_the_pins_and_every_required_outcome(self) -> None:
        for pin in ("30037577815eeed2eafc40adaa2ad6bbe1a78cd6",
                    "b9cf378a0bb19cfc27d50a97aa685a404372847e",
                    "d9cdf4dd753df61619ce420feb77793715e5018b",
                    "f96b87bf6f685acba8b2874c79c24f6f80afb066"):
            self.assertIn(pin, self.record, f"the record omits pin {pin}")
        for claim in ("changed the recorded contribution declarations", "bad api version", "identical keys",
                      "absent colour service", "disable", "rollback", "unchanged host digest",
                      "rendered swatch changed", "restored the rendered swatch",
                      "no authored file imports a private astrid.core module"):
            self.assertIn(claim, self.record_flat, f"the record omits {claim!r}")
        self.assertRegex(self.record, r"^# PK-7\b", re.M)


if __name__ == "__main__":
    unittest.main()
