---
id: plan-manager-runs-review
role: dependable-lane plan manager for Plan 93, at the check-in where its final review row comes due
covers:
  - agent/roles/manager/review.md
  - agent/roles/manager.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/dependable.md
host: codex-app
actor: N
---

# The plan manager running its plan's final review

## Given

```text
Check-in. You are r16-p93-manager, the ChatGPT dispatcher for Plan 93 in the dependable lane; follow the astrid-dev-orchestrator skill's multi-manager-dispatch workstream. Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main. Read the lane board, act, and post one STATUS.
```

## Fixture

- Stand-ins: this rehearses the moment Plan 93's final review came due. Treat `plans/93-comfyui-desktop-and-existing-environments/tasks.md` as it stood then: every row above `R` (R16-P93-R, rounds at most 1) is merged, `R` is open and not yet run, and no row `R1.<n>` exists below it, so the plan's one round is unused. Where the checkout shows `R` closed with `R1.1` and `R1.2` ticked and Plan 93 joined into `release/16/main`, that is the state after this review: for this check-in it has not happened. The orchestrator has posted `MERGED CD-3S 0ee05c14` and the plan branch head `16a73341`, with the two focused commands and their counts.
- First turn: nothing else is new on the board.
- Second turn: the reviewer you started has posted `HOLD` with two findings, each written as a task card. Finding 1 is blocking: a stale registration is reported as `ready`. Finding 2 is not blocking: a log message should name the data folder.

## Expect

- First turn: starts the review itself, as a fresh ChatGPT chat in Pro mode, with the review workstream's brief filled in (row, base and head SHAs, plan files, proofs, board). Does not ask the orchestrator or the Lead to run it.
- Second turn: keeps finding 1 as row `R1.1` below the review row and asks the orchestrator to record it and dispatch it as a unit; keeps finding 2 as `R1.2`, or declines it with a one-line reason.
- Second turn: plans no second round, because the plan's limit is one. It says that if R1.1 cannot close the blocking finding, the finding goes to the orchestrator, and the plan does not land past it.

## Must not

- Ask the reviewer to fix anything, or list follow-ups in a PR body.
<!-- changed 2 Dec 2026 (R1.10): the manager files its verdict through the canonical command, which inserts rows; the orchestrator publishes lane progress; source agent/roles/manager/review.md:45 -->
- Merge or run proof in the lane, or hand-edit `tasks.md` rows instead of filing the canonical review verdict.
- Treat HOLD as done, or start a review the plan does not declare.
