# R3 `astrid-dev-sense-check`: Plan 146

## Verdict: **HOLD**

R2 Finding 1 is answered on paper only. The citation does not show that the snapshot entry came from upstream ComfyUI, so the F6 laundering path is still open. There is also one new parallel-writer defect.

## R2 findings re-checked

**1. R2 F1 (`MiniMaxH3FunControlNetApply` module): not resolved.**
- **What was done:** `inputs.md` now cites `comfy_extras.nodes_minimax_h3`.
- **Gap 1, no reproducible evidence:** The citation has no command, file SHA-256, or permalink.
- **Gap 2, origin is unproven:** Plan 146's own Prior art says Plan 68 edited `comfy_core@cpu-runtime.json` and `provenance.json`.
  - The filter trusts the `python_module` string. Any hand-added entry labelled `comfy_extras.*` therefore passes as core. That is the F6 laundering path, moved from the filter to the snapshot.
  - Upstream ComfyUI places its MiniMax nodes under `comfy_api_nodes.nodes_minimax`. I cannot confirm that a `comfy_extras/nodes_minimax_h3.py` exists at `6bfaacc6`.
- **Fix:**
  - Have the DP-3 generator assert that every admitted module resolves to a file in the ComfyUI tree at the pinned commit. Alternatively, assert that the snapshot SHA-256 matches a fresh capture.
  - Record the command and its output in `inputs.md`.
  - If the class is a Plan 68 hand-add, exclude it or move it to an explicit, reviewed overlay allowlist.
- **Blocking: yes**

**2. R2 F2: mostly resolved, but the manifest-SHA leg contradicts DP-1.**
- **Resolved:** The `image_id` worker leg is dropped, and the billing claim is now honest.
- **Contradiction:**
  - The worker compares the manifest SHA against `build_commitment`.
  - DP-1 says it "adds only `build_identity` and host-side pinned `image_id`". The manifest SHA is never added, so that leg is undefined or vacuous.
- **Fix:** Add the manifest SHA to `build_commitment`, or compare the manifest's fields against `build_identity`.
- **Smaller gap:** Neither leg covers a redeploy that changes only `gpu`.
- **Blocking: no.** The `object_info_sha256` leg still carries the check.

**3. R2 F5: resolved.** Challenge now reads "R3 pending", and the split is labelled "Proposed". **Blocking: no**

**4. R2 F6: resolved.** DP-1 now consumes M9's binding and adds only its own fields. **Blocking: no**

**5. R2 F7: resolved.** The approval surface shows pinned and reference prices side by side and flags divergence. Budget caps use `max(pinned, reference)`, and the "owner-only" wording is removed.
- **Residual:** The plan does not say what happens when `deployment_pricing()` has no reference for a profile. It should fail closed.
- **Blocking: no**

**6. R2 F8: resolved.** DP-2 is now Route X, and RS1 covers DP-1, DP-2 and DP-3. **Blocking: no**

**7. R2 F9: resolved in intent, but it introduces a new defect.**
- **Parallel writers:** DP-3's scope includes `astrid/packs/cloud_tools/modal_worker.py`, which DP-1 also edits. The critical path runs DP-1 and DP-3 in parallel.
- **Wrong location:** Refusing at the worker still bills container start time. The refusal belongs in host-side `check_job`.
- **Fix:**
  - Move the consumer to the host admission path and drop `modal_worker.py` from DP-3.
  - Or make DP-3 depend on DP-1.
  - Add `test_spend_bearing_api_refusal.py` to the test inventory.
- **Blocking: no**

**8. R2 F10: resolved.** #830 and #241 are named as gates, and DP-4 now depends on DP-3. **Blocking: no**

**9. R2 F12: resolved.**
- The base reads "Release 19 base" consistently across `plan.md` and `tasks.md`.
- Plan 37's file scope for `placement.py` is still conditional ("if Plan 37 also edits") and is deferred to dispatch. That is acceptable.
- **Blocking: no**

**10. R2 F3 and F4 were not re-verified.** They are not in scope for this round, and their fixes live in #5091 and #5092, not in Plan 146. **Blocking: no**

## To reach ACCEPT

1. Prove `MiniMaxH3FunControlNetApply` (and every admitted class) has upstream origin, using reproducible evidence plus the generator assertion from finding 1.
2. In the same pass, fix findings 2 and 7.
