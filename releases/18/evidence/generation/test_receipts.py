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

    def test_duplicate_provider_charge_b_and_d_rejected(self):
        # B and D bill the same provider request under distinct settlement
        # ids, with the total corrected to include the second charge.
        cell(self.observed, "D")["provider_request_id"] = \
            cell(self.observed, "B")["provider_request_id"]
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "D", "id": "settle-d-dup",
            "provider_request_id": cell(self.observed, "B")["provider_request_id"],
            "status": "settled"})
        self.observed["spend"]["total_usd"] += 0.25
        self.assertRejected("duplicate provider charge")

    def test_duplicate_provider_charge_settlement_under_other_cell_rejected(self):
        # The duplicate is billed under another cell's settlement even
        # though that cell does not itself claim the request.
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "D", "id": "settle-d-other",
            "provider_request_id": cell(self.observed, "B")["provider_request_id"],
            "status": "settled"})
        self.observed["spend"]["total_usd"] += 0.25
        self.assertRejected("duplicate provider charge")

    def test_same_request_id_distinct_providers_allowed(self):
        # Separate providers have separate request namespaces: the same
        # request id string from Modal (B) and fal.ai (F.fal-image) is
        # not a duplicate charge.
        cell(self.observed, "B")["provider"] = "modal"
        cell(self.observed, "B")["provider_request_id"] = \
            cell(self.observed, "F.fal-image")["provider_request_id"]
        for settlement in self.observed["settlements"]:
            if settlement["cell"] == "B":
                settlement["provider_request_id"] = \
                    cell(self.observed, "F.fal-image")["provider_request_id"]
        self.assertEqual([], check(self.expected, self.observed))

    def test_duplicate_provider_charge_b_and_d_blank_label_rejected(self):
        # B and D are fixed Modal cells: a blank provider label on D (or
        # its settlement) must not disguise the repeated billed request.
        req = cell(self.observed, "B")["provider_request_id"]
        cell(self.observed, "B")["provider"] = "modal"
        cell(self.observed, "D")["provider"] = ""
        cell(self.observed, "D")["provider_request_id"] = req
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "D", "id": "settle-d-blank",
            "provider": "", "provider_request_id": req, "status": "settled"})
        self.observed["spend"]["total_usd"] += 0.25
        self.assertRejected("duplicate provider charge")

    def test_duplicate_provider_charge_b_and_d_false_runpod_label_rejected(self):
        # A false RunPod label on D must not split the fixed Modal
        # namespace shared by B and D.
        req = cell(self.observed, "B")["provider_request_id"]
        cell(self.observed, "B")["provider"] = "modal"
        cell(self.observed, "D")["provider"] = "RunPod"
        cell(self.observed, "D")["provider_request_id"] = req
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "D", "id": "settle-d-runpod",
            "provider": "runpod", "provider_request_id": req, "status": "settled"})
        self.observed["spend"]["total_usd"] += 0.25
        self.assertRejected("duplicate provider charge")

    def test_duplicate_runpod_e_arms_one_labelled_modal_rejected(self):
        # Both RunPod E arms share the frozen runpod namespace, even when
        # one arm (or its settlement) is falsely labelled Modal.
        req = "req-e-runpod-1"
        cell(self.observed, "E.runpod-comfyui")["provider_request_id"] = req
        cell(self.observed, "E.runpod-wan")["provider"] = "modal"
        cell(self.observed, "E.runpod-wan")["provider_request_id"] = req
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "E.runpod-comfyui", "id": "settle-e-comfy",
            "provider_request_id": req, "status": "settled"})
        self.observed["settlements"].append({
            "amount_usd": 0.25, "cell": "E.runpod-wan", "id": "settle-e-wan",
            "provider": "modal", "provider_request_id": req, "status": "settled"})
        self.observed["spend"]["total_usd"] += 0.5
        self.assertRejected("duplicate provider charge")

    def test_implicit_b_modal_vs_f_fal_same_request_id_allowed(self):
        # Unlabelled B is still fixed Modal, so reusing the fal.ai request
        # id string with a separate B settlement is a distinct namespace.
        fal_req = cell(self.observed, "F.fal-image")["provider_request_id"]
        cell(self.observed, "B").pop("provider", None)
        cell(self.observed, "B").pop("destination", None)
        cell(self.observed, "B")["provider_request_id"] = fal_req
        for settlement in self.observed["settlements"]:
            if settlement["cell"] == "B":
                settlement.pop("provider", None)
                settlement.pop("destination", None)
                settlement["provider_request_id"] = fal_req
        self.assertEqual([], check(self.expected, self.observed))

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

    def test_missing_census_rejected(self):
        del self.observed["census"]
        self.assertRejected("census")

    def test_missing_project_media_id_rejected(self):
        del cell(self.observed, "D")["project_media_id"]
        self.assertRejected("project_media_id")

    def test_missing_outbound_fields_rejected(self):
        del cell(self.observed, "F.fal-image")["outbound_fields"]
        self.assertRejected("outbound_fields")

    def test_wrong_type_outbound_fields_rejected(self):
        cell(self.observed, "F.fal-image")["outbound_fields"] = "prompt"
        self.assertRejected("outbound_fields must be a list")

    def test_missing_qualified_owner_rejected(self):
        del self.observed["e_selections"][0]["qualified_owner"]
        self.assertRejected("qualified_owner")

    def test_missing_budget_cap_rejected(self):
        del self.expected["budget_cap_usd"]
        self.assertRejected("budget_cap_usd")

    def test_missing_all_settlements_rejected(self):
        self.observed["settlements"] = []
        self.observed["spend"]["total_usd"] = 0.0
        self.assertRejected("missing settlement for billable cell")

    def test_changed_settlement_request_id_rejected(self):
        for s in self.observed["settlements"]:
            if s["cell"] == "F.fal-image":
                s["provider_request_id"] = "req-other"
        self.assertRejected("does not match any billable request")

    def test_shared_f_asset_rejected(self):
        cell(self.observed, "F.wavespeed-music")["asset_id"] = \
            cell(self.observed, "F.fal-image")["asset_id"]
        self.assertRejected("distinct asset_id")

    def test_shared_f_request_rejected(self):
        cell(self.observed, "F.wavespeed-music")["provider_request_id"] = \
            cell(self.observed, "F.fal-image")["provider_request_id"]
        self.assertRejected("distinct provider_request_id")

    def test_f_cell_wrong_project_rejected(self):
        cell(self.observed, "F.fal-image")["project_id"] = "another-project"
        self.assertRejected("mismatched project across F and G")

    def test_f_cell_wrong_provider_rejected(self):
        cell(self.observed, "F.fal-image")["provider"] = "wavespeed"
        self.assertRejected("frozen operation mismatch")

    def test_f_cell_wrong_operation_rejected(self):
        cell(self.observed, "F.fal-image")["operation"] = "music"
        self.assertRejected("frozen operation mismatch")

    def test_intervening_edit_overwrite_rejected(self):
        cell(self.observed, "G.intervening-edit")["overwrite"] = True
        self.assertRejected("overwrite=true")

    def test_intervening_edit_missing_overwrite_evidence_rejected(self):
        del cell(self.observed, "G.intervening-edit")["overwrite"]
        self.assertRejected("overwrite=false")

    def test_local_only_missing_outbound_count_rejected(self):
        del cell(self.observed, "G.local-only-control")["outbound_request_count"]
        self.assertRejected("outbound_request_count")

    def test_duplicate_e_selection_rejected(self):
        self.observed["e_selections"].append(copy.deepcopy(self.observed["e_selections"][0]))
        self.assertRejected("duplicate E selection")

    def test_frame_count_lockstep_changed_rejected(self):
        for sel in self.observed["e_selections"]:
            sel["frame_count"] = 25
        self.assertRejected("frozen frame count")

    def test_malformed_amount_rejected_without_traceback(self):
        self.observed["settlements"][0]["amount_usd"] = "unknown"
        errors = check(self.expected, self.observed)
        self.assertTrue(any("malformed amount_usd" in e for e in errors), errors)

    def test_reopened_assets_missing_rejected(self):
        del cell(self.observed, "G.local-to-rented")["reopened_asset_ids"]
        self.assertRejected("did not reopen both F assets")

    def test_released_resource_still_in_after_all_rejected(self):
        self.observed["census"]["after_all"].append("res-0")
        self.assertRejected("still in census after_all")

    def test_created_by_run_resource_in_before_rejected(self):
        self.observed["census"]["before"].append("res-0")
        self.assertRejected("created by this run was already present in census before")

    def test_released_resource_still_present_after_cleanup_rejected(self):
        # A pre-existing resource reported released must also be gone
        # after cleanup, not merely absent from the owned census.
        for resource in self.observed["resources"]:
            if resource["id"] == "pod-foreign":
                resource["released"] = True
        self.assertRejected("marked released but still present")

    def test_duplicate_resource_id_rejected(self):
        self.observed["resources"].append(copy.deepcopy(self.observed["resources"][0]))
        self.assertRejected("duplicate resource id")

    def test_duplicate_census_id_rejected(self):
        self.observed["census"]["after_all"].append("pod-foreign")
        self.assertRejected("duplicate resource id in census.after_all")

    def test_after_owned_not_in_after_all_rejected(self):
        self.observed["census"]["after_owned"] = ["res-0"]
        self.assertRejected("inconsistent census")

    def test_empty_resources_valid_with_no_rentals(self):
        self.observed["resources"] = []
        self.assertEqual([], check(self.expected, self.observed))

    def test_empty_slot_placements_rejected(self):
        self.expected["slot_placements"] = {}
        self.assertRejected("slot_placements")

    def test_repeated_required_cell_rejected(self):
        self.expected["required_cells"].append("D")
        self.assertRejected("repeated required cell")

    def test_missing_expected_output_d_rejected(self):
        del self.expected["expected_outputs"]["D"]
        cell(self.observed, "D")["output_digest"] = "sha256:" + "0" * 64
        self.assertRejected("expected_outputs incomplete: missing required cell D")

    def test_missing_declared_placement_in_required_cells_rejected(self):
        self.expected["required_cells"] = [
            c for c in self.expected["required_cells"] if c != "gate:image.t2i:local"]
        self.assertRejected("missing declared placement cell gate:image.t2i:local")

    def test_missing_one_e_origin_rejected(self):
        del self.expected["e_expected_origins"]["E.runpod-wan"]
        self.assertRejected("incomplete origin mapping")

    def test_missing_all_e_origins_rejected(self):
        self.expected["e_expected_origins"] = {}
        self.assertRejected("incomplete origin mapping")

    def test_unknown_e_origin_mapping_rejected(self):
        self.expected["e_expected_origins"]["E.unknown"] = "sha256:" + "3" * 64
        self.assertRejected("unknown or incomplete origin mapping")

    def test_wrong_qualified_owner_rejected(self):
        self.observed["e_selections"][0]["qualified_owner"] = "unrelated-owner"
        self.assertRejected("qualified owner mismatch")

    def test_wrong_e_entry_rejected(self):
        self.observed["e_selections"][1]["entry"] = "unrelated-entry"
        self.assertRejected("entry mismatch")

    def test_missing_e_owner_mapping_rejected(self):
        del self.expected["e_expected_owners"]["E.modal-wan"]
        self.assertRejected("incomplete owner mapping")

    def test_f_cancellation_wrong_project_rejected(self):
        cell(self.observed, "F.cancellation")["project_id"] = "another-project"
        self.assertRejected("mismatched project across F and G")

    def test_f_lost_response_wrong_project_rejected(self):
        cell(self.observed, "F.lost-response")["project_id"] = "another-project"
        self.assertRejected("mismatched project across F and G")

    def test_f_rejected_price_wrong_project_rejected(self):
        cell(self.observed, "F.rejected-price-change")["project_id"] = "another-project"
        self.assertRejected("mismatched project across F and G")

    def test_string_acceleration_claimed_rejected(self):
        cell(self.observed, "A")["acceleration_claimed"] = "true"
        self.assertRejected("acceleration_claimed must be a boolean")

    def test_cli_pass_and_reject(self):
        ok = subprocess.run(
            [sys.executable, str(HERE / "check_receipts.py"),
             str(FIXTURES / "candidate.json"), "--expected", str(FIXTURES / "expected.json")],
            capture_output=True, text=True, check=False)
        self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
        self.assertIn("PASS", ok.stdout)


if __name__ == "__main__":
    unittest.main()
