# Round 0: a warm remote H3 take (8 December 2026)

[Plan](../../plan.md) · [Inputs](../../inputs.md) · [Tasks](../../tasks.md) · [Costs](../../costs.md)

**Source:** [issue #3637](https://github.com/banodoco/astrid-dev/issues/3637) (the measurement and the profiling guide) and its [plan comment](https://github.com/banodoco/astrid-dev/issues/3637#issuecomment-7524466577) (three read-only code investigations of the same day, with the ranked changes). This file restates both against Plan 54's task ids. Nothing here is implemented.

**Setup:**
- Astrid install version `f948327b3f89`.
- One claimed RunPod RTX 5090; remote jobs in the default `align` mode.
- 45 finished H3 takes of 3 to 5 seconds, of mixed kinds (K, R and bridge takes from one project's retakes).

**Files in this folder:**
- [`prof.py`](prof.py): the tracer. It reads only what the Runtime already records (`tasks show --json` → `result.machine.timing`, and the host's `service-pack-host.log`), so it costs nothing to run each round.
- [`rows-2026-12-08.json`](rows-2026-12-08.json): one row of phase seconds per take.
- [`tasks-2026-12-08.txt`](tasks-2026-12-08.txt): the take names and task ids.

## Result

**A warm take costs about 290 seconds, not counting queue wait. The GPU samples for 36 seconds of it (median), which is 12 per cent.** `prof.py summary rows-2026-12-08.json` gives 41 warm and 4 cold takes (cold means prep of 60 s or more), a warm median of 292 s excluding admit, and a sampling share of 0.12.

| Phase | Warm median (p90), s | Cold median, s | What runs (every job) |
| --- | ---: | ---: | --- |
| admit | 99 (510) | 18 | Mostly queue wait behind the previous take. The host's own part is about 10 s: three RunPod REST calls (one lists all pods) and a digest of the local source tree |
| prep | 12 (14) | 579 | A cold `engines status` on the pod (about 6 s) and the install receipt fetched. Cold: machine setup |
| handoff | 43 (62) | 40 | About 12 small files (450 KB in all), each an upload, a PUT, a verify, a GET and a separate `sha256sum` exec: about 3.4 s and 76 requests in all |
| pod_start | 18 (26) | 22 | Unpack the selection, a cold `astrid generate list --json`, an entry-check Python run, a cold `astrid generate` |
| pod_prepare | 14 (21) | 14 | The H3 build hook: stage and load the workflow twice, a `runtime_inspect` subprocess, `judge_declarations`. Not timed inside |
| align | 15 (28) | 156 | pip bootstrap, node restore, `prepare --deps sync` (no change), doctor; verification runs twice; each step its own Python process |
| run | 36 (81) | 64 | The ComfyUI prompt. The sampler is about 19 s (8 steps at 2.5 s/it); the rest moves a 26 GB text encoder and a 20 GB model in and out of VRAM |
| finalize | 36 (65) | 37 | H3 compose writes a lossless master; delivery verification runs twice; the regional mask-preservation check compares pixels one at a time in Python; five cold Python processes declare logs. Up to 105 s on masked edits |
| collect | 94 (144) | 94 | Every file in `out/`: 69 files, 45 MB, one of them the take, each in sequential 1 MiB base64 chunks of one HTTPS request each (about 1 s): 109 requests. Then `engines status` again (about 10 s) |
| release | 13 (16) | 13 | Reset the pod's runtime database and restart it; the task settles only after this |

The small phases (`done_to_end`, `to_collect`, `tail`) are 0 to 1 s each. The phases sum to the wall time apart from a few seconds of poll lag.

**A fresh machine** adds about 580 s of setup and about 150 s to its first align: about 17 minutes for the first take, plus the claim.

**Already fine:** ComfyUI is reused between jobs (1.1 s); model files are not re-hashed (0.07 s); Comfy Kitchen attention is on.

**Rented path against any placement:**

| Where | Phases | Warm seconds |
| --- | --- | ---: |
| The RunPod route only | admit's liveness calls, handoff, collect, release | about 160 |
| Any placement, a local GPU included | pod_start, pod_prepare, align, finalize, prep's `engines status` | about 90 |
| The model | run | 36 |

This is the same pattern as the 14 November image job in [inputs.md](../../inputs.md#planning-evidence) (242 s for 2.9 s in ComfyUI), now on a video take with a larger output.

## What is not timed yet

From reading the code; each is a place for SP-1's shared meter.
- Pod progress keeps only its latest phase and no pod-side time; phases are stamped at the controller's next poll, so `start_engine` is never seen. VibeComfy's `progress.py` could append `{phase, at}` entries.
- Each upload, the selection build and `job_start` inside `astrid/packs/runpod/machine.py` `_start`.
- The shell steps of `generation_command`: flock, untar, `generate list`, the entry check.
- Inside pod prepare: the H3 build, `judge_declarations`, `_guard_runtime`.
- Each align step (pip bootstrap, node restore, dependency sync, doctor), in `_keep_step_output`.
- Inside finalize: `compose_candidate`, `verify_candidate` and the mask check apart; `finish_command`'s five Python processes.
- Bytes and seconds per file in `_fetch_verified`.
- The post-fetch `_checkpoint_installed`.
- In release: the reset apart from settling the task.

## Ranked changes, mapped to Plan 54

Seconds are arithmetic on the phases above; "inferred" marks estimates. Line numbers were read in the installed copy of `f948327b3f89` (`astrid/` in astrid-agent); re-check them at dispatch.

| # | Change | Saves per warm take | Pod-agent change | Plan 54 home |
| --- | --- | --- | --- | --- |
| 1 | Fetch the result manifest first, then only what it lists (`astrid/core/_shared/result_manifest.py:624` already harvests only those, about 15 small files), as one pod-built archive; no duplicate copy of the take (`astrid/packs/vibecomfy/actions/run/run.py:373`, `shutil.copy2`) | about 55 to 60 s | no | the archive and one exchange: SP-4; the selection: new SP-36; the duplicate copy: new SP-37; merge after SP-35 |
| 2 | One upload archive; no `sha256sum` exec per file (`astrid/packs/runpod/remote_placement.py:1054` `_put_checked`; the pod agent already checks each upload's digest); no separate `mkdir` exec (`machine.py:866`) | about 37 s | no | SP-4 |
| 3 | Attestation stamp (decision D2): after a successful align the pod records the manifest digest, receipt sha and engine owner id; on a warm lease `check` replaces `align`, the claim-time and post-job `engines status` become a cheap compare, and `generate list` and the entry check go | about 35 s | no | SP-22 (attestation and the post-job checkpoint), SP-3, SP-5, SP-18, SP-19, SP-27; see below |
| 4 | Vectorise the regional mask-preservation check (`astrid/packs/h3_av/shared/compose.py:780` `_verify_spatial_mask_complement`, the per-pixel loops at about 866 to 890) as `_verify_occurrence_delivery` (`compose.py:1970`) already does; masked edits only. About 2 s in numpy with the same result and the same first-failing-pixel message (benchmarked by the investigation) | about 40 to 55 s on masked edits | no | new SP-38 |
| 5 | Settle the task first, then reset in the background while the next job is admitted | about 13 s | no | SP-6, SP-2 |
| 6 | Verify delivery once per job, the second pass reusing the first by the candidate's digest; one Python process for the logs instead of five | about 5 to 15 s (inferred), and about 2 s | no | SP-14; the log processes: SP-3 |
| 7 | Parallel range reads on one kept-alive connection; raise the pod agent's 1 MiB raw `/files` cap and allow it during a job | about 15 to 20 s (inferred) | yes | SP-8, SP-4 |
| 8 | Poll the pod in one request at a 1 s interval | about 3 s; 150 requests become 40 | yes | SP-4 (its scope has the poll); SP-13 is ComfyUI's history poll, not this one |
| 9 | One liveness call per job; the source digest at admit not recomputed | about 6 s | no | SP-7; the digest: new SP-40 |
| 10 | Inputs named by content on the rented handoff, so a still reused across takes is not uploaded again | about 3 s per reused still | no | new SP-39 (SP-12 is the same idea at ComfyUI's input folder) |
| 11 | Stage the next job's inputs while the current one runs | about 3 to 5 s more | no | SP-2 (a second admission while one runs), SP-22, SP-4: a custody design |

**Totals (inferred from the phases):** 1, 2, 3 and 5, all on the Agent side with no pod-agent re-pin, take a warm take from about 290 s to about 150 s; with 4, 6 and 9, about 130 s on masked edits; with 7, 8 and 11, about 100 s. What remains is the run (36 s) and about 30 to 40 s of transfer and checks the investigation judged necessary. That is still far above this plan's goal of model time plus 5 s, which needs the resident execution of Phase 1.

**Corrections to the source's mapping.** The guide put align under SP-9; SP-9 is the workflow-scoped ComfyUI check, so align's cost is filed under D2's stamp, SP-18 (node receipt) and SP-19 (one audit). The plan comment put item 8 under SP-13; see the table. The guide gives the lossless master as 42 MB and the comment gives the take as 23 MB copied twice; per-file bytes are among the untimed items above, so the first round with SP-1 settles which.

**Every change keeps the custody chain:** the pod-printed manifest digest equals the downloaded manifest; every fetched file matches its digest and size; the evidence namespaces stay whole; `terminal["machine"]` keeps the manifest sha and the file list, with each skipped file recorded as `not_fetched` with its digest.

## The attestation stamp and D2

Owner decision [D2](../../inputs.md#owner-decisions) (14 November 2026) approved a warm attestation: the first job on a claim verifies fully, later jobs with the same requirements skip re-verification, and anything changed re-verifies. **It is approved and not built.** Release 13's card for it failed review: it tried to prove nothing had changed by inventorying everything the engine could import, each review widened the inventory, and a hit cost 26 to 31 s ([inputs.md](../../inputs.md#planning-evidence), "Why two Release 13 speed cards failed review").

What exists today: the install receipt (receipt sha, recipe digest), which each job writes and the lease journal keeps. It is compared against a fresh `engines status`, never used to skip one.

What the stamp adds: a pod-side record, written after a successful align, of the manifest digest, the receipt sha and the engine owner id. A node install, a pod restart, a new requirement, an engine restart or a changed model witness voids it. That answers the review finding that dependency sync and node restore can change packages under a live engine: either voids the stamp. Round 0 prices it at about 35 s per warm take (align, `generate list`, the entry check, and the claim-time and post-job `engines status`).

## The reset

The per-job reset is Plan 32 T5f, "a warm pod keeps no job's data". The pod belongs to one account and is destroyed at release, so within a lease it separates one job from the next, not one tenant from another. Skipping it needs the five requirements in [inputs.md](../../inputs.md#planning-evidence); deferring it until after settlement does not.

## The model's own time

Separate from overhead, each needing a quality check; tracked under the angles in [inputs.md](../../inputs.md#angles-to-explore):
- fewer steps: a 4-step turbo LoRA at 5 steps, against 8 with the Pika turbo LoRA today (a request setting);
- Sage attention instead of Comfy Kitchen (a custom node);
- PyTorch compile back on (the recipe passes `--disable-comfy-compiler` on purpose).

## How to run a round

1. Record the install version, the machine id and GPU, warm or cold, the align mode, and each take's length and kind.
2. Keep the task ids as `name task_id` lines (the take driver writes them to its `run-*.out`).
3. With the install's environment loaded and `ASTRID_HOME` set to the install folder: `python3 prof.py table tasks.txt --json rows.json`, then `python3 prof.py summary rows.json`. Subtract queue wait: a large admit is waiting behind the previous job.
4. For one typical task, `python3 prof.py requests TASK_ID` counts the HTTP requests to the pod per phase from `service-pack-host.log`.
5. Inside the pod job: `run-astrid tasks logs TASK_ID`, or the realm store's `logs/run.json`, for execute, collect, `engine_start_or_reuse` and `verify_models`; `engine.log` for the prompt total and the sampler's s/it.
6. Check that the phases sum to the total.
7. After any speed fix, check the takes are unchanged: frame count and audio length, and the take's bytes for a pure transport change.

`prof.py` is also a candidate driver for the remote-generation scenario of [Plan 85](../../../85-one-place-to-measure/plan.md); that is Plan 85's choice.
