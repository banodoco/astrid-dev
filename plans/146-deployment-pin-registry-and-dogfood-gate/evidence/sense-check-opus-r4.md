# R4 `astrid-dev-sense-check`: Plan 146

## Verdict: **HOLD**

R3 findings 5 and 7 are closed. Finding 2 is closed on paper, but its data source is missing. Finding 1 is narrowed, not closed. The new assertion proves that a *module file* exists upstream. It does not prove that each *class* exists upstream, so the snapshot-laundering path is still open.

## Findings

**1. R3 F1 (upstream origin): not resolved.**
- **Evidence limits:**
  - The `gh api … contents/comfy_extras/nodes_minimax_h3.py?ref=6bfaacc6` output shows only that the file exists (blob `1baa33cb`, 30524 bytes).
  - It does not show that `MiniMaxH3FunControlNetApply` is registered in that file.
  - The command uses a short-SHA `ref`. It should use the full pinned SHA.
- **Assertion (c) checks module granularity only.** A hand-added class labelled `python_module: "comfy_extras.nodes_minimax_h3"`, or any other real module, still passes.
- **Assertion (a) is circular.** It compares the snapshot against `provenance.json`, which Plan 68 also edited.
- **Undefined input.** The "pinned tree manifest" has no defined source, file path, or capture command. The tasks run offline, so the generator's input is unspecified.
- **Fix:**
  - Make assertion (c) class-level. Each admitted class must appear as a registered node id in its module's source at the full pinned SHA. Alternatively, require the snapshot SHA-256 to match a fresh `/object_info` capture at that commit.
  - Commit that manifest with its generation command.
  - Add class-level evidence to `inputs.md`, for example a `gh api …/contents/…?ref=<full-sha>` decode plus a grep for the node id.
- **Blocking: yes**

**2. R3 F2: contradiction fixed, but there is a data-source gap.**
- `build_commitment` now includes `baked_manifest_sha256` and `build_identity` (with `gpu`).
- **Gap 1:** The registry value schema is `{image_id, object_info_sha256, price_card, approved_at, source}`. It has no `baked_manifest_sha256`, so the host has nothing to commit.
- **Gap 2:** `gpu` is Modal function config, not image content. The baked manifest may not know it.
- **Fix:**
  - Add `baked_manifest_sha256` to the registry value.
  - State how the worker attests `gpu` at runtime, for example from the detected device rather than the manifest.
- **Blocking: no**

**3. R3 F5: resolved.** Missing `deployment_pricing()` now fails closed, in both the Design section and DP-2's proof. **Blocking: no**

**4. R3 F7: resolved.**
- Refusal moved host-side to `node_approvals.py`.
- `modal_worker.py` was dropped from DP-3.
- `test_spend_bearing_api_refusal.py` was added to the inventory.
- **Blocking: no**

**5. New: stale wording after the F7 move.**
- Completion item 3 still says "`check_job` refuses spend-bearing API classes on Modal".
- Produces still says "Modal refusal consumer".
- Both should name host-side `node_approvals.py` admission before dispatch.
- **Blocking: no**

## To reach ACCEPT

Close finding 1 with class-level upstream verification, both as a generator assertion and as reproducible evidence. Fix findings 2 and 5 in the same pass.
