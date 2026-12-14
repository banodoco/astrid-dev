# QP-3 verdict lines by head — 13 Dec 2026

Records only. State lines for Q1 and Q7 as of 13 Dec 08:00 UTC, one per head read by ID. "Fixed-reference mode" means `env/baseline-diff.py --strict --allow-base-mismatch` against the served Release 16 reference (or its R16-pin stand-in), approved for this purpose by Lead RULING [#2696 7666854164 and the 07:10Z ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7667762395); the STALE BASE line is expected and was recorded. No candidate verdict, no freeze.

## Q1 — whole-run comparison

| Head | Workflow, run | Comparator | State |
|---|---|---|---|
| astrid-agent `4cc6421f` | CI unit shards 49068185811 | served run 47052288252 (Agent `d6e0ef63`) | **pass by ID for unit shards**: 0 regression, 992 inherited, 95 fixed. The 43 missing ids are identical to `2026-12-11-agent-122/served-only-absences.txt` by identity (diffed, not counted). The 2 no-baseline ids are `tests/test_focused_proof.py::test_exact_node_marker_override_is_per_selector` and `::test_slash_parameter_marker_override`; both are in the recorded inherited list (`full-unit-inherited.txt`) and have no served result. |
| astrid-agent `4cc6421f` | CI Darwin job | served Darwin job 144066952335 | **red by ID**: `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` (62 ids each side, 13 inherited). It also failed on `094c27c1` and passed on `f7efe996`: 2 of 3 observations. |
| astrid-agent `4cc6421f` | Lanes 49068185794 | same-head R16 control 47111121695 | **limit, then red by ID**: run 47111121695 tested the Release 17 cut `6d621e40`, not the served `d6e0ef63`, and no served Agent Lanes run is recorded, so Lanes Tier 1 is measured against the cut. Red by ID: `tests/timeline/test_local_media_streaming_runtime.py::test_configured_limit_rejects_before_body_and_digest_error_reaches_agent` (3 of 3; the Agent test is stale per dependable ANSWER 7662652054). |
| astrid-agent `094c27c1` | CI 49049919041, Lanes 49049919070 attempt 1 | as above | **red by ID, unclassified**: CI unit 3 regressions (`test_fail_closed_g28.py::test_cancel_completion_error_propagates_and_retains_pending_evidence[False]` and `[True]`, `test_pidfd_callers.py::test_sandbox_custody_stops_a_real_tree_without_pidfds`), Darwin 1, Lanes 4. These four suspect ids are classified from the same-commit attempt 2 only (under RULING 7666854164), which is still running; they pass on `f7efe996`, `32a13034` and `4cc6421f`. |
| astrid-runtime `759fa41e` | CI 49062105491 | cut run 47132440520 (R16 pin `d4274c6b`; no served Runtime run is recorded) | **pass by ID with a limit**: 0 regression, 0 no-baseline in unit ubuntu, unit macOS, portability ubuntu and macOS, and sandbox (inherited 477, 476, 7, 8, 488). The 2 "missing" ids are `…admission_budget_without_changing_report[False-None-120.0]` and `[True-None-120.0]`, renamed to `…-600.0]` by #164 and passing. Limit: the comparator is a push run at the R16 Runtime pin, not an observed served run. |
| astrid-app `97f68364` | tests 49050014462 | R16 same-head control 46818244962 and the cut run | **red by ID, inherited**: Vitest 21,665 of 21,666; the one failure is `src/integrations/runtime/workflowPins.test.ts` "no workflow hard-codes a 40-character SHA" (`public-vision.yml:105`), which fails in the R16 control. |
| astrid-app `97f68364` | e2e 49050014470 | cut run 47132893920 | **red by ID**: 98 of 99 failing ids identical to the cut run; 1 new: `[chromium-desktop] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: individual-release` (3 of 3 observations, timeout waiting for `.astrid-roadmap-release`). |
| astrid-app `97f68364` | lanes 49050014471 | earlier push run on `bf30631f` | **red by ID**: `checkout-lanes` GREEN after #447; `quick-journey` red. Cause established by dependable (ANSWERS 7663968426 and 7664744459, STATUS 7665758470): the intrinsic-size probe in `VisualClip.tsx` sets no `crossOrigin`, so Chrome blocks the cross-origin quick-mode media request (`net::ERR_BLOCKED_BY_ORB`); App #450 fixes it and is not merged. With #450 the journey passes the preview assertions (`three-products.spec.ts` 4022–4026) and then hangs at line 4036, where the rendered clip's opacity stays 1 while the revision payload says 0.5; whether that is a product or a test fault is open. |

## Q7 — task recovery

**Red by ID, inherited.** At agent `f7efe996` and again at `4cc6421f` the eight Q7 witness failures are all inherited (also failing in the served run): `test_bug14_settlement_liveness.py::test_conflict_fails_exact_owner_without_conflicting_evidence`, `test_fail_closed_g28.py::test_stalled_stage_deadline_publishes_before_stage_returns[settlement]`, `test_generic_host_child_bridge_d18.py::test_prepared_submission_rechecks_between_upload_and_admission[cancelled]`, `[lease]`, `[source]`, `::test_prepared_submission_uses_current_attempt_receipts_and_private_provenance`, `::test_iteration_video_host_wiring_retains_exact_media_and_normal_submission` and `::test_iteration_video_logical_key_preserved_at_wire_boundary`. Runtime Q7 witnesses: 313 passed at `6887d5ff`. Fixing the eight is Plan 91 work (Release 18) per RULING 7661787075.

## Classifications from same-commit attempt 2 of `094c27c1` (13 Dec, 09:15 UTC)

Under Lead RULING 7666854164 the suspect ids are classified from the re-run of the same commit only. Agent CI 49049919041 and Lanes 49049919070, attempt 2; fixed-reference mode as above.

| Id | Attempt 1 | Attempt 2 | Other pushes read | Classification |
|---|---|---|---|---|
| `tests/core/execution/test_fail_closed_g28.py::test_cancel_completion_error_propagates_and_retains_pending_evidence[False]` and `[True]` | failed | passed | passed on `f7efe996`, `32a13034`, `4cc6421f`; failed on #781's own PR run | **intermittent** |
| `tests/core/execution/test_pidfd_callers.py::test_sandbox_custody_stops_a_real_tree_without_pidfds` | failed | passed | passed on the other three heads | **intermittent** |
| Darwin `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` | failed | passed | failed on `4cc6421f`; passed on `f7efe996` | **intermittent**; the Darwin render tests do not fail in a stable set: attempt 2 had one different regression, `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke` |
| `tests/integrations/test_command_timing_cli.py::test_fresh_cli_reports_elapsed_time_through_admission` | failed (`0.9 * 5.61 <= 4.71`) | passed | passed on `f7efe996`, `32a13034`, `4cc6421f` | **intermittent** (timing ratio under load) |
| `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof` | failed (pytest-timeout 120 s) | passed | passed on the other heads | **intermittent** (timing under load) |
| `tests/editing_conformance/test_historical_shared_redo_authority.py::test_shared_redo_rechecks_source_archive_at_acceptance` | failed | failed | passed on `32a13034` and `4cc6421f` | **red by ID**: fails on this commit both times; dependable's demonstrated cause is random revision-id order (about 1 run in 4), test fix not landed |
| `tests/timeline/test_local_media_streaming_runtime.py::test_configured_limit_rejects_before_body_and_digest_error_reaches_agent` | failed | failed | failed on all four heads read | **red by ID**: the Agent test is stale (dependable ANSWER 7662652054) |

Agent CI attempt 2, unit shards: 0 regression, 2 no-baseline (the same focused-proof ids), 1,071 inherited, 18 fixed, and the 43 missing ids identical to `served-only-absences.txt` by identity. This is the same result as `f7efe996`. Darwin attempt 2: 62 ids each side, 13 inherited, 1 regression (the text-card id above).

Reading across heads: Agent unit shards have no stable regression on any of the four heads read; the standing red rows are the Darwin render family (intermittent, cause not established), the shared-redo test and the stale test.

## Q2, Q3, Q6, Q9, Q10, Q11, Q12 — lines for the rows that read "not run yet" (13 Dec, Agent `20b5a48e`, App `97f68364`, Runtime `759fa41e`)

Each row is ready (with its $0 command and result), failing by id, or missing (with the gap card named). None needs a new gap card; the cards that exist are QJ-1 and QG-1 to QG-3.

| Row | Line |
|---|---|
| Q2 fresh install and engine readiness | **ready on CPU, installed receipt NOT RUN.** Hosted Agent CI `49103166892` (attempt 1) passed the Plan 94 witness tests (94-B, 94-F and the four R112 ids, 0 regression by id); `94-H` tests: 76 passed locally; `122 I9`: 2 passed locally. `122 I3` is not exercised (needs a non-root user). The installed fresh-install and first-result receipt needs the Linux venue (QP-2 decision 5) and the frozen candidate; command and workflow list: `qp4-run-sheet-2026-12-13.md` (PR 4586). Gap: none. |
| Q3 update, rollback, uninstall | **ready on CPU, installed legs NOT RUN.** The journey and update-rollback unit tests (`tests/test_journey_version_jumps.py`, `test_journey_hosted_update.py`, `test_ci_journey.py`, `test_journey_update_rollback.py`): 204 passed and 2 failed by id in hosted CI `49103166892`, both inherited (also failing on the served run): `tests/test_ci_journey.py::test_macos_cleanup_receipt_fails_if_r1_service_remains` and `::test_windows_release0_failure_retains_raw_bootstrap_and_exit_through_cleanup`. My own local run of the same files had 20 failures that the hosted run does not have (18 pass hosted), so those are worker-environment failures only. Direct install update, forced rollback, re-update and removal: NOT RUN; they need `journey.yml` on the cut (a Lead GO) and the native legs on a Mac and a Windows PC. Gap: none. |
| Q6 preview, seek, render, export | **red by id, inherited, plus NOT RUN.** App hosted E2E (`49050014470`, `97f68364`): `playwright-timeline` 31 ids and `playwright-timeline-chrome-export` 3 ids fail and are identical to the cut baseline `47132893920` (inherited, not passes). The three chrome-export ids: 
- `[timeline-chrome-export] › tests/e2e/timeline/audio-reactive-colour-export.spec.ts:304:3 › audio-reactive-colour browser export proof › renders the pinned Astrid marker fixture with exact decoded frame boundaries @chrome-h264`
- `[timeline-chrome-export] › tests/e2e/timeline/audio-reactive-colour-export.spec.ts:412:3 › audio-reactive-colour browser export proof › keeps marker frames clip-relative when the colour clip starts after a global gap @chrome-h264`
- `[timeline-chrome-export] › tests/e2e/timeline/preview-scrub-evidence.spec.ts:231:3 › preview scrubbing pixel evidence › correlates cold/repeat, drag, pause, and replacement seeks with real pixels @chrome-h264`

A real-project render and export receipt is NOT RUN: it needs a Chrome path and a render fixture (the heavy-timeline driver) or the native legs. Product edge, recorded and not hidden: `media add` can succeed without a resolution when the Runtime and the local probe both give none; such a clip previews and later refuses to render. Gap: none carded; the quick-journey render step is QJ-1. |
| Q9 paid safety, no-spend | **ready as code-path proof, no paid run.** `tests/packs/runpod` in hosted CI `49103166892`: 1,618 passed, 4 failed, all four inherited by id: `test_models_lock_paths.py::test_every_lock_path_is_repo_relative_and_safe`, `test_ratchet_invariants.py::test_every_runpod_exception_name_is_receipt_safe_or_explicitly_excluded`, `test_ratchet_invariants.py::test_runpod_host_target_operations_match_manifest_metadata` and `test_review_rest_v2.py::test_terminate_action_is_not_write_permission`. Limit: I have not mapped these tests one-to-one onto the ER-P1 list (disk reserve, lock inversion, ambiguous allocation, duplicate retry, non-ACK, stale credentials, host death or skew, output settlement); the row stays an unqualified-live row for anything beyond them. No paid or GPU run. Gap: the one-to-one map is not carded because the Lead's $0 rule leaves no paid leg to prove. |
| Q10 integrated journey | **NOT RUN, gated.** Needs the joined Tier 1 legs and the hosted journeys on the frozen cut (App `direct-journey.yml`, Agent `journey.yml`) plus the native legs; the quick-journey case (QJ-1) is the known blocker. Gap: none; scheduled in the run sheet. |
| Q11 exact served version and manifest | **readbacks done, final read NOT RUN.** The served manifest, the App identity finding and the R17 App rebind were read on 12 Dec ([qp2-baseline-2026-12-12](qp2-baseline-2026-12-12.md)). The final exact read happens after publication and the owner decision; QP-2 is awaiting the owner's signature. Gap: none. |
| Q12 friction and speed | **NOT RUN, limit stated.** Tier 2. No prior-release speed comparison was taken; the only measurements are CI shard times (about 75 to 115 minutes per Agent shard before #787, faster after). The comparison needs QP-4 on the frozen candidate. Gap: none. |

## Same-commit rerun classification, Agent `20b5a48e` (13 Dec)

CI run `49103166892`, attempt 2 against attempt 1, read by id from the shard logs (board comments 7674208303 and 7674208542).

| id | attempt 1 | attempt 2 | class |
|---|---|---|---|
| `test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[oversize]` | failed | passed | intermittent |
| `test_edit_inputs.py::test_three_edit_image_references_are_admitted` | failed | failed | reproducible under the #787 shards |
| `test_installer_r0_entry.py::test_public_cli_log_becoming_unwritable_cannot_block_manager_recovery` | failed | failed | reproducible under the #787 shards |
| `test_installer_r0_entry.py::test_sigkill_in_manager_stop_real_cli_rerun_recovers` | failed | failed | reproducible under the #787 shards |

The Lead takes the fix (card QG-4). Q1 stays red by id until a new main passes. The full baseline-diff of attempt 2 against the served run is not recorded here.

## Q1 lines for the heads landed on 13 Dec (read by id)

Compared by id against the served Agent run `47052288252` and R16 control Lanes `47111121695` (Lanes baseline measured against the cut, as before), and for the App against the cut E2E baseline `47132893920`.

| Head | Run | Line |
|---|---|---|
| Agent `ab439dbd` (Plan 122, #794) | CI `49117125128`, Lanes `49117125132` | **red by id.** Unit shards: 3 failing ids not in the served run: `test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[redirect]` (same family as the intermittent `[oversize]`), `test_focused_proof.py::test_exact_node_marker_override_is_per_selector` and `::test_slash_parameter_marker_override`. Darwin: the 13 served ids only, 0 new. Lanes: 1 new id vs baseline, `test_dry_run_equals_live_run[audio/tts-attached]`, plus the known QG-2 id. The unit shards ran before the #799 fix. |
| Agent `d096460a` (#799, the #787 shard-isolation fix) | CI `49142533147`, Lanes `49142533220` | **red by id, shard-split ids fixed.** The three shard-split ids pass: `test_three_edit_image_references_are_admitted`, `test_public_cli_log_becoming_unwritable_cannot_block_manager_recovery`, `test_sigkill_in_manager_stop_real_cli_rerun_recovers`. Unit shards still show 4 ids not in the served run: `test_focused_proof.py::test_exact_node_marker_override_is_per_selector` and `::test_slash_parameter_marker_override` ("assert 1 == 0", also red on `ab439dbd`), and `test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[oversize]` and `[redirect]` (custody family, intermittent by earlier evidence). Darwin: 13 served ids plus 2 render flakes (#4532). Lanes integration 1, 2, 3, 4 and opt-in: 0 new vs baseline except the known QG-2 id and the capability-parity gate id (intermittent: it passed in the same-commit attempt 2 of `094c27c1`); integration 3 finished with 0 new ids. Owner request: #2696 comment 7678793368. |
| App `703c851a` (Plan 31, #453) | E2E `49129216474` | **red by id.** `extension-*`, `playwright-timeline` and `playwright-timeline-chrome-export`: 0 new vs the cut baseline. `playwright-default`: 5 new vs the cut baseline, of which 1 is the QG-3 id and 3 are new against the `97f68364` run (card QG-5): `public-astrid-vision-mobile-feedback.spec.ts:68:1` on three projects and `public-astrid-vision-mobile-catalogs.spec.ts:173:3` on mobile. Cause not read yet. |

QG-3 check by id (Lead deep-review ruling): the same App commit `bf30631f` has `[chromium-desktop] … capture real Vision roadmap: individual-release` passing in run `47846647282` (48 failures, not in the list) and failing in run `49029984063` (49 failures). The code is the same, so the cause is the live feed, as the dependable lane found. It is a known red tied to the feed, not a regression of the landing.

Owners for the remaining Agent `d096460a` reds (Lead DECISION 7678808034): the two `test_focused_proof.py` ids go to dependable as card QG-6, and are known reds for landing comparisons until it lands (citing `49117125128` and `49142533147`). The `test_engine_custody.py` `[oversize]` and `[redirect]` ids go to core under #4532, as known intermittents for every landing comparison (ruled in 7678252075); core takes a stabilising card after 38-LAND.

## Q1 line, Agent `dfe692b6` on `release/17/main` (13 Dec, 23:00Z)

Push runs: CI `49164626804`, Lanes `49164626799` (landings QG-1 #803, QG-2, QJ-1b #800, HF-4445-17 on top of `d096460a`). Read by id, against the served run `47052288252` and against my `d096460a` read.

**red by id, narrower than `d096460a`.** Unit shards: 5 ids not in the served run: the `test_focused_proof.py` pair (QG-6, owned by dependable), `test_engine_custody.py` `[oversize]` and `[redirect]` (owned by core under #4532, known intermittents), and one new id, `tests/core/rendering/test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[10]`, which dependable also saw on the HF-4445-17 branch run and called intermittent (it flips across heads); it needs a single re-read before it counts as intermittent here. 19 ids red at `d096460a` are green now, among them the `test_fork_abi1_binding_set.py` ids that HF-4445-17 fixes. Lanes: the QG-1 id (`test_shared_redo_rechecks_source_archive_at_acceptance`), the QG-2 id (`test_configured_limit_rejects_before_body_and_digest_error_reaches_agent`) and the capability-parity gate id all pass; integration 1, 2, 4 and opt-in show 0 new ids against the baseline; integration 3 was still running. Darwin: the 13 served ids plus 4 not served: the two known render flakes (#4532) and `test_r13_transitions_and_legacy_phases_change_real_remotion_pixels` and `test_all_supported_provider_routes_are_ready_and_grantable_with_declared_inputs`, which have no earlier read and are not yet classified.

## Rerun classification, Agent `dfe692b6` (14 Dec, Lead GO 22:56Z, one whole-run rerun of CI `49164626804`)

| id | attempt 1 | attempt 2 | class |
|---|---|---|---|
| `test_remotion_r13_render.py::test_r13_transitions_and_legacy_phases_change_real_remotion_pixels` (Darwin) | failed | passed | intermittent |
| `test_provider_manifest_readiness.py::test_all_supported_provider_routes_are_ready_and_grantable_with_declared_inputs` (Darwin) | failed | passed | intermittent |
| `tests/core/rendering/test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[10]` (unit shard 4) | failed | failed (`RendererTimeoutError: renderer command timed out after 10 seconds`) | deterministic on this head: card QG-8 |

Darwin attempt 2 shows only the known audio-stream flake (#4532) beyond the 13 served ids.

## Q1 lines, Agent `ca678101` and App `d000dec5` (14 Dec, 02:10Z)

Read by id from push runs: Agent CI `49177066785` and Lanes `49177066850`; App E2E `49176937601`.

- **Agent `ca678101`** (#805, restores the exact-node marker override). **red by id, narrower again.** The `test_focused_proof.py` pair (QG-6) and the custody `[oversize]` and `[redirect]` ids are all green here (custody ids are intermittent, so green once is not a close). Unit shards: 2 ids not in the served run: `test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[10]` (card QG-8, dependable started it) and `tests/test_example.py::test_parameter[other]`. The second one is a log artifact, not a failing test: its line is the output of the inner pytest run that the #805 focused-proof test starts (`assert 'other' == 'selected'` is that inner run's expected failure), so it is not counted. Darwin: 13 served ids plus the known audio-stream flake. Lanes integration 1 to 4 and opt-in: 0 new ids vs baseline except the intermittent capability-parity id (`test_every_ready_capability_has_a_passing_family_proof`, passed on `dfe692b6`).
- **App `d000dec5`** (QJ-1 landing, #448 #449 #450 #452, pins Agent `b03303f6`). **red by id, no change from `3625ad46`.** All six E2E jobs show 0 new and 0 fixed ids against the `3625ad46` read. The quick-journey case is a Lanes job; its read is still to do.
- **Plan 90 land head: pre-booked.** When the Lead posts LANDING-READY for Plan 90, I read Agent CI and Lanes and the App runs on that head by id, the same way, and post the line within one wake.

## QG-4 closed as not reproduced (Lead RULING 2757 7686822232, 14 Dec)

The four shard-split ids pass on `release/17/main` `ca678101` (CI `49177066785`). QG-4 is blocked as not reproduced. The three ids (`test_three_edit_image_references_are_admitted`, `test_public_cli_log_becoming_unwritable_cannot_block_manager_recovery`, `test_sigkill_in_manager_stop_real_cli_rerun_recovers`) and the custody `[oversize]` id stay on the qualifier's intermittent list. They are not known reds: a landing comparison can excuse them only if they are red on its base by id. The claim release is the holder's step: `task release` refused for the qualifier session (recorded-role), so dependable releases `dependable-QG-4-1`.
