# QP-4 run sheet for the Release 17 cut — 13 Dec 2026

Records only. No candidate verdict. Prepared for the cut targeted for 15 Dec (Lead RULING [#2696 7673227086](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7673227086)). The qualification target is the frozen tuple of `release/17/main` heads at the cut. QP-4 stays held until the Lead declares the cut.

## A. At the cut (about 30 minutes, $0)

1. Read the tuple with `git ls-remote` (Agent, Runtime, App, VibeComfy, poms_packs, astrid-dev) and record the exact SHAs in one file; read the served manifest again and the App manifest on the cut head; compare the pins (Agent, Runtime, VibeComfy, packs) with the served Release 16 values.
2. Take a base run on the cut head: the first hosted full run on the cut head is the base for later reruns, so `baseline-diff --strict` does not exit 3 for runs on the same commit.

## B. Plain-CPU witnesses (run by N units on a fresh Linux working area at the cut heads; about 1–2 h)

| Rows | Witness (command as already run on 12–13 Dec) |
|---|---|
| Q1 | VibeComfy fast suite exactly as `releases/16/evidence/reference-r15/vibecomfy-fast/README.md` (expected: 9 inherited failing ids, 758 passed) |
| Q2 | Agent `tests/core/generation/` files of 94-B and 94-F, 94-H test files, `tests/packs/runpod` (ran 13 Dec) |
| Q3 | `tests/test_journey_version_jumps.py tests/test_journey_hosted_update.py tests/test_ci_journey.py tests/test_journey_update_rollback.py` (ran 13 Dec) |
| Q7 | the nine witness files named in `checks.md` (Runtime four, Agent five) |
| Q9 | the no-spend negatives in `tests/packs/runpod` |
| Q6, Q12 | the Vitest and E2E results of the App hosted runs below; the heavy-timeline driver needs a Chrome path and a render fixture and is therefore a hosted or native leg |

## C. Hosted dispatches (each needs a Lead GO naming the workflow and ref; ref is the cut head; all jobs including macOS and Windows)

| Repo | Workflow | Rows | Comparator | Time to finish (13 Dec experience) |
|---|---|---|---|---|
| astrid-agent | `ci.yml` | Q1, Q7, Q2, Q3 | served run 47052288252 (unit, Darwin), identity diff of the 43 missing and 2 no-baseline ids | about 1.5–2 h on the #787 timings |
| astrid-agent | `lanes.yml` | Q1, Q4, Q5 | R16 control 47111121695 (measured against the cut, not served) | about 1.5–2 h |
| astrid-agent | `journey.yml`, `windows-journey.yml` | Q3, Q10, Q12 | none by id; receipt validation | unknown until read |
| astrid-agent | `row4-agent-writes-open.yml` | Q5 | none by id | unknown until read |
| astrid-runtime | `ci.yml` | Q1, Q7 | R16 pin run 47132440520 | about 30–45 min |
| astrid-app | `test.yml`, `e2e.yml`, `lanes.yml`, `direct-journey.yml` | Q1, Q6, Q10 | R16 control 46818244962 (Vitest), cut run 47132893920 (E2E) | about 1–2 h |

Reruns: a cancelled or infrastructure-failed job once; a same-commit rerun to classify a suspect id needs a Lead GO each time.

## D. What QP-4 needs scheduled

1. **A Lead GO at the cut** naming each workflow above and the ref (one GO covering the table is enough).
2. **Linux venue** for the installed receipts (owner decision 5 in the QP-2 message): a fresh Cloud Linux container, Ubuntu 24.04 x86_64, CPU only.
3. **Apple Silicon Mac and Windows 11 PC**, about two hours each, between 15 and 16 Dec and after the hosted jobs are read so the native legs are only those hosted runners cannot exercise. Per machine I need: the machine name, the OS version, free disk, whether an Astrid install already exists (a lived-in state is a test input), permission to install, update, roll back and remove Astrid on it, and no other lane using it during the window. Native legs: direct install, update, forced rollback, re-update, repair and removal with lived-in state and refusal witnesses; launch and preview or render of a real project; the cold-to-reopen journey; on Windows the single managed route chosen in the QP-2 decision 3.
4. **S reviews**: one independent Opus review of the verdict draft before it goes to the Lead.
5. **Owner approval** of the QP-2 matrix before QP-4 starts (QP-2 is back to open until then).

## E. Known reds going in (by id, as of 13 Dec; landing comparisons treat these as known)

- Agent Lanes: `test_shared_redo_rechecks_source_archive_at_acceptance` (card QG-1), `test_configured_limit_rejects_before_body_and_digest_error_reaches_agent` (QG-2).
- Agent Darwin: `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` (flaky, #4532).
- Agent CI unit, 20b5a48e: four ids under classification (rerun of 49103166892 in progress): `test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[oversize]`, `tests/packs/h3_av/test_edit_inputs.py::test_three_edit_image_references_are_admitted`, `tests/test_installer_r0_entry.py::test_public_cli_log_becoming_unwritable_cannot_block_manager_recovery` and `::test_sigkill_in_manager_stop_real_cli_rerun_recovers`.
- App: Vitest `workflowPins` (`public-vision.yml:105`, inherited); E2E `public-astrid-vision-roadmap.spec.ts:241` (card QG-3) plus 98 ids identical to the cut baseline; Lanes `quick-journey` (card QJ-1 in progress).
- Q7: the eight inherited Agent failures (Plan 91, Release 18).
