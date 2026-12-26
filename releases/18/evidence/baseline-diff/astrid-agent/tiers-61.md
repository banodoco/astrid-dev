# R18 (`astrid-agent`) True Regressions — 64 Classified IDs (`R330.1` + `R340.1`): Tier-A (26 + `F-B`) and Tier-B (38)

Source: `banodoco/astrid-agent` R18 vs R17 (`env/baseline-diff.py`), as recorded in
`releases/18/checks.md` §2.1/§2.3 and Lead rulings **`R315.1`** (`banodoco/astrid-dev#5722#issuecomment-7979818709` ≙ `#4341#issuecomment-7979817889`), **`R321.1`** (`banodoco/astrid-dev#5722#issuecomment-7983911800` ≙ `#4341#issuecomment-7983909542`, Tier-A 29→28 / Tier-B 32→33 reclassification of `test_multiple_outputs_without_filename_prefix_attribute_each_node` — proven non-harm pin drift from locked `VibeComfy@d9cdf4dd`), **`R322.1`** (`banodoco/astrid-dev#5722#issuecomment-7984661423` ≙ `#4341#issuecomment-7984659435`, Tier-A 28→27 / Tier-B 33→34 reclassification of `test_ambiguous_output_producer_fails_closed` — `vibecomfy/runtime/session.py:914-984` verified node-id-primary attribution with fail-closed fallback intact under locked `VibeComfy@d9cdf4dd`), **`R322.2`** (`banodoco/astrid-dev#5722#issuecomment-7984892362` ≙ `#4341#issuecomment-7984892246`, adding `#970` `test_windows_path_budget.py::test_installed_runtime_pinned_source_witness_fits_fresh_version_staging` to Tier-A, retracting `R322.1`'s `STALE BASE` label and reclassifying `test_render_export_task_adapter.py` ×2 to Tier-B, and confirming `test_engine_custody.py::...[exit]` as a non-gating timing flake), **`R330.1`** (`banodoco/astrid-dev#5722#issuecomment-7994864459` ≙ `#4341#issuecomment-7994864653`, granting Tier-B non-harm waiver `+1` → 37 Tier-B for `tests/core/generation/test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests` on `db6f9b3532`, tracked in **`banodoco/astrid-dev#5752`**), and **`R340.1`** (`banodoco/astrid-dev#5722#issuecomment-8014696254` ≙ `#4341#issuecomment-8014693834`, `2026-12-24T00:34Z`, granting Tier-B non-harm waiver `+1` → 38 Tier-B for `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` — non-harm test-harness dynamic-extension class-identity shard-order artifact; Lead independently verified 0 commits in `507f4b21..db6f9b3532` touched `comfyui_engine.py`, `entries.py`, `_engine_for`, or `test_vibecomfy_production_engine.py`; backlog **`banodoco/astrid-dev#5834`**).

| | Count |
| --- | ---: |
| `R315.1` baseline union (`815185992` + `507f4b21` non-unit) | **61** (`55 reg + 6 no-base`) |
| Deterministic `#970` (`507f4b21`) addition (`R322.2`, Cluster 9) | **+1** (`test_windows_path_budget.py`) |
| `#979` prose-comment grep-guard addition (`R330.1`, Cluster 10, `banodoco/astrid-dev#5752`) | **+1** (`test_one_engine.py`) |
| `#340` dynamic-extension test-isolation waiver (`R340.1`, Cluster 11, `banodoco/astrid-dev#5834`) | **+1** (`test_vibecomfy_production_engine.py`) |
| **Total classified IDs (`tier-a-ids.txt` ∪ `tier-b-ids.txt`)** | **64** |
| **Tier-A (HARM / MUST-FIX)** | **26** (+ `F-B`) |
| **Tier-B (NON-HARM / WAIVED FOR R18 FREEZE)** | **38** (+1 non-gating timing flake `test_engine_custody.py::...[exit]`) |

Families: `R315.1` `815185992` union = `linux_unit` (39 reg + 2 nb), `darwin` (1 reg), `lanes_int` (15 reg + 4 nb) = 61 unique IDs; `+1` deterministic `#970` (`507f4b21` `linux_unit` shard 8) `test_windows_path_budget.py` (`R322.2`); `+1` `#979` (`4e871001f7` / `db6f9b3532` `linux_unit` shard 5) `test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests` (`R330.1`, `banodoco/astrid-dev#5752`); `+1` `#340` (`db6f9b3532` `linux_unit` `unit 1`) `test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` (`R340.1`, `banodoco/astrid-dev#5834`) = **64** unique classified IDs (no ID repeats across families or tiers; `A ∩ B = ∅`).

The `~32–36` ambiguity and the `test_renderer_parity.py` double-mention are resolved:
`test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` is listed inside Cluster 3a's
*narrative* in `checks.md` §2.1, but `R315.1` places it in **Tier-B only** ("3b remaining + `test_renderer_parity.py`").
Tier-B is exactly **38** — the **32** locked by `R315.1`, plus **4** reclassified from Tier-A (`test_multiple_outputs_…` by `R321.1`, `test_ambiguous_output_producer_fails_closed` by `R322.1`, and `test_render_export_task_adapter.py` ×2 by `R322.2`), plus **1** prose-comment grep-guard waiver (`tests/core/generation/test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests` by `R330.1`, tracked in `banodoco/astrid-dev#5752`), plus **1** dynamic-extension test-isolation waiver (`tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` by `R340.1`, tracked in `banodoco/astrid-dev#5834`), plus **1** non-gating timing flake (`tests/core/generation/test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[exit]`, shard 7, confirmed not Tier-A by `R322.2`; 39 if logged in Tier-B).
---

## Cluster 1 — `h3_av` `KeyError: 'dry_run'` in `GenerationFacade._generate_on_target`

**IDs: 11 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **A** | `tests/packs/h3_av/test_file_map_media_handles.py::test_h3_handle_resolution_merges_json_map_with_document_relative_siblings` |
| 2 | linux_unit | regression | **A** | `tests/packs/h3_av/test_file_map_media_handles.py::test_run_handle_passes_h3_validation_build_and_state_archive_with_same_asset_key` |
| 3 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_admission.py::test_digest_source_and_prior_run_mask_are_adapted_and_cleaned` |
| 4 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_admission.py::test_unresolvable_handle_refuses_before_executor_and_cleans_temp_assets[unknown_run]` |
| 5 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_admission.py::test_unresolvable_handle_refuses_before_executor_and_cleans_temp_assets[wrong_project]` |
| 6 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_bridge_digest_handles_reach_public_build_and_exact_av_finish[False]` |
| 7 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_bridge_digest_handles_reach_public_build_and_exact_av_finish[True]` |
| 8 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_cc8_digest_stills_reach_actual_build_finish_and_exact_av[chunk]` |
| 9 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_cc8_digest_stills_reach_actual_build_finish_and_exact_av[frame]` |
| 10 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_h3_digest_handle_reaches_real_build_state_and_composition` |
| 11 | linux_unit | regression | **A** | `tests/packs/h3_av/test_handle_build_compose.py::test_native_insert_digest_handle_reaches_build_and_exact_av_delivery` |

## Cluster 2a — no-engine guidance copy now names `--placement modal or --placement runpod`

**IDs: 4 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | regression | **B** | `tests/installed/test_installed_generation_package.py::test_installed_no_engine_fails_closed_with_guidance[image]` |
| 2 | lanes_int | regression | **B** | `tests/installed/test_installed_generation_package.py::test_installed_no_engine_fails_closed_with_guidance[tts]` |
| 3 | linux_unit | regression | **B** | `tests/core/generation/test_cli_gold_075b.py::test_no_engine_image_fails_closed_with_gpu_guidance` |
| 4 | linux_unit | regression | **B** | `tests/core/generation/test_cli_gold_075b.py::test_no_engine_tts_fails_closed_and_names_edge_tts` |

## Cluster 2b — `core/generation/placement.py:496` reads `placement.endpoint` without `getattr` on `SimpleNamespace` fakes

**IDs: 3 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **A** | `tests/core/generation/test_default_command_discovery.py::test_auto_fallback_loads_only_first_two_ready_workflows` |
| 2 | linux_unit | regression | **A** | `tests/core/generation/test_default_command_discovery.py::test_catalog_first_auto_command_does_not_load_ready_workflow_graphs` |
| 3 | linux_unit | regression | **A** | `tests/core/generation/test_default_command_discovery.py::test_saved_catalog_pin_uses_one_registry_load_and_no_ready_graphs` |

## Cluster 2c — dict placement passed where string expected (`astrid.core.gateway.main` `'dict' has no attribute 'startswith'`; SDK/gateway parity)

**IDs: 3 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **A** | `tests/core/generation/test_cli_installed_subprocess.py::test_installed_module_generate_subprocesses` |
| 2 | linux_unit | regression | **A** | `tests/core/generation/test_workflow_input_a01.py::test_workflow_cli_calls_public_sdk_once_without_private_probe` |
| 3 | linux_unit | regression | **A** | `tests/test_pack_gateway_routes.py::test_public_generate_audio_uses_audio_parser_and_admits_runpod_sfx` |

## Cluster 2d — provider-count / MCP-schema / engine-reason / modal metadata parity drift

**IDs: 6 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | no-baseline | **B** | `tests/integrations/test_modal_generation_cpu.py::test_ordinary_h3_path_imports_valid_media_once_from_the_result_document` |
| 2 | linux_unit | regression | **B** | `tests/core/generation/test_engine_error_reasons.py::test_install_start_raise_sites_have_declared_fixed_reasons` |
| 3 | linux_unit | regression | **B** | `tests/core/test_dataset_build_credentials_parity.py::test_canonical_provider_count` |
| 4 | linux_unit | regression | **B** | `tests/test_mcp_generation_parity.py::test_engine_install_success_and_coded_error_envelopes` |
| 5 | linux_unit | regression | **B** | `tests/test_mcp_generation_parity.py::test_generate_schema_and_argv_for_all_leaves` |
| 6 | linux_unit | regression | **B** | `tests/test_mcp_generation_parity.py::test_phase_one_tools_list_and_parser_registration` |

## Cluster 3a — `_prepare_render_validation` returns `None` (launch `failed` 0 ms) + `test_render_export_task_adapter.py` coarse-jiffy race

**IDs: 8 — Tier A (6) + Tier B (2)**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_generic_host_remotion_register_claim_execute_settle_and_cas` — `4e871001f7` under Node `v20.19.4`: `launch_transaction` completed; hits 120s `pytest-timeout` (`53.63s setup + 67.14s call`) on 2-vCPU EC2 even with browser provisioned (awaits 8-vCPU Step B) |
| 2 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_short_managed_contract_builtin_and_fade_through_command_worker` — `4e871001f7` under Node `v20.19.4`: `launch_transaction` completed; hits 120s `pytest-timeout` (`52.13s setup + 67.95s call`) on 2-vCPU EC2 even with browser provisioned (awaits 8-vCPU Step B) |
| 3 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_short_managed_contract_project_and_collection_elements_through_command_worker` — **DETERMINISTIC SUB-DEFECT on `4e871001f7` under Node `v20.19.4`** (`setup 71.19s + call 33.95s`, not a timeout; reproduced twice without & with browser): `astrid/core/execution/host_pack_admission.py:120` `HostError: film renderer owner 'project_<hex>' is not discovered` (escalated to `#4341`) |
| 4 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_worker_validation_reports_changed_pack_root_without_other_values` — **VERIFIED RED→GREEN on `4e871001f7` under Node `v20.19.4`** (`PASSED`) |
| 5 | lanes_int | regression | **A** | `tests/integrations/test_native_selected_render_validation.py::test_selected_native_action_consumes_real_launch_validation` — **VERIFIED RED→GREEN on `4e871001f7` under Node `v20.19.4`** (`PASSED`) |
| 6 | lanes_int | regression | **A** | `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof` — **VERIFIED RED→GREEN on `#979@e67950c82`** |
| 7 | linux_unit | regression | **B** | `tests/packs/rendering/test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[new_manifest]` — **`R322.1` `STALE BASE` NOTE RETRACTED; RECLASSIFIED Tier-B by `R322.2`** (verified non-harm `ubuntu-latest` ~4 ms coarse-jiffy vs `time.time_ns()` stub-probe race at `remotion_runtime.py:804,:998`, `test_render_export_task_adapter.py:1230,:1345-1367`, pre-existing `7bdc43772` 13 Dec; still failed `507f4b21` `unit_6`; no code/test edit for R18 Freeze) |
| 8 | linux_unit | regression | **B** | `tests/packs/rendering/test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[state_appears]` — **`R322.1` `STALE BASE` NOTE RETRACTED; RECLASSIFIED Tier-B by `R322.2`** (same verified non-harm coarse-jiffy stub-probe race; cleared on `507f4b21` `unit_8`; no code/test edit for R18 Freeze) |
## Cluster 3b — pack-discovery corpus (`os.walk` on `installed/astrid/packs`, `root_state_checks=2`) + `test_renderer_parity.py`

**IDs: 6 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | no-baseline | **B** | `tests/packs/test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` |
| 2 | linux_unit | regression | **B** | `tests/packs/rendering/test_selected_frame_inputs.py::test_selected_edit_forces_second_capture_but_unselected_payloads_are_never_inspected[component.tsx]` |
| 3 | linux_unit | regression | **B** | `tests/packs/rendering/test_selected_frame_inputs.py::test_selected_edit_forces_second_capture_but_unselected_payloads_are_never_inspected[element.yaml]` |
| 4 | linux_unit | regression | **B** | `tests/packs/rendering/test_selected_frame_inputs.py::test_selected_edit_forces_second_capture_but_unselected_payloads_are_never_inspected[geometry.json]` |
| 5 | linux_unit | regression | **B** | `tests/packs/rendering/test_selected_frame_inputs.py::test_selected_edit_forces_second_capture_but_unselected_payloads_are_never_inspected[helper.ts]` |
| 6 | linux_unit | regression | **B** | `tests/timeline/test_type_resolve_registry_reuse.py::test_six_and_136_text_clips_share_one_pack_discovery_and_root_scan` |

## Cluster 4a — local-managed CPU fake ComfyUI lacks new Qwen-2.1-turbo / ACE-Step 1.5 models

**IDs: 7 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | no-baseline | **B** | `tests/integrations/test_remote_machine_job_seam_cpu.py::test_controller_shipped_default_job_runs_on_the_real_local_path[admitted]` |
| 2 | lanes_int | no-baseline | **B** | `tests/integrations/test_remote_machine_job_seam_cpu.py::test_controller_shipped_default_job_runs_on_the_real_local_path[legacy]` |
| 3 | lanes_int | regression | **B** | `tests/integrations/test_runpod_slot_path_cpu.py::test_capability_reaches_generation_on_each_target[audio/music-local-managed]` |
| 4 | lanes_int | regression | **B** | `tests/integrations/test_runpod_slot_path_cpu.py::test_capability_reaches_generation_on_each_target[audio/sfx-local-managed-trust]` |
| 5 | lanes_int | regression | **B** | `tests/integrations/test_runpod_slot_path_cpu.py::test_capability_reaches_generation_on_each_target[image/edit-local-managed]` |
| 6 | lanes_int | regression | **B** | `tests/integrations/test_runpod_slot_path_cpu.py::test_capability_reaches_generation_on_each_target[image/t2i-local-managed]` |
| 7 | lanes_int | regression | **B** | `tests/integrations/test_workflow_file_placements_cpu.py::test_workflow_file_runs_on_each_placement[local-managed]` |

## Cluster 4b — VibeComfy output-producer attribution / pinned-callable `IndexError`

**IDs: 3 — Tier A (1) + Tier B (2)**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | regression | **B** | `tests/packs/vibecomfy/test_local_server_run.py::test_ambiguous_output_producer_fails_closed` — **RECLASSIFIED Tier-B by `R322.1`** (waived for R18 Freeze, do not edit test; `vibecomfy/runtime/session.py:914-984` verified node-id-primary attribution with fail-closed fallback `:967-984` intact under locked `VibeComfy@d9cdf4dd`; carried to R19 Plan 91) |
| 2 | lanes_int | regression | **B** | `tests/packs/vibecomfy/test_local_server_run.py::test_multiple_outputs_without_filename_prefix_attribute_each_node` — **RECLASSIFIED Tier-B by `R321.1`** (pure non-harm naming drift from locked `VibeComfy@d9cdf4dd`: `rules_registry.py:42` / `graph.py:384` `class_type.lower()` → `saveimage_2` vs `SaveImage`; each node still attributed distinctly; carried to R19 Plan 91) |
| 3 | linux_unit | regression | **A** | `tests/packs/test_vibecomfy_ir_bridge.py::test_t9_actual_executor_child_loads_pinned_callable_and_settles_output` — `IndexError` @ `:1320`; fixed on `#979@974bbec83` (`astrid/packs/vibecomfy/actions/run/run.py`, `+8/−3`) → local RED→GREEN (`1 fixed / 0 reg`, `5.32s`), **ACCEPTED by `R322.1`** |

## Cluster 5 — pack-neutrality / import-boundary violations

**IDs: 2 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **B** | `tests/core/test_core_sdk_pack_neutral.py::test_core_and_sdk_hits_are_exactly_the_allowlist` |
| 2 | linux_unit | regression | **B** | `tests/packs/h3_av/test_no_astrid_imports.py::test_module_imports_nothing_from_astrid[shared/stages.py]` |

## Cluster 6 — RunPod pack actions / provider gate / success logs

**IDs: 3 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **B** | `tests/packs/runpod/test_pack_actions.py::test_claim_wait_policy_is_recognized_and_ctrl_c_cancels_known_task` |
| 2 | linux_unit | regression | **B** | `tests/packs/runpod/test_provider_gate_review.py::test_started_create_late_result_retains_exact_custody[timeout]` |
| 3 | linux_unit | regression | **B** | `tests/packs/runpod/test_success_logs.py::test_host_records_successful_job_logs_unavailable` |

## Cluster 7 — new R18 SDK timeline wheel-CI path assertion (no-baseline)

**IDs: 2 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | no-baseline | **B** | `tests/sdk/test_timeline_window_cut_survives.py::test_cut_last_use_survives_checkout_save_publish_and_restructure` |
| 2 | linux_unit | no-baseline | **B** | `tests/sdk/test_timeline_window_cut_survives.py::test_restructure_of_the_fresh_cut_never_writes_the_picture_length` |

## Cluster 8 — single-test regressions (`requirements_preview` extra `'digest'`, `source-overrun`, Darwin audit capture count)

**IDs: 3 — Tier A/B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit | regression | **A** | `tests/editing_conformance/test_producer_insertion.py::test_parent_media_literal_source_and_destination_guards[source-overrun]` |
| 2 | darwin | regression | **B** | `tests/test_generic_host.py::test_native_persistent_capture_failure_contains_known_root_and_scrubs_fake_auth` |
| 3 | linux_unit | regression | **B** | `tests/core/generation/test_requirements_preview.py::test_actual_sam_p56_initial_stale_and_matching_retry` |

## Cluster 9 — `#970` (`507f4b21`) `runtime.lock.json` pin witness (`R322.2`)

**IDs: 1 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit (`507f4b21`) | regression | **A** | `tests/test_windows_path_budget.py::test_installed_runtime_pinned_source_witness_fits_fresh_version_staging` — **ADDED TO TIER-A & FOLDED INTO `#979` by `R322.2` (NOT WAIVED)**; **VERIFIED RED→GREEN on `#979@3321614a8`** (`5 passed` vs base `1 failed, 4 passed`, `1 fixed / 0 reg`, [`pr979-windows-path-budget-3321614a8/`](pr979-windows-path-budget-3321614a8/summary.md)) |

## Cluster 10 — `#979` (`4e871001f7` / `db6f9b3532`) prose-comment grep-guard waiver (`R330.1`, `banodoco/astrid-dev#5752`)

**IDs: 1 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit (`4e871001f7` / `db6f9b3532` `unit 5`) | regression | **B** | `tests/core/generation/test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests` — **WAIVED TIER-B NON-HARM BY `R330.1`** (`#5722/7994864459` ≙ `#4341/7994864653`); Lead source-verified `tests/stage1/test_capability_parity_gate_luna.py:158-161` is a pure 4-line Python comment mentioning `comfy_wrap` in prose (zero product impact / zero harm; other 3 tests in `test_one_engine.py` PASS); follow-up filed in **`banodoco/astrid-dev#5752`** (`backlog`, R19 rewording). |

## Cluster 11 — `#340` dynamic-extension test-isolation waiver (`R340.1`, `banodoco/astrid-dev#5834`)

**IDs: 1 — Tier B**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | linux_unit (`db6f9b3532` `unit 1`) | regression | **B** | `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` — **WAIVED TIER-B NON-HARM BY `R340.1`** (`banodoco/astrid-dev#5722#issuecomment-8014696254` ≙ `#4341#issuecomment-8014693834`, `2026-12-24T00:34Z`); non-harm **test-harness dynamic-extension class-identity shard-order artifact** (`CI 51439994240` `unit shard 1/8` job `158954553458`, log `L6817` FAILED / traceback `L17269`–`L17555`; `r17 unit_7` PASS → `507f4b21 unit_8` PASS → `db6f9b3532 unit_1` FAIL after `+6` tests in `#979`/`#987`); Lead independently verified **0 commits in `507f4b21..db6f9b3532` touched `comfyui_engine.py`, `entries.py`, `_engine_for`, or `test_vibecomfy_production_engine.py`**; follow-up filed in **`banodoco/astrid-dev#5834`** (`backlog`, R19 Plan 91). `PASSIVE-FLAG: R340.1 waives test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result as Tier-B #38 | undo=revoke R340.1 waiver and route a 1-line monkeypatch fix onto release/18/main`. |

---

**Tier totals (`R330.1` + `R340.1`):** Tier-A = **26** (+ `F-B`), Tier-B = **38** (+1 non-gating timing flake `test_engine_custody.py::...[exit]`), sum = **64** (`R321.1` moved 1 ID A→B, `R322.1` moved 1 ID A→B, `R322.2` moved 2 IDs A→B and added 1 deterministic `#970` regression to Tier-A, `R330.1` added 1 prose-comment grep-guard waiver to Tier-B tracked in `banodoco/astrid-dev#5752`, `R340.1` added 1 dynamic-extension test-isolation waiver to Tier-B tracked in `banodoco/astrid-dev#5834`).

## Python verification (exact)

```python
assert len(tier_a) == 26
assert len(tier_b) == 38
assert set(tier_a).isdisjoint(set(tier_b))
assert len(tier_a) + len(tier_b) == 64
assert set(tier_a) | set(tier_b) == set(all_61_ids) | {
    "tests/test_windows_path_budget.py::test_installed_runtime_pinned_source_witness_fits_fresh_version_staging",
    "tests/core/generation/test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests",
    "tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result",
}
# -> all passed; 64 unique classified IDs, A ∩ B = ∅
```
---

## Addendum — complete `507f4b21` (`#970`) 8/8 `linux-unit` measurement vs pre-`#970` `815185992`

The 62-ID table above is the `R315.1`/`R321.1`/`R322.1`/`R322.2` Tier split: the 61 `R315.1` IDs derived
from the `815185992` `linux-unit` + `lanes-integration` runs plus the `507f4b21` `darwin`/`windows`/`lanes-optin`
jobs, **plus** the 1 deterministic `#970` regression added to Tier-A by `R322.2`. The **complete
`507f4b21` push runs finished at `07:36Z–07:43Z`** (`CI 51239782555` 8/8 unit shards,
`Lanes 51239782702` 4/4 integration shards), and are bucketed in:

| Dir | Candidate vs baseline | reg | no-base | pre | fixed | missing |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [`linux-unit-507f4b21/`](linux-unit-507f4b21/summary.md) | `507f4b21` vs R17 `4bb39aa8` | 39 | 2 | 947 | 18 | 20 |
| [`lanes-integration-507f4b21/`](lanes-integration-507f4b21/summary.md) | `507f4b21` vs R17 `4bb39aa8` | 15 | 4 | 825 | 6 | 1 |
| [`linux-unit-507f4b21-vs-815185992/`](linux-unit-507f4b21-vs-815185992/summary.md) | `507f4b21` vs pre-`#970` `815185992` | 2 | 0 | 986 | 2 | 0 |

`linux-unit/` and `lanes-integration/` remain the `R315.1` reference baseline (`815185992`) and are
untouched. `#970` is a 5-file lock/metadata-only commit; the head-vs-parent `linux-unit` delta is a clean
**`+2 / −2` swap**, now fully ruled by **`R322.2`**:

| Direction | Test ID | `R322.2` Ruling & Root Cause |
| --- | --- | --- |
| **+ new regression → Tier-A** | `tests/test_windows_path_budget.py::test_installed_runtime_pinned_source_witness_fits_fresh_version_staging` | Deterministic: `FAILED … AssertionError: refresh the pinned Runtime path witnesses` (`:125`) on `507f4b21` `unit_8` (`158273138472`); `PASSED` on R17 `4bb39aa8` and `815185992`. **Added to Tier-A & folded into `#979`** (`RUNTIME_PIN` at `:23` → `ee56b544d1cee829fd08758c72971372826c29fa`; longest file 79 chars / dir 54 chars unchanged). |
| **+ new regression → non-gating flake** | `tests/core/generation/test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[exit]` | Single occurrence (`507f4b21` `unit_7`, `06:01Z`): `AssertionError: assert False` (`…/install/started` missing); code/tests byte-identical vs `815185992`, 5/6 siblings green. **Confirmed non-gating timing flake by `R322.2` (not Tier-A; `+1` alongside the 36 Tier-B IDs).** |
| **− cleared on `507f4b21` → Tier-B** | `tests/packs/rendering/test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[state_appears]` | Cleared on `507f4b21` `unit_8` while sibling `[new_manifest]` failed `unit_6`; **reclassified Tier-B by `R322.2`** (`R322.1` `STALE BASE` note retracted; pre-existing `7bdc43772` ~4 ms coarse-jiffy vs `time.time_ns()` stub-probe race). |
| **− cleared on `507f4b21` → Tier-B** | `tests/packs/runpod/test_provider_gate_review.py::test_started_create_late_result_retains_exact_custody[timeout]` | Already Tier-B (Cluster 6); cleared on `507f4b21`. |

Family reconciliation at the complete `507f4b21` head: `linux-unit` **41** (39 reg + 2 no-base) +
`darwin-native` **1** + `lanes-integration` **19** (15 reg + 4 no-base) = **61** live reds (`62` classified
IDs minus the 2 Tier-B IDs that cleared on `507f4b21` plus the `+1` non-gating `test_engine_custody.py::...[exit]` flake).
