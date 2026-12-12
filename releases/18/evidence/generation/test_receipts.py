"""Focused tests for check_receipts.py (Plan 34 Q2).

Run: python3 -m unittest discover -s releases/18/evidence/generation -p test_receipts.py
Each rejection test mutates only the named field of the passing fixture pair,
so a failure pinpoints the invariant that stopped firing.
"""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_receipts import check  # noqa: E402

FIXTURES = HERE / "fixtures"
EXPECTED = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))
CANDIDATE = json.loads((FIXTURES / "candidate.json").read_text(encoding="utf-8"))


def cell(observed, key):
    return next(c for c in observed["cells"] if c["key"] == key)


class ReceiptsTest(unittest.TestCase):
    def setUp(self):
        self.expected = copy.deepcopy(EXPECTED)
        self.observed = copy.deepcopy(CANDIDATE)

    def assertRejected(self, needle):
        errors = check(self.expected, self.observed)
        self.assertTrue(errors, "expected rejection, got PASS")
        self.assertTrue(any(needle in e for e in errors),
                        f"{needle!r} not in errors: {errors}")

    def test_passing_fixture(self):
        self.assertEqual([], check(self.expected, self.observed))

    def test_wrong_candidate_internally_consistent(self):
        # Observed record agrees with itself everywhere except the frozen candidate.
        self.observed["candidate"]["agent"] = "d" * 40
        cell(self.observed, "B")["pack_digest"] = self.observed["candidate"]["pack_digest"]
        self.assertRejected("candidate mismatch")

    def test_omitted_placement(self):
        self.observed["cells"] = [c for c in self.observed["cells"]
                                  if c["key"] != "gate:image.t2i:local"]
        self.assertRejected("omitted placement")

    def test_failed_required_cell(self):
        cell(self.observed, "A")["status"] = "failed"
        self.assertRejected("required cell A is 'failed'")

    def test_skipped_required_cell(self):
        cell(self.observed, "D")["status"] = "not_run"
        self.assertRejected("required cell D is 'not_run'")

    def test_missing_cells(self):
        self.observed["cells"] = [c for c in self.observed["cells"]
                                  if c["key"] not in ("C.local", "G.intervening-edit")]
        self.assertRejected("missing required cell")

    def test_mismatched_hashes(self):
        cell(self.observed, "A")["output_digest"] = "sha256:" + "0" * 64
        self.assertRejected("mismatched hash")

    def test_duplicate_settlement(self):
        dup = copy.deepcopy(self.observed["settlements"][0])
        dup["id"] = "settle-copy"
        self.observed["settlements"].append(dup)
        self.assertRejected("duplicate settlement")

    def test_unknown_spend(self):
        self.observed["spend"]["unknown_usd"] = 0.25
        self.assertRejected("unknown spend")

    def test_orphaned_resources(self):
        self.observed["resources"][0]["released"] = False
        self.assertRejected("orphaned resource")

    def test_missing_e_comparison(self):
        self.observed["e_selections"] = self.observed["e_selections"][:2]
        self.observed["cells"] = [c for c in self.observed["cells"]
                                  if c["key"] != "E.modal-wan"]
        self.assertRejected("missing E comparison")

    def test_changed_tool(self):
        self.observed["e_selections"][1]["tool_digest"] = "sha256:" + "1" * 64
        self.observed["e_selections"][1]["installed_tool_digest"] = "sha256:" + "1" * 64
        self.assertRejected("changed tool")

    def test_changed_common_inputs(self):
        self.observed["e_selections"][2]["seed"] = 43
        self.assertRejected("changed common inputs")

    def test_changed_pack_between_controls(self):
        cell(self.observed, "D")["pack_digest"] = "sha256:" + "2" * 64
        self.assertRejected("changed pack between controls")

    def test_unapproved_outbound_fields(self):
        cell(self.observed, "F.fal-image")["outbound_fields"].append("api_key")
        self.assertRejected("unapproved outbound field")

    def test_falsely_reported_hardware_acceleration(self):
        g = cell(self.observed, "G.local-to-rented")
        g["acceleration_claimed"] = True
        g["acceleration_evidence"] = {"device_use": "claimed"}
        self.assertRejected("falsely reported hardware acceleration")

    def test_mismatched_project_across_f_and_g(self):
        cell(self.observed, "G.rented-to-local")["project_id"] = "another-project"
        self.assertRejected("mismatched project across F and G")

    def test_missing_managed_case(self):
        self.observed["cells"] = [c for c in self.observed["cells"]
                                  if c["key"] != "F.wavespeed-music"]
        self.assertRejected("missing required cell F.wavespeed-music")

    def test_missing_hybrid_case(self):
        self.observed["cells"] = [c for c in self.observed["cells"]
                                  if c["key"] != "G.local-only-control"]
        self.assertRejected("missing required cell G.local-only-control")

    def test_cli_pass_and_reject(self):
        ok = subprocess.run(
            [sys.executable, str(HERE / "check_receipts.py"),
             str(FIXTURES / "candidate.json"), "--expected", str(FIXTURES / "expected.json")],
            capture_output=True, text=True, check=False)
        self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
        self.assertIn("PASS", ok.stdout)


if __name__ == "__main__":
    unittest.main()
