#!/usr/bin/env python3
"""Offline checker for the Release 18 generation evidence supplement.

Compares a redacted observed record (candidate.json assembled by the
Qualifier) against the Lead's separately frozen expected.json. Both records
follow schema.json in this directory. The checker is local and offline: it
can prove completeness and invariants only, never a live GPU result.

Usage:
  check_receipts.py OBSERVED --expected EXPECTED
Exit 0 prints PASS; exit 1 prints every rejection reason; exit 2 usage/IO.
"""
import argparse
import json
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
G_IDS = ["G.local-to-rented", "G.rented-to-local", "G.local-only-control"]
CANDIDATE_KEYS = ["app", "runtime", "agent", "vibecomfy", "runpod_lifecycle",
                  "pack_digest", "worker_image_digest", "host_recipe_digest",
                  "worker_recipe_digest", "model_locks_digest", "device", "driver"]


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def required_keys(expected):
    required = set(expected.get("required_cells") or [])
    required.update(MANDATORY)
    for slot in expected.get("slots") or []:
        for placement in (expected.get("slot_placements") or {}).get(slot, []):
            required.add(f"gate:{slot}:{placement}")
    return required


def check(expected, observed):
    errors = []
    if not isinstance(expected, dict) or not isinstance(observed, dict):
        return ["expected and observed records must be JSON objects"]
    for label, rec in (("expected", expected), ("observed", observed)):
        if rec.get("schema_version") != 1:
            errors.append(f"{label}: unsupported schema_version {rec.get('schema_version')!r}")

    # --- Candidate identity: an internally consistent wrong candidate fails.
    exp_cand = expected.get("candidate") or {}
    obs_cand = observed.get("candidate") or {}
    for key in CANDIDATE_KEYS:
        if key not in exp_cand:
            errors.append(f"expected: candidate missing {key}")
        elif obs_cand.get(key) != exp_cand[key]:
            errors.append(
                f"candidate mismatch on {key}: observed {obs_cand.get(key)!r} "
                f"!= expected {exp_cand[key]!r}")

    cells = observed.get("cells")
    if not isinstance(cells, list):
        return errors + ["observed: cells must be a list"]
    by_key = {}
    for cell in cells:
        key = cell.get("key") if isinstance(cell, dict) else None
        if key is None:
            errors.append("observed: cell without a key")
        elif key in by_key:
            errors.append(f"duplicate cell {key}")
        else:
            by_key[key] = cell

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

    approved = set(expected.get("approved_outbound_fields") or [])
    exp_outputs = expected.get("expected_outputs") or {}
    common = expected.get("common_inputs") or {}
    for key, cell in by_key.items():
        status = cell.get("status")
        if key in required and status != "passed":
            errors.append(f"required cell {key} is {status!r}, not passed (failed or skipped)")
        if status == "passed" and key in exp_outputs:
            if cell.get("output_digest") != exp_outputs[key]:
                errors.append(f"mismatched hash: cell {key} output_digest does not match expected")
        for field in cell.get("outbound_fields") or []:
            if field not in approved:
                errors.append(f"unapproved outbound field {field!r} in cell {key}")
        # B, C and D are controls on one candidate: the pack must not change.
        if key == "B" or key == "D" or key.startswith("C."):
            if cell.get("pack_digest") != exp_cand.get("pack_digest"):
                errors.append(f"changed pack between controls: cell {key} pack_digest differs from candidate")
        if common and cell.get("input_digest") not in (None, common.get("input_digest")):
            errors.append(f"changed common inputs: cell {key} input_digest differs from expected fixture")

    # --- E comparison: three live selections, one axis changing at a time.
    selections = observed.get("e_selections")
    if not isinstance(selections, list):
        errors.append("missing E comparison: e_selections must be a list")
        selections = []
    sel_by_id = {}
    for sel in selections:
        if isinstance(sel, dict) and sel.get("id") not in sel_by_id:
            sel_by_id[sel.get("id")] = sel
    for sel_id in E_IDS:
        if sel_id not in sel_by_id:
            errors.append(f"missing E comparison: selection {sel_id} absent")
    tool = expected.get("tool") or {}
    exp_origin = expected.get("e_expected_origins") or {}
    axes = {"E.runpod-comfyui": ("comfyui", "runpod"),
            "E.runpod-wan": ("wan2gp", "runpod"),
            "E.modal-wan": ("wan2gp", "modal")}
    for sel_id, sel in sel_by_id.items():
        if sel_id in axes and (sel.get("implementation"), sel.get("destination")) != axes[sel_id]:
            errors.append(f"E comparison axis wrong for {sel_id}: "
                          f"{sel.get('implementation')}/{sel.get('destination')} != {axes[sel_id][0]}/{axes[sel_id][1]}")
        if tool.get("tool_digest") and sel.get("tool_digest") != tool["tool_digest"]:
            errors.append(f"changed tool: E selection {sel_id} tool_digest differs from expected installed tool")
        if tool.get("tree_id") and sel.get("tree_id") != tool["tree_id"]:
            errors.append(f"changed tool: E selection {sel_id} tree_id differs from expected")
        if sel.get("installed_tool_digest") != sel.get("tool_digest"):
            errors.append(f"changed tool: E selection {sel_id} installed digest differs from invoked digest")
        if sel_id in exp_origin and sel.get("worker_origin_digest") != exp_origin[sel_id]:
            errors.append(f"mismatched hash: E selection {sel_id} worker origin digest differs from expected mapping")
        for field in ("prompt", "seed", "frame_count", "input_digest"):
            exp_val = (common.get(field) if field != "frame_count" else None)
            if exp_val is not None and sel.get(field) != exp_val:
                errors.append(f"changed common inputs: E selection {sel_id} {field} differs from frozen inputs")
    present = [sel_by_id[s] for s in E_IDS if s in sel_by_id]
    if len(present) == 3:
        for field in ("tool_digest", "prompt", "seed", "frame_count", "input_digest"):
            if len({str(s.get(field)) for s in present}) > 1:
                errors.append(f"changed tool or common inputs across E selections: {field} varies")
    disabled = by_key.get("E.disabled-choice") or {}
    if disabled.get("submissions_after_disable") not in (0, None):
        errors.append("E disabled choice produced submissions after disable")
    elif "E.disabled-choice" in by_key and disabled.get("submissions_after_disable") is None:
        errors.append("E disabled-choice cell does not record submissions_after_disable")

    # --- F managed cases and the shared F/G project.
    for key in F_IDS:
        cell = by_key.get(key) or {}
        if key in by_key:
            if not cell.get("provider_request_id") or not cell.get("asset_id"):
                errors.append(f"managed cell {key} lacks provider_request_id or asset_id")
            if cell.get("refused_engine_control") is not True:
                errors.append(f"managed cell {key} does not refuse engine or machine controls")
    project_id = expected.get("project_id")
    if observed.get("project_id") != project_id:
        errors.append("mismatched project: observed project_id differs from expected F/G project")
    f_assets = sorted({by_key[k].get("asset_id") for k in F_IDS if k in by_key} - {None})
    for key in G_IDS + ["G.interrupted-return", "G.intervening-edit"]:
        cell = by_key.get(key) or {}
        if key in by_key and cell.get("project_id") not in (None, project_id):
            errors.append(f"mismatched project across F and G: cell {key} project_id differs")
        if key in G_IDS and key in by_key and f_assets:
            reopened = set(cell.get("reopened_asset_ids") or [])
            if not set(f_assets) <= reopened:
                errors.append(f"mismatched project across F and G: cell {key} did not reopen both F assets")
    control = by_key.get("G.local-only-control") or {}
    if control.get("outbound_request_count") not in (0, None) or control.get("outbound_fields"):
        errors.append("local-only control has outbound requests; expected zero")

    # --- Hardware acceleration claims need device and encoder evidence.
    for key, cell in by_key.items():
        if cell.get("acceleration_claimed") is True:
            ev = cell.get("acceleration_evidence") or {}
            if not ev.get("device_use") or not ev.get("encoder"):
                errors.append(f"falsely reported hardware acceleration in cell {key}: "
                              "device_use and encoder evidence required")

    # --- Settlement and spend.
    settlements = observed.get("settlements") or []
    seen_ids, seen_requests = set(), set()
    total = 0.0
    for s in settlements:
        sid, req = s.get("id"), (s.get("cell"), s.get("provider_request_id"))
        if sid in seen_ids:
            errors.append(f"duplicate settlement id {sid!r}")
        seen_ids.add(sid)
        if req[1] is not None and req in seen_requests:
            errors.append(f"duplicate settlement for cell {req[0]} request {req[1]!r}")
        seen_requests.add(req)
        if s.get("status") != "settled" or s.get("amount_usd") is None:
            errors.append(f"unknown spend: settlement {sid!r} is not settled with a known amount")
        else:
            total += float(s["amount_usd"])
    spend = observed.get("spend") or {}
    if spend.get("unknown_usd"):
        errors.append("unknown spend: unattributed amount recorded")
    if spend.get("total_usd") is None:
        errors.append("unknown spend: spend total missing")
    elif abs(float(spend["total_usd"]) - total) > 1e-9:
        errors.append(f"unknown spend: settlement sum {total} != recorded total {spend['total_usd']}")
    cap = expected.get("budget_cap_usd")
    if cap is not None and spend.get("total_usd") is not None and float(spend["total_usd"]) > float(cap):
        errors.append("spend exceeds approved budget cap")

    # --- Resources: everything this run created must be released.
    owned_after = set((observed.get("census") or {}).get("after_owned") or [])
    for res in observed.get("resources") or []:
        if res.get("created_by_run") and not res.get("released"):
            errors.append(f"orphaned resource {res.get('id')!r} created by this run was not released")
        if res.get("id") in owned_after:
            errors.append(f"orphaned resource {res.get('id')!r} still owned in after census")
    for res_id in sorted(owned_after):
        if not any(r.get("id") == res_id for r in observed.get("resources") or []):
            errors.append(f"orphaned resource {res_id!r} in after census with no resource record")

    # --- Interruption/edit cases must not duplicate publication.
    for key in ("G.interrupted-return", "G.intervening-edit"):
        cell = by_key.get(key) or {}
        if key in by_key and cell.get("duplicate_publication") is True:
            errors.append(f"cell {key} duplicated publication")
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
    errors = check(expected, observed)
    if errors:
        print("REJECTED: release supplement receipts do not satisfy the frozen expectation:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("PASS: observed receipts satisfy the frozen expected record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
