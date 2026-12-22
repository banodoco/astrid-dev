# Plan 132 R17→R19 rebase — not bounded (generation-speed, 20 Dec 2026)

**Verdict.** The Plan 132 "R17→R19 rebase" (the Lead's 20 Dec 2026 directive,
[`#5142` comment `7892342473`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7892342473))
is **not a bounded mechanical rebase**. `release/19/main` refactored the exact
functions Plan 132 changed and already carries two of its outcomes, so replaying
the R-accepted tip `f7b2a7df` onto the R19 base is a semantic reconciliation, not
a pick-a-side merge. Recommended re-scope below.

## Facts (read-only, `banodoco/astrid-agent`)

| Ref | SHA |
| --- | --- |
| `release/19/main` = `release/19/plan-132` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `release/18/plan-132` (R-accepted tip) | `f7b2a7df340bb84edeaa973c4fc0c027251d85c2` |
| merge-base | `942cef2a0dd31aed680926fde219e3a4284698a9` (R17 tip) |

The plan-132 delta is `942cef2a..f7b2a7df`: 25 commits (12 non-merge), 24 files,
`+3595 / -198`. Applying it onto `895d7695` produces **15 conflicts across 6
files**:

- `astrid/core/execution/generic_host.py` — 3
- `astrid/packs/runpod/machine.py` — 7
- `astrid/packs/runpod/remote_placement.py` — 1
- `astrid/packs/vibecomfy/actions/run/run.py` — 2
- `tests/packs/runpod/test_deferred_reset.py` — 1 (add/add)
- `tests/test_vibecomfy_production_engine.py` — 1

## Why "pick a side" is wrong

R19 main did not sit still under the plan-132 files; it refactored them **and
already carries some CT outcomes**:

- **CT-3 (`run.py`, no second copy) is already on R19** in a newer form: a
  `check_destination()` helper plus a deferred `source.replace` in an `ExitStack`
  with rollback (`run.py` ~363-422). Plan-132's inline `is_symlink()` +
  `source.replace` is the older, narrower version. → take **ours**.
- **CT-6 (settle-then-reset / deferred cleanup) is already on R19**, moved to
  `astrid/core/execution/machine_host.py` (`defer_cleanup`, lines 217-220) and
  `astrid/packs/runpod/machine.py::defer_cleanup` (line 696), with the release
  path's `_register_cleanup(finalize)` deferred mechanism. Plan-132's inline
  `generic_host.py` version is the older form. → take **ours**.
- `_run_machine_job_in_scope` on R19 **delegates** to
  `machine_host.run_machine_job_in_scope`; the plan-132 side still edits the old
  inline body. The two bodies do not overlap line-for-line, so the conflict is a
  structure clash, not an edit clash.

R19 `machine.py::_start` also uses a **different transport**:
`job.worker_document()` + an `admission` digest block (`WORKER_DIGEST_ENV`,
4 hits on R19, 0 on plan-132), where plan-132 ships a `tar -xf` handoff archive
plus `input_cache_command(...)`.

## Plan-132 deltas genuinely ABSENT from R19 main

| CT outcome | Marker | R19 main | plan-132 |
| --- | --- | --- | --- |
| CT-2 custody record | `not_fetched` | 0 | 2 |
| CT-5 attestation stamp | `astrid/packs/runpod/attestation.py` | file missing | present |
| CT-10 content-named input reuse | `reuse_inputs` / `input_cache_command` | 0 | 2 |

So the rebase must **re-derive CT-2, CT-5 and CT-10 on R19's
`worker_document`/`admission` architecture** and **drop CT-3 and CT-6** (R19
already supersedes them). None of that is a conflict-resolution pick.

## Recommendation

1. Treat the Plan 132 R17→R19 rebase as an **`X` card** ("re-apply the missing
   Plan 132 CT outcomes on the R19 base"), not as a merge/`rebase --onto` of
   `f7b2a7df`. Scope it to CT-2 (`not_fetched`), CT-5 (`attestation.py`), and
   CT-10 (`reuse_inputs`) against `release/19/plan-132 @ 895d7695`.
2. Do **not** merge `release/18/plan-132` wholesale: taking `theirs` anywhere in
   `generic_host.py` / `machine.py` / `run.py` would revert R19's refactor.
3. The CPU inventory in `plans/132-faster-cloud-takes/tasks.md` remains the
   proof for whichever card does this; re-check every path against `895d7695`
   first (the plan's own test-inventory note requires this).

## Environment

- `astrid-agent` clone: `~/astrid/astrid-agent` (blobless); worktree
  `~/astrid/wt132` on `task/132/rebase-r19` (aborted merge, tree clean).
- Self-serve test venv: `bash scripts/worker-env/agent-setup.sh` builds
  `~/astrid/wt132.env/venv` (Python 3.13, `uv`, `-e .[dev]` + pinned Runtime,
  VibeComfy, runpod-lifecycle). Result recorded in the lane STATUS.
