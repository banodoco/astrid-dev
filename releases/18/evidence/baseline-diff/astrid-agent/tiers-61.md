# R18 (`astrid-agent`) True Regressions — 61 IDs split into Tier-A (29) and Tier-B (32)

Source: `banodoco/astrid-agent` R18 vs R17 (`env/baseline-diff.py`), as recorded in
`releases/18/checks.md` §2.1/§2.3 and Lead ruling **`R315.1`** (`banodoco/astrid-dev#5722#issuecomment-7979818709` ≙ `#4341#issuecomment-7979817889`).

| | Count |
| --- | ---: |
| Total true R18 regressions | **61** |
| `regression` bucket | 55 |
| `no-baseline` bucket | 6 |
| **Tier-A (HARM / MUST-FIX)** | **29** |
| **Tier-B (NON-HARM / WAIVED FOR R18 FREEZE)** | **32** |

Families: `linux_unit` (39 reg + 2 nb), `darwin` (1 reg), `lanes_int` (15 reg + 4 nb). No ID string repeats across families (61 unique IDs).

The `~32–36` ambiguity and the `test_renderer_parity.py` double-mention are resolved:
`test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` is listed inside Cluster 3a's
*narrative* in `checks.md` §2.1, but `R315.1` places it in **Tier-B only** ("3b remaining + `test_renderer_parity.py`").
Tier-B is exactly **32**, not 32–36.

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

## Cluster 3a — `_prepare_render_validation` returns `None` (launch `failed` 0 ms) + `RemotionValidationError` not raised

**IDs: 8 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_generic_host_remotion_register_claim_execute_settle_and_cas` |
| 2 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_short_managed_contract_builtin_and_fade_through_command_worker` |
| 3 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_short_managed_contract_project_and_collection_elements_through_command_worker` |
| 4 | lanes_int | regression | **A** | `tests/integrations/test_generic_host_remotion_render.py::test_worker_validation_reports_changed_pack_root_without_other_values` |
| 5 | lanes_int | regression | **A** | `tests/integrations/test_native_selected_render_validation.py::test_selected_native_action_consumes_real_launch_validation` |
| 6 | lanes_int | regression | **A** | `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof` |
| 7 | linux_unit | regression | **A** | `tests/packs/rendering/test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[new_manifest]` |
| 8 | linux_unit | regression | **A** | `tests/packs/rendering/test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[state_appears]` |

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

**IDs: 3 — Tier A**

| # | Family | Bucket | Tier | Test ID |
| ---: | --- | --- | --- | --- |
| 1 | lanes_int | regression | **A** | `tests/packs/vibecomfy/test_local_server_run.py::test_ambiguous_output_producer_fails_closed` |
| 2 | lanes_int | regression | **A** | `tests/packs/vibecomfy/test_local_server_run.py::test_multiple_outputs_without_filename_prefix_attribute_each_node` |
| 3 | linux_unit | regression | **A** | `tests/packs/test_vibecomfy_ir_bridge.py::test_t9_actual_executor_child_loads_pinned_callable_and_settles_output` |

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

---

**Tier totals:** Tier-A = 29, Tier-B = 32, sum = 61.

## Python verification (exact)

```python
assert len(tier_a) == 29
assert len(tier_b) == 32
assert set(tier_a).isdisjoint(set(tier_b))
assert len(tier_a) + len(tier_b) == 61
assert set(tier_a) | set(tier_b) == set(all_61_ids)
# -> all passed; 61 unique IDs, no ID appears in more than one family
```
