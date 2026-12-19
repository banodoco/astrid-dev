# R5 `astrid-dev-sense-check`: Plan 146

## Verdict: **ACCEPT**

All R4 blocking findings are closed. The remaining items are wording and definition cleanups for the DP-3 implementer and RS1.

## Findings

**1. R4 F1 (class-level upstream origin): resolved.**
- Assertion (c) is now class-level. Each admitted `(class_name, python_module)` pair must be registered as a node ID in the committed `comfy_core_upstream_classes.json`. That manifest records `source_path` and `blob_sha`, comes from an unpatched checkout at the full pinned SHA, and is committed with its capture script.
- The DP-3 proof includes a negative fixture: a fake class that claims `python_module="comfy_extras.nodes_minimax_h3"`. This closes module-level laundering.
- `inputs.md` now uses the full 40-hex `ref` and greps for the node id. It shows the line 573 class, the line 577 `node_id`, and the line 626 export.
- **Blocking: no**

**2. Residual from F1: `snapshot_sha256` source is undefined.**
- Assertion (a) compares the snapshot against `snapshot_sha256` in the upstream manifest. The plan does not say whether that value comes from:
  - a fresh `/object_info` capture at the pinned commit, or
  - a copy of the existing file's hash, which would be circular again.
- If it is a fresh capture, `/object_info` output may not be byte-deterministic. Combo lists, for example, depend on the environment.
- Assertion (c) alone defeats laundering, so this is not blocking.
- DP-3 should state where the value comes from, or downgrade (a) to "recorded, not independently derived."
- **Blocking: no**

**3. R4 F2 (data-source gap): resolved.**
- The registry value now includes `baked_manifest_sha256`. The plan, the DP-1 scope and the Produces section agree.
- GPU is attested from the runtime-detected device, not the manifest.
- The redeploy-race test covers a GPU mismatch.
- **Blocking: no**

**4. R4 F5 (stale wording): mostly resolved.**
- Completion item 3 and Produces now name host-side `node_approvals.py` admission before dispatch.
- **Residual:** Purpose item 3 still says "explicitly refusing spend-bearing API classes **on Modal**". It should say host-side `node_approvals.py` admission before Modal dispatch.
- **Blocking: no**

**5. New: test placement mismatch.**
- `test_spend_bearing_api_refusal.py` sits under `tests/packs/cloud_tools/`.
- The code under test is `astrid/core/generation/node_approvals.py`.
- Consider moving the test to `tests/core/generation/` so it follows the ownership boundary.
- **Blocking: no**

**6. Cosmetic: short SHA in `inputs.md` table.**
- The table's disposition column still says `6bfaacc6`.
- The evidence section and the assertion text correctly use the full SHA.
- **Blocking: no**

## Disposition

ACCEPT for queueing. Resolve findings 2 and 4 in the DP-3 scope text before dispatch, and have RS1 confirm that the capture script reproduces the manifest.
