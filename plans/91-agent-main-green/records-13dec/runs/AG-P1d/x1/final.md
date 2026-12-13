All six ids now pass; the cause was as hypothesised. Nothing is deleted, so there are no prune rows.

**Cause and kind:** each test's subject is current behaviour (the runtime media boundary, render authority, kernel admission, no pack event sidecar, kernel signal custody, result-only timeline workers). Only the sample files it read lived in packs that moved to poms_packs, so each read raised `FileNotFoundError` on `astrid/packs/<moved>/…`. The kind is **stale-test** for all six: the pack moved and the sample path was not updated.

The first reading "retired" is corrected, because the asserted behaviour is still shipped and the moved pack was only the input.

**Quoted source (D10):** `config/astrid-beta-capabilities.json` records each sample's capability as `"evidence_reason": "Moved to poms_packs; install with \`astrid packs add …\`."`:
- line 83 `editorial.arrange`
- line 122 `video_editing.human_notes`
- line 200 `editorial.shots`
- line 252 `editorial.transcribe`
- line 487 `video_editing.sync_draft_voiceover`
- line 497 `iteration.assemble`
- line 1117 `understanding.scene_describe`
- line 1251 `video_editing.cut`
- line 1268 `video_editing.event_talks`
- line 1285 `video_editing.hype`
- line 1301 `video_editing.iteration_video`
- line 1330 `video_editing.thumbnail_maker`

**One limit on the source's date:** in this checkout both the test files and the D10 file show the same last commit, `f7efe996f` (2026-12-12, the PR #779 squash merge), and `git log` has no history for `astrid/packs/video_editing`. I could not show that D10 postdates the tests' last change; the record itself is the evidence that the packs moved.

Only sample paths changed; every assertion is kept as written.

Changed:
- `tests/stage1/test_asset_cache_retired_luna.py`: `LIVE_FILES` now lists the kernel runner plus the two in-tree pack files that use `require_runtime_materialized_file` (`rendering/actions/render/task_adapter.py`, `rendering/actions/timeline_storyboard/run.py`); the eight moved-pack files are gone.
- `tests/stage1/test_final_render_authority_luna.py`: the sample loop in `test_attached_render_module_and_nested_runner_are_deleted` now reads six in-tree rendering action files (`render/run.py`, `render/managed_timeline.py`, `assemble_timeline`, `timeline_storyboard`, `timeline_prepare_import`, `timeline_export_plan`).
- `tests/stage1/test_kernel_admission_runtime.py`: the pack callers are now `generation/actions/generate_image/run.py`, `generate_video/run.py`, and rendering `assemble_timeline`, `timeline_storyboard`, `timeline_prepare_import` `run.py`; the kernel_admission.py entry is unchanged.
- `tests/stage1/test_thread_authority_cutover.py`: the sidecar-writer sample is now rendering `assemble_timeline` and `timeline_storyboard` `run.py`.
- `tests/stage1/test_zero_shim_execution_pack_deletion.py`: the pack-side process sample is now `astrid/packs/runpod/worker_process.py`, with `astrid/packs/rendering/actions/render/task_adapter.py` added beside it; the kernel paths are unchanged.
- `tests/stage1/test_zero_shim_timeline_cutover_luna.py`: the worker samples are now rendering `assemble_timeline`, `timeline_prepare_import`, `timeline_export_plan` `run.py`.

Why: stale-test, per the D10 lines quoted above.

Ids now passing:
- `test_asset_cache_retired_luna.py::test_live_media_code_has_no_retired_asset_cache_boundary`
- `test_final_render_authority_luna.py::test_attached_render_module_and_nested_runner_are_deleted`
- `test_kernel_admission_runtime.py::test_admission_and_normal_callers_have_no_local_composition`
- `test_thread_authority_cutover.py::test_video_editing_orchestrators_have_no_pack_event_sidecar_writer`
- `test_zero_shim_execution_pack_deletion.py::test_supported_cleanup_paths_use_kernel_custody_and_anchored_group_signal`
- `test_zero_shim_timeline_cutover_luna.py::test_pack_workers_are_result_only_and_have_no_timeline_write_binding`

Still failing (not this card's ids; their tests are untouched):
- `test_thread_authority_cutover.py::test_live_pack_imports_do_not_reach_retired_thread_store`: FAILED in the whole-file run; first-failure line not captured.
- `test_thread_authority_cutover.py::test_logo_dry_run_publishes_manifest_without_variant_sidecar`: FAILED in the whole-file run; first-failure line not captured.
- `test_zero_shim_execution_pack_deletion.py::test_in_process_runtime_and_pack_install_authority_are_absent`: FAILED in the whole-file run; first-failure line not captured.
- `test_zero_shim_execution_pack_deletion.py::test_generic_host_runs_external_python_orchestrator_from_admitted_pack`: FAILED in the whole-file run; first-failure line not captured.
- `test_zero_shim_execution_pack_deletion.py::test_generic_host_discovers_explicit_astrid_packs_path_without_default_scan`: FAILED in the whole-file run; first-failure line not captured.

I did not run these five before editing, so I cannot say whether they failed the same way beforehand; the card lists them as failing on CI.

Proof (all with `-v -rA`, via `bash scripts/worker-env/agent-pytest.sh`):
- Before the change, the six card ids: 6 failed, each with `FileNotFoundError` on an `astrid/packs/video_editing/…` path; the two I saw in the log were `video_editing/actions/hype/runner.py` and `video_editing/actions/cut/timeline_build.py`.
- After the change, the six card ids: 6 passed.
- After the change, the six whole files: 35 passed, 5 failed (the five listed above).
- No other test file imports from the six changed modules; `tests/.test_durations` and `tests/removed.yaml` only name them.

`git status` shows only the six permitted files modified. Nothing was committed.