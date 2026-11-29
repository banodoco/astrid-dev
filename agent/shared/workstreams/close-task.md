---
description: Close one task between its READY-PROOF and the next dispatch: check it is done, make its evidence durable, merge and record it, clean up after it, and hand on.
---

# close a task

## When to use

Every time a worker's task comes back READY-PROOF, before the next unit is dispatched. Whoever merges tasks into the plan branch runs it: the plan's manager where it merges (the H3 lane), the orchestrator where it does (the dependable lane), and outside a lane the plan's accountable agent.

## Outcome

The task is merged on evidence anyone can read, its record is complete, nothing it made is left behind, and the units it unblocks are moving.

## Inputs

The task's card in `tasks.md`, the worker's READY-PROOF, the reviewer's verdict if the card's route needs one ([review](../../roles/manager/review.md)), the plan branch's head, and the worker's worktree and scratch folders.

## Procedure

Run the six steps below in order. A step that fails stops the close: the task goes back to its author or to a review round, and nothing is merged.

## Completion

The MERGED post ends with the `closed:` line, the plan branch holds the merge, the task branch and the worker's folders are gone, and the next unit is dispatched or its wait is named.

This page is the one home for closing a task. The [pipeline](../pipeline.md#branches-and-pull-requests) says how branches merge; [who proves what](../pipeline.md#who-proves-what) says which proof each level runs; the [review workstream](../../roles/manager/review.md) says when an ACCEPT is needed. This page puts them in order.

## Steps

1. **Check it is done.**
   - Read the diff against the card's outcome.
   - Every changed file is inside the card's Scope or an admitted adjacent edit ([what each level decides](../run-contract.md#who-answers-for-a-run)).
   - No test is weakened, skipped or deleted, and no assertion changes without its card or ruling saying so.
2. **Validate the evidence.**
   - READY-PROOF names the repository, branch, SHA, tests run (with the CI run id, or "not run" and why) and `claims left:`.
   - If the card's route needs a review, the reviewer's own ACCEPT post is on the board, for this head.
   - The reviewed tree equals the tree you will merge (`git rev-parse <sha>^{tree}`). If it differs, run the next review round, not a merge.
3. **Make the evidence durable.** Every claim cites something another session can read: a CI run id, or the counts and failing ids pasted into the post. A path inside your container is never the only evidence: logs that back a reported count go into a CI run or into the post before the folder is deleted.
4. **Merge and record.**
   - Merge with `--no-ff` in a scratch worktree, run the task's focused proof on the merged tree, push, and post MERGED with the merge SHA, its tree, the proof's run id, the review link and `claims left:`.
   - The task's `tasks.md` row gets its tick, its `claims left:` and any kept review findings, in the next progress PR.
5. **Clean up.**
   - Delete the remote task branch, and any scratch branch made for this task.
   - Remove the worker's worktree, its environment folder (`<worktree>.env`), and the scratch merge and proof folders.
   - Once step 3 has copied what they back, delete the local logs.
   - Check the disk before the next dispatch. If less than a fifth of the session's allowance is free, clean further first; a full disk loses evidence and stalls every unit.
6. **Hand on.** Find the rows whose Depends this merge completes, dispatch the next one, and name any that still wait, with what they wait on, in the next STATUS.

## The closed line

The MERGED post's last line shows the steps ran:

```text
closed: proof <run id>, review <post id or "not needed: route N">, tree matches, claims left: <none or list>, branch deleted, worktree removed
```

A MERGED post without it is a task that was not closed. The Lead's health check counts them.

## Limits

- It closes one task. A plan closes by its review rows and its plan PR ([pipeline](../pipeline.md#branches-and-pull-requests)).
- It deletes only what this task made, never a shared clone, another task's worktree, or a branch someone else may still push.
