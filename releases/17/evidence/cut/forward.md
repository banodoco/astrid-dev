# Release 17 forward merge rehearsal

Observed 2026-12-15T12:00:33.395298+00:00. The Release 18 Lead owns any push. A clean text merge does not establish compatibility or qualification.

| Repository | Release 17 head | Release 18 head | Result tree | Changed paths |
|---|---|---|---|---|
| astrid-runtime | `759fa41ed83e8004abd610966379a6e942902c29` | `889a4159bb84699a6be51a7e886291446d3bb938` | `890fe3d636659ec82e22ecc4d73fe39023bcb9ad` | 0 |
| VibeComfy | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` | `e096789c45ad0446c513cc5a4f919ef647053373` | `4cf52aa69dadd31dd90dea52e56e23c9af0d88e4` | 23 |
| astrid-agent | `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` | `104514d22d08c4533f7c78c0736168b990ec87d8` | `616f8e7c33321d81589481837489d5dc71fe0a2b` | 212 |
| astrid-app | `7a259204c6b40a3c49e86158b8decc1e8116b5e8` | `b4bd88b4d09b6dc8be533cc3abe499867e829f9c` | `211bfdf58f62496a166ae768a92e4ff8c64d1a93` | 13 |
| astrid-dev | `6432a167cc0e65cafb7beb65dcd454a92765385d` | `6432a167cc0e65cafb7beb65dcd454a92765385d` | `9a693e4ead64a1ef16a4d69d3add51fff77a6889` | 0 |
| astrid-pinokio | absent | absent | unavailable | — |

## VibeComfy

File status against the Release 18 head.

~~~text
M	custom_nodes.lock
A	tests/fixtures/comfyui/sam-audio-object-info.json
A	tests/fixtures/sam_audio/object_info.json
A	tests/fixtures/sam_audio/sam-audio-separation.api.json
A	tests/fixtures/sam_bundle/source.json
A	tests/fixtures/sam_bundle/workflow.py
A	tests/fixtures/sam_bundle/workflow.vibe.json
A	tests/test_api_ingest_native_roster.py
M	tests/test_entries.py
M	tests/test_entry_publication_transaction.py
M	tests/test_import_service.py
M	tests/test_runtime_run.py
A	tests/test_sam_audio_object_info_cache.py
M	vibecomfy/entries.py
M	vibecomfy/ingest/normalize.py
A	vibecomfy/porting/cache/object_info/ComfyUI-SAM-Audio@live-3cfbd03.json
M	vibecomfy/porting/cache/object_info/index.json
M	vibecomfy/porting/cache/object_info/provenance.json
M	vibecomfy/porting/emit/emit_ready.py
M	vibecomfy/porting/import_service.py
M	vibecomfy/runtime/session.py
M	vibecomfy/workflow.py
M	vibecomfy/workflow_bundle.py
~~~

## astrid-agent

File status against the Release 18 head.

~~~text
M	.github/focused-proof.py
M	.github/workflows/ci.yml
M	.github/workflows/focused-proof.yml
M	astrid/core/cli/domain_tasks.py
M	astrid/core/dev/reference_realm.py
M	astrid/core/generation/cli.py
M	astrid/core/generation/engine_facts.py
M	astrid/core/generation/entries.py
M	astrid/core/generation/requirements.py
A	astrid/core/generation/requirements_admission.py
A	astrid/core/generation/requirements_apply.py
A	astrid/core/generation/requirements_apply_io.py
A	astrid/core/generation/requirements_custody.py
A	astrid/core/generation/requirements_enrollment.py
A	astrid/core/generation/requirements_record.py
A	astrid/core/generation/requirements_resume.py
M	astrid/core/pack/cli_manage.py
M	astrid/core/pack/release_manifest.py
M	astrid/installer/default_packs.py
M	astrid/installer/tools.py
M	astrid/packs/generation/docs/SKILL.md
M	astrid/packs/h3_av/README.md
A	astrid/packs/h3_av/docs/continuation-parity.md
M	astrid/packs/h3_av/docs/design.md
M	astrid/packs/h3_av/docs/recipes/continuation.json
M	astrid/packs/h3_av/docs/reference.md
M	astrid/packs/h3_av/docs/retake/shots/shot-types.md
M	astrid/packs/h3_av/docs/retake/voice/SKILL.md
A	astrid/packs/h3_av/extensions/points/library.schema.json
A	astrid/packs/h3_av/extensions/points/library.yaml
M	astrid/packs/h3_av/extensions/points/provider.schema.json
M	astrid/packs/h3_av/extensions/vibecomfy.workflows/h3.yaml
M	astrid/packs/h3_av/extensions/vibecomfy.workflows/hooks.py
M	astrid/packs/h3_av/pack.yaml
M	astrid/packs/h3_av/profiles/native-v1.yaml
M	astrid/packs/h3_av/profiles/native-v2.yaml
M	astrid/packs/h3_av/schemas/request.v2.json
M	astrid/packs/h3_av/shared/compile.py
M	astrid/packs/h3_av/shared/compose.py
M	astrid/packs/h3_av/shared/contributions.py
M	astrid/packs/h3_av/shared/custody_payload.py
M	astrid/packs/h3_av/shared/generation.py
M	astrid/packs/h3_av/shared/planner.py
M	astrid/packs/h3_av/shared/prepare.py
M	astrid/packs/h3_av/shared/request.py
M	astrid/packs/h3_av/shared/request_v2.py
M	astrid/packs/h3_av/shared/spec.py
M	astrid/packs/h3_av/shared/stages.py
M	astrid/packs/h3_av/shared/take.py
M	astrid/packs/h3_av/testkit/README.md
D	astrid/packs/h3_av/workflows/native_h3_continuation/source.json
D	astrid/packs/h3_av/workflows/native_h3_continuation/workflow.py
D	astrid/packs/h3_av/workflows/native_h3_continuation/workflow.vibe.json
D	astrid/packs/h3_av/workflows/native_h3_continuation_refs/source.json
D	astrid/packs/h3_av/workflows/native_h3_continuation_refs/workflow.py
D	astrid/packs/h3_av/workflows/native_h3_continuation_refs/workflow.vibe.json
A	astrid/packs/h3_av/workflows/native_v2v_discovery/_v2v.py
A	astrid/packs/h3_av/workflows/native_v2v_discovery/_v2v.vibe.json
A	astrid/packs/h3_av/workflows/native_v2v_discovery/source.json
M	astrid/packs/runpod/environment.linux-cu130.json
M	astrid/packs/runpod/machine.py
M	astrid/packs/runpod/pins.json
M	astrid/packs/runpod/recipe.linux-cu130.json
M	astrid/packs/vibecomfy/actions/run/run.py
M	astrid/packs/vibecomfy/asset_manifest.py
M	astrid/packs/vibecomfy/environment.windows-nvidia.json
M	astrid/packs/vibecomfy/extensions/generation.engine/comfyui.yaml
M	astrid/packs/vibecomfy/extensions/generation.engine/comfyui_engine.py
M	astrid/packs/vibecomfy/local_job.py
M	astrid/packs/vibecomfy/pins.json
M	astrid/packs/vibecomfy/recipe.windows-cu130.json
M	astrid/sdk/_child_bridge.py
M	astrid/sdk/client.py
M	astrid/sdk/generation.py
M	astrid/sdk/generation_publication.py
M	astrid/sdk/remote.py
M	docs/focused-proof.md
A	docs/plan90-rs1-5r-drift.md
M	remotion/pcm-aac-stitch.ts
M	remotion/tests/pcm-aac-stitch.test.cjs
M	tests/ci/test_focused_runtime_binding.py
A	tests/core/cli/test_tasks_show_failure_reason.py
M	tests/core/extensions/test_installed_provider_host.py
A	tests/core/generation/fixtures/__pycache__/plan56_sam.cpython-313.pyc
M	tests/core/generation/fixtures/sam.requirements-dry-run.expected.json
M	tests/core/generation/test_entry_publication_transaction.py
M	tests/core/generation/test_extension_facts.py
M	tests/core/generation/test_h3_build_after_outputs.py
M	tests/core/generation/test_h3_local_job.py
M	tests/core/generation/test_h3_prepared_source_worker.py
M	tests/core/generation/test_import_missing_pack_readiness.py
M	tests/core/generation/test_local_job_h3_evidence.py
M	tests/core/generation/test_plan90_ws17_preview_wording.py
A	tests/core/generation/test_requirements_apply.py
A	tests/core/generation/test_requirements_apply_io.py
A	tests/core/generation/test_requirements_apply_runner.py
A	tests/core/generation/test_requirements_enrollment.py
M	tests/core/generation/test_requirements_preview.py
M	tests/core/generation/test_requirements_reconcile.py
A	tests/core/generation/test_rs15_action_record_custody.py
A	tests/core/generation/test_rs15_resume_contract.py
M	tests/core/generation/test_run_local.py
M	tests/core/generation/test_saved_raw_audio_entry.py
M	tests/core/generation/test_templates.py
M	tests/core/pack/test_cli_manage.py
M	tests/core/pack/test_release_manifest.py
M	tests/core/rendering/fixtures/transport_backend.py
M	tests/core/rendering/test_transport.py
M	tests/editing_conformance/test_historical_shared_redo_authority.py
A	tests/fixtures/h3_experiments_package/h3_experiments/actions/mask_profile.py
A	tests/fixtures/h3_experiments_package/h3_experiments/admit.py
A	tests/fixtures/h3_experiments_package/h3_experiments/docs/SKILL.md
A	tests/fixtures/h3_experiments_package/h3_experiments/docs/templates/steer-generated-timeline.md
A	tests/fixtures/h3_experiments_package/h3_experiments/extensions/h3_av.provider/mask_profile.yaml
A	tests/fixtures/h3_experiments_package/h3_experiments/extensions/h3_av.provider/omni_reference_blend.yaml
A	tests/fixtures/h3_experiments_package/h3_experiments/extensions/h3_av.provider/timeline_offset.yaml
A	tests/fixtures/h3_experiments_package/h3_experiments/extensions/h3_av.provider/virtual_head_start.yaml
A	tests/fixtures/h3_experiments_package/h3_experiments/node-source.json
A	tests/fixtures/h3_experiments_package/h3_experiments/pack.yaml
A	tests/fixtures/h3_experiments_package/source.json
A	tests/fixtures/h3_experiments_successor/h3_experiments/actions/mask_profile.py
A	tests/fixtures/h3_experiments_successor/h3_experiments/admit.py
A	tests/fixtures/h3_experiments_successor/h3_experiments/admit_u5.py
A	tests/fixtures/h3_experiments_successor/h3_experiments/docs/SKILL.md
A	tests/fixtures/h3_experiments_successor/h3_experiments/docs/templates/steer-generated-timeline.md
A	tests/fixtures/h3_experiments_successor/h3_experiments/docs/templates/steer-regional-shot.md
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/continuation_sampler.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/mask_profile.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/masked_conditioning_guider.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/omni_reference_blend.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/regional_attention_guider.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/regional_interaction_guider.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/timeline_offset.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/extensions/h3_av.provider/virtual_head_start.yaml
A	tests/fixtures/h3_experiments_successor/h3_experiments/node-source-u5.json
A	tests/fixtures/h3_experiments_successor/h3_experiments/node-source.json
A	tests/fixtures/h3_experiments_successor/h3_experiments/pack.yaml
A	tests/fixtures/h3_experiments_successor/source.json
A	tests/fixtures/h3_testkit/palette_nodes.py
M	tests/integrations/test_runpod_slot_path_cpu.py
M	tests/journeys/test_journey_plumbing.py
M	tests/lanes.py
A	tests/packs/dials/conftest.py
A	tests/packs/dials/fixtures/loader/__init__.py
A	tests/packs/dials/fixtures/rack.yaml
A	tests/packs/dials/fixtures/source.json
A	tests/packs/dials/focused-proof.json
A	tests/packs/dials/test_dial_library_binding.py
A	tests/packs/dials/test_dial_loader.py
A	tests/packs/h3_av/derive_v2v_discovery.py
M	tests/packs/h3_av/fixtures/edit_inputs/baseline_compilation_pill.json
M	tests/packs/h3_av/fixtures/edit_inputs/baseline_compilation_two_refs.json
M	tests/packs/h3_av/fixtures/edit_inputs/baseline_compilation_watermark.json
M	tests/packs/h3_av/fixtures/edit_inputs/baseline_digests.json
M	tests/packs/h3_av/fixtures/spec_min.json
A	tests/packs/h3_av/focused-proof.json
M	tests/packs/h3_av/test_build_custody_context.py
M	tests/packs/h3_av/test_capabilities.py
M	tests/packs/h3_av/test_character_swap.py
M	tests/packs/h3_av/test_compile.py
M	tests/packs/h3_av/test_compile_generalized.py
A	tests/packs/h3_av/test_continuation_captured_parity.py
M	tests/packs/h3_av/test_continuation_minimum_source_context.py
M	tests/packs/h3_av/test_continuation_timing.py
M	tests/packs/h3_av/test_edit_binding.py
M	tests/packs/h3_av/test_edit_inputs.py
M	tests/packs/h3_av/test_edit_inputs_plan64.py
A	tests/packs/h3_av/test_h3_experiments_provider.py
A	tests/packs/h3_av/test_h3_experiments_successor.py
A	tests/packs/h3_av/test_historical_verification.py
A	tests/packs/h3_av/test_host_provider_inputs.py
M	tests/packs/h3_av/test_lead_in.py
A	tests/packs/h3_av/test_library_job_bindings.py
M	tests/packs/h3_av/test_managed_asset_staging.py
M	tests/packs/h3_av/test_native_masked_edit.py
M	tests/packs/h3_av/test_native_v2_contract.py
M	tests/packs/h3_av/test_planner.py
M	tests/packs/h3_av/test_provider_identity_drift.py
M	tests/packs/h3_av/test_provider_snapshot_integration.py
M	tests/packs/h3_av/test_real_media_preflight.py
M	tests/packs/h3_av/test_release_runtime_guard.py
M	tests/packs/h3_av/test_remote_prepared_source_handoff.py
M	tests/packs/h3_av/test_request_contract.py
M	tests/packs/h3_av/test_runtime_declaration_sync.py
A	tests/packs/h3_av/test_size_contract.py
M	tests/packs/h3_av/test_skill_examples_admitted.py
M	tests/packs/h3_av/test_socket_assembly.py
M	tests/packs/h3_av/test_source_rate_prepare.py
M	tests/packs/h3_av/test_spec.py
M	tests/packs/h3_av/test_speedup_lora.py
M	tests/packs/h3_av/test_speedup_v1_public.py
M	tests/packs/h3_av/test_timed_prompt.py
A	tests/packs/h3_av/test_v2_output_admission.py
A	tests/packs/h3_av/test_v2v_discovery.py
M	tests/packs/h3_av/test_workflow_pair.py
M	tests/packs/runpod/test_machine.py
A	tests/packs/toy_library/focused-proof.json
A	tests/packs/toy_library/test_engine_deps.py
A	tests/packs/toy_library/test_focused_proof.py
A	tests/packs/toy_library/test_library_intent.py
M	tests/packs/vibecomfy/test_local_server_media.py
M	tests/packs/vibecomfy/test_local_server_run.py
M	tests/sdk/test_child_bridge_d18.py
M	tests/sdk/test_generation_publication_consumer.py
M	tests/sdk/test_output_cardinality.py
M	tests/sdk/test_workflow_placement_client.py
A	tests/test_installer_default_packs_selected_closure.py
A	tests/test_installer_installed_subset.py
M	tests/test_installer_sources.py
M	tests/test_lane_registry.py
M	tests/test_windows_path_budget.py
M	tests/timeline/test_local_media_streaming_runtime.py
~~~

## astrid-app

File status against the Release 18 head.

~~~text
M	.github/workflows/lanes.yml
M	config/astrid-cli-surface/cli-surface.json
M	config/astrid-cli-surface/vendor.lock.json
M	public/install-manifest.json
M	runtime.lock.json
M	src/integrations/runtime/contract-metadata.ts
M	src/integrations/runtime/generated-contract-metadata.ts
M	src/integrations/runtime/runtime-update-contract.mjs
M	src/tools/video-editor/compositions/VisualClip.test.tsx
M	src/tools/video-editor/compositions/VisualClip.tsx
M	tests/e2e/local/three-products.spec.ts
M	tests/e2e/public-astrid-vision-mobile-feedback.spec.ts
M	tests/e2e/public-astrid-vision-roadmap.spec.ts
~~~
