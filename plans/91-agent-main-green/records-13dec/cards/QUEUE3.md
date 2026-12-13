# Agent-green dispatch queue, round 3 (Plan 91, Release 18)

Written 13 Dec 2026 by the agent-green card writer (round 3). Base astrid-agent `f7efe996`. Ids come only from the sealed ceiling `release-18-f7efe996/agent-ceiling.tsv`; every card validates with `card_prompt.validate_card`, and each has a matching `<CARD>.ids`. Nothing was pushed, posted, filed or dispatched; no Muse/GLM call.

**Totals.** 45 new cards: 5 fix (30 ids), 40 diagnose (212 ids). 216 ceiling rows are newly covered (all Wave C); the 26 ids of the three follow-up fix cards were already covered by their diagnose cards. Coverage of the ceiling by any card: **924 of 1,930** (was 708). **1,006 rows remain uncovered**; every one has a reason below.

**Disjointness and holds.** No new fix card shares a scope file (or glob) with any existing fix card, and no new fix card's scope is a live or stale held file in `run-20261212T2250Z/held-files.generated.md` (checked by script). Diagnose cards edit nothing; several read files that are another card's fix scope (AG-A10's `tests/editing_conformance/*.py`, AG-A7e, AG-B4a) and say so in their notes. Diagnose cards are named AG-C228 onward; the two Wave C fix cards are AG-C226 (storyboard) and AG-C227 (matrix docs), continuing past the ceiling's highest, AG-C225.

## Job A: follow-ups to four Muse diagnoses (reports spot-checked against the code and history)

| Diagnosis | Verdict | Follow-up |
| --- | --- | --- |
| AG-WC-CA34 | retired: `training.checkpoint_review_sampler` declared unavailable on purpose (`30af70b47`, 29 Oct; re-declared `353b0c74c`); `review.py:132` only touches empty mp4s | **AG-WC-CA34f1** (fix, retired, 16 ids): delete the 16 with citations, keep refusal tests `:118`/`:142`, fix STAGE.md wording; X reads the deletion list. No issue. |
| AG-WC-CA22 | stale-test: fixtures write v2 packs that discovery quarantines (`edaa8e7c1`); kinds are still supported in v3 (`5e2c58d44`, Plan 29 R12) | **AG-WC-CA22f1** (fix, stale-test, 8 ids), scope adds `tests/fixtures/third_party_helpers.py` (free). No issue. |
| AG-WC-CA21 | 2 stale-test (write-path lint roots deleted by `f25b3fa3a`, `5d841e305`), 14 product drift, 1 repo-hygiene owner call | **AG-WC-CA21f1** (fix, 2 ids). Issue draft `repository-guards-product-drift.md` (15 ids). Notes carry the rule: never grow an allowlist/ratchet/baseline/snapshot; fix the tripping code, or retire a guard only with a citation. `test_skip_policy` alone is 83 hand skips in 57 files, 22 held. |
| AG-A7i | product-bug: inverse-stage staging (`_commit_patch.py`, `inverse.py`, `_commit_preview.py`) and retained historical text after a share (`validation.py:738-743`, `:1024-1037`); the AG-A7 output fix changes no first failure | Issue draft `inverse-stage-materialization-refusals.md` (13 lanes ids). Held: `_commit_patch.py`, `commit.py` (Plans 121/63), `validation.py` (121, fix branch). No fix card. |

**D8/D13 dependence.** None of the four follow-ups depends on D8 or D13. Uncovered ids that do: D8 126 (AG-A9, L03), D13 105 (AG-A8 96, AG-A7 ids belonging to L02 9).

**Issue drafts (in `/root/ember/issues/`, not filed).** No new draft is harm-class yes. `inverse-stage-materialization-refusals.md` (harm-class: no, 13 ids); `repository-guards-product-drift.md` (harm-class: no, 15 ids; compatibility note on the frozen pack API). Earlier drafts unchanged; the only harm-class yes stays `fork-abi1-legacy-commit-effect-bindings.md`.

## Queue (most ids per engineering day first)

Every card starts on N unless the row says why. Diagnose rows with L25 ids should start from a base with AG-A7a-c merged, or re-measure first.

| # | Card | Mode | Kind | Ids | Files | Size (days) | First route | Cause / files |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | AG-WC-CA34f1 | fix | retired | 16 | 6 | 0.25 | N; X reviewer reads the deletion list (D5) | CA34 retire 16 + STAGE.md wording; test_training_run_support.py, test_training_run_ai_toolkit_support.py, test_training_run_seinfeld_parity.py, test_runtime_state_resume.py, test_seinfeld_parity.py, STAGE.md |
| 2 | AG-C234 | diagnose | unknown | 12 | 1 | 0.25 | N; hiding risk (removed symbol, no shim) | Wave C tail (no ceiling cause); test_remotion_runtime.py |
| 3 | AG-C250 | diagnose | unknown | 11 | 4 | 0.25 | N | CA11; test_claim_runpod_5090_backup.py, test_pod_h3_install.py, test_cuda_default_sites.py, test_pod_action_source.py |
| 4 | AG-C252 | diagnose | unknown | 11 | 4 | 0.25 | N | CA30; test_generation_verified_preparation_gr03.py, test_p1_case_corpus.py, test_d124_shared_custody.py, test_generation_source_retention.py |
| 5 | AG-C256 | diagnose | unknown | 11 | 4 | 0.25 | N; L25 part after AG-A7a-c; selected_schema file is AG-A7e scope | L25; test_timeline_commit_provider_runtime.py, test_timeline_selected_schema_runtime.py, test_timeline_checkout_history.py, test_timeline_current_union_schema.py |
| 6 | AG-C265 | diagnose | unknown | 11 | 4 | 0.25 | N | CA11; test_skills_selected_composition.py, test_omp_agent.py, test_skills_cli.py, test_skills_developer.py |
| 7 | AG-C229 | diagnose | unknown | 9 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_qwen_21_turbo.py, test_cli_gold_075b.py, test_edit_image_ref_admission.py, test_generation_setup_walk.py |
| 8 | AG-C230 | diagnose | unknown | 8 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_moved_data_composition.py, test_param_map_migration_parity.py, test_public_route_guard.py, test_readiness_inputs_f04.py |
| 9 | AG-C238 | diagnose | unknown | 8 | 4 | 0.25 | N; L24/L26 may need hosted proof (X) | L24, L26; test_dry_run_equals_live_run.py, test_pinned_source_cpu.py, test_e2_publication_contract_roundtrip.py, test_generic_host_remotion_render.py |
| 10 | AG-C228 | diagnose | unknown | 7 | 4 | 0.25 | N | CA29; test_private_network_command.py, test_bug14_settlement_liveness.py, test_fail_closed_g28.py, test_generic_host_verified_preparation_gr03.py |
| 11 | AG-C235 | diagnose | unknown | 7 | 4 | 0.25 | N, after AG-A7a-c merge (L25) or re-measure first | L21, L25; test_commit_runtime_source_copy.py, test_commit_runtime_first_clip.py, test_commit_runtime_identity.py, test_commit_runtime_numeric_params.py |
| 12 | AG-C246 | diagnose | unknown | 7 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_remotion_backend.py, test_render_remotion_registry.py, test_scene_source_carry.py, test_timeline_route_integration.py |
| 13 | AG-C226 | fix | stale-test | 3 | 1 | 0.125 | N | CA23 storyboard symbol; test_timeline_storyboard.py |
| 14 | AG-C241 | diagnose | unknown | 6 | 3 | 0.25 | N; L27 product side held by H3 | L27; test_character_swap_cpu_boundary.py, test_static_mask_preflight.py, test_workflow_model_urls.py |
| 15 | AG-C248 | diagnose | unknown | 6 | 4 | 0.25 | N; verbs_working_copy is AG-B4a scope (report only) | Wave C tail (no ceiling cause); test_cli_parity.py, test_parent_clips.py, test_show_clip_working_copy.py, test_verbs_working_copy.py |
| 16 | AG-C254 | diagnose | unknown | 6 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_projectless_admission.py, test_runtime_response_conformance.py, test_scene_real_public_summary_rle.py, test_selected_param_neutral_stage.py |
| 17 | AG-C262 | diagnose | unknown | 6 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_external_app_contract.py, test_external_pack_contract.py, test_failure_mode_executor.py, test_gpu_journey_receipts.py |
| 18 | AG-C263 | diagnose | unknown | 6 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_installed_generation_journey.py, test_pipeline_dispatch_aliases.py, test_provider_route_grant.py, test_public_boundary.py |
| 19 | AG-C236 | diagnose | unknown | 5 | 4 | 0.25 | N, after AG-A7a-c merge (L25) or re-measure first | L25; test_commit_runtime_occurrence_create.py, test_occurrence_shared_d20.py, test_occurrence_shared_historical.py, test_prepared_video_birth.py |
| 20 | AG-C242 | diagnose | unknown | 5 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_models_lock_paths.py, test_ratchet_invariants.py, test_review_rest_v2.py, test_b2_integrated_closure.py |
| 21 | AG-C245 | diagnose | unknown | 5 | 4 | 0.25 | N; L26 may need hosted Remotion | L25, L26; test_timeline_transfer_actions.py, test_hyperframes_backend.py, test_shot_layering_export.py, test_normal_audio_http.py |
| 22 | AG-C253 | diagnose | unknown | 5 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_generation_target.py, test_openai_image_admission.py, test_p1_doc_patch_requests.py, test_p4_note_rerun.py |
| 23 | AG-C258 | diagnose | unknown | 5 | 4 | 0.25 | N | L26, L28; test_media_handoff_render_boundary.py, test_runtime_client_cutover.py, test_core_import_authority.py, test_generic_host_process_bootstrap_luna.py |
| 24 | AG-C261 | diagnose | unknown | 5 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_boundary_handoff.py, test_boundary_registration.py, test_canonical_entrypoint.py, test_diagnostics_callers.py |
| 25 | AG-C232 | diagnose | unknown | 4 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_v3_core_worker_luna.py, test_executor_registry_snapshot.py, test_generation_backend_registry.py, test_generation_taxonomy_registry.py |
| 26 | AG-C233 | diagnose | unknown | 2 | 2 | 0.125 | N | Wave C tail (no ceiling cause); test_pack_coherence_elements.py, test_clip_fields.py |
| 27 | AG-C239 | diagnose | unknown | 4 | 4 | 0.25 | N | L29; test_core_hivemind_installed.py, test_pinned_element_render_proof.py, test_runpod_host_endpoint_r5.py, test_cross_client.py |
| 28 | AG-C243 | diagnose | unknown | 4 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_executor_admission.py, test_generation_verb_extensions.py, test_packs_validate.py, test_public_id_resolution.py |
| 29 | AG-C251 | diagnose | unknown | 4 | 1 | 0.25 | N | Wave C tail (no ceiling cause); test_pod_held_budget.py |
| 30 | AG-C255 | diagnose | unknown | 2 | 1 | 0.125 | N | Wave C tail (no ceiling cause); test_wc6_completion_capture.py |
| 31 | AG-C257 | diagnose | unknown | 4 | 4 | 0.25 | N | Wave C tail (no ceiling cause); test_timeline_film_length.py, test_timeline_public_command.py, test_timeline_render_publication.py, test_timeline_selected_param_authority.py |
| 32 | AG-C260 | diagnose | unknown | 4 | 3 | 0.25 | N | Wave C tail (no ceiling cause); test_effects_catalog.py, test_html_canvas_effect.py, test_local_media_streaming_runtime.py |
| 33 | AG-C264 | diagnose | unknown | 2 | 2 | 0.125 | N | Wave C tail (no ceiling cause); test_recoverability_conformance.py, test_sdk_public_surface.py |
| 34 | AG-C266 | diagnose | unknown | 2 | 2 | 0.125 | N | Wave C tail (no ceiling cause); test_skills_installed_composition.py, test_skills_package_data.py |
| 35 | AG-WC-CA21f1 | fix | stale-test | 2 | 1 | 0.125 | N | CA21 write-path lint roots (guard: no vacuous pass); test_pack_write_path_lint.py |
| 36 | AG-WC-CA22f1 | fix | stale-test | 8 | 4 | 0.5 | N | CA22 v3 fixture port; test_element_kind_registry.py, test_elements_cli.py, test_timeline_elements_catalog.py, third_party_helpers.py |
| 37 | AG-C231 | diagnose | unknown | 3 | 3 | 0.25 | N | Wave C tail (no ceiling cause); test_release_python.py, test_run_local.py, test_trusted_inventory.py |
| 38 | AG-C237 | diagnose | unknown | 3 | 3 | 0.25 | N | Wave C tail (no ceiling cause); test_compile_contracts.py, test_historical_shared_redo_authority.py, test_recipe_m2_clip_trim.py |
| 39 | AG-C240 | diagnose | unknown | 3 | 3 | 0.25 | N | L29; test_journey_plumbing.py, test_command_count_capture.py, test_r14_builtin_transitions.py |
| 40 | AG-C244 | diagnose | unknown | 3 | 3 | 0.25 | N | Wave C tail (no ceiling cause); test_vibecomfy_ir_bridge.py, test_local_launch_facts.py, test_local_server_media.py |
| 41 | AG-C267 | diagnose | unknown | 3 | 3 | 0.25 | N | Wave C tail (no ceiling cause); test_docs_cli_alignment.py, test_domain_cli_projects_timelines.py, test_release_reproducibility.py |
| 42 | AG-C227 | fix | product-bug | 1 | 1 | 0.125 | N | CA24 matrix doc evidence; where-things-run.md |
| 43 | AG-C247 | diagnose | unknown | 1 | 1 | 0.125 | N | Wave C tail (no ceiling cause); test_timeline_visualize_motion.py |
| 44 | AG-C249 | diagnose | unknown | 1 | 1 | 0.125 | N | Wave C tail (no ceiling cause); test_visualize_drafts.py |
| 45 | AG-C259 | diagnose | unknown | 1 | 1 | 0.125 | N | Wave C tail (no ceiling cause); test_vendored_workspace_client_parity_luna.py |

Generators: `/tmp/claude-0/s/347072209355/scratchpad/r3/{jobA.py,cand.py,waveC.py}` (re-run after RS1 or a held-file refresh).

## Not carded (1,006 rows)

| Reason | Rows | Detail / unblocks when |
| --- | ---: | --- |
| AG-A1 (CA01) Runtime install from archive | 227 | `.github/workflows/ci.yml` held (Plan 63 fast-checks, Plan 38 E1); 45 D40 custody ids also need S (Plan 38, D3). ci.yml agreement on #2686 or R17 freeze |
| D8 (AG-A9, L03 rational `output.fps`) | 126 | Opus D8 search; `timeline-config.schema.json` held H3 126/67 |
| D13 (AG-A8, L02 opaque/namespaced keys; incl. 9 AG-A7 ids that belong to it) | 105 | S verdict + RS1; `sync.py` (121/63), timeline `cli.py` (H3) |
| Plan 09 installer hold, A/B families (AG-A5 74, AG-B13 39, AG-B5 29, AG-B4 2) | 144 | R17 freeze; AG-B13 also needs a D5 call and hosted Pinokio (X) |
| Plan 09 installer hold, Wave C/AG-P1 test files (`test_installer_*`, `test_local_install`, `tests/upgrade/*`, `tests/installed/*`, incl. `test_installer_acl.py`) | 39 | R17 freeze |
| AG-A2 env (CA03 Node/esbuild, CA04 Remotion, L19, CA27, CA08-style git objects, failure_mode_executor C73) | 102 | `ci.yml`/`lanes.yml` held; `tests/core/pack/test_transaction.py` held H3 116/67 |
| AG-A3 rest (installer CA10, CA08 historical objects, skills_sync_registry, `test_thread_authority_cutover` 2) | 25 | Plan 09; S decision on CA08; fix branch; thread_authority_cutover after AG-P1d (its fix scope) |
| Product fix in a held file (AG-B19 23 incl. pod_owned_preparation, AG-B20 16, AG-B7 15, AG-B10 13, AG-B11 13 incl. CA28 result_json, AG-B9 4, AG-B22 2, AG-B21 1, CA24 docs 4: `_core`/`rendering`/`runpod` SKILL.md) | 91 | R17 freeze or holder agreement (dependable, 121/63, Plan 38 + #4080, Plan 63) |
| Held stale only (AG-B2 40, AG-B18 10, Wave C 15: `test_host_cleanup_ack_barrier`, `test_https_transport`, `test_h3_runtime_*_cpu`, `test_runpod_slot_path_cpu`, `test_managed_host_preparation` part) | 65 | Holder confirms the old Plan 67/38 branches are dead; then card as N |
| Wave C test file held live (R17 fix branches 24, Plan 38 8+3+1, H3 67/70/116/126 7+3+1+1+1, R18 Plan 32 3, 121/63 2, H3 66/63 2, dependable 125/128 2, R18 fixes 135 I2 1); incl. `test_timeline_checkout.py` 19 | 59 | R17 freeze or the branch lands |
| Darwin native only (CA25) | 13 | Hosted darwin batch (X); C93 is D14 |
| Waiting on another card's fix scope or X | 10 | AG-P1d scope (`test_zero_shim_execution_pack_deletion` 3), AG-P1b scope (`test_canonical_aliases` 3), L18 gate1 3 (X per D5, after AG-A10), L19 `test_authoring_media` 1 (lanes.yml env; AG-A7c scope) |

Sum: 227 + 126 + 105 + 144 + 39 + 102 + 25 + 91 + 65 + 59 + 13 + 10 = 1,006.

## Round 4

Written 13 Dec 2026 by the agent-green card writer (round 4). Follow-ups to seven finished Muse diagnoses: AG-C234, AG-C265, AG-C252, AG-C229, AG-C228, AG-C230 and AG-C238 (added by the coordinator mid-round). Base `f7efe996`. Every claim used below was spot-checked in the worktrees and dated against full history (a blobless clone of astrid-agent, read-only, in the scratchpad at `r4/full`; the worktrees are depth 1). For stale-test cards, "postdates" was checked against `git blame` of the failing lines and the test function, not just the file. Nothing was pushed, posted, filed or committed; no Muse/GLM call.

**Totals.** 13 new fix cards covering 44 ids: 10 stale-test (38 ids; AG-C234f1 also deletes 2 redundant ids), 1 product-bug (2), 1 redundant (1), 1 env (4, test setup only). No retired cards this round. 22 ids stay uncarded (table below). All 66 ids were already covered by their diagnose cards, so ceiling coverage stays **924 of 1,930**.

**Checks (by script).** Every card passes `card_prompt.validate_card`, and every id is in `agent-ceiling.tsv`. Each card has `.ids` and `.scope`. The redundant deletions also have `.cite` (AG-C228f2, and AG-C234f1 for its two). No new card shares a scope file or glob with any existing fix card or with another new card. No new scope file is held, live or stale, in `run-20261212T2250Z/held-files.generated.md`. No id sits in two fix cards.

**Where the cards differ from the diagnoses.**
- AG-C252's four model-selection GR03 ids are carded as stale-test (AG-C252f3), not product-bug. Reason: `generation.py:1119` says single-candidate selection is deliberate. qwen-image-2.1-turbo entered the catalog in `8d96186db` (31 Oct), after the test (29 Oct). AG-C228 reached the same verdict on the generic-host sibling.
- AG-C265's three developer-default ids are not carded (the diagnosis proposed inverting them). Reason: `a68a62e47` dropped the default silently, and docs and code still promise it.
- AG-C230's param_map and route-guard ids are not carded. Reason: both proposed fixes grow an exemption map or census.

| # | Card | Mode | Kind | Ids | Files | Size (days) | First route | Cause / files |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | AG-C229f1 | fix | stale-test | 4 | 1 | 0.125 | N | whisper row added to vibecomfy lock by `4a89391f8` (16 Nov); test_qwen_21_turbo.py (not the pin id) |
| 2 | AG-C228f1 | fix | stale-test | 4 | 1 | 0.125 | N | `-m` leaf command outside selected namespace (`edaa8e7c1`, `2caeb813f`, `77b55f83c`); test_private_network_command.py |
| 3 | AG-C234f1 | fix | stale-test (+2 redundant) | 12 | 1 | 0.5 | N; X reads the 2 deletions and the retargets (D5) | launch-bound admission adopted by `7c4e6e295` (26 Oct 21:15) after the failing lines (26 Oct morning), merged `97cf9fb4c`; missing_home `e09356558`; test_remotion_runtime.py |
| 4 | AG-C252f1 | fix | stale-test | 3 | 2 | 0.125 | N | P1 snapshot behind its source (`c61e892b9` image->video); p1_feasibility/canonical_clip_trim.json, manifest.json |
| 5 | AG-C265f1 | fix | stale-test | 5 | 4 | 0.25 | N | retired pixel/foley/media (`5d841e305`), notice path (`6cb3c6504`); test_skills_selected_composition.py, test_omp_agent.py, test_skills_cli.py, agent_profiles/astrid.md (stale example) |
| 6 | AG-C252f3 | fix | stale-test | 4 | 1 | 0.25 | N | qwen21 first preferred once cataloged (`8d96186db`); tests/sdk/test_generation_verified_preparation_gr03.py |
| 7 | AG-C265f2 | fix | product-bug | 2 | 2 | 0.25 | N; owner may rule --check retired instead (stop and hand back) | generator --check / selected_pack_ids never landed; scripts/gen_capability_index.py, scripts/gen_tool_catalog.py |
| 8 | AG-C238f1 | fix | env | 4 | 1 | 0.5 | N (lanes); X if a cell needs hosted ComfyUI | dry-run cells lack audio_ref, imported h3 source, h3 custom sources; test_dry_run_equals_live_run.py |
| 9 | AG-C238f2 | fix | stale-test | 2 | 2 | 0.25 | N (lanes) | RunPod lock 36->38 (`2c58a6b21`, `4a89391f8`), v1 pack quarantined (`edaa8e7c1`); test_pinned_source_cpu.py, test_e2_publication_contract_roundtrip.py |
| 10 | AG-C252f2 | fix | stale-test | 1 | 1 | 0.125 | N; X reads the changed [2-2.0] expectation | equal numeric write keeps literal, no materialization (`25b1e8ea1`); test_d124_shared_custody.py |
| 11 | AG-C228f2 | fix | redundant | 1 | 1 | 0.125 | N; X reads the deletion (D5) | Runtime no longer produces the conflict; covered by replay settlement-409 and rejection readback tests; test_bug14_settlement_liveness.py |
| 12 | AG-C228f3 | fix | stale-test | 1 | 1 | 0.125 | N | qwen21 first preferred (`8d96186db`); test_generic_host_verified_preparation_gr03.py |
| 13 | AG-C230f1 | fix | stale-test | 1 | 1 | 0.125 | N | readiness codes missing_node_pack / user_env fix (`bf4cde7b4`, `81bf6c83f`); test_readiness_inputs_f04.py |

Generator: `/tmp/claude-0/s/347072209355/scratchpad/r4/gen.py` (refuses to overwrite; `--force` to regenerate).

### Issue drafts (in `/root/ember/issues/`, not filed)

**None of the six new drafts is harm-class yes.** One to re-rate on filing: `g28-settlement-deadline-not-published.md`. If a hung real settle can keep a claimed paid machine busy, it becomes yes. The only harm-class yes overall is still `fork-abi1-legacy-commit-effect-bindings.md`.

| Draft | Ids | harm-class | Card |
| --- | ---: | --- | --- |
| `skills-generators-check-and-selection.md` | 2 | no | AG-C265f2 |
| `developer-skill-default-dropped.md` | 3 | no | none (owner call) |
| `gr03-private-image-preparation-guards.md` | 1 (+1 unknown named) | no | none (`astrid/sdk/generation.py` held) |
| `generation-dry-run-and-no-run-reach-target.md` | 4 | no | none (`cli.py`, `sdk/generation.py` held) |
| `g28-settlement-deadline-not-published.md` | 1 | no (re-rate if a paid machine stays held) | none (`generic_host.py` held) |
| `explicit-inventory-scans-unselected-pack-files.md` | 1 | no | none (owner/X ruling; `loader.py` held) |

### Round 4 ids left uncarded (22)

| Diagnosis | Ids | Reason / unblocks when |
| --- | ---: | --- |
| AG-C265 `test_skills_developer.py` x3 | 3 | Owner call: `a68a62e47` dropped developer from default skills with no stated decision; `637577faa`, `__init__.py:71-73`, skills-install.md still promise it (issue draft) |
| AG-C265 `test_generate_managed_dry_run_without_comfyui_returns_target_not_ready` | 1 | Unknown: no dated source postdates the test's last change (`b9a611eaa`, 9 Nov). The blocked-envelope contract is asserted in `test_installed_wheel_smoke.py` since `97cf5ebb5` (1 Nov), and `b9a611eaa` edited both files. X to name the source, or reclassify it |
| AG-C252 `test_missing_target_schema_fails_closed` | 1 | Product bug, `astrid/sdk/generation.py` held (R17 H3 116/67, fix branch, R18 Plan 32) |
| AG-C252 `test_opaque_target_model_alias_is_rejected` | 1 | Unknown: under qwen-first selection the exact-relative guard may be unreachable through the alias route. Card after AG-C252f3 lands and shows whether it is reachable |
| AG-C252 `test_public_workflow_freezes_execution_before_importer_changes_original[True]` | 1 | Unknown: the re-emit freeze dates from `6730cc58d` (29 Oct), before the test (`7d419175b`, 9 Nov). Candidates `c518417a1`, `0b6aec086` are unproved. X to date it |
| AG-C229 `test_generate_and_h3_share_vibecomfy_pin` | 1 | Unknown: no source says whether foley/qwentts are deliberately Linux-only. Owner decision |
| AG-C229 gold x2, edit, setup-walk | 4 | Product bugs in held `cli.py` / `sdk/generation.py` (issue draft) |
| AG-C228 `test_fail_closed_g28.py[settlement]` | 1 | Product bug, `generic_host.py` held. Owner/X on the late-settle semantics (issue draft) |
| AG-C230 `test_moved_data_composition[True]` | 1 | Contract conflict: owner/X ruling (issue draft) |
| AG-C230 `test_param_map_parity` x3 | 3 | Proposed fix adds entries to `_CATALOG_ALIAS_MAPS`, an exemption from the parity check (growing an allowlist). The alternative changes the product fallback `DEFAULT_PARAM_MAP`. X/owner ruling with a cited decision |
| AG-C230 `test_public_route_guard` x3 | 3 | Guard census: the 11 new facade methods would be enumerated (census growth). X ruling with a cited decision that the delegated `_media_request` route is the central path |
| AG-C238 remotion theme, installed render | 2 | env (AG-A2): worker Node/npm and provisioned Remotion; installed-lane inputs/lane selection |

Sum: 3 + 1 + 1 + 1 + 1 + 1 + 4 + 1 + 1 + 3 + 3 + 2 = 22.

## Round 5

Written 13 Dec 2026 by the agent-green card writer (round 5). This round covers follow-ups to 24 finished Muse diagnoses (AG-C232, C233, C235, C236, C239, C241, C242, C243, C245, C246, C248, C250, C251, C253, C254, C255, C256, C257, C258, C260, C261, C262, C263, C264), re-cards of the MOVED ids of 7 accepted attempts, the AG-S3 speed-ups and the focused-proof override ids. Base `f7efe996`. Every stale-test source was dated against the failing test function with `git blame` in the read-only full clone (`r4/full`; blobs fetched lazily, auto-gc off). Nothing was pushed, posted, filed or committed. There were no Muse/GLM calls.

**Totals.** 38 new cards.
- 35 fix cards covering 78 ids: 24 stale-test (56 ids; 3 of them also delete one retired id each, with a `.cite`), 1 retired (1), 1 redundant (2), 3 env (4), 4 product-bug (6) and 2 flaky (9, the AG-S3 speed-ups).
- 3 diagnose cards (134 MOVED ids).

69 of the 126 diagnosis ids are now in fix cards; 57 stay uncarded (table below). All carded ceiling ids were already covered by their diagnose or parent cards, so ceiling coverage is unchanged. 8 of the 9 AG-S3 ids are not ceiling ids: they pass hosted but run slowly.

**Checks (by script `r5/gen.py`).**
- Every card passes `card_prompt.validate_card` and has `.ids` and `.scope`. The 5 cards that delete tests have a `.cite`, and each `.cite` names its covering or refusal tests by full id.
- No new fix card shares a scope file or glob with any existing fix card or with another new card.
- No new fix-card scope file is held (live or stale).
- No id sits in two fix cards.
- Every id is in `agent-ceiling.tsv`, except the 8 AG-S3 speed-up ids.

**Holding rule this round.** Where a MOVED id's next fix lies in its parent fix card's own file, I did not write a fix card, because that would share scope with the parent. Those fixes are written out in full in the table below, so each can be carded the moment its parent lands. Diagnose cards edit nothing, so the three MOVED diagnose cards may read their parents' files.

**Where the cards differ from the diagnoses.**
- AG-C233 `shape0`, AG-C239 hivemind and AG-C253 id5 are not carded. Respectively, these fixes would move a refusal to another layer, broaden the interpreter assertion, or stub the function-rerun guard. Each needs an owner/X ruling.
- AG-C242's receipt-exception id stays uncarded. The fix adds a name to `EXCEPTIONS`, which is the allowlist the guard checks. The census pin change (24 -> 27) is carded alone (AG-C242f2), with the FIX-25 citation and an X read.
- AG-C251 is not carded. Its only fix file, `tests/helpers/pod_jobs_runtime.py`, is held (stale; R17 H3 Plan 67).
- AG-C256's union-schema ids are not carded. Their fix grows the reviewed-additions fixture, and only code is cited for it, no approval.
- AG-C248 `publish` is not carded. The retiring commits the diagnosis names (`c61c56d2f`, `4948253ff`) predate the test's last change (`97cf9fb4c`, 1 Nov), so the actual retiring change is not identified.
- AG-C235 and AG-C236 are not carded: all 12 ids live in `tests/editing_conformance/*.py`, which is AG-A10's fix scope.

| # | Card | Mode | Kind | Ids | Files | Size (days) | First route | Cause / files |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | AG-C241f1 | fix | stale-test | 5 | 3 | 0.25 | N | shared lock grew (`4a89391f8`), streamed import body (`70a35ca63`), runtime bindings = workflow inputs (`f9276d16c`); 3 H3 test files |
| 2 | AG-C232f1 | fix | stale-test | 4 | 4 | 0.25 | N | expected_pack_id (`1d4c1b16e`), unavailable dependency (`f609fe073`), v3/pack_api (`edaa8e7c1`, `6cb3c6504`); 4 core test files |
| 3 | AG-C260f1 | fix | stale-test | 4 | 3 | 0.25 | N (EFFECT_IDS proof hosted) | v3 fixture, am-* moved (`25b1e8ea1`), personal pack (`d4665c5c3`), payload_too_large (`c7b5bb122`); tests/timeline x3 |
| 4 | AG-C246f3 | fix | stale-test (+1 retired) | 4 | 1 | 0.25 | N; X reads the retired deletion and the occurrence leg (D5) | visualize grammar (`2edfc629d`, `8432d07e8`, `f289318eb`); test_timeline_route_integration.py |
| 5 | AG-C248f3 | fix | redundant | 2 | 1 | 0.125 | N; X reads the deletions (D5) | retained working-copy-default duplicates; test_show_clip_working_copy.py |
| 6 | AG-S3f1 | fix | flaky | 7 | 2 | 0.5 | N; 20 paired hosted trials (repeat input) | module snapshots of discovery for auto-placement + readiness; no timeout change |
| 7 | AG-C243f1 | fix | stale-test | 3 | 3 | 0.25 | N | v3/pack_api fixtures, blender retired (`5d841e305`); executor_admission, verb_extensions, packs_validate |
| 8 | AG-C242f1 | fix | stale-test | 3 | 3 | 0.25 | N | lock web form (`4a89391f8`), RETAINED_OPERATION_POLICY (`a5198a148`), watchdog vocabulary (`0460b621f`); runpod tests |
| 9 | AG-C254f1 | fix | stale-test | 3 | 1 | 0.25 | N; X reads the census (9 -> 11) | Runtime lock 35a1cda7 cases (`c7b5bb122`, test_vendor_lock.py); test_runtime_response_conformance.py |
| 10 | AG-C258f1 | fix | stale-test (+1 retired) | 3 | 2 | 0.25 | N; X reads the deletion (D5) | understanding/editorial moved (`97feee116`, `ee39c2eb5`); h3_av.transform retired (`3079370d5`); stage1 x2 |
| 11 | AG-C261f1 | fix | stale-test (+1 retired) | 3 | 3 | 0.25 | N; X reads the deleted row (D5) | refusal wording (`896544e95`), uninstall gate (`27d66671d`), h3_av.transform row (`3079370d5`) |
| 12 | AG-C263f1 | fix | stale-test | 3 | 3 | 0.25 | N | budget_cap_usd (`748625413`), help rewrite (`4886b0fd8`, `42fd8f8f1`), v3 fixture (`edaa8e7c1`) |
| 13 | AG-C250f1 | fix | stale-test | 3 | 2 | 0.25 | N; X reads receipt[mismatch] 'invalid' -> 'valid' (mismatch still asserted) | max_wait_sec=0 (`6252848ed`), --models-root (`7e3314ad2`, `4f5cf5488`, `47950c4a0`), receipt is a cache (`8ac844bdc`) |
| 14 | AG-C256f1 | fix | stale-test | 3 | 2 | 0.25 | N (1 ci, 2 lanes) | 'acknowledged' state (`e41817f8a`), tracks labelled by id (`8c026af80`) |
| 15 | AG-C262f2 | fix | product-bug | 3 | 1 | 0.25 | X (D6) confirms, then N | execute() resolves Runtime before Agent; scripts/failure_mode_executor.py |
| 16 | AG-C239f1 | fix | stale-test | 2 | 2 | 0.25 | N (lanes) | RunPod fixtures not visible + SeedImage asset (`8c4fea092`, `0c0d0cab7`); host log outputs (`83eaa2402`) |
| 17 | AG-C245f1 | fix | env | 2 | 1 | 0.25 | N (1 ci, 1 lanes); body past :260 may hit L25 (depends on AG-A7a-c) | fixture motion pack + authoring_profile 'astrid'; test_timeline_transfer_actions.py |
| 18 | AG-C246f1 | fix | stale-test | 2 | 1 glob | 0.25 | N; proof hosted (Node 20.19.4) | v2 fixture pack quarantined (`edaa8e7c1`); tests/fixtures/local_effect_smoke/** |
| 19 | AG-C262f1 | fix | stale-test | 2 | 1 + glob | 0.25 | N | editorial moved (`ee39c2eb5`), v3 fixture (`edaa8e7c1`); test_external_app_contract.py, tests/fixtures/external_pack/** |
| 20 | AG-C233f1 | fix | stale-test | 1 | 1 | 0.125 | N | pack_api (`6cb3c6504`); test_pack_coherence_elements.py |
| 21 | AG-C242f2 | fix | stale-test | 1 | 1 | 0.125 | N; X reads the census pin 24 -> 27 | FIX-25 elements (`9c7152de4`); test_b2_integrated_closure.py |
| 22 | AG-C243f2 | fix | retired | 1 | 1 | 0.125 | N; X reads the deletion; adds a refusal test (D5) | h3_av.transform (`3079370d5`, `218a46d53`); test_public_id_resolution.py |
| 23 | AG-C245f2 | fix | stale-test | 1 | 1 | 0.125 | N; proof hosted lanes | timeline-composition 0.0.19 (`e4f3d13ec`); test_shot_layering_export.py |
| 24 | AG-C246f2 | fix | stale-test | 1 | 1 | 0.125 | N | renderer reads timeline.json (`d4665c5c3`); test_scene_source_carry.py |
| 25 | AG-C248f1 | fix | stale-test | 1 | 1 | 0.125 | N | tracks [] default (`ee3b4aef5`); test_cli_parity.py |
| 26 | AG-C248f2 | fix | env | 1 | 1 | 0.125 | N | fixture motion pack, in-file autouse (mirrors conftest.py:97-107); test_parent_clips.py |
| 27 | AG-C250f2 | fix | env | 1 | 1 | 0.125 | N | child isolated with -S (editable finder leaks); test_pod_action_source.py |
| 28 | AG-C253f1 | fix | stale-test | 1 | 1 | 0.125 | N | target= refused, placement= passed (`a54ba1bc8`); test_openai_image_admission.py |
| 29 | AG-C257f1 | fix | stale-test | 1 | 1 | 0.125 | N; X reads the meaning change (accept -> guarded refusal + retry) | function-rerun guard (`5e352b0ae`); test_timeline_public_command.py |
| 30 | AG-C255f1 | fix | stale-test | 1 | 1 | 0.25 | N; X reads the session-layer change (not_ready kept as the cause) | CommitOutcomeUnknown (`f31564fd0`), Runtime port factory (`c7b5bb122`); test_wc6_completion_capture.py |
| 31 | AG-C257f2 | fix | product-bug | 1 | 1 | 0.25 | X (D6) confirms, then N | base-less check never blocks; astrid/sdk/timeline/check.py |
| 32 | AG-C262f3 | fix | product-bug | 1 | 1 | 0.25 | X (D6) confirms, then N | GPU gate skips one_runtime; scripts/check_journey_evidence.py |
| 33 | AG-C263f2 | fix | product-bug | 1 | 1 | 0.25 | X (D6) confirms, then N | missing runtime_protocol escapes doctor bundle; astrid/core/gateway/dispatch.py |
| 34 | AG-S3f2 | fix | flaky | 2 | 3 | 0.5 | N; 20 paired hosted trials | session wheel build + session pip cache, per-test venv; timeline + qwen installed tests, new tests/helpers/installed_wheel_cache.py |
| 35 | AG-C253f2 | fix | stale-test | 1 | 1 | 0.125 | **after AG-C252f1 lands** | doc-patch digests follow the re-synced snapshot (`c61e892b9`); p1_feasibility/doc_patch_requests.json |
| 36 | AG-A10m1 | diagnose | unknown | 71 | 1 glob | 0.5 | **after AG-A10 lands**; re-measure with AG-A7a-c (L25) | MOVED: 39 reader-check refusals, 9 timing, 8 BufferedRandom len(), 4 identity occupied, singles |
| 37 | AG-A7am1 | diagnose | unknown | 51 | 2 | 0.5 | **after AG-A7a lands** | MOVED: setup 'replacement changes provider-managed edges'; guard `8a66b1ac8` (22 Oct) predates the test (25 Oct), so the cause is unknown |
| 38 | AG-B14m1 | diagnose | unknown | 12 | 1 | 0.25 | **after AG-B14f2 lands** | MOVED: 'cannot resolve admitted saved revision parent-1' |

Generator: `/tmp/claude-0/s/347072209355/scratchpad/r5/gen.py`. It refuses to overwrite, unless run with `--force`; `--check` validates only.

`NEXT.txt` gets rows 1-34 only. Rows 35-38 wait for their parent to land on `release/18/plan-91`. `new_worktree.sh` always cuts from the plan branch tip, so a card dispatched early would see the old failure. Append each of these rows once its parent lands.

### Issue drafts (in `/root/ember/issues/`, not filed)

**HARM-CLASS YES: `claim-runpod-defaults-regressed.md` (7 ids, AG-C250).**
- `scripts/claim_runpod_5090_backup.py` again waits up to **12 hours** for capacity by default (`DEFAULT_MAX_WAIT_SECONDS = 43200`), and on success it **leaves the pod running** (`leave_running`). A forgotten unattended claim can therefore start a billed RTX 5090 pod hours later and keep it running. `--max-wait-seconds 0` now waits forever without the explicit `--wait-forever` flag.
- `375ead8bc` (27 Oct) set a deliberate one-hour bound. `9914ae3cf` (11 Nov, "Restore the RunPod pod claim as the full operator script") silently reverted it, along with the shared CUDA list.
- The fix is small and the file is free. It restores a product deadline default, though, so it is **D14 (owner)**. No card was written until the owner rules. Re-rate to no only if the owner confirms that the script never runs unattended.

The other drafts are all harm-class no.

| Draft | Ids | harm-class | Card |
| --- | ---: | --- | --- |
| `claim-runpod-defaults-regressed.md` | 7 | **yes** (money) | none (D14 owner call; file free) |
| `timeline-check-and-render-refusal-details.md` | 3 | no | AG-C257f2 (check.py); remote.py held; PARAM unknown |
| `failure-tools-attribution-and-gpu-one-runtime.md` | 4 | no | AG-C262f2, AG-C262f3 |
| `doctor-missing-runtime-escapes-bundle.md` | 1 | no | AG-C263f2 |
| `generation-placement-double-probe-and-dry-run-judging.md` | 2 | no | none (`astrid/sdk/generation.py` held) |
| `installer-failed-update-reported-as-recovery.md` | 2 | no | none (`update_job.py` held; D8 if fixed in Runtime) |
| `recoverability-guard-tripped-by-generation-and-vibecomfy.md` | 1 | no | none (`astrid/packs/vibecomfy/actions/run/run.py` held) |
| `pack-cli-update-rollback-still-registered.md` | 1 | no | none (no retiring decision found; `cli_manage.py` held) |
| `runpod-policy-mismatch-receipt-class.md` | 1 | no | none (fix grows the `EXCEPTIONS` allowlist; owner/X) |
| `focused-proof-exact-node-override-missing.md` | 2 | no | none (`.github/focused-proof.py` held and in AG-S2 scope) |

`training-run-resume-ungated.md` was left as it was. The only other harm-class yes is still `fork-abi1-legacy-commit-effect-bindings.md`.

### Focused-proof override (2 ids): never landed, not removed

`git log -S exact_node_marker_override` in the full clone shows the following:
- `2d51239e0` (7 Dec 2026, #753, "Fix Agent exact-node focused-proof marker selection (CC-18)") added both the override and its tests. It is on `origin/main` but is **not an ancestor of `f7efe996`**.
- `db62a4db4` (10 Dec 2026, a cherry-pick) brought only the tests into the base line, and they still expect the override.

So this is a fix (a port of 8 lines), not a retirement. No card was written:
- `.github/focused-proof.py` is held (live; the R17 fix branch `release/17/focused-proof-node-ids`, among others).
- The file is in AG-S2's scope together with `tests/test_focused_proof.py`.

Card it after AG-S2 merges and the hold clears. Before that, an X ruling is needed: with the override, opt_in/gpu/integration nodes named by node id run in the unit-shard environment.

### Round 5 ids left uncarded

| Source | Ids | Reason / unblocks when |
| --- | ---: | --- |
| AG-C233 `test_composition_and_string_entrance_shapes_are_refused[shape0]` | 1 | The fix moves the refusal from `validate_timeline` to `clip_fields.coerce` (refused -> accepted at the validator), which changes the assertion's meaning. Owner/X: is canonical-only validation intended at the validator? If yes, this is a product bug in `validators/timeline.py` |
| AG-C235 (all) | 7 | `tests/editing_conformance/*.py` is AG-A10's fix scope. After AG-A10 lands: source-copy fake `receipt` and identity registration order are stale-test (no dated product commit yet). Numeric `[2-2.0]` is stale-test per `25b1e8ea1` (same ruling as AG-C252f2, so not a product bug). First-clip is the `opaque` reader refusal (D13/AG-A8). The L25 ids depend on AG-A7a-c |
| AG-C236 (all) | 5 | AG-A10 scope. Birth x2 and d20 are clip `opaque` (D13/AG-A8; `banodoco_schema.py` is held by R17 H3 126/67). d20 also has an env layer (child `PYTHONPATH`). The historical id is stale-test per `f31564fd0`. Prepared-video is a Runtime pin update (`c7b5bb122`). Card after AG-A10 lands. L25 ids depend on AG-A7a-c |
| AG-C239 hivemind | 1 | The fix broadens `== (3, 12)` to `>= (3, 11)`. Owner call on the supported interpreter set |
| AG-C239 pinned-element render | 1 | env: lanes provide no `ASTRID_APP_CHECKOUT`. The proposed `app_checkout` marker needs an X ruling that a lane runs it; otherwise it goes to AG-1/AG-A2 provisioning |
| AG-C241 public-workspace pin | 1 | env: the B-evidence file is provisioned by no setup. Owner: does the file still exist, or is the pin retired? |
| AG-C242 receipt exception name | 1 | Product bug, but the fix grows the `EXCEPTIONS` allowlist (issue draft) |
| AG-C245 hyperframes combined render, normal-audio order | 2 | unknown: the hosted `reasons[]` were not captured, and the other id passes locally 3/3 (hosted-only; no flaky label without 20 hosted trials) |
| AG-C248 `test_publish_requires_a_message` | 1 | Retired, but the retiring commit is not identified (the named commits predate the test's last change, `97cf9fb4c`). It needs a refusal assertion, since a user can still type `publish` |
| AG-C248 `test_duplicate_is_all_or_nothing` | 1 | `tests/packs/timeline/test_verbs_working_copy.py` is AG-B4a's scope. Stale-test per `657187ea9` and `0095f9b7e` after AG-B4a lands |
| AG-C250 claim defaults | 7 | Harm-class yes issue draft; D14 owner call |
| AG-C251 (all) | 4 | Stale-test, but the only fix file, `tests/helpers/pod_jobs_runtime.py`, is held (stale; R17 H3 Plan 67, task/67/release-join-proof). The eviction source (lifecycle pin `9f88ef7`) is also undated |
| AG-C253 placement double probe, dry-run judging | 2 | Product bug; `generation.py` held (issue draft) |
| AG-C253 `test_p4_note_conflict_reruns_public_function_from_verified_peer_document` | 1 | The proposed fix stubs the product guard `_function_rerun_conflict` to None, which is a stub of the behaviour under test. X ruling, or fix the shared fake in `tests/sdk/test_timeline_sync.py` to accept `limit=100` with a cited source |
| AG-C254 projectless, RLE scene, selected-param `[False]` | 3 | unknown (no source for the intended first failure; hosted span diff truncated; needs Node 20.19.4). The selected-param id is a suspected product bug in legacy v2 handling |
| AG-C255 `test_preserved_original_and_mounted_source_attachment` | 1 | It pins the blob hash of `tests/timeline/test_authoring_media.py`, which AG-A7c is editing. Re-pin only after AG-A7c lands, with X reading it |
| AG-C256 current-union schema x4 | 4 | The fix grows the reviewed-additions fixture `tests/fixtures/current-union-command-schemas/next-command-additions.json`. Only code is cited, no approval. Owner/X |
| AG-C256 selected-schema x4 | 4 | `tests/sdk/test_timeline_selected_schema_runtime.py` is AG-A7e's scope; the selected-PARAM authority is unknown (Node 20.19.4). The pre-enforcement id has a second layer that is a suspected `_commit_patch.py` defect (Plan 121) |
| AG-C257 render refusal details, selected PARAM batch | 2 | `remote.py` held; PARAM unknown (issue draft) |
| AG-C258 Remotion render boundary | 1 | env (lanes `npm ci` under Node 20.19.4); AG-1/AG-A2 |
| AG-C258 `test_retired_public_commands_are_absent` | 1 | Product bug, but no retiring decision is found; `cli_manage.py` held (issue draft) |
| AG-C261 diagnostics callers x2 | 2 | Product bug; `update_job.py` held; D8 (issue draft) |
| AG-C263 `test_generation_package_probe[False]`/`[True]` | 2 | The proposed fix seams the loopback scan and the settings store inside the read-only probe. Whether a loopback scan by `targets` breaks the read-only contract (product bug) or is allowed (stale seam) needs an X ruling |
| AG-C264 recoverability zero mode | 1 | Product bug; the vibecomfy `run.py` is held (issue draft) |
| AG-C264 `test_generate_facade_maps_contract_failures_and_openai_rejection` | 1 | The project-required refusal dates from `b768588e7` (13 Aug), before the test (`c106358e2`, 14 Nov). No postdating source, so unknown. The fix would also change the exception type and match |
| **Successor fixes of MOVED ids (would share the parent's scope)** | | |
| AG-B12 `test_openai_authenticated_managed_jsonl_and_ref_order_reach_real_materialization` | 1 | After AG-B12 lands: `fake_urlopen(request, *, timeout, context=None)`, asserting the context is an SSLContext. Source `b9740f64b` (18 Nov, OS TLS policy, `openai.py:385`); the test last changed `fd67bc829` (30 Oct) |
| AG-C238f2 `test_publication_contract_producer_upload_fenced_settlement_roundtrip` | 1 | After AG-C238f2 lands: `assert 4 == 2` at :163 is the host's job.stdout/job.stderr log outputs (`83eaa2402`, 12 Nov). The line last changed `cc8cc812e` (11 Sep). Assert the two product outputs plus exactly the two declared logs |
| AG-B15f1 i2i[True], qwen_edit[True], t2i[0] | 3 | After AG-B15f1 lands (it is still `ENV_NEEDS_HOSTED`; ids sit in its card): a failed task now carries the declared job logs (`83eaa2402`). Lines :1456/:1689/:1941 (`da6f3a10b`, `07a98f292`, `9ca44bc00`, 10 Sep) should assert the outputs are exactly the two job logs |
| AG-B15f1 t2i[1] | 1 | unknown: a failed task also publishes `output_000.png` (is_primary). Diagnose after AG-B15f1 lands |
| AG-A3a (all moved) | 11 | env, local only: 'Root callback probe requires TypeScript'. `typescript` is a declared devDependency in `remotion/package.json:40`, and hosted CI runs `npm ci --prefix remotion`. Confirm on a hosted run; no card |
| AG-B14f2 remotion-missing x2, `ASTRID_REMOTION_PROJECT_DIR` x2 | 4 | env, local only (hosted lanes provide both); confirm hosted |
| AG-A7a later layers | (51, same ids) | After AG-A7am1: (a) the `opaque` reader refusal is **D13 (AG-A8)** and stays uncarded. (b) 'provider executed a different command' is raised in the Runtime (`runtime_protocol/timeline_commit_auth.py`); the env Runtime checkouts are depth-1, so no Runtime commit can be cited, and it stays uncarded. (c) The catalog_digest narrowing (Runtime `timeline_commit_port.py:1068-1079`) needs a retired-kind card citing the Runtime commit, which cannot be found here. Uncarded |
| **Follow-ups** | | |
| AG-S3 `test_real_selected_manifest_composes_through_generation_cli` | 1 | Its speed-up is the stat-keyed manifest cache in `astrid/core/pack/loader.py`, which is held (R17 H3 116/67, fix branch). No card |
| AG-S3 other ids (h3_av, setup-skill, entries, fresh wheel, baselines, workflow replacement, remotion temp) | 10 | Not profiled in a3 (shards 1, 5, 7, 8): no speed-up is proposed yet |
| `tests/test_focused_proof.py` override x2 | 2 | Held file and AG-S2 scope (see above) |
| **AG-A1 list (ci.yml):** `tests/test_journey_diagnostic_checkpoint.py::test_native_windows_locked_owner_file_is_not_read`, `tests/test_journey_windows_acl_capture.py::test_windows_explicit_users_ace_and_hardlink` | 2 | AG-WC-CA26 option B: name both ids in the windows-native-and-installer step (ci.yml:51-58), and add a guard that every `windows_native` id is named by a step. The job is skipped on pull_request, so the proof is a push/dispatch run. ci.yml is AG-1/AG-A1's file, so there is no new card |

Diagnosis ids: 126 in total; 69 are carded and 57 uncarded (1 + 7 + 5 + 1 + 1 + 1 + 1 + 2 + 1 + 1 + 7 + 4 + 2 + 1 + 3 + 1 + 4 + 4 + 2 + 1 + 1 + 2 + 2 + 1 + 1 = 57).

### Decisions for the owner / X

1. **D14: the RunPod claim defaults** (harm-class yes). Restore the 1-hour default, `--wait-forever`, the positive-wait type and the shared CUDA list from `375ead8bc`? If yes, card it (scripts/claim_runpod_5090_backup.py is free; 0.25 day).
2. **Focused-proof override.** Port `2d51239e0` after AG-S2 and the hold clear? This accepts that opt_in/gpu/integration nodes named by node id run in the unit-shard environment.
3. **Successor cards.** May a successor fix card share its parent's scope once the parent has landed? Otherwise the 5 successor ids above wait for the parent card to be retired from /root/ember/cards.
4. X rulings on uncarded meaning changes: C233 shape0; C239 interpreter gate; C253 guard stub; C256 reviewed-additions growth; C263 read-only probe and loopback scan; C242 `EXCEPTIONS` growth; C248/C258 retiring decisions for `publish` and `update`/`rollback`.
5. AG-S3f1/f2 are kind `flaky`, which needs 20 paired hosted trials through the repeat input. 8 of their 9 ids are not ceiling ids.

## Round 6

Written 13 Dec 2026 by the agent-green card writer (round 6). This round covers:
- the MOVED ids of four accepted attempts (AG-C241f1, AG-C239f1, AG-C238f2, AG-C262f1);
- two flaky diagnoses from the AG-1 runs;
- the AG-S3f2 review follow-ups;
- the show→visualize selector hint;
- the sprite_sheet table row;
- the AG-C263f2 doctor issue;
- one tool note.

The new base is `origin/release/18/plan-91` = `92c6e5335` (f7efe996 + AG-1). New cards carry it as `base`. All dates and blame were compared with `f7efe996` in the read-only full clone (`r4/full`, read with `-c gc.auto=0`). Nothing was pushed, posted, filed or committed. There were no Muse/GLM calls, no test environment was built, and no RunPod pod was claimed.

**Totals.** 10 new cards.
- 6 fix cards covering 6 ids: 3 stale-test, 1 product-bug, 1 env and 1 retired (with a `.cite` and a new refusal test).
- 4 diagnose cards: 2 for MOVED ids (kind unknown) and 2 flaky (kind flaky).

Only the 2 flaky diagnosis cards can run now. The other 8 wait for a parent to land. Ceiling coverage is unchanged at **924 of 1,930**: every carded ceiling id was already in its parent's card, and the 2 flaky ids are not ceiling ids (they pass on base).

**Checks (by script `/tmp/claude-0/s/347072209355/scratchpad/r6/gen.py`; `--check` validates only).** The rules are round 5's, with one change: an after-merge card may share scope and ids with its own parent, and with no other card.
- Every card passes `card_prompt.validate_card` and has `.ids` and `.scope`. AG-P1af1 also has a `.cite` that names its refusal test by full id.
- No fix-card scope file is held, live or stale.
- No new fix card shares a scope file or glob with any card other than its declared parent. The 5 shares are all with the parent: AG-C241f2/AG-C241f1, AG-C239f2/AG-C239f1, AG-C238f3/AG-C238f2, AG-S3f3/AG-S3f2 and AG-P1af1/AG-P1a.
- No id sits in two fix cards except a parent's id that its successor takes over.
- Every id is in `agent-ceiling.tsv`, except the 2 flaky ids, which the script allows by name.
- No scope names `scripts/claim_runpod_5090_backup.py` or `tests/scripts/test_claim_runpod_5090_backup.py`.
- **Owner rule (no claimed pods).** Every card carries the no-claim note. None needs a claimed GPU or a live pod: the r5 RunPod test (AG-C239f2) runs on the retained fake transport and a local Runtime. So no card is BLOCKED (owner) this round.

**Successor cards share their parent's files.** Round 5's decision 3 asked whether a successor may share its parent's scope. This round's brief marks such cards "after <parent> merges", and I followed that. They go to `HELD-UNTIL-PARENT.txt`, never to `NEXT.txt`. Each card's first note says to cut the worktree from the plan tip after the parent has landed. `muse_card.py` takes its base from the worktree's start SHA, so a card dispatched before the parent lands would see the old failure, and would also put the parent's files in its own diff.

| # | Card | Mode | Kind | Ids | Files | Size (days) | First route | Cause / files |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | AG-C241f2 | fix | stale-test | 1 | 1 | 0.125 | **after AG-C241f1 merges**; N | [accepted] counts uploads against all manifest assets (2 == 3); only workflow-input bindings are runtime bindings (`f9276d16c`, 19 Nov; line from `b70a00db8`, 30 Oct). Also asserts permission_mask_0 is not uploaded; test_static_mask_preflight.py |
| 2 | AG-C241f3 | fix | product-bug | 1 | 4 | 0.125 | **after AG-C241f1 merges**; X (D6) confirms, then N | the 4 Seitanism H3 workflow.py files lost their MiniMax-H3 revision pins (`60a1cba09`, 29 Oct) in merge `d4ab21d20` (31 Oct), so `/resolve/main/` trips the URL guard. Restore the 5 URL lines per file (lock revision `e5eb578a…`); workflows/ is not in the wheel |
| 3 | AG-C239f2 | fix | stale-test | 1 | 1 | 0.125 | **after AG-C239f1 merges**; N (lanes) | the preferences stub `lambda: c.prefs` rejects `client=` (`5bbdbd4db`, `781d5cc5a`, 9 Nov 13:07/13:15); test function last changed `7d419175b` (9 Nov 03:15). Change to `lambda **_kwargs` (sibling test_machine.py:2338); test_runpod_host_endpoint_r5.py |
| 4 | AG-C238f3 | fix | stale-test | 1 | 1 | 0.25 | **after AG-C238f2 merges**; N (lanes) | settlement now carries job.stdout/job.stderr log outputs (`83eaa2402`, 12 Nov; function last changed `e704b7842`, 23 Oct): 4 == 2. Exact product + two logs in outputs and uploads; test_e2_publication_contract_roundtrip.py |
| 5 | AG-S3f3 | fix | env (+1 stale-test layer) | 1 | 1 | 0.25 | **after AG-S3f2 merges**; N; X reads the heading change; layer 1 proof is hosted (shard 6) | (1) the `.pth` points at the host site-packages on hosted, because CI installs the Runtime non-editably (`497714c73`, 20 Oct); the probe guard is older (`b9d89c6f0`, 20 Aug), so this is env, not stale. Copy the package outside site-packages instead. (2) '# Timeline editing' -> whole-line '# Timeline' (`b2fe72bbe`, 17 Nov; line `d16c2ab78`, 31 Oct); test_timeline_installed_skills.py |
| 6 | AG-P1af1 | fix | retired | 1 | 1 | 0.125 | **after AG-P1a merges**; N; X reads the deletion and the new refusal test (D5) | `d4665c5c3` (5 Nov) removed every `--ai-upscale-*` argument from sprite_sheet/run.py (confirmed: present at `d4665c5c3^` :504-512, absent after). Drop the table row (:42) and add a parser refusal test; test_pack_run_cli_choices.py |
| 7 | AG-C241m1 | diagnose | unknown | 1 | 2 | 0.25 | **after AG-C241f1 merges** | [unbound_picker] DID NOT RAISE: the case never reached `_live_preflight` before AG-C241f1. Leads: `_uploaded_media_targets`, the compiled mask default, the pinned VibeComfy choice validation, local_server_engine changes 12-15 Nov |
| 8 | AG-C262m1 | diagnose | unknown | 1 | 2 | 0.25 | **after AG-C262f1 merges** (its verdict is ENV_NEEDS_HOSTED: accept it first) | `orchestrator_count > 0` fails 0 > 0. Is there no shipped orchestrator on purpose (h3_av.transform retired by `3079370d5`; training graph children moved to poms_packs)? If so, name the retiring commit; else it is a product drop |
| 9 | AG-C268 | diagnose | flaky | 1 | 4 | 0.5 | **now**; 20 paired hosted trials via the repeat input only to prove a fix | darwin only: the bounded observation (process_group.py:648-660) has a 1 s `_CANDIDATE_RECONCILIATION_SECONDS` budget covering lock wait, census and walk. It ran out after 1.089 s during the renderer's tree observation (transport.py:285). Linux takes the unbounded path, so it cannot reproduce locally. Read-only; custody_broker.py and process_group.py are held |
| 10 | AG-C269 | diagnose | flaky | 1 | 5 | 0.5 | **now**; as above | after the task succeeded (13 s), host shutdown -> fence -> cleanup_prompts cancels an 'accepted' prompt on the attached fake Comfy server, which is already stopped (Connection refused). The failure is the errors[0] of CleanupUncertainError (generic_host.py:7276). Slow runner only (shard 2:15 vs 1:31). Reads AG-C238f1's test file and the held generic_host.py |

Both flaky cards forbid a retry, a rerun, a raised timeout or a looser budget or deadline. They also forbid any ceiling, baseline or known-flaky entry: the comparator must not absorb either id.

### Issue drafts (in `/root/ember/issues/`, not filed)

**No harm-class yes this round.** The open harm-class yes drafts are still `claim-runpod-defaults-regressed.md` (D14) and `fork-abi1-legacy-commit-effect-bindings.md` (filed #4445).

| Draft | Ids | harm-class | Card |
| --- | ---: | --- | --- |
| `timeline-show-emits-refused-visualize-selectors.md` (new) | 0 (the occurrence test's show leg pins the refused hint) | no | none: `astrid/packs/timeline/cli.py` and `astrid/core/cli/domain_timelines.py` are both held (live). Card it when the holds clear and AG-C246f3 has merged (it retargets the show leg at test_timeline_route_integration.py:212, citing `8432d07e8`) |
| `doctor-missing-runtime-escapes-bundle.md` (updated: **ready to file on the fixes board #4423**) | 1 | no | AG-C263f2 blocked: part (c) is in held `astrid/core/gateway/__init__.py` (R17 cli-broken-pipe; R18 Plan 135 I14). The draft now carries the full tested diff (`fd0065ea2` + `3409aac92`, 3 files, +33/-7), the proof counts and the ask |

### Round 6 items left uncarded

| Item | Reason / unblocks when |
| --- | --- |
| numpy 1.26.4 has no cp313 wheel in `requirements/runtime.lock` (0 cp313 hashes) | env/lock, worker image only. The installer pins Python 3.11 (`astrid/installer/core.py:51`), and CI and the release wheels run 3.11/3.12. The hashed lock never meets 3.13 outside the 3.13 worker image. No issue draft. Owner: move the worker image to 3.11, or decide that 3.13 is supported (then the lock needs a numpy bump, which is a product dependency change). Until then, installed-wheel tests on the worker time out building numpy from sdist (AG-S3f3 notes it) |
| AG-S3 a3 table: timeline row | Correction only, no card. On hosted base shard 6 the timeline lifecycle test **FAILED** at 67.19 s (`foreign site-packages`); a3 read the durations line as a pass. AG-S3f2's "timeline speed-up" is therefore proved only as a speed-up, and AG-S3f3 owns the red |
| AG-P1c refusal also asserting `invalid choice: 'publish'` | Optional follow-up from the P1 review; AG-P1c's scope. Not carded (no id) |
| `/home/user/wt/91-AG-C238f2` whole-file `test_shallow_checkout_retains_product_source_integrity` setup ERROR | Not a card id (AG-C238f2 reported it as an untouched path). Left for the next ceiling refresh |

### Tool card note (lane tools; not an astrid-agent card)

**verify_card: a deleted parametrize row of a cited retired id gives `ERROR 'not found'`.** Seen on AG-C261f1 a1 (`code: ERROR`; `deleted_tests`, `cited_deletions` and `covering_tests` all empty). Head pytest exited 4 with "ERROR: not found: tests/test_canonical_entrypoint.py::test_guard_names_exact_public_sdk_action (no match …)".
- **Cause** (plans/91-agent-main-green/tools/verify_card.py):
  - `static_scan` records deletions only as whole functions (`deleted_ranges` from `fn.lineno`/`fn.end`, :472-489), so removing one `@pytest.mark.parametrize` row yields no deleted or cited id.
  - `exists_at` (:1040-1049) strips the `[...]` suffix and checks only that the function exists, so the deleted row counts as present on head and is passed to the head pytest run, which exits 4.
- **Fix** (lane tools, astrid-dev):
  - In `exists_at`, a parametrized id is present only if `--collect-only` on head lists it (or the param id appears in the parsed parametrize list).
  - In `static_scan`, a card id that was collected on base and is absent on head, in a file with a `retired`/`redundant` `.cite` row, becomes a cited deletion (the per-file citation match that the subtest path already does at :1183-1197).
  - Add a test in `test_verify_card.py` with a fixture whose head drops one parametrize row.
- **Unblocks:** re-verifying AG-C261f1 a1. AG-P1af1 deletes a subTest table row, which goes through the `sub-absent` path and should not hit this bug; its card says to hand back if it does.

### Decisions for the owner / X

1. **Successor cards.** Confirm the rule used here: a card marked "after <parent> merges" may share its parent's files and ids. 8 cards depend on it.
2. **numpy / Python 3.13** (uncarded): worker image to 3.11, or 3.13 support plus a numpy bump in the runtime lock?
3. **AG-C241f3** is a product-data fix (a merge lost a deliberate pin). X (D6): confirm that restoring `60a1cba09`'s URLs is the intent, and that no later decision unpinned the Seitanism examples.
4. **AG-S3f3 layer 1.** Copying `runtime_protocol` outside site-packages keeps the probe guard intact. The alternative is installing the Runtime into the child venv the way the installer does (needs its source or network). X: pick one.
5. **Doctor issue:** file it on the fixes board #4423. It needs the I14 owner to take part (c), or the whole patch.
6. **Flaky cards AG-C268/AG-C269** read held files (custody_broker.py, process_group.py, generic_host.py). Any fix they find will be a fixes-board item, not an agent-green card.

## Round 7

Written 13 Dec 2026 by the agent-green card writer (round 7). Release 18 Lead's goal: card the ceiling ids not yet on any card whose hold has cleared, or that sit in files no open plan holds. New cards base on the stacked branch `ag/91-batch2` = `73b1658c0` (written to each card's `base` and `<CARD>.base`). Nothing was pushed, posted, filed or committed. There were no Muse/GLM calls, no test environment was built, and no RunPod pod was claimed.

**Uncovered set, rebuilt.** Every `agent-ceiling.tsv` id that is not in any `/root/ember/cards/*.ids`: **1,005** (round 3 said 1,006; the darwin `test_r14_builtin_transitions` id is now in AG-C240.ids). Coverage before this round: 925 of 1,930.

**Totals.** 11 new cards covering 291 new ceiling ids, plus 10 ids taken over from parents (2 Windows journey ids from AG-WC-CA26, AG-A2c's 8).
- 7 fix cards: 4 env, 2 stale-test, 1 env workflow card blocked on a decision.
- 4 diagnose cards.

Ceiling coverage is now **1,216 of 1,930** (was 925). **714 ids stay uncovered** (table at the end).

Runnable now: AG-C270 (fix), AG-B9d and AG-B19d (diagnose). The other 8 wait for a parent to land, and AG-A2d also waits for a decision. They are not in `NEXT.txt`. I did not write `HELD-UNTIL-PARENT.txt` (outside this round's write scope), so the coordinator should add them (list below).

### Holds re-checked against live state

**Method.** `held_files.sh` re-run at 11:45Z, using read-only `gh api` GETs only, into `scratchpad/r7/held`. Base was live `release/17/main` = `20b5a48e6`, which has 4 new commits since `f7efe996`; Release 17 is not frozen.
- The script counts our own `release/18/plan-91` as a holder ("R18 ? Plan 91"). I dropped that branch and re-ran `held_files.py` into `r7/held2`.
- 1,146 held files (was 1,029). No file left the list; 117 are new, mostly `release/18/plan-135` (fixes lane, 170 files) and the new R18 dependable/pin branches.
- For every stale-only hold on an uncovered file, I compared the file's blob on each holding branch with `release/17/main` (`gh api contents?ref=`).

| File | Was | Now | Why |
| --- | --- | --- | --- |
| `tests/integrations/test_h3_runtime_handle_receipt_cpu.py` | stale (task/67/release-join-proof) | **cleared** | the branch's copy equals `release/17/main` (`8a609b40`): its change has landed. Carded: AG-C270 |
| `tests/integrations/test_h3_runtime_qualified_handle_cpu.py` | stale (same branch) | **cleared** | equal blob (`99e71801`). Carded: AG-C270 |
| `tests/integrations/test_managed_host_preparation.py` | stale (same branch) | **cleared** | equal blob (`1b64dc42`). The product file `managed_preparation.py` is still held live (dependable 132, 90), so AG-B19d is a diagnose card |
| `tests/integrations/test_runpod_slot_path_cpu.py` | stale (67 + 38) | stale (38 only) | the 67 copy equals base; `task/38/triage-7` and `task/38/r17e-proof-driver` differ (`887445f4` vs `92f60af9`) |
| `tests/scripts/test_pod_jobs.py`, `test_pod_session.py` | stale (67) | stale | `task/67/release-join-proof` differs from base (`2dd46c6a`, `ebe62483`). AG-B2 stays uncarded |
| `tests/packs/runpod/test_worker_staging.py`, `test_https_transport.py`, `tests/integrations/test_generic_host_runtime_restart.py`, `tests/core/execution/test_host_cleanup_ack_barrier.py` | stale (38) | stale | the Plan 38 triage/proof branches differ from base. No astrid-dev record calls them dead; releases/17.md (12 Dec) says to preserve Plan 38's joined proof |
| `.github/workflows/lanes.yml` | stale | **live** | `release/17/ci-shard-balance`, `release/18/ci-shard-balance` (#787) and `task/38/r17e-proof-driver` |
| `astrid/core/generation/asset_alignment.py` | stale | **live** | (no uncovered id depends on it) |
| `tests/sdk/test_timeline_editing_acceptance_runtime.py` | free | **live** | `release/17/plan-122-e14-fixture`. #783 (`4cc6421fa`, "accept the pinned Runtime installed in site-packages") already landed on `release/17/main` and `release/18/main` and fixes this file's 27 CA01 ids. They are not carded |
| `tests/core/rendering/test_remotion_registry_context_key.py` | free | **live** | `release/18/plan-135` (R18 fixes) |
| `tests/v10/test_docs_cli_alignment.py` | free | **live** | `release/18/plan-135` |

**D8 and D13.** Still not cardable. `git -C astrid-dev log origin/main -5 -- plans/91-agent-main-green` shows only `93feaaf2` (verifier tools) and `fd4fe617` (Plan 129). `inputs.md` still records only the 24 Nov decisions. There is no AG-A9 finding (does a production writer emit a rational fps?) and no RS1 verdict on AG-A8 (RS1 rounds used: 0 of 1).

### Cards

**Checks** (by `scratchpad/r7/gen.py`; `--check` validates only). They are round 6's rules, with five changes:
1. **Several parents.** A card may name several parents; parents are transitive. It may share scope and ids with its parents only.
2. **Landed cards.** Cards already on `release/18/plan-91` or the batch branches (AG-1 and batches 1 and 2) do not count for scope clashes.
3. **Holds.** Holds come from the fresh run.
4. **Allowed scope files.** A fix-card scope file may be held only if it is ci.yml/lanes.yml under the #2686 agreement (AG-A1, AG-A2, AG-A2d) or a stale hold cleared above.
5. **Ids.** Every id must be in the ceiling and uncovered before this round, unless it comes from a named parent.

All 11 cards pass `card_prompt.validate_card` (re-checked from disk) and have `.ids`, `.scope` and `.base`. AG-P1df1 also has a `.cite`. Every card carries the no-pod note. No scope names the RunPod claim files.

| # | Card | Mode | Kind | Ids (new) | Route / when | Cause / files |
| ---: | --- | --- | --- | ---: | --- | --- |
| 1 | AG-C270 | fix | stale-test | 3 (3) | **now**; N (lanes) | `_h3_built_classes()` gained `registry_cache` in `94d663f59` (29 Nov 22:37). The callers' lines date from `c518417a1`/`bff956d27` (16 Nov). Pass a per-test cache as the sibling does (`test_runpod_slot_path_cpu.py:564-572`). Scope: the two h3 handle CPU tests |
| 2 | AG-B9d | diagnose | unknown | 3 (3) | **now** | v3 manifests of runpod/training/vibecomfy declare `extensions.astrid.*`, which the product may still read: stale rule, or product move? Rendering row held. `test_portfolio_parity.py` is AG-P1b scope (read only) |
| 3 | AG-B19d | diagnose | unknown | 21 (21) | **now** (lanes) | managed alignment fails at `nodes_restore`. Test-file hold cleared; `managed_preparation.py` held live (dependable 132/90). Verdict: product, stale fixture or Lanes input |
| 4 | AG-A1 | fix | env (workflow) | 157 (155) | **after AG-1b and AG-WC-CA26**, and after #787 is merged forward; N; hosted proof | CA01: unit shards and fast checks install the Runtime editable from the checkout, as darwin native does (`ci.yml:526-527`), plus a check step. agent-setup.sh does the same. The 2 Windows journey ids get the `windows_native` marker, are named in the Windows step, and get a guard test `tests/test_windows_native_lane_steps.py`. Excludes the 45 D40 custody ids and the 27 E14 ids |
| 5 | AG-A2 | fix | env (workflow) | 97 (97) | **after AG-1b and AG-A1**; N; hosted proof | CA03 `ASTRID_BUILD_TEST_NODE/_NODE_VERSION/_ESBUILD`, CA04 `ASTRID_REMOTION_PROJECT_DIR`/`ASTRID_NODE_EXECUTABLE` in the unit-shard env, release-0 Runtime object `6d53a19` (C73). lanes.yml: `a0dca169` added to the historical fetch list (for AG-C272) |
| 6 | AG-A2d | fix | env (workflow) | 8 (0) | **BLOCKED (decision)**, then after AG-A2 and AG-A2c | AG-A2c's parked ids: the exact BASES commits for Agent, Runtime and lifecycle, the declared build backends (hatchling), and `ASTRID_RUNPOD_CHECKOUT`. The RunPod source is pinned nowhere, and `c5c5942b2` (7 Nov) retired the patched runpod-python source for pods |
| 7 | AG-C271 | fix | env | 3 (3) | **after AG-A2** | CA27: d09 fixture hard-codes workstation Remotion/Node/schema paths (`:33-40`). Read the env AG-A2 provides, with no default |
| 8 | AG-C272 | fix | env | 1 (1) | **after AG-A7c and AG-A2** (lanes) | L19: `test_authoring_media.py:1008` overrides the job's Runtime checkout with a workstation path. Delete it; `a0dca169` comes from AG-A2's fetch |
| 9 | AG-P1df1 | fix | stale-test (+1 retired) | 2 (2) | **after AG-P1d**; N; X reads the deletion (D5) | CA06/D10: the live-import guard drops the moved iteration/video_editing modules and probes in-tree rendering actions. The logo dry-run test (moved pack's own behaviour) is retired with an absence pin (`.cite`) |
| 10 | AG-C273 | diagnose | unknown | 3 (3) | **after AG-P1d** | zero-shim execution: explicit packs-path discovery, installed-Runtime-origin refusal (does AG-A1 fix it?), in-process authority still present |
| 11 | AG-C274 | diagnose | unknown | 3 (3) | **after AG-P1b** | canonical aliases: orchestrator API set, timeline parser verbs and the `import-scene` alias |

**For HELD-UNTIL-PARENT.txt (coordinator):**
- AG-A1 after AG-1b and AG-WC-CA26 (and #787 merged forward);
- AG-A2 after AG-A1;
- AG-A2d after AG-A2 and AG-A2c, plus the RunPod-source decision;
- AG-C271 after AG-A2;
- AG-C272 after AG-A7c and AG-A2;
- AG-P1df1 and AG-C273 after AG-P1d;
- AG-C274 after AG-P1b.

**Shared files, all with a declared parent:**
- ci.yml: AG-A1/AG-1b, AG-A2/AG-A1 and AG-1b, AG-A2d/AG-A1 and AG-1b;
- lanes.yml: AG-A2/AG-1b;
- the 2 Windows journey test files: AG-A1/AG-WC-CA26;
- `test_thread_authority_cutover.py`: AG-P1df1/AG-P1d;
- `test_authoring_media.py`: AG-C272/AG-A7c.

AG-1b (the comparator hardening, which edits the ci.yml/lanes.yml dispatch blocks) has not landed, so AG-A1 and AG-A2 wait for it.

### Still uncardable (714)

| Reason | Ids | Unblocks when |
| --- | ---: | --- |
| Plan 09 installer hold: AG-A5 74, AG-B13 39, AG-B5 29, AG-B4 2, AG-A3 CA10 10, Wave C installer files 39 (`test_installer_*`, `test_local_install`, `tests/upgrade/*`, `tests/installed/*`) | 193 | Release 17 freeze (not yet; `release/17/main` = `20b5a48e6`). AG-B13 also needs lanes.yml (Pinokio), D5 and hosted Pinokio (X) |
| D8 (AG-A9) | 126 | an AG-A9 finding and RS1 verdict recorded in Plan 91 |
| D13 (AG-A8 96, plus 9 AG-A7 ids that belong to it) | 105 | RS1 verdict on AG-A8; `reader_projection.py` (R18 Plan 135), `sync.py`, timeline `cli.py` held |
| Test file held live (Wave C 59, plus AG-A2's remotion registry/element 3 and AG-A3's skills_sync_registry 3) | 65 | R17 freeze or the holding branch lands; R18 Plan 135/32/dependable by function list. Largest: `tests/sdk/test_timeline_checkout.py` 19 (fix branches, R18 Plan 135) |
| AG-A1 D40 custody (still red after the editable install: `_write_owner_grants` gone at Runtime pin 35a1cda7) | 45 | Plan 38 / D3 |
| Held stale only, not cleared: AG-B2 (`test_pod_jobs`, `test_pod_session`; task/67/release-join-proof differs from base) | 40 | H3 confirms the branch dead, or its content lands |
| Fixed upstream: `test_timeline_editing_acceptance_runtime.py` (#783, `4cc6421fa`) | 27 | no card; confirm green after `release/18/main` is merged into the plan branch |
| Product fix in a held file: AG-B20 16 (lanes.yml opt-in, `test_renderer_parity.py`), AG-B7 15 (`sync.py`), AG-B10 13 (`_commit_patch.py`; `inverse.py` is free), AG-B11 12 (`generic_host.py`; `_child_bridge.py` is free), AG-B19 2 (dry_live_seam, slot_path), AG-B22 2, AG-B9 1 (rendering `pack.yaml`), AG-B21 1, CA24 docs 4 (`_core`/`rendering`/`runpod` SKILL.md), CA28 1 | 67 | R17 freeze or holder agreement |
| Held stale only, not cleared (Plan 38 triage-7 / r17e-proof-driver): `test_runpod_slot_path_cpu` 7, `test_https_transport` 3, `test_host_cleanup_ack_barrier` 2 | 12 | core confirms the Plan 38 triage branches dead |
| Darwin native only (CA25) | 12 | hosted darwin batch (X) |
| AG-B18 `test_worker_staging.py` (lanes.yml VibeComfy step, now live and outside the #2686 agreement; Plan 38 stale branches) | 10 | #2686 extended to that lanes.yml step, and core confirms the Plan 38 branches dead |
| CA08 historical git objects (`test_prepared_video_birth.py`) | 7 | S: retire under D5 or fetch |
| L18 gate1 (`test_gate1_fresh_word_transcript_frontends.py`) | 3 | AG-A10 lands, then X per D5 |
| L18 `test_generic_host_runtime_restart.py` (pins old Runtime `df3d4dd`) | 2 | X: retarget to the lock pin or fetch; file stale-held by Plan 38 |

Sum: 193 + 126 + 105 + 65 + 45 + 40 + 27 + 67 + 12 + 12 + 10 + 7 + 3 + 2 = 714.

### Decisions for the owner / X / Lead

1. **AG-A2d (8 ids):** which repository and revision `ASTRID_RUNPOD_CHECKOUT` must use. `pins.json` has no runpod source, and `c5c5942b2` (7 Nov, "one runpod install route: lock pin, no source dir") retired the patched runpod-python fork for pods. But `engine_release.PRODUCTS` still has `runpod` and the test builds `1.12.0+astrid.2`. If the engine release no longer builds a runpod source wheel, those ids are a D5 or product question, not env.
2. **CA01 route.** R17 Plan 122 fixed E14 test-side (#783: accept the archive install). AG-A1 follows tasks.md and fixes the install (editable, as darwin native does). Confirm AG-A1 is still wanted. It also needs #787 (ci.yml shard balance) merged into `release/18/plan-91` first.
3. **AG-1b** has not landed and blocks AG-A1/AG-A2 (same files). Merge it first, or allow AG-A1 to proceed in parallel on disjoint hunks.
4. **#2686 scope:** extend the ci.yml split agreement to the lanes.yml steps of AG-B18 (VibeComfy, 10 ids) and AG-B20 (opt-in, 16 ids)?
5. **Stale branches:** confirm `task/67/release-join-proof` (40 AG-B2 ids) and the Plan 38 triage/proof branches (`task/38/triage-7`, `task/38/r17e-proof-driver` and 30 diag/triage siblings; 14 ids plus AG-B18) are dead. Then those ids can be carded as N.
6. **AG-B10/AG-B11:** a diagnose card could test whether a fix fits in the free file (`inverse.py`, `_child_bridge.py`). It is not written because tasks.md routes both through the holders (Plan 121, #4080).
7. **Tool note (held_files.py):** it now counts our own `release/18/plan-91` and every new `release/18/*` branch as holders ("R18 ? Plan 91/None"). Exclude plan-91 (and `ag/91-*`) in `holder_of`, and name the R18 lane for the new branches.
