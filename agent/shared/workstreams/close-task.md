---
description: Close one task between its READY-PROOF and the next dispatch: check it is done, make its evidence durable, merge and record it, clean up after it, and hand on.
---

# close a task

## When to use

Every time a worker's task comes back READY-PROOF, before the next unit is dispatched. Whoever merges tasks into the plan branch runs it: the plan's manager, unless the lane brief names someone else.

## Outcome

The task is merged on evidence anyone can read, its record is complete, nothing it made is left behind, and the units it unblocks are moving.

## Inputs

The task's card in `tasks.md`, the worker's READY-PROOF, the reviewer's verdict if the plan has a review stop on this card ([review](../../roles/manager/review.md)), the plan branch's head, and the worker's worktree and scratch folders.

## Procedure

Run the six steps below in order. A step that fails stops the close: the task goes back to its author or to a review round, and nothing is merged.

## Completion

The MERGED post ends with the `closed:` line, the plan branch holds the merge, the task branch is gone or recorded as retained, the worker's folders are gone, and the next unit is dispatched or its wait is named.

This page is the one home for closing a task. The [pipeline](../pipeline.md#branches-and-pull-requests) says how branches merge; [who proves what](../pipeline.md#who-proves-what) says which proof each level runs; the [review workstream](../../roles/manager/review.md) says when an ACCEPT is needed. This page puts them in order.

## Steps

1. **Check it is done.**
   - Read the diff against the card's outcome.
   - Every changed file is inside the card's Scope or an admitted adjacent edit ([what each level decides](../run-contract.md#who-answers-for-a-run)).
   - No test is weakened, skipped or deleted, and no assertion changes without its card or ruling saying so.
2. **Validate the evidence.**
   - READY-PROOF names the repository, branch, SHA, tests run (with the CI run id, or "not run" and why) and `claims left:`.
   - If the plan has a review stop on this card, the reviewer's own ACCEPT post is on the board, for this head.
   - If the card has a review stop, the reviewed tree equals the tree you will merge (`git rev-parse <sha>^{tree}`); if it differs, run the next review round, not a merge. Without a review stop, a changed tree needs only the task's focused proof on the tree you will merge.
3. **Make the evidence durable.** Every claim cites something another session can read: a CI run id, or the counts and failing ids pasted into the post. A path inside your container is never the only evidence: logs that back a reported count go into a CI run or into the post before the folder is deleted.
4. **Merge and record.**
   - Merge with `--no-ff` in a scratch worktree, run the task's focused proof on the merged tree and push. Record the merge SHA, tree, proof's run id, review link and `claims left:` in durable evidence; do not post a second MERGED by hand.
   - At step 6, after cleanup, use `task close <plan> <card>` with the linked READY-PROOF, exact merge SHA, passing merged-head proof, review evidence and cleanup attestations (see [workflow commands](../../../docs/workflow-transitions.md)). It writes the tick and `claims left:` into the Progress cell and posts MERGED with the `closed:` line. Put that row and any kept review findings in the next progress PR.
5. **Clean up.**
   - Delete the remote task branch, and any scratch branch made for this task, unless a standing rule says no session deletes branches. Then keep it, and close with `--branch-retained`: the command checks its fetched tip is already in the merge and records it.
   - Remove the worker's worktree, its environment folder (`<worktree>.env`), and the scratch merge and proof folders.
   - Once step 3 has copied what they back, delete the local logs.
   - Check the disk before the next dispatch. If less than a fifth of the session's allowance is free, clean further first; a full disk loses evidence and stalls every unit.
6. **Hand on.** Run the `task close` checkpoint after cleanup for a supported release-linked plan; confirm the receipt and publish the progress record before dispatching the next dependent card. Find the rows whose Depends this merge completes, dispatch the next one, and name any that still wait, with what they wait on, in the next STATUS.

## The closed line

The MERGED post's last line shows the steps ran:

```text
closed: proof <run id> (READY-PROOF <link>), review <post id or "not needed: no review stop declared for this card">, tree matches, claims left: <none or list>, branch deleted, worktree removed
```

When the task branch is kept, `branch deleted` reads `branch retained at <sha>`.

The transition includes the linked READY-PROOF beside the proof reference in this line. A MERGED post without it is a task that was not closed. The Lead's health check counts them.

## Limits

- The command does not merge, run tests, delete branches or remove worktrees; attest cleanup only after doing it. Fetch the actual plan and task refs before invoking it. A board proof receipt must name the exact merged SHA, focused selectors and passing result; a worker's candidate proof alone is not sufficient. When the selectors carry inherited failures, the receipt names them as inherited and says `0 new failures` (compared by id): `PROOF <merged sha>: <selectors>: 164 passed, 1 failed, exit 1; the failure is inherited (base run <id>); 0 new failures`. An attested cleanup of an author environment that has already ended is "environment ended, nothing to remove". On the explicitly authorized release-less manual path, link the manager's focused run on the returned SHA and separate focused run on the scratch merge in the receipt, then retain the manual tick and MERGED/closed line procedure after proof and cleanup. For a supported plan with missing or legacy holder/evidence, escalate reconciliation; do not bypass a guard by fabricating evidence.
- It closes one task. A plan closes by its review rows and its plan PR ([pipeline](../pipeline.md#branches-and-pull-requests)).
- It deletes only what this task made, never a shared clone, another task's worktree, or a branch someone else may still push.
