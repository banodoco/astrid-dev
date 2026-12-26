# R18 `astrid-agent` — the 21 `missing` test IDs, explained

A `missing` ID is present (PASSED) in the R17 served cut `4bb39aa8` and has **no pytest outcome** in the R18 candidate
(`815185992` full suite / `507f4b21` post-#970), per `env/baseline-diff.py`. All 21 are **test-side** changes —
no product code was lost and no test was silently disabled at runtime. 20 are `linux_unit`, 1 is `lanes_int`
(`/tmp/r18-qual/agent/diffs/linux_unit/missing.txt` = 20, `/tmp/r18-qual/agent/diffs/lanes_int/missing.txt` = 1).

Investigation base: bare clone `/tmp/r18-qual/branches-a/repos/astrid-agent.git` (`4bb39aa8` vs `507f4b21`/`815185992`) +
R17/R18 job logs in `/tmp/r18-qual/agent/logs/`. Every test file still exists at R18; **no file was deleted or moved**.

## Cause taxonomy

| Cause | IDs |
| --- | ---: |
| Test function **renamed** (old ID gone) | 12 |
| Parametrize **id/value/shape changed** (function kept) | 7 |
| Test **became parametrized** (old plain ID gone) | 1 |
| Test **gained a marker** -> moved off the Linux unit lane (`DESELECTED`) | 1 |
| **Total** | **21** |

## The 21 rows

| # | Test ID | Family | R17 (`4bb39aa8`) | R18 (`815185992`/`507f4b21`) | Exact cause | Commit (SHA / subject) | File |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `tests/core/generation/test_engine_recipe.py::test_the_linux_base_engine_is_one_package_owned_row_with_the_merged_locks` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Old name no longer exists at R18; same test renamed to `test_the_linux_platform_holds_the_base_engine_and_the_wan2gp_engine` (asserts the linux platform now holds BOTH the base engine and the wan2gp engine). | `026e0a4d7e1fb13bd9e6e88d15039c22fb33b523` — feat(12/W2): supply a reproducible Linux Wan2GP environment and model lock | `tests/core/generation/test_engine_recipe.py` |
| 2 | `tests/core/generation/test_engine_release.py::test_plain_comfyui_release_handoff_requires_the_same_cli_engine` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Renamed to `test_release_handoff_selects_the_declared_engine_not_a_fixed_name` (release handoff now follows the *declared* engine rather than a fixed name). | `3a07c60aa25c9d59defe23112516bdd16abca9a0` — W1: release handoff selects the declared engine, not a fixed name | `tests/core/generation/test_engine_release.py` |
| 3 | `tests/core/generation/test_one_engine.py::test_one_engine_row_per_platform` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Renamed to `test_one_recipe_row_per_engine_and_platform`; the one-row-per-platform invariant was relaxed so a platform may host two engines (comfyui + wan2gp). | `5baeba7b71fb5379600f62c8dea7c77decb081b5` — W1: resolve one admitted engine by declared identity; allow two engines per platform | `tests/core/generation/test_one_engine.py` |
| 4 | `tests/core/generation/test_runpod_engine_selection.py::test_engine_choice_uses_recipe_order_and_requires_a_recipe` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Renamed to `test_engine_choice_is_by_declared_identity_not_recipe_order`; RunPod engine choice now resolves the entry's declared engine instead of first-by-recipe-order. | `5baeba7b71fb5379600f62c8dea7c77decb081b5` — W1: resolve one admitted engine by declared identity; allow two engines per platform | `tests/core/generation/test_runpod_engine_selection.py` |
| 5 | `tests/core/rendering/test_installed_registry_security.py::test_installed_context_refuses_even_restatements_of_default_roots[ASTRID_PACKS_PATH]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Renamed to `test_installed_context_collapses_restatements_but_refuses_foreign_roots`; `@pytest.mark.parametrize('name', ['PYTHONPATH','ASTRID_PACKS_PATH'])` unchanged, so only the function-name part of both IDs changed. Restated default roots are now *collapsed* (accepted) rather than refused. | `4870e0a15f2987700a19ce9b016e1f3e5a22177a` — banodoco/astrid-dev#748 Collapse restated roots before installed registry guard | `tests/core/rendering/test_installed_registry_security.py` |
| 6 | `tests/core/rendering/test_installed_registry_security.py::test_installed_context_refuses_even_restatements_of_default_roots[PYTHONPATH]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Same rename as `[ASTRID_PACKS_PATH]` (2nd parametrisation). | `4870e0a15f2987700a19ce9b016e1f3e5a22177a` — banodoco/astrid-dev#748 Collapse restated roots before installed registry guard | `tests/core/rendering/test_installed_registry_security.py` |
| 7 | `tests/editing_conformance/test_preexisting_violations_scoped.py::test_shrinking_the_occurrence_so_an_untouched_clip_overruns_is_refused` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Renamed to `test_shrinking_the_occurrence_so_an_untouched_clip_overruns_is_accepted` — SWN-3 (`astrid-agent 0860179b`) now *accepts* a pure occurrence-window cut over an exactly-retained clip; the old refusal oracle was retired. | `e63b5706e12f99bedc6956b7b53fb14f6ba84192` — R18: retire the two half-open-bounds tests superseded by SWN-3 | `tests/editing_conformance/test_preexisting_violations_scoped.py` |
| 8 | `tests/packs/rendering/test_ffmpeg_sdk_shapes.py::test_audio_must_not_overrun_the_picture_in_frames` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED** — Renamed to `test_audio_may_overrun_the_picture_in_frames` — Plan 136 SWN-10 lets ffmpeg render to the end of the last audio clip, so an audio overrun is now admitted. | `e488ed20486ec9809e8c90f3730b3681dddc3da9` — fix(rendering): ffmpeg admits overlapping audio and renders to the end of the last clip (Plan 136 SWN-10) | `tests/packs/rendering/test_ffmpeg_sdk_shapes.py` |
| 9 | `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[graph-child-audio-parent-visual]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Renamed to `test_parent_track_kind_wins_lane_collision_for_playback` — Plan 136 SWN-5b flips the rule: a lane collision is classified by the PARENT's declared kind. `project`/`case_id` fixtures and their ids (`graph`/`runtime` x `child-audio-parent-visual`/`child-visual-parent-audio`) are unchanged, so all 4 IDs changed name only. | `9dae51824f448aff3300a0a5a01c05bb424c204b` — fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b) | `tests/timeline/test_shot_layering_projection.py` |
| 10 | `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[graph-child-visual-parent-audio]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (2nd of 4 combos). | `9dae51824f448aff3300a0a5a01c05bb424c204b` — fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b) | `tests/timeline/test_shot_layering_projection.py` |
| 11 | `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[runtime-child-audio-parent-visual]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (3rd of 4 combos). | `9dae51824f448aff3300a0a5a01c05bb424c204b` — fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b) | `tests/timeline/test_shot_layering_projection.py` |
| 12 | `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[runtime-child-visual-parent-audio]` | linux_unit | PASSED | absent (renamed) | **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (4th of 4 combos). | `9dae51824f448aff3300a0a5a01c05bb424c204b` — fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b) | `tests/timeline/test_shot_layering_projection.py` |
| 13 | `tests/core/rendering/test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[10]` | linux_unit | PASSED | absent (param id changed) | **Parametrize VALUE changed** — `@pytest.mark.parametrize('timeout', [10, None])` -> `[60, None]`; the `[10]` id became `[60]`. Function name and file unchanged. | `42f11d1f7816b25228d29bf0b4819df9a230fe1e` — tests(rendering): give sigint transport test headroom over loaded CI shards | `tests/core/rendering/test_transport.py` |
| 14 | `tests/editing_conformance/test_commit_boundaries_d12.py::test_new_changed_or_rebound_occurrence_intervals_are_strict[bound]` | linux_unit | PASSED | absent (param id dropped) | **Parametrize ID REMOVED** — `@pytest.mark.parametrize('damage', ['new','interval','bound','owner'])` -> `['new','interval','owner']`; the `bound` case moved to `test_pure_bound_shrink_over_a_retained_clip_is_accepted`. | `e63b5706e12f99bedc6956b7b53fb14f6ba84192` — R18: retire the two half-open-bounds tests superseded by SWN-3 | `tests/editing_conformance/test_commit_boundaries_d12.py` |
| 15 | `tests/editing_conformance/test_compile_contracts.py::test_audio_vector[source-offset-is-metadata-only]` | linux_unit | PASSED | absent (param id renamed) | **Parametrize ID RENAMED (fixture data)** — The test file is byte-identical R17->R18; the id comes from `AUDIO['vectors']` in `tests/editing_conformance/fixtures/audio_compile_contract.json`, whose vector id `source-offset-is-metadata-only` was renamed to `source-offset-trims-linked-audio` (Plan 136 SWN-5 V5: linked audio takes the occurrence source offset). | `6617d63a6b1714a380cf8acdd41c121d0726af92` — feat(timeline): linked audio takes the occurrence source offset (Plan 136 SWN-5 V5) | `tests/editing_conformance/fixtures/audio_compile_contract.json` |
| 16 | `tests/packs/rendering/test_ffmpeg_support.py::test_support_fails_closed_for_every_unsupported_semantic[overlapping_audio-Overlapping audio]` | linux_unit | PASSED | absent (param id dropped) | **Parametrize ID REMOVED** — The `('overlapping_audio', 'Overlapping audio')` case was removed from the parametrize list because ffmpeg now ADMITS overlapping audio (same SWN-10 change that renamed `test_ffmpeg_sdk_shapes`). | `e488ed20486ec9809e8c90f3730b3681dddc3da9` — fix(rendering): ffmpeg admits overlapping audio and renders to the end of the last clip (Plan 136 SWN-10) | `tests/packs/rendering/test_ffmpeg_support.py` |
| 17 | `tests/packs/rendering/test_ffmpeg_support.py::test_support_fails_closed_for_every_unsupported_semantic[window-frame windows]` | linux_unit | PASSED | absent (param id dropped) | **Parametrize ID REMOVED / replaced** — The `('window', 'frame windows')` case was replaced by `('window_rate', 'but the timeline renders at 30 fps')` and `('window_beyond_clock', "beyond the timeline's")` — a window the renderer can honour is now served by re-encoding rather than refused. | `388bca55c40b91e72437209f144496679e0fd218` — feat(media,rendering,llm): R18 friction sweep - audio preview + listen tools (F26,F27,F28) | `tests/packs/rendering/test_ffmpeg_support.py` |
| 18 | `tests/v10/test_domain_cli_projects_timelines.py::test_timelines_transfer_runtime_conflict_is_a_clean_failure_envelope[verb_args0]` | linux_unit | PASSED | absent (param id changed) | **Parametrize SHAPE changed** — R17: `parametrize('verb_args', [['import','x.astrid'], ['export','film','--out','x.astrid']])` (ids `verb_args0/1`). R18: `parametrize('verb_args, conflict_at', [...3 cases...])` — the extra `conflict_at` axis changes the auto-generated ids; the CLI now previews the selection (`export_plan`) before writing. | `f34b39c45cc9a72ef7f37585c5fe0d26d1c93882` — 137 ARC-3b: update the two existing tests for the CLI's preview call and cover an unknown extra | `tests/v10/test_domain_cli_projects_timelines.py` |
| 19 | `tests/v10/test_domain_cli_projects_timelines.py::test_timelines_transfer_runtime_conflict_is_a_clean_failure_envelope[verb_args1]` | linux_unit | PASSED | absent (param id changed) | **Parametrize SHAPE changed** — Same parametrize reshape as `[verb_args0]` (2nd of the old 2-case `verb_args` list). | `f34b39c45cc9a72ef7f37585c5fe0d26d1c93882` — 137 ARC-3b: update the two existing tests for the CLI's preview call and cover an unknown extra | `tests/v10/test_domain_cli_projects_timelines.py` |
| 20 | `tests/integrations/test_remote_machine_job_seam_cpu.py::test_controller_shipped_default_job_runs_on_the_real_local_path` | lanes_int | PASSED | absent (new parametrization) | **Test became PARAMETRIZED** — Plain test in R17; R18 adds `@pytest.mark.parametrize('admitted', [False, True], ids=['legacy', 'admitted'])`, so the un-suffixed ID no longer exists. The two new IDs are in `lanes_int/no-baseline.txt` (`[admitted]`, `[legacy]`, HTTP 400 on the CPU fake server). | `9ca09c8122f25793b424d87c21ed14e17b74e19e` — R18-4 (32) | `tests/integrations/test_remote_machine_job_seam_cpu.py` |
| 21 | `tests/timeline/test_authoring_bundle.py::test_frozen_candidate_projects_to_labelled_managed_render_without_publication` | linux_unit | PASSED | DESELECTED (marker) | **Test gained a MARKER -> lane moved** — R17: no `remotion` marker on this test (file has 0). R18: adds `@pytest.mark.remotion`, routing it to the `darwin-native` CI job; the Linux unit lane reports it `DESELECTED` (R18 `r18_pre970_ci/unit_1.log`: "DESELECTED ...test_frozen_candidate..."; also present as PASSED in the R18 darwin log). The diff parser only counts real pytest outcomes, so a DESELECTED-only entry reads as 'missing' from `linux_unit`. | `f79154890641161f4326c3f9255178720f3943f3` — #757 retire stale tests superseded by replacement APIs | `tests/timeline/test_authoring_bundle.py` |

## Per-row commit detail

### 1. `tests/core/generation/test_engine_recipe.py::test_the_linux_base_engine_is_one_package_owned_row_with_the_merged_locks`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Old name no longer exists at R18; same test renamed to `test_the_linux_platform_holds_the_base_engine_and_the_wan2gp_engine` (asserts the linux platform now holds BOTH the base engine and the wan2gp engine).
- Commit: `026e0a4d7e1fb13bd9e6e88d15039c22fb33b523` (feat(12/W2): supply a reproducible Linux Wan2GP environment and model lock)
- File: `tests/core/generation/test_engine_recipe.py`

### 2. `tests/core/generation/test_engine_release.py::test_plain_comfyui_release_handoff_requires_the_same_cli_engine`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Renamed to `test_release_handoff_selects_the_declared_engine_not_a_fixed_name` (release handoff now follows the *declared* engine rather than a fixed name).
- Commit: `3a07c60aa25c9d59defe23112516bdd16abca9a0` (W1: release handoff selects the declared engine, not a fixed name)
- File: `tests/core/generation/test_engine_release.py`

### 3. `tests/core/generation/test_one_engine.py::test_one_engine_row_per_platform`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Renamed to `test_one_recipe_row_per_engine_and_platform`; the one-row-per-platform invariant was relaxed so a platform may host two engines (comfyui + wan2gp).
- Commit: `5baeba7b71fb5379600f62c8dea7c77decb081b5` (W1: resolve one admitted engine by declared identity; allow two engines per platform)
- File: `tests/core/generation/test_one_engine.py`

### 4. `tests/core/generation/test_runpod_engine_selection.py::test_engine_choice_uses_recipe_order_and_requires_a_recipe`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Renamed to `test_engine_choice_is_by_declared_identity_not_recipe_order`; RunPod engine choice now resolves the entry's declared engine instead of first-by-recipe-order.
- Commit: `5baeba7b71fb5379600f62c8dea7c77decb081b5` (W1: resolve one admitted engine by declared identity; allow two engines per platform)
- File: `tests/core/generation/test_runpod_engine_selection.py`

### 5. `tests/core/rendering/test_installed_registry_security.py::test_installed_context_refuses_even_restatements_of_default_roots[ASTRID_PACKS_PATH]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Renamed to `test_installed_context_collapses_restatements_but_refuses_foreign_roots`; `@pytest.mark.parametrize('name', ['PYTHONPATH','ASTRID_PACKS_PATH'])` unchanged, so only the function-name part of both IDs changed. Restated default roots are now *collapsed* (accepted) rather than refused.
- Commit: `4870e0a15f2987700a19ce9b016e1f3e5a22177a` (banodoco/astrid-dev#748 Collapse restated roots before installed registry guard)
- File: `tests/core/rendering/test_installed_registry_security.py`

### 6. `tests/core/rendering/test_installed_registry_security.py::test_installed_context_refuses_even_restatements_of_default_roots[PYTHONPATH]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Same rename as `[ASTRID_PACKS_PATH]` (2nd parametrisation).
- Commit: `4870e0a15f2987700a19ce9b016e1f3e5a22177a` (banodoco/astrid-dev#748 Collapse restated roots before installed registry guard)
- File: `tests/core/rendering/test_installed_registry_security.py`

### 7. `tests/editing_conformance/test_preexisting_violations_scoped.py::test_shrinking_the_occurrence_so_an_untouched_clip_overruns_is_refused`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Renamed to `test_shrinking_the_occurrence_so_an_untouched_clip_overruns_is_accepted` — SWN-3 (`astrid-agent 0860179b`) now *accepts* a pure occurrence-window cut over an exactly-retained clip; the old refusal oracle was retired.
- Commit: `e63b5706e12f99bedc6956b7b53fb14f6ba84192` (R18: retire the two half-open-bounds tests superseded by SWN-3)
- File: `tests/editing_conformance/test_preexisting_violations_scoped.py`

### 8. `tests/packs/rendering/test_ffmpeg_sdk_shapes.py::test_audio_must_not_overrun_the_picture_in_frames`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED** — Renamed to `test_audio_may_overrun_the_picture_in_frames` — Plan 136 SWN-10 lets ffmpeg render to the end of the last audio clip, so an audio overrun is now admitted.
- Commit: `e488ed20486ec9809e8c90f3730b3681dddc3da9` (fix(rendering): ffmpeg admits overlapping audio and renders to the end of the last clip (Plan 136 SWN-10))
- File: `tests/packs/rendering/test_ffmpeg_sdk_shapes.py`

### 9. `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[graph-child-audio-parent-visual]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Renamed to `test_parent_track_kind_wins_lane_collision_for_playback` — Plan 136 SWN-5b flips the rule: a lane collision is classified by the PARENT's declared kind. `project`/`case_id` fixtures and their ids (`graph`/`runtime` x `child-audio-parent-visual`/`child-visual-parent-audio`) are unchanged, so all 4 IDs changed name only.
- Commit: `9dae51824f448aff3300a0a5a01c05bb424c204b` (fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b))
- File: `tests/timeline/test_shot_layering_projection.py`

### 10. `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[graph-child-visual-parent-audio]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (2nd of 4 combos).
- Commit: `9dae51824f448aff3300a0a5a01c05bb424c204b` (fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b))
- File: `tests/timeline/test_shot_layering_projection.py`

### 11. `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[runtime-child-audio-parent-visual]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (3rd of 4 combos).
- Commit: `9dae51824f448aff3300a0a5a01c05bb424c204b` (fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b))
- File: `tests/timeline/test_shot_layering_projection.py`

### 12. `tests/timeline/test_shot_layering_projection.py::test_child_track_kind_wins_parent_collision_for_playback[runtime-child-visual-parent-audio]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (renamed)`
- Cause: **Test function RENAMED (params kept)** — Same rename as the `[graph-child-audio-parent-visual]` case (4th of 4 combos).
- Commit: `9dae51824f448aff3300a0a5a01c05bb424c204b` (fix(timeline): classify a lane collision by the parent's declared kind (Plan 136 SWN-5b))
- File: `tests/timeline/test_shot_layering_projection.py`

### 13. `tests/core/rendering/test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[10]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id changed)`
- Cause: **Parametrize VALUE changed** — `@pytest.mark.parametrize('timeout', [10, None])` -> `[60, None]`; the `[10]` id became `[60]`. Function name and file unchanged.
- Commit: `42f11d1f7816b25228d29bf0b4819df9a230fe1e` (tests(rendering): give sigint transport test headroom over loaded CI shards)
- File: `tests/core/rendering/test_transport.py`

### 14. `tests/editing_conformance/test_commit_boundaries_d12.py::test_new_changed_or_rebound_occurrence_intervals_are_strict[bound]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id dropped)`
- Cause: **Parametrize ID REMOVED** — `@pytest.mark.parametrize('damage', ['new','interval','bound','owner'])` -> `['new','interval','owner']`; the `bound` case moved to `test_pure_bound_shrink_over_a_retained_clip_is_accepted`.
- Commit: `e63b5706e12f99bedc6956b7b53fb14f6ba84192` (R18: retire the two half-open-bounds tests superseded by SWN-3)
- File: `tests/editing_conformance/test_commit_boundaries_d12.py`

### 15. `tests/editing_conformance/test_compile_contracts.py::test_audio_vector[source-offset-is-metadata-only]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id renamed)`
- Cause: **Parametrize ID RENAMED (fixture data)** — The test file is byte-identical R17->R18; the id comes from `AUDIO['vectors']` in `tests/editing_conformance/fixtures/audio_compile_contract.json`, whose vector id `source-offset-is-metadata-only` was renamed to `source-offset-trims-linked-audio` (Plan 136 SWN-5 V5: linked audio takes the occurrence source offset).
- Commit: `6617d63a6b1714a380cf8acdd41c121d0726af92` (feat(timeline): linked audio takes the occurrence source offset (Plan 136 SWN-5 V5))
- File: `tests/editing_conformance/fixtures/audio_compile_contract.json`

### 16. `tests/packs/rendering/test_ffmpeg_support.py::test_support_fails_closed_for_every_unsupported_semantic[overlapping_audio-Overlapping audio]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id dropped)`
- Cause: **Parametrize ID REMOVED** — The `('overlapping_audio', 'Overlapping audio')` case was removed from the parametrize list because ffmpeg now ADMITS overlapping audio (same SWN-10 change that renamed `test_ffmpeg_sdk_shapes`).
- Commit: `e488ed20486ec9809e8c90f3730b3681dddc3da9` (fix(rendering): ffmpeg admits overlapping audio and renders to the end of the last clip (Plan 136 SWN-10))
- File: `tests/packs/rendering/test_ffmpeg_support.py`

### 17. `tests/packs/rendering/test_ffmpeg_support.py::test_support_fails_closed_for_every_unsupported_semantic[window-frame windows]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id dropped)`
- Cause: **Parametrize ID REMOVED / replaced** — The `('window', 'frame windows')` case was replaced by `('window_rate', 'but the timeline renders at 30 fps')` and `('window_beyond_clock', "beyond the timeline's")` — a window the renderer can honour is now served by re-encoding rather than refused.
- Commit: `388bca55c40b91e72437209f144496679e0fd218` (feat(media,rendering,llm): R18 friction sweep - audio preview + listen tools (F26,F27,F28))
- File: `tests/packs/rendering/test_ffmpeg_support.py`

### 18. `tests/v10/test_domain_cli_projects_timelines.py::test_timelines_transfer_runtime_conflict_is_a_clean_failure_envelope[verb_args0]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id changed)`
- Cause: **Parametrize SHAPE changed** — R17: `parametrize('verb_args', [['import','x.astrid'], ['export','film','--out','x.astrid']])` (ids `verb_args0/1`). R18: `parametrize('verb_args, conflict_at', [...3 cases...])` — the extra `conflict_at` axis changes the auto-generated ids; the CLI now previews the selection (`export_plan`) before writing.
- Commit: `f34b39c45cc9a72ef7f37585c5fe0d26d1c93882` (137 ARC-3b: update the two existing tests for the CLI's preview call and cover an unknown extra)
- File: `tests/v10/test_domain_cli_projects_timelines.py`

### 19. `tests/v10/test_domain_cli_projects_timelines.py::test_timelines_transfer_runtime_conflict_is_a_clean_failure_envelope[verb_args1]`
- Family `linux_unit` · R17 `PASSED` · R18 `absent (param id changed)`
- Cause: **Parametrize SHAPE changed** — Same parametrize reshape as `[verb_args0]` (2nd of the old 2-case `verb_args` list).
- Commit: `f34b39c45cc9a72ef7f37585c5fe0d26d1c93882` (137 ARC-3b: update the two existing tests for the CLI's preview call and cover an unknown extra)
- File: `tests/v10/test_domain_cli_projects_timelines.py`

### 20. `tests/integrations/test_remote_machine_job_seam_cpu.py::test_controller_shipped_default_job_runs_on_the_real_local_path`
- Family `lanes_int` · R17 `PASSED` · R18 `absent (new parametrization)`
- Cause: **Test became PARAMETRIZED** — Plain test in R17; R18 adds `@pytest.mark.parametrize('admitted', [False, True], ids=['legacy', 'admitted'])`, so the un-suffixed ID no longer exists. The two new IDs are in `lanes_int/no-baseline.txt` (`[admitted]`, `[legacy]`, HTTP 400 on the CPU fake server).
- Commit: `9ca09c8122f25793b424d87c21ed14e17b74e19e` (R18-4 (32))
- File: `tests/integrations/test_remote_machine_job_seam_cpu.py`

### 21. `tests/timeline/test_authoring_bundle.py::test_frozen_candidate_projects_to_labelled_managed_render_without_publication`
- Family `linux_unit` · R17 `PASSED` · R18 `DESELECTED (marker)`
- Cause: **Test gained a MARKER -> lane moved** — R17: no `remotion` marker on this test (file has 0). R18: adds `@pytest.mark.remotion`, routing it to the `darwin-native` CI job; the Linux unit lane reports it `DESELECTED` (R18 `r18_pre970_ci/unit_1.log`: "DESELECTED ...test_frozen_candidate..."; also present as PASSED in the R18 darwin log). The diff parser only counts real pytest outcomes, so a DESELECTED-only entry reads as 'missing' from `linux_unit`.
- Commit: `f79154890641161f4326c3f9255178720f3943f3` (#757 retire stale tests superseded by replacement APIs)
- File: `tests/timeline/test_authoring_bundle.py`

## Verification commands used

```
# R17 vs R18 file/function existence
git --git-dir=/tmp/r18-qual/branches-a/repos/astrid-agent.git show <rev>:<path> | grep -n 'def <test>'
# rename/removal commit
git --git-dir=... log --oneline 4bb39aa8..507f4b21 -S'<test_name>' -- <path>
# marker change
git --git-dir=... log --oneline 4bb39aa8..507f4b21 -S'@pytest.mark.remotion' -- tests/timeline/test_authoring_bundle.py
# per-lane DESELECTED audit (R18 linux unit)
grep -n 'DESELECTED' /tmp/r18-qual/agent/logs/r18_pre970_ci/unit_1.log
```
