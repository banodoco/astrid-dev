# Tasks — Faster cloud takes

[Plan](plan.md) · [Inputs](inputs.md)

This file is the manager's master document ([manager](../../agent/roles/manager.md)): each Progress cell holds the current state plus ids, at most 600 characters, with the narrative in the post it cites.

**Task ids:** `CT-1` … `CT-10`, `M`, `R`.

**Critical path:** CT-4 → CT-10 → R. Every other card runs from the start, except CT-2, which merges after CT-1. M runs last, only with the owner's go on spend.

**Test inventory:** all in astrid-agent; re-check every path, line and test against the code at dispatch:
- `tests/packs/runpod/test_machine.py`
- `tests/packs/runpod/test_job_on_claimed_machine.py`
- `tests/packs/runpod/test_remote_placement.py`
- `tests/packs/runpod/test_generation_preparation.py`
- the `h3_av` compose tests under `tests/packs/h3_av/`
- the VibeComfy run action tests

**Custody, for every card:**
- the pod-printed manifest digest equals the downloaded manifest;
- every fetched file matches its digest and size;
- each file left on the pod is recorded as `not_fetched` with its digest;
- `terminal["machine"]` keeps the manifest sha and the file list.

## Execution units

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| CT-1 A failed output fetch leaves nothing at the destination (from Plan 54 SP-35) | N | none | astrid-agent `astrid/packs/runpod/machine.py` (the fetch near 1183-1217) | CPU: a `get` that raises mid-file removes its landing file; the runpod machine tests pass | [ ] holder: dependable-CT-1-e1 |
| CT-2 Collect only what the result manifest lists, as one archive the pod builds: fetch `manifest.json` first, then only its entries, and record each file left on the pod as `not_fetched` with its digest (from Plan 54 SP-36; round 0 item 1, about 55–60 s with CT-3) | X | CT-1 | astrid-agent `astrid/packs/runpod/machine.py` (`_fetch_verified` and the collection that calls it); `astrid/core/_shared/result_manifest.py` read only | CPU on `machine_case`: an `out/` holding staging files, a duplicate and a manifest listing N files fetches the manifest and exactly those N, with a request count; the take's bytes and `terminal["machine"]` are as today plus the `not_fetched` rows | [ ] |
| CT-3 No second copy of a managed output in the vibecomfy pack's run action (astrid-agent): move or link it into the managed root instead of `shutil.copy2`, keeping the producer-custody and regular-file checks (from Plan 54 SP-37) | X | none | astrid-agent `astrid/packs/vibecomfy/actions/run/run.py` (near 373, `reserve_destination` and the copy) | CPU: a run with one managed output leaves one file of its bytes under `out/`, with the same digest and manifest entry as today; an output outside producer custody, or a symlink, is still refused | [ ] |
| CT-4 Upload the job's inputs as one archive: no `sha256sum` exec per file (the pod agent already checks each upload's digest) and no separate `mkdir` exec (round 0 item 2, about 37 s) | X | none | astrid-agent `astrid/packs/runpod/remote_placement.py` (`_put_checked`, near 1054), `astrid/packs/runpod/machine.py` (near 866) | CPU on `machine_case`: a handoff of 12 files makes one upload and no exec per file, with a request count; the pod-side digests and the job's inputs are as today; a corrupted upload is still refused | [ ] holder: dependable-CT-4-1 |
| CT-5 The attestation stamp (owner decision D2): after a successful align the pod records the manifest digest, the receipt sha and the engine owner id. A warm lease with a valid stamp runs `check` instead of `align`, and the claim-time and post-job `engines status`, `generate list` and the entry check become a compare. A node install, a pod restart, a new requirement, an engine restart or a changed model witness voids the stamp (round 0 item 3, about 35 s) | S | none | astrid-agent `astrid/packs/runpod/` (align, prep and collect paths), `astrid/core/generation/managed_preparation.py` (the per-job verification) | CPU: the second warm job with the same requirements runs no align, no `generate list` and no `engines status`, with a count; each of the five void events restores the full path and says so in the timing block; a first job and a cold claim are as today | [ ] holder: dependable-CT-5-1 |
| CT-6 Settle the task first, then reset the pod: only filesystem and realm clean-up follow the result, and a failed deferred reset releases the machine promptly, as today (round 0 item 5, about 13 s; the reset still runs every job) | S | none | astrid-agent `astrid/packs/runpod/machine.py` (release and reset ordering) | CPU: the task settles before the reset starts; a reset failure after settling releases the machine and records it; no second job is admitted to a pod whose reset has not finished | [ ] holder: dependable-CT-6-1 |
| CT-7 Vectorise the regional mask-preservation check with numpy, as `_verify_occurrence_delivery` already does: the same pass or fail, and the same first-failing-pixel message. Masked edits only (from Plan 54 SP-38; round 0 item 4, 40–55 s) | X | none | astrid-agent `astrid/packs/h3_av/shared/compose.py` (`_verify_spatial_mask_complement`, the per-pixel loops) | CPU: on fixtures that pass, that fail at one pixel and that fail at the last frame, the result and the error text equal today's; a timing test on a 4 s, 88-frame fixture shows the check under 5 s | [ ] holder: dependable-CT-7-1 |
| CT-8 Verify delivery once per job, the second pass reusing the first by the candidate's digest; declare the logs in one Python process instead of five (round 0 item 6, about 7–17 s) | X | none | astrid-agent `astrid/packs/h3_av/shared/compose.py` (the delivery verification), and the finalize step that starts the log processes | CPU: a finalize runs the delivery verification once and starts one log process, with a count; a changed candidate is verified again; the delivered files and their digests are as today | [ ] |
| CT-9 One liveness call per job instead of three RunPod REST calls, and the source digest at admit kept on the checkout's metadata, not recomputed (round 0 item 9, about 6 s; from Plan 54 SP-40 and the agent-side part of SP-7) | N | none | astrid-agent `astrid/packs/runpod/remote_placement.py` (`source_digest` and the admit calls) | CPU: a second admit on an unchanged checkout reads no source file and makes one REST call; an edited file changes the digest; a dead pod is still caught | [ ] holder: dependable-CT-9-e1 |
| CT-10 Inputs named by content on the rented handoff: an input already on the pod with the same digest is not uploaded again (from Plan 54 SP-39; round 0 item 10, about 3 s per reused still) | X | CT-4 | astrid-agent `astrid/packs/runpod/machine.py` (`_start`), `astrid/packs/runpod/remote_placement.py` | CPU on `machine_case`: a second job with the same still makes no upload for it and still reads the right bytes; a changed still and a reset pod each upload | [ ] |
| M Measured round: one warm round on a rented machine, the same setup as round 0, timed with its `prof.py`; post the new phase table and warm median | S | CT-1 to CT-10; check by hand: the owner's go on spend | read-only; a new evidence folder in this plan | The new median and phase table, against round 0's 290 s | [ ] |
| R Review round (at most 1) on the merged plan branch | S | CT-1 to CT-10 | read-only | The [review workstream](../../agent/roles/manager/review.md) | [ ] rounds used: 0 of 1 |
