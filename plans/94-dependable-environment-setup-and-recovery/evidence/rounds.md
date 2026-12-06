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
