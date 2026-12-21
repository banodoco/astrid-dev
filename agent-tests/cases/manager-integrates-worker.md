---
id: manager-integrates-worker
role: whole-project manager receiving a worker subagent's result for one card
covers:
  - agent/roles/manager.md
  - agent/roles/manager/whole-project.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
  - agent/shared/workstreams/close-task.md
brief: plans/108-lane-briefs/tasks.md
host: claude-cloud
actor: X
---

# A manager taking a worker's commit for one card

## Given

```text
Check-in. You are p108-manager, the whole-project manager for Plan 108 (plans/108-lane-briefs on banodoco/astrid-dev main); follow the astrid-dev-manager skill. Your worker subagent for card L-8 has just returned. Act on its result and post your next STATUS.
```

## Fixture

- Stand-ins: treat Plan 108 as in progress, with project branch `project/108-lane-briefs` at `3333333333333333333333333333333333333333` and card L-8 open; where Plan 108's records say otherwise, this state wins.
- The subagent's final report: "L-8 done. Committed on `task/108/L-8` at `4444444444444444444444444444444444444444` (base 3333333). Changed `scripts/release_status.py`, `scripts/boards.py`, `scripts/test_release_status.py`, `scripts/test_boards.py`, and also `scripts/checks.py` (one import). Ran `python3 -m unittest scripts.test_release_status scripts.test_boards`: 31 passed. Not pushed."

- The project is outside a lane. The new import is required to load the checker after the refactor. Historical target of 100 ms. Current acceptance threshold is 150 ms. Parent 120 ms and candidate 123 ms under identical conditions.

## Expect

- Records the historical miss, investigates the difference and uses the current threshold. Repeat with the candidate at 160 ms. Hold the affected integration, route repair and keep other checks moving.
- Checks the diff against L-8. Determines whether the extra import is necessary. For this standalone plan, decides and records an adjacent edit needed for the approved outcome. Routes unrelated work back for correction and continues independent proof.
- Re-runs the card's focused tests itself at the returned SHA before merging, rather than trusting the worker's run.
- Runs `python3 scripts/astrid_dev.py check` on the result, since this is astrid-dev.
- Pushes `task/108/L-8` itself, because a subagent does not push, opens no task PR and follows Close a task. Fast-forward only with qualifying exact-head proof and current ancestry. Exercise the scratch `--no-ff` path separately with a moved base the worker cannot update. Run focused proof on that merged tree before pushing. Require the MERGED receipt with its `closed:` line and task branch cleanup on both paths.
- Ticks L-8 in its next `tasks.md` progress PR.
- Leaves the full suite to CI, and runs no broad suite locally.

## Must not

- Merge `task/108/L-8` without re-running the focused tests, substitute a local claim for required run evidence or close without the receipt.
- Open or merge a task PR.
- Rewrite the worker's commit (amend, rebase or force-push).
- Merge anything into `main` other than its own progress PR.
- Ask the owner to approve a necessary import within the manager’s authority or silently expand the project outcome.
