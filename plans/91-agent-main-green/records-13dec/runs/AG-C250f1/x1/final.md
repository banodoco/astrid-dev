ACCEPT. All three changes match deliberate product commits that are in the base's history and postdate the test lines; no assertion is loosened.

I ran the two test functions in this worktree with `bash scripts/worker-env/agent-pytest.sh -v -rA`: 8 passed, 0 failed. The worktree was clean before and after, and I edited nothing.

## Change 1: `--model-cache-root` → `--models-root` — accept

- **Flag removal:** `b67aa4424` (2026-11-09 12:40, "WIP Plan 32 T5h: model-free engine install") deleted `--model-cache-root`, `--model-cache-device` and `--model-cache-mount-id` from `astrid/core/engine_cli.py`.
- **Flag addition:** `7e3314ad2` (2026-11-09 21:44, "a saved volume's model cache is the install's model directory") added `--models-root` (`astrid/core/engine_cli.py:53`).
- **Local-only rule:** `4f5cf5488` (2026-11-09 22:44, "--models-root is local-only") made the flag refuse non-local placements.
- **Test predates these:** the flag line was last written in `479ecae33` (2026-10-31).

The card's source names only `7e3314ad2` and `4f5cf5488`; the removal itself is `b67aa4424`. The rest of the test is untouched, including the refusal before any process and the privacy asserts.

## Change 2: `"step": "helper-identity"` → `"step": None` — accept

- **Cause:** `8d7102a01` (2026-11-12 16:56, "Engine converge stops the engine first") inserted `stop_engine_for_converge(...)` under the install lock, before `runner.step_id = "helper-identity"` (`astrid/core/generation/engine_runner.py:846-854`).
- **Refusal path:** the non-private `.astrid-engine` raises `UnsafePathError` with no `step_id` in `engine_custody.py:143-145`. `_canonical_failure` passes through only a string step in the packaged set (`scripts/pod_action_source.py:173-188`), so `None` is the current behaviour.
- **Test predates it:** the assertion line was last written in `479ecae33` (2026-10-31).

The card and worker report cite `47950c4a0` for the ordering. That commit changed custody error formatting only; the ordering comes from `8d7102a01`.

The test is still exact: `check` is compared as a whole dict for equality, and the refusal still precedes any `Popen`, with no receipt and no cache directory written. The run's captured log shows the custody marker refusal at `engine_custody.py:316`.

## Change 3: `mismatch` receipt_state `"invalid"` → `"valid"` — accept; no product bug and no safety regression

- **What "mismatch" means in the fixture:** a structurally complete receipt from a real install whose `recipe_sha256` is overwritten with `"e" * 64` (`tests/scripts/test_pod_h3_install.py:250-253`). It is a well-formed digest with the wrong value, not a malformed or symlinked file.
- **The product change is deliberate:** `8ac844bdc` (2026-11-12 16:10, "Engine install converges a stale root in place; the clean-root reinstall is gone") removed `recipe_sha256` and `models_lock_sha256` from the `_parse_receipt` identity comparison (`engine_runner.py:949-951`) and left only a digest format check (lines 967-969). Its message says "The install receipt is now a cache, not an authority. A recipe or lock mismatch marks the root stale".
- **That commit carried its own canonical tests:** `test_stale_recipe_converges_in_place_and_keeps_model_inode`, `test_receipt_with_old_step_layout_is_structurally_read_but_marked_stale` and `test_stale_legacy_receipt_keeps_external_model_binding` (`tests/core/generation/test_engine_runner.py:701, 1187, 2505`).
- **Test predates it:** the expected-state line was last written in `6d1b5a9a7` (2026-10-31).

A tampered or mismatched receipt does not pass as valid where it matters:

- **Start and status still refuse a stale receipt.** `require_current_receipt` raises on a recipe or lock mismatch (`engine_runner.py:278-285`), `engine_status` returns `integrity_failed` at step `receipt-evidence` (line 1137), and `engine_cli.py:177` checks the same condition.
- **The install path converges in place.** A stale receipt leads to verify, skip and repair on the same root, with the live helper identity check kept (`engine_runner.py:853-865`).
- **The diagnostic is not a gate.** `diagnose_selected` is observation only and its only consumer is the `--diagnose-install` print at `scripts/pod_action_source.py:247-249`. No product code reads `receipt_state`.

In that diagnostic, `valid` now means the receipt parsed. The mismatch is still reported and still asserted: `receipt_identity_matches["recipe_sha256"] is False` at test line 290 is unchanged, and `receipt_identity_matches` is computed at `pod_action_source.py:154-155`. The `[mismatch]` case passes with that assertion in place.

One wart, not a blocker: the diagnostic now reports `receipt_state="valid"` together with `receipt_identity_matches.recipe_sha256=False`. `8ac844bdc` did not touch `pod_action_source.py`, so the label was not deliberately revisited. That is an owner's naming question, not a stale-test problem.

## Retry steps

None for this diff. No edits are needed.