CONFIRM — merge 8b668cf5 as is; no changes to the commit. Follow-up steps are at the end.

I reviewed `git diff 73b1658c0 HEAD` (two files, +6/−5, clean worktree, `pins.json` and all VibeComfy files untouched) and ran the tests listed in section 5.

## 1. Is the old behaviour a real product defect?

Yes. A connected, unbound `LoadImageMask.image` passed `_live_preflight`, where the same blank `LoadImage.image` was already refused before any upload.

- **Astrid's blank-refusal rule (bb98c94c5, "Refuse connected blank image inputs before submission"):** the comment at `astrid/packs/vibecomfy/local_server_engine.py:144` (base) says "A blank LoadImage may be an unused workflow placeholder. Refuse it when it actually feeds an output, before sending the prompt to ComfyUI." The guard at base `:159-160` matched `class_type == "LoadImage"` only.
- **Test written before the change:** `tests/packs/h3_av/test_static_mask_preflight.py:145` at base read `pytest.raises(production_engine.ProductionEngineError, match="LoadImageMask.*image.*declared choices")`, followed by `assert not uploads and not queue_records` (`:162` at base). The file's docstring (`:1`) is "Generated H3 masks use managed file pickers without relaxing other choices."
- **Why the refusal stopped firing:** at the pinned VibeComfy 9d176376, `vibecomfy/schema/validate.py:343` skips the enum check when `_is_dynamic_file_choice` is true, and that set at `:1409-1426` includes `("LoadImageMask", "image")`. I confirmed this in the env checkout: the validator returns no issue for a `LoadImageMask` node with `image=""`.

So the mask refusal was only ever a side effect of the choices check, and the pinned VibeComfy removed it. I did not check ComfyUI's own handling of an empty image name.

## 2. Does the diff fix exactly that, minimally?

Yes. The full list of behaviour changes:

- **New refusal:** a reached `LoadImageMask` node whose `image` is blank or whitespace now raises `ProductionEngineError("ComfyUI workflow has a connected LoadImageMask without an image binding")` at `local_server_engine.py:161`.
- **`LoadImage` message:** byte-identical. It is now `f"ComfyUI workflow has a connected {class_type} without an image binding"` with `class_type == "LoadImage"`, which gives the same string as before. `tests/packs/vibecomfy/test_blank_image_binding.py:45` (`match='connected LoadImage'`) and `tests/packs/vibecomfy/test_local_server_run.py::test_connected_blank_image_without_binding_is_refused` both still pass.
- **Nothing else changes:**
  - The comment at `:144-145` is reworded only.
  - `class_type in ("LoadImage", "LoadImageMask")` matches `LoadImage` exactly as the old equality test did.
  - The blank test, the reached-node traversal, the order of the later checks and the `missing_models` loop are untouched.
  - A dormant (unreached) blank `LoadImageMask` is still allowed, as it is for `LoadImage`.
- **Callers:** the three callers (`local_server_engine.py:446`, `astrid/core/execution/generic_host.py:13153` and `:13171`) are not modified.

## 3. Does it loosen any guard, refusal, timeout or validation?

No. The change only adds a refusal on a path that previously passed. No validator, marker, timeout, pin, allowlist or baseline is touched, and the assertion in `test_static_mask_preflight.py` keeps the same exception type.

## 4. Is the `match=` change a loosening?

It is a legitimate change of expectation, not a loosening.

- **What stays:** `tests/packs/h3_av/test_static_mask_preflight.py:145` still expects `production_engine.ProductionEngineError`, and `assert not uploads and not queue_records` (`:160`) still runs because it is outside the `if/else`.
- **What the new text checks:** it still names the mask class and the binding, and is stricter than the old regex about the reason.
- **Can the old wording ("declared choices") still be produced for this case at the pinned VibeComfy?** No.
  - The only non-test site in `vibecomfy/schema/validate.py` that formats "declared choices" is `:379`, and `:343` exempts `("LoadImageMask", "image")`; my probe returned no issue.
  - The other site is `vibecomfy/schema/call_validation.py:93` in `validate_node_call`. Nothing under `astrid/` calls it, and in any case the new guard raises at `local_server_engine.py:161`, before validation runs at `:164`.

## 5. Other tests that exercise the changed code

All runs used `bash scripts/worker-env/agent-pytest.sh -v -rA`.

| Tests | Filter | Result |
|---|---|---|
| `tests/packs/h3_av/test_static_mask_preflight.py::test_generated_static_mask_staging_and_live_preflight[unbound_picker]` | lanes | PASSED |
| `…[invalid_channel]` | lanes | PASSED |
| `…[accepted]` | lanes | FAILED: `AssertionError: assert 2 == 3` at `test_static_mask_preflight.py:159` |
| `tests/packs/vibecomfy/test_local_server_mask_preflight.py::test_managed_mask_passes_stale_picker_and_queues_uploaded_name` | lanes | PASSED |
| `tests/packs/vibecomfy/test_local_server_mask_preflight.py::test_invalid_mask_channel_fails_before_upload` | lanes | PASSED |
| `tests/packs/vibecomfy/test_local_server_run.py::test_connected_blank_image_without_binding_is_refused` | lanes | PASSED |
| `tests/packs/vibecomfy/test_local_server_run.py::test_managed_image_is_uploaded_and_bound_to_load_image[original.png]` and `[]` | lanes | 2 PASSED |
| `tests/packs/vibecomfy/test_blank_image_binding.py` (3 ids) | none (file has no lane marker, so the lanes filter deselects all 3) | 3 PASSED |
| `tests/core/generation/test_target_asset_declaration.py` (25 ids calling `_live_preflight`) | none | all PASSED |
| `tests/core/generation/test_trusted_inventory.py` (11 ids calling `_live_preflight`) | none | 10 PASSED, 1 FAILED |

- **`[accepted]` is not caused by this commit.** Its mask is bound, so the new guard cannot fire, and the test reaches line 159 after the queue boundary. The failure is `len(uploads) == 2` against 3 manifest assets (`mask_0` and `permission_mask_0` share one member). I did not run the base commit to reproduce it there; the worker report records the same first failure before the fix.
- **`tests/core/generation/test_trusted_inventory.py::test_catalog_trust_resolves_only_a_single_declared_missing_name` is unrelated.** It fails with `AttributeError: 'types.SimpleNamespace' object has no attribute 'folder_paths'` at `astrid/core/generation/backends/comfy_target.py:721`, a file this commit does not touch.
- **No existing test needs a change.** No other test asserts on the blank-mask path, and no h3_av test besides `test_static_mask_preflight.py` sends a `LoadImageMask` through `_live_preflight`.

## Follow-up steps

1. Merge 8b668cf5 unchanged; no rework is needed.
2. File a separate card for `test_generated_static_mask_staging_and_live_preflight[accepted]` (`assert 2 == 3` at `test_static_mask_preflight.py:159`). It stays red and is out of scope here.
3. The `test_catalog_trust_resolves_only_a_single_declared_missing_name` failure in `comfy_target.py:721` is also unrelated to this card; the worker report lists a failure of the same kind in `test_local_server_media.py` (`[audio-clip.mp4]`), which I did not rerun.