CONFIRM-WITH-CHANGES — merge 3be0200b7 as is; no change to the diff. The follow-up is a new card, because the guard id stays red after this commit: `astrid/packs/h3_av/workflows/native_h3_continuation_refs/workflow.py` lacks the FL2V turbo URL the test demands. Follow-up steps:
1. Merge 3be0200b7 unchanged; it restores the deliberate pin and touches nothing else.
2. File a separate product-bug card under `astrid/packs/h3_av/**` for the refs graph, which this card forbids editing. Decide whether it should carry both turbo LoRAs or the lock's LoRA row should move to Ref2V. Do not treat AG-C241f3 as turning the id green.

## 1. What changes

`git diff 73b1658c0 HEAD` touches only the four `workflows/seitanism_h3_av_extension*/workflow.py` files (4 files, +20/−20). On each of the five `ModelAsset` URLs, `/resolve/main/` becomes `/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/`. The file names and paths are unchanged:

| Asset | Path under `Comfy-Org/MiniMax-H3` |
|---|---|
| `audio_vae` / `vae` | `vae/minimax_h3_audio_vae_fp32.safetensors` |
| `turbo_lora` / `lora` | `loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors` |
| `ref2va` / `diffusion_model` | `diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors` |
| `video_vae` / `vae_2` | `vae/minimax_h3_video_vae_int8_convrot.safetensors` |
| `text_encoder` | `text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors` |

- **Restored from:** commit `60a1cba09`, "122: pin H3 workflow model URLs", POM, 2026-10-29 02:39 +0100. It added the test and pinned these four files plus `native_h3_continuation*` in the same commit.
- **Exactness:** `workflows/seitanism_h3_av_extension/workflow.py` at HEAD is byte-identical to its `60a1cba09` version. For the `_fixed`, `_repaired` and `_verified` files, the only remaining difference from `60a1cba09` is one later `requirements=` line each (comfy commit and package versions). The commit leaves that line alone.
- **How it was lost:** the merge `d4ab21d20`, "Astrid merge (M-AG) Merge GPU Agent source on published Runtime lane", 2026-10-31 21:56 UTC, with parents `690cbe446` and `3bac73026`. The pinned side `3bac73026` has 0 `resolve/main` and carries `60a1cba09` as an ancestor. The unpinned side `690cbe446` has 5 and never contained the pin. The merge result equals `690cbe446` for all four files and differs from `3bac73026` by exactly these URL lines.
- **Deliberate or drift:** accidental merge drift. The merge message has no mention of unpinning, the lock kept revision `e5eb578a…`, and the sibling pack workflows `native_h3_continuation*` kept their pins through the same merge. [INFERENCE] Nothing in the history states the intent; this is the reading the evidence supports.

## 2. Does the product contract require it?

Yes, from three sources:

- **Lockfile:** `astrid/packs/runpod/models.lock.json` gives all five `Comfy-Org/MiniMax-H3` rows `"revision": "e5eb578a89295337b8ff433a035929ce0279e0b6"` (lines 6-50, e.g. line 7). `_required_locked_url` builds `https://huggingface.co/{repository}/resolve/{revision}/{path}` and rejects anything but a 40-hex revision (`astrid/packs/h3_av/shared/generation.py:702-711`).
- **Test:** `tests/packs/h3_av/test_workflow_model_urls.py:125` asserts `"/resolve/main/" not in text` for every file under `astrid/packs/h3_av/workflows` and `workflows/*h3*` (roots at line 32). Lines 148-150 name these four files as expected workflows, and line 153 requires each to carry all locked URLs: `assert locked_urls <= files_with_models.get(path, set())`.
- **Docs:** the README and SKILL.md edits in `60a1cba09` shipped with the pin. I did not open those hunks. No manifest pins the URL strings separately.

## 3. Guards, refusals, timeouts, validation, other workflows

None loosened; the change tightens behaviour.

- **Scope:** the diff replaces only the revision segment on five URL strings per file. No guard, assertion, timeout or validation code changes, and `test_workflow_model_urls.py` and `astrid/packs/h3_av/**` are untouched.
- **Other workflows:** none change. At HEAD there is no `/resolve/main/` left under either guard root. The three remaining hits in the repo are FLUX LoRA rows in `astrid/core/model_catalog/loras.yaml`, which are outside the guard's roots.
- **Consumers:** `workflows/astrid_intro_h3_anchor_chain/workflow.py` (and `workflow_cuda13.py`) load the `_verified` bundle as their canonical workflow. They inherit the pin and are not edited. Nothing under `astrid/` imports the four modules, and `workflows/` is not in the wheel (`pyproject.toml:111`, `include = ["astrid*", "astrid_runtime_client*"]`).

## 4. Tests

The lane env is not set up: `bash scripts/worker-env/agent-pytest.sh` exits with "ENV: run agent-setup.sh first". I did not run the setup, to stay read-only. A system-Python attempt stopped at collection with `ModuleNotFoundError: No module named 'runtime_protocol'`. So this is a static review; I traced the test's logic against the files instead.

- **`tests/packs/h3_av/test_workflow_model_urls.py::test_h3_workflow_model_urls_match_lock`** is the only test that references these workflows. The other five ids in that file do not read them.
  - **Before this commit:** fails at line 125 on `workflows/seitanism_h3_av_extension/workflow.py`.
  - **At HEAD:** all four files pass lines 125-135 (no `resolve/main`; their five `ModelAsset` URLs equal the lock's) and line 153 for these four paths.
  - **Still fails:** at line 153 for `astrid/packs/h3_av/workflows/native_h3_continuation_refs/workflow.py`. That file has five model URLs, and its LoRA is the Ref2V turbo at `0f7fb980…` (line 45), not the FL2V turbo the lock records. This matches the worker report and the card's instruction to record and stop.
- **`tests/packs/h3_av/test_generation.py::test_generation_assets_use_recipe_lock_revisions`**: the worker reports it fails with `assert 38 == 5` at line 60, unrelated to these files. I could not run it either way.
- **Nothing newly fails from this commit.** [INFERENCE] A pinned URL can only fail the guard if the lock's revision or paths differ, and they match exactly.

One cleanup: my compile check and imports wrote gitignored `__pycache__` directories under `workflows/`, `astrid/` and `tests/`. I deleted them, and `git status` is clean at `3be0200b7`.