# 94-J — Release 17 CPU rounds of user test request #1952

**Disposition: CPU and no-spend proof only; real-hardware claims unqualified at the cut.** 9 December 2026; author `core-orchestrator` (Release 17 core lane orchestrator). Evidence only, from hosted runs already on the Release 17 heads. Release 17 forbids live GPU and paid runs, so no tester ran the request on a Windows machine; this record is one round read from automated proofs, not a live round.

## Builds

Rounds run on what Plan 93 has landed on release/17; unlanded rows are claims left. That is the Lead ruling on [#2686](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7535159314) (comment 7535159314), and it fixes the two heads below.

| repository | branch | head SHA | hosted run | conclusion |
| --- | --- | --- | --- | --- |
| banodoco/astrid-agent | release/17/main | 942cef2a0dd31aed680926fde219e3a4284698a9 | CI run 48103832951 | failure as a whole (7 of 8 unit shards failed) |
| banodoco/astrid-app | release/17/main | bf30631f044350cb0d787000d384cd15fe1775af | Tests run 47846647411 | failure as a whole (vitest: 1 failed of 21666 tests; the failing test is `src/integrations/runtime/workflowPins.test.ts > no workflow hard-codes a 40-character SHA`) |

## Round 1, by step

| step | existing CPU/no-spend proof (repo, workflow/job or test id) | last completed release/17 run (id, conclusion, head SHA) | coverage | Plan 93 row and its state |
| --- | --- | --- | --- | --- |
| 1 Desktop running | astrid-agent, `ci.yml` unit shards: `tests/core/generation/test_generate_targets_desktop.py::test_bound_sdk_and_cli_payload[running-None]`, `::test_setup_first_image_uses_rechecked_endpoint` (2 cases), `test_desktop_rungs.py::test_classifier_to_ladder[running-None-None]`, `tests/packs/test_vibecomfy_scan_desktop.py::test_running_desktop_is_also_a_scan_server`, `test_ladder_wording.py::test_running_desktop_copy_does_not_claim_compute_or_delivery`. Fixture loopback server only; no Desktop executable, no real queue. | astrid-agent CI run 48103832951: conclusion failure; head 942cef2a0dd31aed680926fde219e3a4284698a9 (release/17/main head 2026-12-08). All named tests PASSED inside it. | part (state and attach path proved; the real image in the editor is unproved) | CD-2 closed; CD-3 closed by Lead disposition #7443730809 (no [x] marker); CD-5 open |
| 2 Desktop closed | `test_generate_targets_desktop.py::test_manual_open_reprobe_is_same_address_and_does_not_attach`, `::test_setup_first_image_uses_rechecked_endpoint[manual_open-local-None]`, `::test_bound_sdk_and_cli_payload[closed-closed]`, `test_desktop_rungs.py::test_classifier_to_ladder[closed-reachable-closed]`, `test_vibecomfy_scan_desktop.py::test_closed_registration_is_not_a_server`, `test_install_offer_next_action.py::test_other_first_stops_do_not_offer_install[closed-closed]`. Wording pinned at `astrid/core/generation/preflight.py:275`. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | part (no test asserts the exact sentence in the issue; the pinned sentence differs) | CD-2 closed; CD-3 Lead disposition; CD-5 open |
| 3 Desktop broken (folder moved) | `test_install_offer_next_action.py::test_stale_registration_keeps_repair_first_and_unavailable_alternative`, `test_desktop_install.py::test_known_recorded_file_absence_is_still_stale`, `::test_stale_never_calls_http_even_if_responder_exists`, `test_vibecomfy_scan_desktop.py::test_stale_does_not_probe_desktop_ports`, `test_generate_targets_desktop.py::test_bound_sdk_and_cli_payload[stale-stale_registration]`. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | part (diagnosis and no-write proved; the separate-copy choice is not offered as an executable option) | CD-2 closed; CD-3 Lead disposition; CD-0L open; CD-5 open |
| 4 Foreign program on Desktop's old port | `tests/packs/test_vibecomfy_scan_desktop.py::test_non_comfy_at_desktop_port_is_rejected_and_reported`, `::test_other_comfy_at_desktop_port_is_not_this_install`, `::test_changed_port_in_ordinary_scan_is_bound_by_folder`; `test_desktop_install.py::test_other_comfy_at_recorded_port_is_wrong_responder`, `::test_other_comfy_at_different_port_leaves_desktop_closed`, `::test_changed_port_wins_over_old_wrong_responder`, `::test_shape_check_never_queries_folders_of_non_comfy`; `test_desktop_rungs.py::test_classifier_to_ladder[wrong_responder-identified-not_comfyui]`, `[wrong_install-identified-not_this_install]`. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | full (CPU) | CD-2 closed; CD-3 Lead disposition; CD-0 closed |
| 5 Job already queued in Desktop | `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls` (5 cases) plus the `/queue` assertion in `::test_public_image_command_registers_view_bytes_and_canonical_receipt`. Lane: integration. | `lanes.yml` run 48103832745: failure, head 942cef2a; the 5 unowned-control cases PASSED, but both `test_public_image_command...` cases FAILED there (`RuntimeError: process control is already sandbox; refusing to change it to strict`). | part (Astrid's own cleanup leaves other prompts alone; a real queued Desktop job finishing is unproved) | CD-5 open (the row names this case) |
| 6 No usable ComfyUI, offer | astrid-agent `tests/core/generation/test_comfy_portable_offer.py::test_offered_exact_consent[rtx5070ti]`, `[rtx4090]` (pinned sentence names destination, download GB, peak free disk, minutes, no cost; `cost_usd == 0`), `test_comfy_portable_cli.py::test_offer_and_decline_write_nothing`, `test_comfy_portable_install.py::test_consent_refusals_write_nothing` (4), `::test_refused_offer_writes_nothing` (3), `::test_digest_stability_and_decline`. Fixture GPU and archive; no real download. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | part (offer wording and decline proved on a fixture pin; the real install and GPU check are unproved) | No Plan 93 row: Plan 94 ER-2. |
| 7 Install interrupted | `test_comfy_portable_install.py::test_interrupted_extract_resumes_without_downloading`, `::test_interrupted_download_resumes_the_existing_part`, `::test_incomplete_archive_is_not_promoted_and_archive_is_kept`, `::test_resume_offer_counts_existing_bytes_without_changing_consent`, `::test_stale_staging_is_replaced_but_other_destination_files_are_kept`, `::test_broken_complete_install_is_kept_with_all_remaining_contents`; `test_comfy_portable_steps.py::test_interrupted_download_keeps_prefix_then_resumes`, `::test_install_with_default_steps` (interrupted case); `test_comfy_portable_cli.py::test_step_error_and_resume_progress`. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | part (simulated interruption in a temp folder; a real Windows install killed mid-write is unproved) | No Plan 93 row (Plan 94 ER-2, RS1.1, RS1.4) |
| 8 Model download interrupted | `test_download_progress_and_resume.py::test_real_interruption_range_and_repeat_safe`, `::test_resume_summary` (3), `::test_apply_prints_resume_and_total_once` (2), `::test_real_mismatch_cleans_staging_and_part`; `test_attached_model_download.py::test_an_interrupted_download_keeps_only_its_resumable_part`, `::test_a_truncated_large_file_resumes_with_a_range_request`, `::test_the_same_digest_then_fetches_only_the_rest`. Local HTTP fixture server. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | part (resume and bytes-done wording proved against a loopback server; a real 12 GB download interrupted is unproved) | No Plan 93 row (Plan 94 ER-4) |
| 9 Too little disk | `test_download_space_budget.py::test_plan_is_read_only_and_checks_peak_plus_margin`, `::test_apply_rechecks_space_and_refuses_without_writing`, `::test_apply_probes_each_folder_before_fetch`; `test_attached_model_download.py::test_refuses_when_free_space_is_below_the_total`, `::test_free_space_margin_is_part_of_the_check_and_is_stated`; `test_comfy_portable_offer.py::test_low_space_and_nearest_ancestor`, `::test_first_refusal_stops_before_disk`; `test_comfy_portable_cli.py::test_refusals_are_read_only[insufficient_space-bytes...]`; `test_engine_cli.py::test_install_disk_check_is_read_only_on_refusal`. | Same run 48103832951 (failure, 942cef2a); all named tests PASSED. | full (CPU) | No Plan 93 row (Plan 94 ER-2, ER-4) |
| 10 Warm images (repeat 1, 2, 6) | `tests/core/generation/test_warm_models_remain_loaded.py::test_models_stay_loaded_between_settled_jobs_on_warm_session`, `::test_free_occurs_for_each_containment_condition` (5). | Same run 48103832951 (failure, 942cef2a): the 5 containment cases PASSED; `test_models_stay_loaded_between_settled_jobs_on_warm_session` FAILED there and in the two earlier release/17/main runs (47973593593, 47877129365). | none (the one test that matches the step fails on the head; nothing covers a second warm image after a fresh install) | CD-5 open (the row names steps 1-5 and 10) |

## Result of the round

- Steps 1 to 9 each have a passing CPU proof on the Agent head. Steps 4 and 9 are full (CPU); steps 1, 2, 3, 5, 6, 7 and 8 are part.
- Step 10 has no proof: the one test that matches the step fails on the head.
- The round does not meet ER-L's stop rule (two consecutive rounds, both a cold journey to an image in the editor, then a warm image, with every negative case passing). No image in the editor was produced, step 10 fails, and this is the only round.

## Step 10 failure

`tests/core/generation/test_warm_models_remain_loaded.py::test_models_stay_loaded_between_settled_jobs_on_warm_session` fails with `KeyError: 'ckpt_name'` at the line `del comfy.schema["SeedImage"]["input"]["required"]["ckpt_name"]` in the three most recent release/17/main CI runs (48103832951, 47973593593, 47877129365).

Inference, not yet reproduced locally: the test deletes that field from the shared `comfy` fixture (`tests/packs/vibecomfy/test_local_server_run.py`) and the fixture no longer declares it, so this is a fixture drift.

The five `test_free_occurs_for_each_containment_condition` cases pass.

## Limits of this record

- The CI run is red as a whole (7 of 8 unit shards failed), so each pass is read from that run's job logs, not from a green run.
- The lanes `installed wheel` job ran only one unrelated H3 test and proves no step.
- No Windows run, no Desktop executable, no real download and no GPU were used. Steps 1, 2, 3, 5, 6, 7, 8 and 10 are unqualified-live.
- `astrid/packs/vibecomfy/portable.pin.json` has `release: null` on release/17/main. Inference: a live run of steps 6 and 7 would refuse at the offer.
- astrid-app has no Desktop-state wording test; wording evidence is on the Agent side only.

## Claims left

- Step 10's failing test.
- A second consecutive round.
- A live round on a Windows 11 machine with an NVIDIA GPU.
- Real image in the editor.
- Real queued job in Desktop.
- Real interrupted install and download.

---

# ER-L2 — Round 0: historical Windows baseline

**Run date:** 2026-11-24. **Status:** historical exploratory pre-release Release 15 report, not a formal ER-L qualification round. **Source:** [tester report #1848](https://github.com/banodoco/astrid-dev/issues/1848) and its [final tester comment](https://github.com/banodoco/astrid-dev/issues/1848#issuecomment-7131315819). This is a transcription of reported observations, not a new install, GPU run or independent measurement. The unpublished matching Release 15 App UI was not tested.

The [frozen build handoff](https://github.com/banodoco/astrid-dev/blob/main/releases/15/tester-run/exploratory-build-a09ea669.md), [tester brief](https://github.com/banodoco/astrid-dev/blob/main/releases/15/tester-run/tester-brief.md) and [technical matrix](https://github.com/banodoco/astrid-dev/blob/main/releases/15/tester-run/test-matrix.md) describe the intended route, not a record of commands actually executed. [#1952](https://github.com/banodoco/astrid-dev/issues/1952) specifies the later live-loop journey. Do not treat the exploratory run as satisfying that request or the ER-L stop rule.

## Reported build, versions and starting state

All values below are from #1848 unless separately attributed. The frozen handoff agrees with the four full source pins and two digests.

| Field | Reported value |
| --- | --- |
| Release / active build selector | 15 (unpublished exploratory); `46839808c93d` |
| App supplying installer and manifest (not UI proof) | `d53685f3adfc4ed725936b4a9d7ebc435dedbcc0` |
| Active Agent | `a09ea669a35a104451e48679e242aeb390a4df58` |
| Active Runtime | `24e2c9291d5bcaface78324696286f2dc896debc` |
| Active VibeComfy | `c0e910caab9734a551fb2c1a455fff72c3a1b1cb` |
| Installer SHA-256 | `ea581d5d7c2d02f9f062dc15affabe1f7c3e38d641984cecf4797f13ac58b3a9` |
| Frozen manifest SHA-256 | `d23b2aa8331aca539e9b0aceea676d84297a9f27d5488bca1b16f53010d9a63c` |
| OS | Windows 11 Pro 26H2 x64, build 26300.9974 |
| Shell / RAM | PowerShell 7.6.9; 32 GB RAM |
| GPU / driver | RTX 5070 Ti Laptop GPU (12 GB); NVIDIA driver 610.88 |
| Astrid starting state | Fresh install; sign-in autostart, PATH command and skills disabled by choice |
| Existing ComfyUI | Desktop 0.7.2 still registered; recorded executable and data directory missing |
| Working ComfyUI | Isolated official Portable 0.46.0, PyTorch 2.14.1+cu130; CUDA 13 per [#725 tester comment](https://github.com/banodoco/astrid-dev/issues/725#issuecomment-7131303458) |
| Public editor / installer | Public editor schema incompatible with active Runtime; public installer offered Release 14 |
| Other environment details | Python and other dependency versions, actual loopback address/port, free disk before/after, archive identity/URL/digest, prior Astrid version (if any beyond the reported fresh-install route): unknown |

## Reported measurements (not remeasured)

| Measurement | Value | Evidence / boundary |
| --- | --- | --- |
| Fresh Astrid install wall time | 622.5 s; exit 0 | #1848 |
| Installer visible-output pause | About 3 min 39 s (219 s) | [#723 tester comment](https://github.com/banodoco/astrid-dev/issues/723#issuecomment-7131303871): during dependency preparation, installer still active; [#2287](https://github.com/banodoco/astrid-dev/issues/2287) routes the finding. Not total install time. |
| A (cold/first generation), seed 7 | CLI 47.23 s; ComfyUI 10.21 s | 768 × 768 Qwen Image 2.1 Turbo; task `c77a0419ea1f41aab0984fb92b2af393`; #1848 |
| A2 (warm repeat), seed 8 | CLI 32.39 s; ComfyUI 2.89 s | Same model and dimensions; task `8d1d89c113ab45c385e418b5b4219f13`; #1848 |
| Both generation receipt durations | `duration_ms: 0` | #1848; [#2286](https://github.com/banodoco/astrid-dev/issues/2286) routes the discrepancy. Not a valid elapsed-time measurement; tester used CLI wall clock and ComfyUI logs instead. |
| Setup time beyond fresh Astrid install | Unknown | Separate Portable download/extraction/start, GPU check, model planning/download/staging/verification times were not reported. |
| End-to-end time from request to first image | Unknown | The A CLI interval is not the whole cold setup journey. No elapsed time to first image in the editor: editor connection blocked. |

### Downloads, extraction and disk

| Field | Reported amount |
| --- | --- |
| Model transfer | 17.28 GB (source's unit and precision; three expected files staged via an external resumable downloader) |
| Exact model bytes downloaded (including retries/overhead), per-file byte counts and hashes | Unknown; no exact byte values or individual hashes in the accessible report. The reported aggregate is not an exact byte count. |
| Astrid installer, Agent/Runtime/dependency downloads | Unknown byte counts |
| Portable compressed archive download | Unknown byte count |
| Portable extracted/unpacked size | Unknown byte count |
| Model extracted/staged on-disk bytes, peak temporary/total disk usage, total session download/extracted bytes | Unknown |

Source: #1848 reports the model transfer and verification but no archive size, exact byte measurements or extraction accounting. The tester matrix's approximate planned model size is an instruction, not a measured result; it is not substituted for missing measurements.

## Tester-attributed outcomes (not independently verified)

| Check | Reported outcome |
| --- | --- |
| Fresh install and active identity | Passed; exit 0, Runtime health `ok`, Release 15 and matching source pins |
| Existing Desktop discovery | Blocked; `generate scan --json` returned no servers and no errors despite stale Desktop registration ([#725 comment](https://github.com/banodoco/astrid-dev/issues/725#issuecomment-7131303458)). Not a successful Desktop connection or generation. |
| Isolated Portable and local GPU computation | Passed; CUDA calculation passed; Astrid marked the loopback target ready. Exact compute command, operation/dtype and raw output unknown. Only this reported GPU/configuration was exercised. |
| Astrid model plan and hash verification | Passed; all three expected files reported and SHA-256 values verified after external staging. Individual names, hashes, plan receipt and raw verification output unknown. |
| Astrid built-in model transfer and resume | Skipped, not failed. External staging covered plan/verification only; no interrupted Astrid transfer or verified resume witness. |
| A and A2 | Passed; two local images completed. Tester reported the images matched the prompt and the repeat was faster. No independent review of the PNGs. |
| Published editor connection | Blocked after local network access was granted; rejected Runtime schema and displayed “This page needs a newer Astrid,” recommending the official update command. Public installer offered R14 and its update guard would not apply it over active R15 ([#1206 tester comment](https://github.com/banodoco/astrid-dev/issues/1206#issuecomment-7131304354)). No successful editor image delivery or matching App UI claim. |
| Image editing, audio, video, update, paid GPU | Skipped; fresh-install/two-image run only; tester reported no paid resources used. |

## Off-script steps, deviations and consent/cleanup

The complete set of **reported** departures/workarounds from the intended first-image journey (not an assertion that the unreported command history contained no others):

1. With Desktop unusable and discovery returning no servers/no errors, the tester used an isolated official Windows Portable ComfyUI 0.46.0 instead of the existing Desktop. The report calls this a Portable workaround; the related #725 comment says the existing Desktop files and settings were left alone. Exact install, extraction, startup, attachment commands, who performed each action and whether/where Astrid instructed them are unknown. The technical matrix describes separate Portable for optional cases; this was a workaround for the core image journey, not evidence that Astrid provisioned or repaired a target.
2. Staged the three exact model files using an external resumable downloader instead of Astrid's built-in model transfer/apply route; Astrid reported the model plan and verified the files after staging; exact plan-to-transfer order unknown. Downloader identity, commands, whether a transfer was actually interrupted/resumed and staging procedure unknown. Resumable tool use alone does not demonstrate resume.
3. Used CLI wall clock and ComfyUI logs for both image timings instead of the returned zero-duration receipts. This is a diagnostic/measurement workaround, not a repair or a successful timing-receipt claim.

Also reported: installation choices deliberately disabled sign-in autostart, PATH command and skills (permitted choice, not itself an off-script action); browser local network access was granted (normal consent step), but the public editor refused the schema. No actual downgrade/update workaround is reported. The report does not give the consent conversation for fresh install, Portable setup, downloads or generation, exact prompts/answers or the complete command log. Other off-script steps and consent details are therefore unknown, not zero. The earlier #652 observations in the bodies of #725/#723 are separate runs and are not imported as Round 0 actions.

Cleanup evidence: the #725 tester comment says the pre-existing Desktop files and settings were left alone; #1848 and its final comment state that diagnostics and example images were retained locally. No accessible archive or PNG attachment is linked in the report/comments. Final disposition of the new Astrid and Portable installations, test-added models/files, restore/rollback choice, cleanup consent and teardown verification: unknown. No credentials or private paths transcribed.

## Boundaries for subsequent ER-L rounds

- Historical evidence only. #1848 and the [maintainer disposition](https://github.com/banodoco/astrid-dev/issues/1848#issuecomment-7132720058) distinguish successful local Portable images from unproved Desktop, built-in transfer and matching-editor qualification.
- The fresh Astrid installation and stale Desktop are reported starting states; no separate clean/no-ComfyUI and working-Desktop cold journeys reached the editor. No zero-off-script round can be credited. The later [#1952](https://github.com/banodoco/astrid-dev/issues/1952) cases for running/closed Desktop, another program on its port, queued job preservation, accepted/declined managed offer, interrupted install/download, low disk, incompatible CUDA, unsupported GPU and warm editor results have no passing witness here. Older-editor mismatch is an observed blocker, not a demonstrated safe compatibility response.
- Related issues: [#725](https://github.com/banodoco/astrid-dev/issues/725#issuecomment-7131303458) (stale discovery/Portable), [#677](https://github.com/banodoco/astrid-dev/issues/677) (Windows code-hunt leads, not additional confirmed Round 0 observations), [#1206](https://github.com/banodoco/astrid-dev/issues/1206#issuecomment-7131304354) (mixed releases), [#723](https://github.com/banodoco/astrid-dev/issues/723#issuecomment-7131303871) (installer silence), and the already routed [#2287](https://github.com/banodoco/astrid-dev/issues/2287) / [#2286](https://github.com/banodoco/astrid-dev/issues/2286). No new findings routed or task state changed here.
- Claims left: raw local diagnostics/PNG verification and absent byte/timing/consent/cleanup details; native Desktop and Astrid-managed setup/transfer/recovery; matching-editor and two consecutive accepted cold/warm rounds with all negative cases; current Release 17 installed/live-hardware qualification (unqualified-live). No new live machine, GPU, paid venue, spending or test execution by ER-L2.
