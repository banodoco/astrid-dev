#!/usr/bin/env python3
"""Offline checker for the Release 18 generation evidence supplement.

Compares a redacted observed record (candidate.json assembled by the
Qualifier) against the Lead's separately frozen expected.json. Both records
follow schema.json in this directory. The checker is local and offline: it
can prove completeness and invariants only, never a live GPU result.
Incomplete or wrongly typed records are rejected with diagnostics, never a
traceback. A recorded zero is affirmative evidence; a missing field is not.

Usage:
  check_receipts.py OBSERVED --expected EXPECTED
Exit 0 prints PASS; exit 1 prints every rejection reason; exit 2 usage/IO.
"""
import argparse
import json
import math
import sys

MANDATORY = [
    "A", "B", "C.runpod", "C.local", "D",
    "E.runpod-comfyui", "E.runpod-wan", "E.modal-wan", "E.disabled-choice",
    "F.fal-image", "F.wavespeed-music", "F.rejected-price-change",
    "F.lost-response", "F.cancellation",
    "G.local-to-rented", "G.rented-to-local", "G.local-only-control",
    "G.interrupted-return", "G.intervening-edit",
]
E_IDS = ["E.runpod-comfyui", "E.runpod-wan", "E.modal-wan"]
F_IDS = ["F.fal-image", "F.wavespeed-music"]
F_ALL = F_IDS + ["F.rejected-price-change", "F.lost-response", "F.cancellation"]
G_IDS = ["G.local-to-rented", "G.rented-to-local", "G.local-only-control"]
G_ALL = G_IDS + ["G.interrupted-return", "G.intervening-edit"]
CANDIDATE_KEYS = ["app", "runtime", "agent", "vibecomfy", "runpod_lifecycle",
                  "pack_digest", "worker_image_digest", "host_recipe_digest",
                  "worker_recipe_digest", "model_locks_digest", "device", "driver"]
EXPECTED_REQUIRED = ["schema_version", "candidate", "budget_cap_usd", "project_id",
                     "slots", "slot_placements", "required_cells",
                     "approved_outbound_fields", "common_inputs", "tool",
                     "expected_outputs", "e_expected_origins", "e_expected_owners",
                     "e_expected_entries", "managed_cases",
                     "billable_cells"]
OBSERVED_REQUIRED = ["schema_version", "candidate", "project_id", "cells",
                     "e_selections", "settlements", "spend", "resources", "census"]
CELL_REQUIRED = ["key", "status", "output_digest", "project_media_id", "outbound_fields"]
E_REQUIRED = ["id", "implementation", "destination", "tool_digest", "tree_id",
              "prompt", "seed", "frame_count", "input_digest", "entry",
              "qualified_owner", "worker_resource_id", "worker_origin_digest",
              "installed_tool_digest"]
E_STR_FIELDS = ["id", "implementation", "destination", "tool_digest", "tree_id",
                "prompt", "input_digest", "entry", "qualified_owner",
                "worker_resource_id", "worker_origin_digest", "installed_tool_digest"]
SETTLEMENT_REQUIRED = ["id", "cell", "provider_request_id", "amount_usd", "status"]
E_AXES = {"E.runpod-comfyui": ("comfyui", "runpod"),
          "E.runpod-wan": ("wan2gp", "runpod"),
          "E.modal-wan": ("wan2gp", "modal")}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)))


def is_nonempty_str(value):
    return isinstance(value, str) and bool(value)


def str_list(value):
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def request_namespace(cell=None, settlement=None, cell_key=None, expected=None):
    """Provider namespace for a request id.

    Known cells use a fixed namespace that no observed label can change:
    B and D are Modal, E cells follow the frozen E_AXES destinations, and
    managed F cells follow the required provider in the frozen expected
    record. A blank or false provider label on those cells (or on their
    settlements) therefore never disguises a duplicate request, and an
    unlabelled B still counts as Modal against a fal.ai F request. Other
    cells fall back to recorded provider evidence; when neither side
    records one, sameness of the id cannot be proved distinct, so callers
    must fail closed.
    """
    key = cell_key
    if not is_nonempty_str(key) and isinstance(cell, dict):
        key = cell.get("key")
    if key in ("B", "D"):
        return "modal"
    if key in E_AXES:
        return E_AXES[key][1].lower()
    if is_nonempty_str(key) and key in F_ALL:
        managed = expected.get("managed_cases") if isinstance(expected, dict) else None
        case = managed.get(key) if isinstance(managed, dict) else None
        if isinstance(case, dict) and is_nonempty_str(case.get("provider")):
            return case["provider"].strip().lower()
    for source in (settlement, cell):
        if isinstance(source, dict):
            for field in ("provider", "destination"):
                value = source.get(field)
                if is_nonempty_str(value):
                    return value.strip().lower()
    return None


def same_request_namespace(left, right):
    """True unless both namespaces are recorded and different."""
    return not (left is not None and right is not None and left != right)


def required_keys(expected):
    required = set()
    cells = expected.get("required_cells")
    if str_list(cells):
        required.update(cells)
    required.update(MANDATORY)
    slots = expected.get("slots")
    placements = expected.get("slot_placements")
    if str_list(slots) and isinstance(placements, dict):
        for slot in slots:
            places = placements.get(slot)
            if str_list(places):
                for placement in places:
                    required.add(f"gate:{slot}:{placement}")
    return required


def check_candidate(label, cand, errors):
    if not isinstance(cand, dict):
        errors.append(f"{label}: candidate must be an object")
        return {}
    for key in CANDIDATE_KEYS:
        if key not in cand:
            errors.append(f"{label}: candidate missing {key}")
        elif not is_nonempty_str(cand[key]):
            errors.append(f"{label}: candidate field {key} must be a non-empty string")
    return cand


def validate_expected(expected, errors):
    for key in EXPECTED_REQUIRED:
        if key not in expected:
            errors.append(f"expected: missing required field {key}")
    if "schema_version" in expected and expected["schema_version"] != 1:
        errors.append(f"expected: unsupported schema_version {expected['schema_version']!r}")
    if "budget_cap_usd" in expected:
        cap = expected["budget_cap_usd"]
        if not is_number(cap) or float(cap) < 0:
            errors.append("expected: budget_cap_usd must be a finite nonnegative number")
    if "project_id" in expected and not is_nonempty_str(expected["project_id"]):
        errors.append("expected: project_id must be a non-empty string")
    if "slots" in expected and not (str_list(expected["slots"]) and expected["slots"]):
        errors.append("expected: slots must be a non-empty list of strings")
    if "slot_placements" in expected:
        placements = expected["slot_placements"]
        if not isinstance(placements, dict) or not all(
                str_list(v) for v in placements.values()):
            errors.append("expected: slot_placements must map slots to lists of strings")
    for key in ("required_cells", "approved_outbound_fields", "billable_cells"):
        if key in expected and not str_list(expected[key]):
            errors.append(f"expected: {key} must be a list of strings")
    if "billable_cells" in expected and str_list(expected["billable_cells"]) \
            and not expected["billable_cells"]:
        errors.append("expected: billable_cells must not be empty")
    for key in ("expected_outputs", "e_expected_origins"):
        if key in expected:
            value = expected[key]
            if not isinstance(value, dict) or not all(
                    isinstance(k, str) and is_nonempty_str(v) for k, v in value.items()):
                errors.append(f"expected: {key} must map strings to non-empty strings")
    common = expected.get("common_inputs")
    if "common_inputs" in expected:
        if not isinstance(common, dict):
            errors.append("expected: common_inputs must be an object")
        else:
            for key in ("fixture_digest", "prompt", "seed", "input_digest", "frame_count"):
                if key not in common:
                    errors.append(f"expected: common_inputs missing {key}")
            for key in ("fixture_digest", "prompt", "input_digest"):
                if key in common and not is_nonempty_str(common[key]):
                    errors.append(f"expected: common_inputs.{key} must be a non-empty string")
            if "seed" in common and not is_int(common["seed"]):
                errors.append("expected: common_inputs.seed must be an integer")
            if "frame_count" in common and not (is_int(common["frame_count"])
                                                and common["frame_count"] > 0):
                errors.append("expected: common_inputs.frame_count must be a positive integer (frozen frame count)")
    tool = expected.get("tool")
    if "tool" in expected:
        if not isinstance(tool, dict):
            errors.append("expected: tool must be an object")
        else:
            for key in ("tree_id", "tool_digest"):
                if key not in tool:
                    errors.append(f"expected: tool missing {key}")
                elif not is_nonempty_str(tool[key]):
                    errors.append(f"expected: tool.{key} must be a non-empty string")
    managed = expected.get("managed_cases")
    if "managed_cases" in expected:
        if not isinstance(managed, dict):
            errors.append("expected: managed_cases must be an object")
        else:
            for key in F_IDS:
                case = managed.get(key)
                if not isinstance(case, dict):
                    errors.append(f"expected: managed_cases missing frozen operation for {key}")
                else:
                    for field in ("provider", "operation"):
                        if field not in case:
                            errors.append(f"expected: managed_cases {key} missing {field}")
                        elif not is_nonempty_str(case[field]):
                            errors.append(f"expected: managed_cases {key}.{field} must be a non-empty string")
    # Complete, unique and mutually consistent frozen keys. The declared
    # slots and placements define the gate cells; no placement list is assumed.
    slots = expected.get("slots")
    placements = expected.get("slot_placements")
    derived_gates = set()
    if str_list(slots):
        if not all(is_nonempty_str(s) for s in slots):
            errors.append("expected: slots must be non-empty strings")
        if len(set(slots)) != len(slots):
            errors.append("expected: slots must be unique (repeated slot assignment)")
        if isinstance(placements, dict) and set(placements) != set(slots):
            errors.append("expected: contradictory slot assignments: slot_placements must "
                          f"declare exactly the declared slots (declared {sorted(set(slots))}, "
                          f"placed {sorted(placements)})")
    if isinstance(placements, dict):
        if not placements:
            errors.append("expected: slot_placements must not be empty when slots are declared")
        for slot, places in placements.items():
            if not is_nonempty_str(slot):
                errors.append("expected: slot_placements keys must be non-empty strings")
            if not str_list(places) or not places:
                errors.append(f"expected: slot_placements.{slot} must be a non-empty list of strings")
                continue
            if not all(is_nonempty_str(p) for p in places):
                errors.append(f"expected: slot_placements.{slot} placements must be non-empty strings")
            if len(set(places)) != len(places):
                errors.append(f"expected: slot_placements.{slot} has a repeated placement")
            for placement in places:
                if is_nonempty_str(slot) and is_nonempty_str(placement):
                    derived_gates.add(f"gate:{slot}:{placement}")
    required_cells = expected.get("required_cells")
    required_set = set(MANDATORY) | derived_gates
    if str_list(required_cells):
        if not all(is_nonempty_str(c) for c in required_cells):
            errors.append("expected: required_cells must be non-empty strings")
        if len(set(required_cells)) != len(required_cells):
            errors.append("expected: required_cells must be unique (repeated required cell)")
        req_set = set(required_cells)
        required_set |= req_set
        for key in MANDATORY:
            if key not in req_set:
                errors.append(f"expected: required_cells incomplete: missing required cell {key}")
        for key in sorted(derived_gates - req_set):
            errors.append(f"expected: required_cells incomplete: missing declared placement cell {key}")
        for key in sorted({c for c in req_set if c.startswith("gate:")} - derived_gates):
            if isinstance(placements, dict) and placements:
                errors.append(f"expected: contradictory required key {key} is not a declared placement")
    exp_outputs = expected.get("expected_outputs")
    if isinstance(exp_outputs, dict):
        for key in sorted(required_set - set(exp_outputs)):
            errors.append(f"expected: expected_outputs incomplete: missing required cell {key}")
        for key in sorted(set(exp_outputs) - required_set):
            errors.append(f"expected: expected_outputs inconsistent: unexpected key {key} "
                          "is not a required cell")
    if str_list(expected.get("billable_cells")) \
            and len(set(expected["billable_cells"])) != len(expected["billable_cells"]):
        errors.append("expected: billable_cells must be unique")
    # Frozen E mappings: exactly the three selections, no unknown or missing key.
    for key, label in (("e_expected_origins", "origin"), ("e_expected_owners", "owner"),
                       ("e_expected_entries", "entry")):
        if key not in expected:
            continue
        mapping = expected.get(key)
        if isinstance(mapping, dict):
            if set(mapping) != set(E_IDS):
                errors.append(f"expected: {key} has an unknown or incomplete {label} mapping: "
                              f"must map exactly {E_IDS}, got {sorted(mapping)}")
            if not all(is_nonempty_str(v) for v in mapping.values()):
                errors.append(f"expected: {key} must map strings to non-empty strings")
        else:
            errors.append(f"expected: {key} must map the three E selections to non-empty strings")


def validate_observed_top(observed, errors):
    for key in OBSERVED_REQUIRED:
        if key not in observed:
            errors.append(f"observed: missing required field {key}")
    if "schema_version" in observed and observed["schema_version"] != 1:
        errors.append(f"observed: unsupported schema_version {observed['schema_version']!r}")
    if "project_id" in observed and not is_nonempty_str(observed["project_id"]):
        errors.append("observed: project_id must be a non-empty string")
    if "cells" in observed and not isinstance(observed["cells"], list):
        errors.append("observed: cells must be a list")
    if "e_selections" in observed and not isinstance(observed["e_selections"], list):
        errors.append("missing E comparison: e_selections must be a list")
    if "settlements" in observed and not isinstance(observed["settlements"], list):
        errors.append("observed: settlements must be a list")
    if "resources" in observed and not isinstance(observed["resources"], list):
        errors.append("observed: resources must be a list")
    census = observed.get("census")
    if "census" in observed:
        if not isinstance(census, dict):
            errors.append("observed: census must be an object with before, after_owned and after_all")
        else:
            for key in ("before", "after_owned", "after_all"):
                if key not in census:
                    errors.append(f"observed: census missing {key}")
                elif not str_list(census[key]):
                    errors.append(f"observed: census.{key} must be a list of strings")


def check(expected, observed):
    errors = []
    if not isinstance(expected, dict) or not isinstance(observed, dict):
        return ["expected and observed records must be JSON objects"]
    validate_expected(expected, errors)
    validate_observed_top(observed, errors)
    exp_cand = check_candidate("expected", expected.get("candidate"), errors) \
        if "candidate" in expected else {}
    obs_cand = check_candidate("observed", observed.get("candidate"), errors) \
        if "candidate" in observed else {}
    # Candidate identity: an internally consistent wrong candidate fails.
    for key in CANDIDATE_KEYS:
        if key in exp_cand and is_nonempty_str(exp_cand.get(key)) \
                and obs_cand.get(key) != exp_cand[key]:
            errors.append(
                f"candidate mismatch on {key}: observed {obs_cand.get(key)!r} "
                f"!= expected {exp_cand[key]!r}")

    cells = observed.get("cells") if isinstance(observed.get("cells"), list) else []
    by_key = {}
    for cell in cells:
        if not isinstance(cell, dict):
            errors.append("observed: cell is not an object")
            continue
        key = cell.get("key")
        if not is_nonempty_str(key):
            errors.append("observed: cell without a key")
            continue
        if key in by_key:
            errors.append(f"duplicate cell {key}")
            continue
        by_key[key] = cell
        for field in CELL_REQUIRED:
            if field not in cell:
                errors.append(f"cell {key}: missing required field {field}")
        if "status" in cell and cell["status"] not in ("passed", "failed", "not_run"):
            errors.append(f"cell {key}: status {cell['status']!r} is not passed, failed or not_run")
        for field in ("output_digest", "project_media_id"):
            if field in cell and not is_nonempty_str(cell[field]):
                errors.append(f"cell {key}: {field} must be a non-empty string")
        if "outbound_fields" in cell and not str_list(cell["outbound_fields"]):
            errors.append(f"cell {key}: outbound_fields must be a list of strings")

    required = required_keys(expected)
    for key in sorted(required):
        if key not in by_key:
            if key.startswith("gate:"):
                errors.append(f"omitted placement: missing required cell {key}")
            elif key in MANDATORY:
                errors.append(f"missing required cell {key}")
            else:
                errors.append(f"missing cell {key}")
    for key in sorted(set(by_key) - required):
        errors.append(f"unexpected cell {key} not in expected required cells")

    approved = set(expected["approved_outbound_fields"]) \
        if str_list(expected.get("approved_outbound_fields")) else set()
    exp_outputs = expected.get("expected_outputs") \
        if isinstance(expected.get("expected_outputs"), dict) else {}
    common = expected.get("common_inputs") \
        if isinstance(expected.get("common_inputs"), dict) else {}
    common_digest = common.get("input_digest") if is_nonempty_str(common.get("input_digest")) else None
    for key, cell in by_key.items():
        if key in required and cell.get("status") != "passed":
            errors.append(f"required cell {key} is {cell.get('status')!r}, not passed (failed or skipped)")
        if cell.get("status") == "passed" and key in exp_outputs:
            if cell.get("output_digest") != exp_outputs[key]:
                errors.append(f"mismatched hash: cell {key} output_digest does not match expected")
        if str_list(cell.get("outbound_fields")):
            for field in cell["outbound_fields"]:
                if field not in approved:
                    errors.append(f"unapproved outbound field {field!r} in cell {key}")
        # B, C and D are controls on one candidate: the pack must not change.
        if key == "B" or key == "D" or key.startswith("C."):
            if not is_nonempty_str(exp_cand.get("pack_digest")) \
                    or cell.get("pack_digest") != exp_cand.get("pack_digest"):
                errors.append(f"changed pack between controls: cell {key} pack_digest differs from candidate")
        if common_digest is not None and cell.get("input_digest") != common_digest:
            errors.append(f"changed common inputs: cell {key} input_digest differs from expected fixture")

    errors.extend(check_e(expected, observed, by_key, common))
    errors.extend(check_f_g(expected, observed, by_key))
    errors.extend(check_settlements(expected, observed, by_key))
    errors.extend(check_resources(observed))
    # Hardware acceleration claims need device and encoder evidence.
    for key, cell in by_key.items():
        if "acceleration_claimed" in cell and not isinstance(cell["acceleration_claimed"], bool):
            errors.append(f"cell {key}: acceleration_claimed must be a boolean, "
                          f"got {cell['acceleration_claimed']!r}")
        elif cell.get("acceleration_claimed") is True:
            ev = cell.get("acceleration_evidence")
            ev = ev if isinstance(ev, dict) else {}
            if not is_nonempty_str(ev.get("device_use")) or not is_nonempty_str(ev.get("encoder")):
                errors.append(f"falsely reported hardware acceleration in cell {key}: "
                              "device_use and encoder evidence required")
    # Interruption/edit cases must affirmatively record no duplicate publication.
    for key in ("G.interrupted-return", "G.intervening-edit"):
        cell = by_key.get(key)
        if cell is not None:
            if cell.get("duplicate_publication") is True:
                errors.append(f"cell {key} duplicated publication")
            elif cell.get("duplicate_publication") is not False:
                errors.append(f"cell {key} lacks affirmative duplicate_publication=false evidence")
    edit = by_key.get("G.intervening-edit")
    if edit is not None:
        if edit.get("overwrite") is True:
            errors.append("cell G.intervening-edit overwrite=true overwrote the intervening edit")
        elif edit.get("overwrite") is not False:
            errors.append("cell G.intervening-edit lacks affirmative overwrite=false evidence")
    control = by_key.get("G.local-only-control")
    if control is not None:
        if "outbound_request_count" not in control:
            errors.append("local-only control missing outbound_request_count: "
                          "affirmative zero evidence required (expected 0)")
        elif not is_int(control["outbound_request_count"]) or control["outbound_request_count"] != 0:
            errors.append("local-only control has outbound requests; expected zero outbound_request_count")
        if str_list(control.get("outbound_fields")) and control["outbound_fields"]:
            errors.append("local-only control has outbound requests; expected zero")
    return errors


def check_e(expected, observed, by_key, common):
    errors = []
    selections = observed.get("e_selections")
    if not isinstance(selections, list):
        return ["missing E comparison: e_selections must be a list"]
    tool = expected.get("tool") if isinstance(expected.get("tool"), dict) else {}
    exp_origin = expected.get("e_expected_origins") \
        if isinstance(expected.get("e_expected_origins"), dict) else {}
    exp_owners = expected.get("e_expected_owners") \
        if isinstance(expected.get("e_expected_owners"), dict) else {}
    exp_entries = expected.get("e_expected_entries") \
        if isinstance(expected.get("e_expected_entries"), dict) else {}
    frozen_frames = common.get("frame_count") \
        if is_int(common.get("frame_count")) and common.get("frame_count", 0) > 0 else None
    sel_by_id = {}
    for sel in selections:
        if not isinstance(sel, dict):
            errors.append("missing E comparison: E selection is not an object")
            continue
        sel_id = sel.get("id")
        if not is_nonempty_str(sel_id):
            errors.append("missing E comparison: E selection without an id")
            continue
        if sel_id in sel_by_id:
            errors.append(f"duplicate E selection {sel_id}")
            continue
        sel_by_id[sel_id] = sel
        if sel_id not in E_IDS:
            errors.append(f"unexpected E selection {sel_id}")
        for field in E_REQUIRED:
            if field not in sel:
                errors.append(f"E selection {sel_id}: missing required field {field}")
        for field in E_STR_FIELDS:
            if field in sel and not is_nonempty_str(sel[field]):
                errors.append(f"E selection {sel_id}: {field} must be a non-empty string")
        if "seed" in sel and not is_int(sel["seed"]):
            errors.append(f"E selection {sel_id}: seed must be an integer")
        if "frame_count" in sel and not (is_int(sel["frame_count"]) and sel["frame_count"] > 0):
            errors.append(f"E selection {sel_id}: frame_count must be a positive integer")
    for sel_id in E_IDS:
        if sel_id not in sel_by_id:
            errors.append(f"missing E comparison: selection {sel_id} absent")
    for sel_id, sel in sel_by_id.items():
        if sel_id in E_AXES and (sel.get("implementation"), sel.get("destination")) != E_AXES[sel_id]:
            errors.append(f"E comparison axis wrong for {sel_id}: "
                          f"{sel.get('implementation')}/{sel.get('destination')} != {E_AXES[sel_id][0]}/{E_AXES[sel_id][1]}")
        if is_nonempty_str(tool.get("tool_digest")) and sel.get("tool_digest") != tool["tool_digest"]:
            errors.append(f"changed tool: E selection {sel_id} tool_digest differs from expected installed tool")
        if is_nonempty_str(tool.get("tree_id")) and sel.get("tree_id") != tool["tree_id"]:
            errors.append(f"changed tool: E selection {sel_id} tree_id differs from expected")
        if sel.get("installed_tool_digest") != sel.get("tool_digest"):
            errors.append(f"changed tool: E selection {sel_id} installed digest differs from invoked digest")
        if sel_id in exp_origin:
            if sel.get("worker_origin_digest") != exp_origin[sel_id]:
                errors.append(f"mismatched hash: E selection {sel_id} worker origin digest differs from expected mapping")
        elif sel_id in E_IDS:
            errors.append(f"unknown or incomplete origin mapping: no frozen origin for E selection {sel_id}")
        if sel_id in exp_owners:
            if sel.get("qualified_owner") != exp_owners[sel_id]:
                errors.append(f"qualified owner mismatch: E selection {sel_id} qualified_owner "
                              f"{sel.get('qualified_owner')!r} differs from frozen owner mapping")
        elif sel_id in E_IDS:
            errors.append(f"unknown or incomplete owner mapping: no frozen owner for E selection {sel_id}")
        if sel_id in exp_entries:
            if sel.get("entry") != exp_entries[sel_id]:
                errors.append(f"entry mismatch: E selection {sel_id} entry "
                              f"{sel.get('entry')!r} differs from frozen entry mapping")
        elif sel_id in E_IDS:
            errors.append(f"unknown or incomplete entry mapping: no frozen entry for E selection {sel_id}")
        for field in ("prompt", "seed", "input_digest"):
            if field in common and sel.get(field) != common[field]:
                errors.append(f"changed common inputs: E selection {sel_id} {field} differs from frozen inputs")
        if frozen_frames is not None and sel.get("frame_count") != frozen_frames:
            errors.append(f"changed common inputs: E selection {sel_id} frame_count "
                          f"{sel.get('frame_count')!r} differs from frozen frame count {frozen_frames}")
    present = [sel_by_id[s] for s in E_IDS if s in sel_by_id]
    if len(present) == 3:
        for field in ("tool_digest", "prompt", "seed", "frame_count", "input_digest"):
            if len({str(s.get(field)) for s in present}) > 1:
                errors.append(f"changed tool or common inputs across E selections: {field} varies")
    disabled = by_key.get("E.disabled-choice")
    if disabled is not None:
        if "submissions_after_disable" not in disabled:
            errors.append("E disabled-choice cell does not record submissions_after_disable")
        elif not is_int(disabled["submissions_after_disable"]) \
                or disabled["submissions_after_disable"] != 0:
            errors.append("E disabled choice produced submissions after disable")
    return errors


def check_f_g(expected, observed, by_key):
    errors = []
    project_id = expected.get("project_id") if is_nonempty_str(expected.get("project_id")) else None
    if project_id is not None and observed.get("project_id") != project_id:
        errors.append("mismatched project: observed project_id differs from expected F/G project")
    managed = expected.get("managed_cases") if isinstance(expected.get("managed_cases"), dict) else {}
    for key in F_IDS:
        cell = by_key.get(key)
        if cell is None:
            continue
        if not is_nonempty_str(cell.get("provider_request_id")) or not is_nonempty_str(cell.get("asset_id")):
            errors.append(f"managed cell {key} lacks provider_request_id or asset_id")
        if cell.get("refused_engine_control") is not True:
            errors.append(f"managed cell {key} does not refuse engine or machine controls")
        if project_id is not None and cell.get("project_id") != project_id:
            errors.append(f"mismatched project across F and G: cell {key} project_id "
                          f"{cell.get('project_id')!r} != expected {project_id!r}")
        frozen = managed.get(key) if isinstance(managed.get(key), dict) else {}
        for field in ("provider", "operation"):
            if is_nonempty_str(frozen.get(field)) and cell.get(field) != frozen[field]:
                errors.append(f"frozen operation mismatch: cell {key} {field} "
                              f"{cell.get(field)!r} != expected {frozen[field]!r}")
    for field in ("asset_id", "provider_request_id"):
        values = [by_key[k].get(field) for k in F_IDS
                  if k in by_key and is_nonempty_str(by_key[k].get(field))]
        if len(values) == 2 and values[0] == values[1]:
            errors.append(f"managed operations must use distinct {field} values "
                          f"(one verified local asset per operation)")
    f_assets = sorted({by_key[k].get("asset_id") for k in F_IDS
                       if k in by_key and is_nonempty_str(by_key[k].get("asset_id"))})
    # Adverse managed cases (rejected price, lost response, cancellation) must
    # affirm the same shared project as every other F and G cell.
    for key in F_ALL:
        cell = by_key.get(key)
        if cell is None:
            continue
        if project_id is not None and cell.get("project_id") != project_id:
            errors.append(f"mismatched project across F and G: cell {key} project_id "
                          f"{cell.get('project_id')!r} != expected {project_id!r}")
    for key in G_ALL:
        cell = by_key.get(key)
        if cell is None:
            continue
        if project_id is not None and cell.get("project_id") != project_id:
            errors.append(f"mismatched project across F and G: cell {key} project_id differs")
    for key in G_IDS:
        cell = by_key.get(key)
        if cell is None:
            continue
        reopened = cell.get("reopened_asset_ids")
        if not str_list(reopened):
            errors.append(f"mismatched project across F and G: cell {key} did not reopen both F assets "
                          "(reopened_asset_ids missing or not a list of strings)")
        elif f_assets and not set(f_assets) <= set(reopened):
            errors.append(f"mismatched project across F and G: cell {key} did not reopen both F assets")
    return errors


def check_settlements(expected, observed, by_key):
    errors = []
    settlements = observed.get("settlements") if isinstance(observed.get("settlements"), list) else []
    seen_ids, seen_requests = set(), set()
    charge_claims = []
    total = 0.0
    valid_pairs = []
    for s in settlements:
        if not isinstance(s, dict):
            errors.append("unknown spend: settlement is not an object")
            continue
        sid = s.get("id")
        for field in SETTLEMENT_REQUIRED:
            if field not in s:
                errors.append(f"settlement {sid!r}: missing required field {field}")
        for field in ("id", "cell", "provider_request_id"):
            if field in s and not is_nonempty_str(s[field]):
                errors.append(f"settlement {sid!r}: {field} must be a non-empty string")
        if is_nonempty_str(sid):
            if sid in seen_ids:
                errors.append(f"duplicate settlement id {sid!r}")
            seen_ids.add(sid)
        cell_key, req = s.get("cell"), s.get("provider_request_id")
        if is_nonempty_str(cell_key) and is_nonempty_str(req):
            pair = (cell_key, req)
            if pair in seen_requests:
                errors.append(f"duplicate settlement for cell {cell_key} request {req!r}")
            seen_requests.add(pair)
            valid_pairs.append((sid, pair))
            # One provider request can be billed once, under any cell or
            # settlement id. Distinct fixed provider namespaces stay
            # distinct; an absent or false observed label cannot split one.
            namespace = request_namespace(by_key.get(cell_key), s,
                                          cell_key=cell_key, expected=expected)
            for prev_req, prev_ns, prev_sid, prev_cell in charge_claims:
                if prev_req == req and same_request_namespace(prev_ns, namespace):
                    errors.append(
                        f"duplicate provider charge: settlement {sid!r} (cell {cell_key}) "
                        f"bills provider request {req!r} already billed by settlement "
                        f"{prev_sid!r} (cell {prev_cell}) in the same provider namespace")
                    break
            charge_claims.append((req, namespace, sid, cell_key))
        if s.get("status") != "settled":
            errors.append(f"unknown spend: settlement {sid!r} is not settled with a known amount")
        amount = s.get("amount_usd")
        if "amount_usd" in s and (not is_number(amount) or float(amount) < 0):
            errors.append(f"unknown spend: settlement {sid!r} has malformed amount_usd {amount!r}; "
                          "expected a finite nonnegative number")
        elif is_number(amount) and float(amount) >= 0 and s.get("status") == "settled":
            total += float(amount)
    spend = observed.get("spend") if isinstance(observed.get("spend"), dict) else {}
    if "total_usd" not in spend:
        errors.append("unknown spend: spend total missing")
    elif not is_number(spend["total_usd"]) or float(spend["total_usd"]) < 0:
        errors.append(f"unknown spend: malformed spend total_usd {spend['total_usd']!r}; "
                      "expected a finite nonnegative number")
    elif abs(float(spend["total_usd"]) - total) > 1e-9:
        errors.append(f"unknown spend: settlement sum {total} != recorded total {spend['total_usd']}")
    if "unknown_usd" not in spend:
        errors.append("unknown spend: spend unknown_usd missing")
    elif not is_number(spend["unknown_usd"]) or float(spend["unknown_usd"]) < 0:
        errors.append(f"unknown spend: malformed spend unknown_usd {spend['unknown_usd']!r}; "
                      "expected a finite nonnegative number")
    elif float(spend["unknown_usd"]) > 0:
        errors.append("unknown spend: unattributed amount recorded")
    cap = expected.get("budget_cap_usd")
    if is_number(cap) and is_number(spend.get("total_usd")) and float(spend["total_usd"]) > float(cap):
        errors.append("spend exceeds approved budget cap")
    # Complete, unique settlement for every billable request, and no orphans.
    billable = set()
    if str_list(expected.get("billable_cells")):
        billable.update(expected["billable_cells"])
    billable.update(F_IDS)
    billable.update(k for k, c in by_key.items() if is_nonempty_str(c.get("provider_request_id")))
    expected_pairs = {}
    for key in sorted(billable):
        cell = by_key.get(key)
        if cell is None:
            continue
        req = cell.get("provider_request_id")
        if not is_nonempty_str(req):
            errors.append(f"missing settlement for billable cell {key}: cell lacks provider_request_id")
            continue
        expected_pairs[key] = req
        matches = [p for _, p in valid_pairs if p == (key, req)]
        if len(matches) != 1:
            errors.append(f"missing settlement for billable cell {key} request {req!r}: "
                          f"expected exactly one matching settlement, found {len(matches)}")
    for sid, pair in valid_pairs:
        cell_key, req = pair
        if expected_pairs.get(cell_key) != req:
            errors.append(f"settlement {sid!r} does not match any billable request "
                          f"(cell {cell_key!r} request {req!r})")
    # Two cells claiming the same provider request in the same namespace
    # would bill it twice, however the settlements are labelled.
    cell_claims = []
    for key in sorted(by_key):
        req = by_key[key].get("provider_request_id")
        if not is_nonempty_str(req):
            continue
        namespace = request_namespace(by_key[key], cell_key=key, expected=expected)
        for prev_req, prev_ns, prev_key in cell_claims:
            if prev_req == req and same_request_namespace(prev_ns, namespace):
                errors.append(
                    f"duplicate provider charge: cells {prev_key} and {key} claim "
                    f"the same provider request {req!r} in the same provider namespace")
                break
        cell_claims.append((req, namespace, key))
    return errors


def check_resources(observed):
    errors = []
    census = observed.get("census") if isinstance(observed.get("census"), dict) else {}
    before = set(census["before"]) if str_list(census.get("before")) else set()
    owned_after = set(census["after_owned"]) if str_list(census.get("after_owned")) else set()
    after_all = set(census["after_all"]) if str_list(census.get("after_all")) else set()
    for name in ("before", "after_owned", "after_all"):
        values = census.get(name)
        if str_list(values) and len(set(values)) != len(values):
            errors.append(f"duplicate resource id in census.{name}")
    if owned_after - after_all:
        errors.append("inconsistent census: after_owned ids "
                      f"{sorted(owned_after - after_all)} are not in after_all")
    resources = observed.get("resources") if isinstance(observed.get("resources"), list) else []
    seen_resource_ids = set()
    for res in resources:
        if not isinstance(res, dict):
            errors.append("observed: resource is not an object")
            continue
        rid = res.get("id")
        for field in ("id", "created_by_run", "released"):
            if field not in res:
                errors.append(f"resource {rid!r}: missing required field {field}")
        if "id" in res and not is_nonempty_str(rid):
            errors.append(f"resource {rid!r}: id must be a non-empty string")
        for field in ("created_by_run", "released"):
            if field in res and not isinstance(res[field], bool):
                errors.append(f"resource {rid!r}: {field} must be a boolean")
        if is_nonempty_str(rid):
            if rid in seen_resource_ids:
                errors.append(f"duplicate resource id {rid!r}")
            seen_resource_ids.add(rid)
        if res.get("created_by_run") is True and res.get("released") is not True:
            errors.append(f"orphaned resource {rid!r} created by this run was not released")
        # A resource created by this run cannot already have been present
        # in the before census.
        if res.get("created_by_run") is True and is_nonempty_str(rid) and rid in before:
            errors.append(f"inconsistent resource history: resource {rid!r} created by this run "
                          "was already present in census before the run started")
        if is_nonempty_str(rid) and rid in owned_after:
            errors.append(f"orphaned resource {rid!r} still owned in after census")
        # A resource reported released must be gone from the provider
        # inventory too; after_owned alone cannot prove release. Only a
        # resource not reported released may remain in after_all.
        if res.get("released") is True and is_nonempty_str(rid) and rid in after_all:
            errors.append(f"orphaned resource {rid!r} still in census "
                          "after_all (marked released but still present)")
    for res_id in sorted(owned_after):
        if res_id not in seen_resource_ids:
            errors.append(f"orphaned resource {res_id!r} in after census with no resource record")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observed", help="redacted observed record (candidate.json)")
    parser.add_argument("--expected", required=True, help="frozen expected record (expected.json)")
    args = parser.parse_args(argv)
    try:
        expected, observed = load(args.expected), load(args.observed)
    except (OSError, ValueError) as exc:
        print(f"REJECTED: cannot load records: {exc}")
        return 2
    try:
        errors = check(expected, observed)
    except Exception as exc:  # malformed records must reject, never traceback
        print(f"REJECTED: malformed records: {exc!r}")
        return 1
    if errors:
        print("REJECTED: release supplement receipts do not satisfy the frozen expectation:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("PASS: observed receipts satisfy the frozen expected record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
