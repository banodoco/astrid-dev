# Tasks: Install and update confidence

Release 17 scope locked 2 Dec 2026: see [scope review](evidence/2026-12-02-scope-review.md). R17-0 is preparatory records work. Dispatch remains gated by the core orchestrator's separate GO and the scheduled :03/:33 tick.

[Plan](plan.md) · [Inputs](inputs.md) · [Project status and owner](../../README.md)

Only the Release 17 rows below are in the live queue. Exact selectors must be confirmed against the pinned source and the Qualifier handoff before a product task starts. Do not run broad or auto-discovered suites. Task progress is the single `[ ]` record in each index row.

**09-B decision and split:** Owner decision [#2686/7440666100](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7440666100) requires App `pin.mjs` to emit per-target peak bytes and the Agent installer to require them without legacy fallback. Core [#2687/7441268969](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7441268969) requires revision-bound values and actual selected volumes. Lead [#2696/7441478381](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7441478381) split this into App producer 09-B1 and dependent Agent consumer 09-B2, same holder one card at a time. The prior 09-B Agent head and its receipts are retained as historical evidence only; they do not prove either new card. The App `release/17/plan-09` row exists in [the R17 branch table](../../releases/17.md); its task base is the Lead-recorded App `release/17/main` SHA above.

The separately paused [legacy-to-standalone conversion draft](legacy-conversion/tasks.md) records its own proposed task cards and intersects IU-1 and IU-13. Its cards are not part of this index's current dispatch or completion set; reconcile the shared work before either run uses them.

## Task index

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
|---|---|---|---|---|---|
| R17-0 Reconcile the accepted Release 17 scope, evidence and task records | N | — | `plan.md`, `inputs.md`, `tasks.md` | Verify each recorded Release 16 source SHA against its fetched ref and link the accepted readiness receipt. Run `python3 scripts/astrid_dev.py check` with Astrid Dev's pinned Otto environment. | [x] merged c0129d8fa433d87d28e36ba830cb44c363c71ec9; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7368710544; proof https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7368797342; claims left: none |
| 09-A Extend the supported-route update, rollback, lived-in and reinstall journey | X | R17-0 | Agent `journey.yml`, `journey_hosted_update.py`, `journey_update_forced.py`, `journey_update_receipts.py` and `journey_matrix.py`; take these files from the Qualifier at the 3 Dec 08:00Z freeze. Include Releases 15 and 16 on all three routes, Release 10 Hivemind on Linux and the permanent safe Windows Release 0 refusal. Preserve UR-15d/i when Plan 38 changes its Agent; those witnesses wait for 38-06/07. | Focused journey selectors; `update_rollback` on `macos-15` and `windows-2022` with the UR-12 all-OS health-failure stand-in, a busy task and uninstall/reinstall. Release 16 is Final; hosted rows still need the exact current candidate tuple. Native proof needs the current Agent source and Runtime 38 pin. Retained UR-15d/i reruns wait for 38-06/07. | [x] merged 1839ec9bbdcdbb99f11070a4be0eebb1a6ff4bf4; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7382843657; proof https://github.com/banodoco/astrid-agent/actions/runs/47135019768; claims left: R10 path is fixture-backed; no live managed-source installation/rollback. Full 09-A route matrix and hosted/native gates remain, including waits for Plan 38. Adjacent edit: merge `1839ec9b` also changes `scripts/journey_update_attempt.py` (+138; 20 passed in run 47135019768), outside the Scope above; no authorization was recorded at the time and the orchestrator ratifies it on 8 Dec (R1.6). |
| 09-B1 Emit revision-bound per-target peak bytes in the install manifest | X | R17-0 | App `scripts/installer/pin.mjs` manifest producer and existing manifest tests; branch `release/17/plan-09` from App `release/17/main` at `3fa332aceb546bbae3a71a951b899c724e66c014` | Existing selector `node --test scripts/installer/manifest.test.mjs` must witness per-target peak-byte output for the pinned revision; use no new workflow and re-confirm selector at dispatch | [x] merged 0c3a366b369febf4481b0adcff518d76bdf5f1d7; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7501608972; proof https://github.com/banodoco/astrid-app/actions/runs/47960444899; claims left: production capacity receipt and measured margins on real targets (Plan 124); Windows ACL bootstrap; sampled margins unqualified; proof-only runner child awaits separate mechanical review/landing by orchestrator. (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7501890311) The `.github/focused-proof.py` child was reviewed (ruling #2687 7501890311) and is part of plan head `0c3a366b` (R1.7). |
| 09-B2 Require peak bytes and refuse before downloading when the selected volume is short | X | 09-B1 | Agent installer consumers; require revision-bound per-target peak bytes with no fallback, measure the actual selected destination volume, preserve current-path safety assertions, and coordinate overlapping Agent functions with #697 | Existing focused Agent checks must witness missing-input refusal, pre-download capacity refusal, and compatible/incompatible motion pack selectors; no new workflow | [x] merged 1a21d6bd5a3f6d425ccafb3aa780007ce930a024; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7521699238; proof https://github.com/banodoco/astrid-agent/actions/runs/48092827074; claims left: hosted result not yet established; merged-tree proof; production measured receipts and real margins/volumes (Plan 124), earlier bootstrap/manifest downloads, native Windows ACL and volume/quota behavior; no full installed journey run. (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7522368912) Gate (R1.2): no App pin of an Agent at or after `1a21d6bd` until the manifest has measured entries for every supported target. |
| 09-B3 Bound App bootstrap writes before Agent starts | X | 09-B1, 09-B2 | App `public/install`, `public/install.ps1`, their installer helpers and focused tests. Cover the first remote fetch and temporary bootstrap files. Record the per-volume accounting and handoff contract for 09-B4. [Adjacent local proof](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7646557821) on the same holder only. Trace RuntimeConnection/copy.ts ASTRID_COMMANDS and installCommand through scripts/installer/pin.mjs, release-guard.mjs and served-manifest.mjs. Reserve functions on #2687 first. No remote installer, publication or distribution change. [Trace the current App bundle](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7647412056) read-only as the intended command producer. Group modes, choices, install.sh, saved and direct commands, Agent, update and doctor by actual source. [Bounded physical writer feasibility](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7647647903) on the same holder only. Isolated local fixtures, first uncontrolled writer per OS family. Check inherited allocation limits across children and destinations before any confined materializer. Include reservation cost, metadata, temporary overlap and concurrency. Show admission and refusal, first escape or missing primitive, and exact provenance gap. No product implementation or live installer execution in this local investigation. The [D9 metadata decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7653442054) covers no file data. The [first-file finding and next design check](evidence/2026-12-12-first-file.md) supersede the earlier fixture instruction. | Reproduce the [missed transfer](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7641831744) on the original path. Exercise both entry points with local fixtures. Prove normal success and one-unit-short refusal per destination. Prove an over-budget file write is refused before allocation, including a short-lived download, and that an in-budget transfer succeeds. Refuse unknown coverage. At the [earlier boundary](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7646452120) demonstrate in-memory verification on both local entries against independent expected values before interpretation. Identify authentication and uncovered routes. The [local checks](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7646879211) alone cannot close the card. Show delivery and version binding, independently supplied values and stale-caller handling before interpretation. Identify uncovered routes and the smallest compatible change. Preserve ordinary setup and volume proof on all five targets. | Release 19 (owner, 23 Dec 2026; continue release/19/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2) — [ ] [Core handoff](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7644026833). Original holder retained on the [first-file hold](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7653678349). No additional tests or implementation without an explicit decision on this stop and fresh admission. Reserve the actual functions before editing. Superseded for dispatch by 09-B3r under the owner's restated bar ([#2696 7660073727](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7660073727)). Holder `core-09-B3-1`, its stopped run and its evidence stay untouched; nothing here replays them.; holder: core-09-B3-1 |
| 09-B3r Bound App bootstrap writes per volume: preflight, confinement, cleanup, stop at budget (fresh card; restates 09-B3) | X | 09-B1, 09-B2 | App `public/install`, `public/install.ps1`, their installer helpers and focused tests, from the recorded base App `0c3a366b369febf4481b0adcff518d76bdf5f1d7`; branch `task/09/09-B3r`. No pre-installed helper: the copied one-line install command works on a clean machine by itself. Implement the restated per-volume guarantee ([owner decision via Lead, #2696 7660073727](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7660073727)), which replaces "nothing written before the budget check": (a) Preflight: before any file is written, measure free space on every target volume with tools already present (df/statvfs on Linux and macOS; PowerShell Get-PSDrive or .NET DriveInfo on Windows), compare it with the planned per-volume total plus a stated safety margin, and refuse truthfully naming each volume's need and available space. (b) Confinement: every write goes under one staging directory per volume (downloads, extraction, compiler, Python and child-process temporaries, logs; TMPDIR and equivalents pointed there); nothing goes elsewhere until the final atomic move. (c) Cleanup: on refusal, failure or interrupt the staging directories are removed; only a bounded refusal log may remain, with a stated maximum size. (d) During the install, a write that would cross a volume's budget stops the install, followed by (c). Trace RuntimeConnection/copy.ts ASTRID_COMMANDS and installCommand through scripts/installer/pin.mjs, release-guard.mjs and served-manifest.mjs as 09-B3 does. Record the per-volume accounting and handoff contract for 09-B4. Reserve functions on #2687 first. No remote installer, publication, distribution or pin change; the five targets, 09-B4 and machine authority are unchanged. | Reproduce the [missed transfer](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7641831744) on the original path. Exercise both entry points with local fixtures. Per target: normal success; a one-unit-short refusal per volume that names each volume's need and available space and writes nothing outside staging; confinement (no file outside the staging directory before the final move, including child-process temporaries); cleanup after refusal, failure and interrupt leaves only a refusal log within its stated maximum; a write crossing the budget mid-install stops it and is cleaned up. Each of a to d is covered by a test. Preserve ordinary setup and volume proof on all five targets. The independent review (route S, read-only, fresh Opus unit) checks these against the exact head before close. | [x] merged bfa47a915a08f938d56ed1ea875e1f2559e5a5f8; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7667787571; proof https://github.com/banodoco/astrid-app/actions/runs/49048706335; claims left: as listed in the READY-PROOF (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7667789619) |
| 09-B4 Enforce the remaining budget through Agent installation and recovery | X | 09-B3 | Agent installer and storage writers, with focused tests against the exact 09-B3 inputs. Cover expansion, child processes, temporary storage and caches. Coordinate shared functions with 38-L and P1-S before editing. | Reproduce the [aggregate allocation case](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7642396531). Count the independently measured metadata allowance once per destination. No file may draw on it. Multiple small writes must respect the same destination limit, including concurrent parent and child writes, open files after unlink where supported, and paths sharing a volume. Prove separate volumes, incomplete accounting refusal, in-budget success and safe recovery. Preserve the existing pre-download check. | Release 19 (owner, 23 Dec 2026; continue release/19/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2) — [ ] Record the exact joined inputs and any uncovered writer on [Plan 09](https://github.com/banodoco/astrid-dev/issues/2687). |
| 09-C Prove Windows locked-file and service-stop behavior | X | R17-0 | Agent `scripts/windows_update_journey.py` and its focused tests; final proof after Plan 38 38-03 | Run the focused Windows journey: a locked file causes a safe refusal before mutation, preserves the old working version and data, and service-stop ordering is recorded, on the exact Agent/Runtime tuple containing 38-03. | [x] merged 224186c3df8de226c7567d23538c4f832ae46a97; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7446291931; proof https://github.com/banodoco/astrid-agent/actions/runs/47572613063; claims left: native Windows journey on Agent plan-38 `7ebced12` with 09-C candidate `67daff3f` and Runtime plan-38 `3e8b4156`, on `windows-2025` with TaskScheduler/Operational enabled and retained. Known blockers: Agent runner map supports only `windows-2022`; evidence validator requires an App manifest pinning the exact Agent/Runtime pair. Inert workflow `1a0eda2a` stays unmerged and unreferenced. Lead/Core rulings [#2696/7467424205](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7467424205), [#2686/7467571666](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7467571666), [#2686/7467801241](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7467801241): hosted Focused proof is accepted; native journey is claims left. |
| LAND-09P Partially land Plan 09's accepted, self-contained rows on `release/17/main` (landing push; Lead FILL on 2696, 13 Dec 2026) | S | none | Forward-merge `release/17/main` into the Plan 09 branches in each repo (merges only; no cherry-pick, no history rewrite). Ship only rows that are self-contained for a user; name every excluded row (09-B3 and 09-B4 holds unchanged). The landed `install-manifest.json` must pass `pin.mjs --check`. If the shippable rows cannot be separated without rewriting history, post that and the plan carries whole. Otherwise one landing PR per repo per the [landing rules](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7673227086). | Independent S review confirms nothing unfinished is advertised; full CI compared by test id against the current main push run: 0 new and 0 unexplained missing failing ids; `pin.mjs --check` passes on the landed manifest; then LANDING-READY to the Lead. | [ ] blocked: Plan 09 carries whole to Release 18 (core-orchestrator DECISION 2687#7678576053, under the Lead's standing approval 2696#7678568375); no landing PR; do not admit. |
| R Final independent plan review (at most one round) | S | 09-A, 09-B1, 09-B2, 09-C | Read-only review of the exact integrated Release 17 candidate | Follow the [review workstream](../../agent/roles/manager/review.md); record findings as new task rows and prove each accepted fix | rounds used: 1 of 1; reviewer: r17-p09-review-claude-opus-r1; repository: banodoco/astrid-dev; reviewed: fd67bac8e11bbd86c956c76037a4fd33067edbc5...7a7c9298bfea08752a4e357d522969ca67c142ee; repository: banodoco/astrid-agent; reviewed: 6d621e407b2753069035ccb264871198fa24d32d...1a21d6bd5a3f6d425ccafb3aa780007ce930a024; repository: banodoco/astrid-app; reviewed: 3fa332aceb546bbae3a71a951b899c724e66c014...0c3a366b369febf4481b0adcff518d76bdf5f1d7; verdict: HOLD https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175; findings: R1.1,R1.2,R1.3,R1.4,R1.5,R1.6,R1.7 |
| R1.1 09-B2 breaks `test_update_stages_recorded_git_from_restricted_service_environment`: add the synthetic capacity setup (test setup only, no assertion weakened) and run every file that calls `Backend.stage` ([review finding 1](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | X | 09-B2 | Agent `tests/test_installer_tools.py` (setup only) | Hosted pytest of `tests/test_installer_tools.py` plus the 8 files 09-B2 edited (`test_installer_acl`, `_platforms`, `_schema`, `_installed_schema`, `_bootstrap_schema`, `_sources`, `_real_product_root`, `installed/test_installed_generation_package`) at the fixed head, with counts | [x] merged afbb90a60b9ad9885ea90c0ef3e20c80df9b7828; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7537525726; proof https://github.com/banodoco/astrid-agent/actions/runs/48304191254; claims left: a green nine-file proof and a merged-tree proof (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7551490777), branch retained at afbb90a60b9ad9885ea90c0ef3e20c80df9b7828 |
| R1.2 Measure all five targets with the 09-B1 harness on the public $0 runners in [the venue ruling](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7446960211). Gate: no App pin of an Agent at or after `1a21d6bd` until the manifest has a measured entry for every supported target ([review finding 2](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | X | 09-B1, 09-B2, 09-B4, one eligible release tuple and a validated method to bound missed allocations on every target | Verify the joined App and Agent inputs under [D9](inputs.md#owner-decisions). Keep the Agent-hosted collector, App `public/install-manifest.json` and the release page pin note. | Verify a revision-matched measured entry for every one of the five targets. Run `node scripts/installer/pin.mjs --check` and prove staging gets past `_stage_capacity`. Reject missing entries, mixed revisions and incomplete accounting. | Release 19 (owner, 23 Dec 2026; continue release/19/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2) — [ ] waiting on one eligible release tuple and a validated margin method. [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7640519950) allows public hosted collection only. [Windows](https://github.com/banodoco/astrid-agent/actions/runs/48905523786) completed cold install, retained update and backup on diagnostic revision `d21f1a1d`. The [Linux and macOS observations](https://github.com/banodoco/astrid-agent/actions/runs/48204982002) used `629a509b`. [Review](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7640501321) found no qualified margins. Before another run, demonstrate short-lived allocation coverage and event-loss detection on each target and obtain fresh authorization. Keep all five measured entries on one revision through `--capacity` and final pin checks. The attended Windows journey stays separate under release qualification. |
| R1.3 Committed App `public/install-manifest.json` fails `pin.mjs --check` and the manifest test no longer checks the real file: re-pin with a receipt after R1.2, or record the claim on 09-B1 with a README note ([review finding 3](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | X | R1.2 | App `public/install-manifest.json` | `node scripts/installer/pin.mjs --check` exits 0 on the committed manifest and `node --test scripts/installer/manifest.test.mjs` passes (nonblocking) | Release 19 (owner, 23 Dec 2026; continue release/19/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2) — [ ] waiting on R1.2 |
| R1.4 Support matrix and the hosted three-route journeys as Plan 09 rows (the attended Windows 11 non-admin Defender-on and Apple Silicon runs and the Linux Release 10 Hivemind journey are breadth, routed to release qualification, not Plan 09 cards) ([review finding 4](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | N | 09-A, 09-C, R1.2 | Plan 09 `tasks.md` and `evidence/` | A support matrix with each path x OS cell passing or a named limit, linked to evidence; `python3 scripts/astrid_dev.py check` | Release 19 (owner, 23 Dec 2026; continue release/19/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2) — [ ] (Lead DECISION #2686 7526318024 (c)) |
| R1.5 Workspace backup bytes in the pre-download capacity check (nonblocking): count them on a shared volume, or record the claim ([review finding 5](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | X | 09-B2 | Agent `astrid/installer/backend.py:_stage_capacity` (or the caller in `core.py`) | A pytest case where the shared volume holds stage plus 0 but not stage plus the measured backup size, and the update refuses before any download | [x] merged d136f6dca5369a1fbdd43b45a7f81026fdea5085; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7536577690; proof https://github.com/banodoco/astrid-agent/actions/runs/48201179830; claims left: as listed in the READY-PROOF (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7536685909) |
| R1.8 Restore the forced-update tests that R1.5's backup-space check refuses: `tests/test_installer_sources.py::test_forced_update_restages_damaged_agent_and_tools_from_fresh_candidate` (all 12 parametrizations) fails on plan-09 `d136f6dc` and passes on `1a21d6bd` | N | R1.5 | Agent `tests/test_installer_sources.py` (test setup only) and the fixture helpers it already uses; no product file; no assertion weakened | Hosted Focused proof on the task tip for `tests/test_installer_sources.py`: 105 passed, 0 failed; and the nine files 09-B2 edited plus `tests/test_installer_backup.py`, with 0 new failures by id against the base run on the exact parent | [x] merged 5e637a4790b3e90cac8d5337a2fd29471b1c03f2; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7551702651; proof https://github.com/banodoco/astrid-agent/actions/runs/48307107385; claims left: tests/test_installer_backup.py::test_windows_failed_update_restores_private_support_and_can_retry fails on the plan head and on this tip, and is not this card's (approved by https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7553366960) |
| R1.6 Record 09-A's adjacent edit to `scripts/journey_update_attempt.py` (+138, merge `1839ec9b`) and its authorization (nonblocking) ([review finding 6](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | N | none | Plan 09 `tasks.md`, 09-A row | `python3 scripts/astrid_dev.py check` | [x] recorded in the 09-A row (core-orchestrator, 8 Dec) |
| R1.7 Correct the 09-B1 Progress note: the `.github/focused-proof.py` child was reviewed (ruling #2687 7501890311) and is part of plan head `0c3a366b` (nonblocking) ([review finding 7](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7524663175)) | N | none | Plan 09 `tasks.md`, 09-B1 Progress | `python3 scripts/astrid_dev.py check` | [x] recorded in the 09-B1 row (core-orchestrator, 8 Dec) |

**Test inventory:** Baseline source trees fetched from `release/16/main` on 3 Dec 2026; re-confirm selectors and job configuration at task dispatch and after the Qualifier handoff. Current Agent tests are `tests/test_installer_backup.py` (existing backup-space floor, not a pre-download volume guard), `tests/test_installer_candidate_validation.py`, `tests/test_installer_asset_checksums.py` (motion-pack manifest pin, not the Agent-import compatibility assertion), `tests/test_pack_import_compatibility.py`, `tests/test_installer_pack_home.py`, `tests/test_installer_update_recovery.py`, `tests/test_installer_platforms.py`, `tests/test_installer_acl.py`, `tests/test_journey_hosted_update.py`, `tests/test_journey_update_rollback.py` and `tests/test_journey_windows_acl_capture.py`. The adjacent Runtime service-stop baseline is `tests/test_service_stop.py`; App motion-pin manifest coverage is `scripts/installer/manifest.test.mjs`. The exact checked source identities are in [inputs.md](inputs.md#starting-code). These tests are inventory only; no test result is claimed.

## Historical IU task index

The following index and the IU task descriptions below are retained as history from the earlier plan shape. They are not Release 17 dispatch rows; the Release 17 task table above is authoritative.

```text
| ID / outcome | Route | Depends on | Progress |
|---|---|---|---|
| [IU-0 Freeze sources and record path × OS × evidence baseline](#iu-0-freeze-sources-and-record-path--os--evidence-baseline) | N | start | [ ] |
| [IU-1 Consolidate update transaction and delegate routes](#iu-1-consolidate-update-transaction-and-delegate-routes) | X | IU-0 | [ ] |
| [IU-2 Hosted update-while-running and rollback legs on three OSes](#iu-2-hosted-update-while-running-and-rollback-legs-on-three-oses) | X | IU-1 | [ ] |
| [IU-3 Real version update with schema migration](#iu-3-real-version-update-with-schema-migration) | X | IU-1 | [ ] |
| [IU-4 Windows locked-file handling](#iu-4-windows-locked-file-handling) | X | IU-2 | [ ] |
| [IU-5 Hosted in-app/background routes or removal](#iu-5-hosted-in-appbackground-routes-or-removal) | N | IU-1 | [ ] |
| [IU-6 Uninstall after R0→R1 upgrade](#iu-6-uninstall-after-r0r1-upgrade) | N | IU-0 | [ ] |
| [IU-7 Windows R0→R1 upgrade or permanent refusal](#iu-7-windows-r0r1-upgrade-or-permanent-refusal) | X | IU-1 | [ ] |
| [IU-8 Typed Agent↔Runtime control contract and dead-code retirement](#iu-8-typed-agentruntime-control-contract-and-dead-code-retirement) | S | IU-1 | [ ] |
| [IU-9 Platform breadth](#iu-9-platform-breadth) | N | IU-2 | [ ] |
| [IU-10 Captured real service-manager output in unit fakes](#iu-10-captured-real-service-manager-output-in-unit-fakes) | N | IU-0 | [ ] |
| [IU-11 Update-test hardening (from the R1 update-test review)](#iu-11-update-test-hardening-from-the-r1-update-test-review) | N / Luna | IU-1 | [ ] |
| [IU-12 Windows pack-host retirement premise](#iu-12-windows-pack-host-retirement-premise) | X | IU-0 | [ ] |
| [IU-13 Installer lock hand-off for schema-changing updates](#iu-13-installer-lock-hand-off-for-schema-changing-updates) | X | IU-1 | [ ] |
| [IU-14 Unblock: set aside managed copies of built-in packs (Release 13)](#iu-14-unblock-set-aside-managed-copies-of-built-in-packs-release-13) | X | start | [ ] |
| [IU-15 Lived-in update gate from every published release](#iu-15-lived-in-update-gate-from-every-published-release) | X | IU-14 | [ ] |
| [IU-16 Sign-in on clean installs without the legacy copy](#iu-16-sign-in-on-clean-installs-without-the-legacy-copy) | X | IU-14 | [ ] |
| [IU-17 One bundled-pack root, capabilities proven](#iu-17-one-bundled-pack-root-capabilities-proven) | N | start | [ ] |
| [IU-18 Nothing outside the version root is authoritative or fatal](#iu-18-nothing-outside-the-version-root-is-authoritative-or-fatal) | S | IU-15, IU-17 | [ ] |
| [IU-19 Tombstones retired with version pruning](#iu-19-tombstones-retired-with-version-pruning) | X | IU-15, IU-18 | [ ] |
| [IU-20 An update a person can follow](#iu-20-an-update-a-person-can-follow) | X | IU-14 | [ ] |
| [IU-21 Review rule for ownership moves](#iu-21-review-rule-for-ownership-moves) | N | IU-15 | [ ] |
| [IU-END Scoped review and promotion](#iu-end-scoped-review-and-promotion) | X | all | [ ] |
```

## Historical IU task details (not in the Release 17 queue)


### IU-0 Freeze sources and record path × OS × evidence baseline

- **Outcome:** Frozen starting identities and a baseline matrix classifying each supported path on Linux, macOS, and Windows as real, mocked, or untested.
- **Route:** N
- **Dependencies and inputs:** Start; see [inputs](inputs.md). Record exact `pre-main` heads for all three repositories, Plan 08 verified outputs and donor commits, and create-only candidate naming rule. Recover baseline evidence at task start.
- **Work:** Enumerate supported paths from this plan: newer-release update; update while Runtime runs; failed-update rollback after staging; in-app button; background job (or note proposed removal dependency); install-line repair; uninstall; real R1→candidate schema migration; Windows locked-file case; Linux without a systemd user manager; Intel macOS; Windows 11 Home, non-admin, and Defender. Mark each path/OS cell and evidence mode.
- **Baseline matrix (record at start):** Each cell is `real`, `mocked`, `none`, or a named limitation; all are TBD until evidence is collected.

  | Path | Linux | macOS | Windows |
  |---|---|---|---|
  | Fresh install | TBD | TBD | TBD |
  | Update to newer release | TBD | TBD | TBD |
  | Update while Runtime runs | TBD | TBD | TBD |
  | Rollback after post-stage failure | TBD | TBD | TBD |
  | In-app update route (if retained) | TBD | TBD | TBD |
  | Background update job (if retained) | TBD | TBD | TBD |
  | Install-line repair | TBD | TBD | TBD |
  | Uninstall | TBD | TBD | TBD |
  | Released R1→candidate schema migration | TBD | TBD | TBD |
  | Locked file during update | TBD | TBD | TBD |
  | No systemd user manager | TBD | N/A | N/A |
  | Intel Mac | N/A | TBD | N/A |
  | Windows 11 Home / non-admin / Defender | N/A | N/A | TBD |
- **Focused checks:** No product test selector specified. Record the exact existing selectors and hosted job IDs during setup; the matrix itself must distinguish real hosted evidence from mocked/unit evidence and absence.
- **Done:** Baseline matrix and exact frozen identities are recorded; source and predecessor custody is clear.

### IU-1 Consolidate update transaction and delegate routes

- **Outcome:** Install-line `--update`, in-app `astrid/installer/local_update.py`, `update_job.py`, and `app_update.py` delegate to one stage → switch `current` → restart → verify transaction, with rollback on failure; fold in or retire `custody.py`.
- **Route:** X
- **Dependencies and inputs:** IU-0; Plan 08 update step and Plan 01 I-02 file overlap. See [inputs](inputs.md).
- **Work:** Implement the single update path while preserving data and old working version on failure/refusal. Coordinate shared `cli.py` and `backend.py` changes with Plan 01; rebase whichever lands second.
- **Focused checks:** Source acceptance names existing update unit tests, expected to pass unchanged, and one shared call path. Exact selectors are TBD at setup; do not substitute broad suites.
- **Done:** Existing focused update tests pass and route inspection shows a single transaction path; evidence records `custody.py` disposition.

### IU-2 Hosted update-while-running and rollback legs on three OSes

- **Outcome:** Hosted Linux, macOS, and Windows legs update while Runtime is running and roll back after an injected failure after staging.
- **Route:** X
- **Dependencies and inputs:** IU-1; frozen candidate and matrix from IU-0.
- **Work:** Exercise both behaviors per OS. On injected failure, verify the old version remains current and healthy and user data remains intact. Include: an upgrade or update stops a busy Runtime and interrupts its in-flight task (R1 named limitation); prove the task is resumed or cleanly failed.
- **Focused checks:** Exact hosted workflow/job selectors TBD at setup; record each OS result and fault-injection point.
- **Done:** Both hosted legs pass on all three OSes, or affected matrix cells are explicitly recorded as unsupported limitations.

### IU-3 Real version update with schema migration

- **Outcome:** Previous released R1 updates to the candidate, including workspace schema migration, with data checked after restart.
- **Route:** X
- **Dependencies and inputs:** IU-1; recover the actual released R1 identity and candidate identity at setup. Plan 08 stand-in evidence alone is insufficient.
- **Work:** Run a genuine version-to-version update on Linux, macOS, and Windows; verify migrated workspace data and task state after restart.
- **Focused checks:** Exact hosted job selectors and data assertions TBD at setup.
- **Done:** Real R1→candidate hosted evidence verifies data and task intact after restart on each supported OS, or records a named limitation per matrix cell.

### IU-4 Windows locked-file handling

- **Outcome:** Windows update handles stop ordering and locked files safely.
- **Route:** X
- **Dependencies and inputs:** IU-2; Windows service behavior at `service.py` around lines 972–983 (verify current source at setup).
- **Work:** Exercise service stop ordering and a locked file during update; refuse cleanly when the file cannot be safely changed. The CI direct-windows row now uses the real user profile on hosted runners (astrid-agent #270); the old sandbox profile split the installer from the Task-Scheduler-started Runtime and hid its logs. Keep the real profile, or make the Runtime's paths profile-independent.
- **Focused checks:** Exact Windows hosted selector and lock injection mechanism TBD at setup.
- **Done:** Update succeeds or refuses in one sentence while the old version remains working and data remains intact.

### IU-5 Hosted in-app/background routes or removal

- **Outcome:** Each retained in-app update button and background-job route has hosted coverage, or redundant routes are removed under the single-entry design.
- **Route:** N
- **Dependencies and inputs:** IU-1; route inventory from IU-0.
- **Work:** Decide which of `local_update.py`, `update_job.py`, and `app_update.py` remain user-facing/necessary after consolidation; test every kept route.
- **Focused checks:** Exact hosted selectors TBD at setup; each kept route requires a pass on Linux, macOS, and Windows.
- **Done:** Every retained route has three-OS hosted evidence, or its removal is evidenced and its replacement route is covered.

### IU-6 Uninstall after R0→R1 upgrade

- **Outcome:** Uninstall after an R0→R1 upgrade follows the verified-program-path rule.
- **Route:** N
- **Dependencies and inputs:** IU-0; R0 and R1 identities from the frozen source/release records.
- **Work:** Verify R1's program label/path first, then R0's only when each path points inside its own root. Preserve refusal on ambiguity and protect user data.
- **Focused checks:** Exact hosted upgrade/uninstall selectors TBD at setup.
- **Done:** Hosted upgrade legs assert clean uninstall with the program-path rule and retained data behavior.

### IU-7 Windows R0→R1 upgrade or permanent refusal

- **Outcome:** Implement Windows R0→R1 upgrade, or record the owner's choice to keep the R1 refusal permanently.
- **Route:** X
- **Dependencies and inputs:** IU-1; Windows R0/R1 identities and current refusal behavior to be frozen at setup.
- **Work:** Owner decision is preserved: this is low priority because few R0 Windows users exist; if refusal remains, ensure it is permanent and safe.
- **Focused checks:** Exact Windows hosted selector TBD at setup; for refusal, verify it occurs before mutation and preserves old version/data.
- **Done:** Hosted Windows upgrade passes, or the permanent refusal decision and evidence are recorded.

### IU-8 Typed Agent↔Runtime control contract and dead-code retirement

- **Outcome:** Runtime CLI schema becomes the typed Agent↔Runtime control contract; retire the Runtime discovery file except as an endpoint hint and delete R0-era Agent code with no remaining callers.
- **Route:** S
- **Dependencies and inputs:** IU-1; frozen astrid-agent and astrid-runtime source identities from IU-0.
- **Work:** Define/align both sides on the typed CLI contract, preserve discovery file only as endpoint hint, and establish that deleted legacy code has no callers.
- **Focused checks:** Contract tests on both Agent and Runtime and a caller search; exact selectors TBD at setup.
- **Done:** Both contract-test evidence and no-caller evidence are recorded for removed code.

### IU-9 Platform breadth

- **Outcome:** Fresh install and update coverage addresses Linux without a systemd user manager, Intel macOS, and Windows 11 Home, non-admin users, and Defender.
- **Route:** N
- **Dependencies and inputs:** IU-2; per-OS gap matrix from IU-0. Linux fallback is identified in `service.py` around lines 110–127; verify current source at setup.
- **Work:** Exercise each named environment and classify supported versus limited behavior for fresh install and update. Add the real-Mac (self-hosted) fresh install and update smoke: it never passed during R1 (MAC-UPDATE-01..04 on astrid-agent issue #167); hosted macOS passes.
- **Focused checks:** Exact environment/hosted selectors TBD at setup.
- **Done:** Fresh install and update pass for each environment, or a named limitation is recorded for each unsupported matrix cell.

### IU-10 Captured real service-manager output in unit fakes

- **Outcome:** Unit fakes for `systemctl`, `launchctl`, and `schtasks` use captured real output.
- **Route:** N
- **Dependencies and inputs:** IU-0; capture provenance from the relevant OSes.
- **Work:** Replace synthetic output that previously missed the `=> true` versus `=> disabled` distinction, a bug hit twice in R1.
- **Focused checks:** Exact focused unit selectors TBD at setup; compare fake fixtures to captured output.
- **Done:** Captures and provenance are recorded, fakes match them, and the focused tests pass.

### IU-11 Update-test hardening (from the R1 update-test review)

- **Outcome:** The update tests share one stand-in release generator, check old-version retention by digest, and use fewer mocks.
- **Route:** N / Luna.
- **Dependencies and inputs:** IU-1. Source: the R1 update-test review.
- **Work:** Dedupe the stand-in release generator into `make_standin_release.py`; `journey_fresh_update.standin` and `windows_update_journey.py` hold copies with differing markers. Strengthen the old-version retention check: compare the old manifest digest before and after the update, not only that `version.json` exists. The gate binds `manifest_sha256` to the uploaded artifact bytes and marker. Reduce mocks in `tests/test_journey_fresh_update.py` and `tests/test_windows_fresh_update.py`.
- **Focused checks:** Exact selectors TBD at setup; the two test files above only, no broad suite.
- **Done:** One generator remains; the retention check compares digests; the gate binding is covered by a focused check; both test files use fewer mocks.

### IU-12 Windows pack-host retirement premise

- **Outcome:** The R1 fix B premise holds on Windows, and parked fix A is decided.
- **Route:** X.
- **Dependencies and inputs:** IU-0. R1 fix B (astrid-agent #283) retires an old pack-host registration when its Runtime instance has exited. It relies on Runtime services running in a Windows Job with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (astrid-runtime `runtime_protocol/platform.py`, around line 724).
- **Work:** Confirm that every Windows service launch is inside that Job, with no breakaway. Decide parked fix A: the Runtime writes the pack-host `job_drained` receipt before the installer's manager-stop callback (astrid-runtime `runtime_protocol/services.py`).
- **Focused checks:** Source inspection of each Windows service launch path; exact selectors TBD at setup.
- **Done:** Evidence lists each Windows launch path as inside the Job or a named breakaway, and fix A has a recorded decision.

### IU-13 Installer lock hand-off for schema-changing updates

- **Outcome:** An update that changes the workspace schema completes on both the direct and Pinokio paths.
- **Route:** X.
- **Dependencies and inputs:** IU-1. Found while proving Pinokio (Plan 07; astrid-agent #290). The installer holds `astrid-install.lock` for the whole update: the direct CLI holds it itself, and on Pinokio the stopped-path custody child holds it. The Runtime's `upgrade` takes the same lock without waiting (astrid-runtime `astrid_runtime/operator_upgrade.py` `_installer_mutex`, around lines 208-226) and refuses with "another installer owns the installation lifetime lock". #290 made same-schema updates skip `upgrade`, so no released update hits this yet. The first schema-changing release will.
- **Work:** Let the Runtime accept proof that its parent installer already holds the lock: an inherited lock descriptor on the direct path, and a custody lease on Pinokio, because a Windows byte-range lock cannot be handed to another process. Or have the Agent run the migration without the Runtime's own installer mutex. Do not weaken or bypass the lock.
- **Focused checks:** A stand-in release with a newer schema target updates through both paths on Linux, macOS and Windows, with the workspace preserved.
- **Done:** That stand-in update passes on all six direct and Pinokio rows.

### IU-14 Unblock: set aside managed copies of built-in packs (Release 13)

- **Outcome:** A user who signed in to Hivemind on Release 1, 9 or 10 updates to the current release by re-running the normal update, keeps Hivemind sign-in, and can still roll back.
- **Route:** X. Implemented on astrid-agent `claude/bold-keller-m2v22v` `4d9c8e447`, including the skills-sync stderr fix found by the journey.
- **Dependencies and inputs:** [Phase 2 evidence](inputs.md#phase-2-upgrade-safe-installed-state).
  - R1, R9 and R10 `astrid login` provisions a managed Hivemind *before* authenticating: an `active.hivemind` entry in `~/.local/state/astrid/default/pack-sources.json` and a checkout in `~/.local/share/astrid/packs/hivemind`.
  - From R11, Hivemind is built in, and `astrid/core/pack/ownership.py:39-45` makes the duplicate fatal. The pack host exits 1 and the installer rolls back.
  - An edited legacy checkout fails at verification (`source_setup.py:384`). A registration whose checkout was deleted fails in `custody_broker.py:2412`.
- **Work:**
  - Derive the product pack ids from what ships in the version.
  - In `active_sources`, set aside managed entries with those ids *before verification*. The custody broker's own parser does the same.
  - Sign-in keeps reading the legacy helper, and nothing writes the state file or the checkout.
- **Focused checks:**
  - Unit fixtures with an R1-shaped state: a clean, a dirty and a deleted checkout; the state is byte-identical afterwards; a non-product managed pack is still verified.
  - A macOS journey that provisions the managed Hivemind with R1's own code, then updates. It fails on R12, passes on the hotfix, and includes a forced rollback.
- **Done:** The journey passes in all three variants from R1, R9 and R10. Folded into Release 13 (owner, 12 Nov), together with IU-20's progress lines.

### IU-15 Lived-in update gate from every published release

- **Outcome:** The update gate starts from every published release, in a state that real use creates, and from a hostile home folder.
- **Route:** X.
- **Dependencies and inputs:** IU-14. The R12 matrix starts from three hand-picked releases with an empty, isolated HOME, so it could not see this incident.
- **Work:**
  - **Fixtures:** for each release in the App manifest history, build a fixture with that release's own code in a disposable HOME/XDG. It signs in (provisioning only), adds a pack, makes a project with a timeline, and keeps an App tab polling during the update. Save it once per release.
  - **Gate rows:** update from each fixture to the candidate, plus one forced rollback from each origin.
  - **Hostile-state test:** whatever is under XDG state and data (garbage, duplicates, dirty or missing checkouts, old formats), the host reaches ready with every product capability.
  - **Write-set:** record each release's write-set outside `versions/` and diff it at review.
- **Focused checks:** each new row fails against R12 for the incident fixture and passes on IU-14.
- **Done:** The gate's origin list is generated from the manifest history, and the release skill requires it.

### IU-16 Sign-in on clean installs without the legacy copy

- **Outcome:** `astrid login` works on a fresh install, and updating or rolling back never signs a user out.
- **Route:** X.
- **Dependencies and inputs:** IU-14. The R12 `auth.py:45-63` finds a helper only in a managed Hivemind checkout or on PATH. Core Hivemind ships none, and the default declarations are empty (`source_setup.py:508`).
- **Work:** Ship the helper from core Hivemind (its protocol lives in the Hivemind repository), using the same credential store as the legacy helper.
- **Focused checks:**
  - login, status and logout on a clean install;
  - a signed-in R10 fixture updates and is still signed in;
  - rollback keeps the login.
- **Done:** Those three pass on macOS and Linux.

### IU-17 One bundled-pack root, capabilities proven

- **Outcome:** An installed release scans its bundled packs once, and its capability set matches a source checkout.
- **Route:** N.
- **Dependencies and inputs:** On installed R12, 11 bundled packs are "quarantined" from `versions/<v>/a/astrid/packs/<id>` while their capabilities still register, which points to a second physical copy. `loader.packs_root()` is path-derived (`loader.py:98-99`), so a second copy makes path-based ownership unsound.
- **Work:** Find why the second root is scanned and remove it or exclude it. Compare installed and source capability sets.
- **Focused checks:** No quarantine lines for bundled packs on an installed host, and identical capability ids.
- **Done:** Both hold on macOS, Linux and Windows.

### IU-18 Nothing outside the version root is authoritative or fatal

- **Outcome:** Astrid's own code lives only inside `versions/<v>`. Anything outside it is user data or cache, and can never override a product pack or stop the host.
- **Route:** S.
- **Dependencies and inputs:**
  - IU-15 protects the refactor; IU-17 makes path-derived ownership sound.
  - Today ownership is reconstructed independently by name reservation (`discovery.py:437`), manifest arbitration (`ownership.py:39`), path ancestry (`loader.py:296`) and sign-in (`auth.py:45`).
  - About ten consumers read the managed inventory, including `loader.py`, `skills/__init__.py:29`, `scopes.py:57` and `remotion_runtime.py`.
- **Work:**
  - One admission decision, consulted by every discovery path, provisioning, the custody broker and sign-in.
  - Product pack ids are derived from the version.
  - Problems with optional inputs set that item aside: duplicate, dirty, malformed, unknown collision. Only loss of a required product component is fatal.
  - Take managed sources out of the host start path; they are vestigial since R12.
  - Do **not** rewrite `generic_host.py`, build a generic migration framework or loosen validation.
- **Focused checks:** IU-15's hostile-state test; the existing pack suites. Replace `tests/core/pack/test_inventory_review_fix.py:163` only with an assertion of the new rule, never a weaker one.
- **Done:** The hostile-state test passes, and a single admission function is the only place ownership is decided.

### IU-19 Tombstones retired with version pruning

- **Outcome:** Leftovers of older releases that Astrid can recreate are removed aggressively, without ever losing user data or breaking rollback.
- **Route:** X.
- **Dependencies and inputs:** IU-15 and IU-18. Owner direction (12 Nov): be aggressive about cleaning up redundant state; never lose projects, timelines, media, credentials or packs the user wrote.
- **Work:**
  - Keep one list of legacy product state outside `versions/`. Examples:
    - the managed Hivemind registration and checkout;
    - the stale chat command;
    - old pack-host registration and ready files;
    - the R0 workspace the R1 handoff retained, once every project is verified in the new workspace;
    - old version folders beyond the rollback target.
  - Each entry records its preservation rule (user edits and unknown content are kept; git cleanliness is not proof, because ignored files escape the digest) and which retained versions still need it.
  - Remove an entry, registration and files together, when the last version needing it is pruned. Log each removal in install.log, and list pending removals in the diagnostics download.
- **Focused checks:**
  - an update from an R10 fixture removes the legacy Hivemind only after the rollback target no longer needs it;
  - an edited copy is kept;
  - the space freed is reported.
- **Done:** Those checks pass, and an IU-15 fixture shows no unlisted product leftovers.

### IU-20 An update a person can follow

- **Outcome:** Someone watching an update knows what is happening, why it failed, and what state they are left in.
- **Route:** X, across Agent, Runtime and App.
- **Dependencies and inputs:** IU-14. Today:
  - The installer prints only "Installing Astrid." and "Starting Astrid." across about 15 phases, and prints a log path instead of the cause. The rollback receipt drops the cause (`installer/outcome.py:165-168`).
  - The App shows "Couldn't load this timeline" while the Runtime is fenced.
  - The R1-era App shows "Astrid needs repair before it can update" during any update.
  - "Last update result: Recovery needed" stays after a clean rollback.
- **Work:**
  - The installer prints one line per phase, and the failing service's safe cause in plain words, in both the terminal and the receipt. A clean rollback says so plainly, with the next step.
  - Long phases show a small animated indicator when the terminal is interactive: the owner's zigzag line that draws itself and then erases (12 Nov). Never in logs or piped output.
  - The bootstrap's first line stops saying "the first time takes a few minutes" on an update.
  - Internal notes such as "Previous chat command is unavailable…" go to the log only. Building on Agent and App `r13/installer-progress`, for Release 13.
  - The Runtime and App distinguish an update in progress, temporary fencing and abandoned recovery. The App shows one "Astrid is updating" state and holds edits.
  - The diagnostics download includes the service logs.
  - The `timeline_commit_error` name for fenced polls is corrected.
- **Focused checks:** A scripted failing update with an App tab open asserts the terminal lines, the receipt cause, the App states, and the final "back on Release N" state.
- **Done:** Those assertions pass on macOS, Linux and Windows.

### IU-21 Review rule for ownership moves

- **Outcome:** A change that moves who owns something names its old writers, current consumers and rollback needs before it merges.
- **Route:** N.
- **Dependencies and inputs:** IU-15's write-set diff makes the rule mechanical. The incident came from Hivemind moving into core on the R2–R8 line, which merged into the user line at R11 without reconciling R1, R9 and R10 state.
- **Work:** Add the rule to the review and release skills, triggered whenever the write-set diff or the product pack ids change, and always at a release-line merge.
- **Focused checks:** Doc check; the release skill cites the write-set diff.
- **Done:** The rule is in both skills.

### IU-END Scoped review and promotion

- **Outcome:** Review the exact candidate and promote it to `pre-main`.
- **Route:** X
- **Dependencies and inputs:** All IU tasks and their evidence; existing run review/publication authority.
- **Work:** Assess IU-0 matrix coverage and all named limitations, verify candidate identities, then apply only the existing review and promotion rules.
- **Focused checks:** Exact review target and permitted promotion operation recorded by the existing run; no additional suite implied.
- **Done:** Exact candidate review is complete and the authorized promotion to `pre-main` is recorded. Completion does not claim unsupported paths are covered; they remain named limitations.


## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

all IU rows are currently unchecked; preserve them. IU-0 freezes served/integrated/candidate/launcher/engine and origin facts. IU-1 traces and repairs the existing runner; inventory/fixtures for dependent rows may start alongside it, with actual transaction changes landing after its contract. IU-2/3/4/9/15 retain native/latest and actual published-origin proofs. IU-6 retains uninstall acceptance; IU-7 retains Windows R0 update or explicitly approved permanent safe refusal; IU-10 retains captured service output; IU-11 retains existing assertion hardening. IU-13 owns changed-schema migration lock transfer. IU-14/16/17/18/19/21 implement or verify selected-root, default/engine/personal-pack, credential and rollback-aware retention with P35. IU-5/8/12/20 consume P29/P30 actions and P38/P10 custody. IU-END joins every retained row and cross-plan preservation witness. No same-schema Linux pass discharges IU-13, and no invented historical integer becomes an origin. Evidence: [SC-09](../../releases/16/evidence/scoping/README.md#receipts), [ISS-01](../../releases/16/evidence/scoping/README.md#receipts), [INV-01](../../releases/16/evidence/scoping/README.md#receipts), [INV-04](../../releases/16/evidence/scoping/README.md#receipts), [AUD-01](../../releases/16/evidence/scoping/README.md#receipts).

## Release 17 issue evidence (owner, 2 Dec 2026)

- [#2587](https://github.com/banodoco/astrid-dev/issues/2587): 09-B covers the disk-space check before update staging; settle platform-aware thresholds.
- [#2582](https://github.com/banodoco/astrid-dev/issues/2582): **Must:** manifest-check work must detect incompatible pack/Agent pins, including the base motion-pack pin against the newer Agent's import check. Prove a mismatched pair fails and a compatible pair passes.
