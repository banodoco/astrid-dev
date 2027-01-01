---
description: Finish a task after READY-PROOF. Verify the result, merge it, record the evidence and close the task before the next dispatch.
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
   - Check unexpected files against the outcome, proof and explicit limits. Return unrelated edits for repair. A forecast mismatch alone needs no permission ([what each level decides](../run-contract.md#who-answers-for-a-run)).
   - No test is weakened, skipped or deleted, and no assertion changes without its card or ruling saying so.
2. **Validate the evidence.**
   - READY-PROOF names the repository, branch, SHA, tests run (with the CI run id, or "not run" and why) and `claims left:`. The first line starts `READY-PROOF <repository> <branch> <sha>`, or `READY-PROOF <card> <repository> <branch> <sha>`. The tests run and `claims left:` may follow on that line or on later lines, Claims left written on the `claims left:` line are that line (a line under it explains them); written under a bare `claims left:` line, they run to a blank line, the signature, or an `acted on:` or `cursor:` line. `task accept` reads the repository, branch, SHA, run and claims left from it; whether the tests are the right ones is yours to read. For a multi-repository card, a secondary READY-PROOF may name the primary proof's full Actions run URL when that run exercises the secondary change. The primary run must be green on the exact primary tip, and `--approved` must name both READY-PROOF comment ids, both `repository@full-SHA` pairs, and the exact green primary run URL or `run <id>`; the secondary branch and landing checks still apply. A shared run cannot substitute for a secondary `--also-forward` run.
   - If the plan has a review stop on this card, the reviewer's own ACCEPT post is on the board, for this head.
   - If the card has a review stop, the reviewed tree equals the tree you will merge (`git rev-parse <sha>^{tree}`); if it differs, run the next review round, not a merge. Without a review stop, a changed tree needs only the task's focused proof on the tree you will merge.
3. **Make the evidence durable.** Every claim cites something another session can read: a CI run id, or the counts and failing ids pasted into the post. A path inside your container is never the only evidence: logs that back a reported count go into a CI run or into the post before the folder is deleted.
4. **Merge and record.**
   - **Fast-forward.** If the task head contains the plan branch head (the worker merged it in and proved that commit), fast-forward the plan branch to the task head: `git push origin <task head>:refs/heads/<plan branch>`, never `--force`. Close with `--merge <task head> --run <the worker's focused-proof run>`. That run is on the exact merged commit, so there is no second proof. If the task head is already inside the plan branch, close the same way with no push.
   - **Behind.** Prove the combined tree first. Prefer authorized [clean integration](../../../docs/task-dispatch.md#integrate-clean-changes). Escalate conflicts or changed claims to the orchestrator. Otherwise have the holder update and re-prove.
   - **`--no-ff`** only when the worker cannot bring its branch up to date. Merge in a scratch worktree, run the task's focused proof on the merged tree, and push.
   - The plan PR's full CI stays the quality gate: compare its failures with the base by test id with `python3 -I scripts/ci_compare.py <proof run URL> [--base <run>] [--known <file>]`, and quote its final `ci compare: …` line in the RULING or READY-PROOF; the bar is no new failures, never all green ([green 3A](green.md#3a-no-new-failures)). Do not post a second MERGED by hand.
   - At step 6, after cleanup, record the close:

     ```text
     task close <plan> <card> --merge <sha> --run <url> [--ready-proof <url>] [--claims-left <text>] [--session <name>]
     ```

     `--run` is the Actions run on the merge, or, where the repository has no Actions, a receipt comment on astrid-dev that contains the full merge SHA. The command writes the tick and `claims left:` into the Progress cell and posts MERGED with the `closed:` line (see [workflow commands](../../../docs/workflow-transitions.md)). The MERGED post is the close every reader takes (`task ready`, `plan complete`, `boards.py health`, `release status`): commit the row it wrote with the keeps and findings you already have open, and open no PR for the tick alone.
   - It refuses unless all of these hold:
     - the plan is active, and the card is one open non-review row;
     - the merge is a commit in the plan's recorded repository (from its branch record, not a local checkout) and on its recorded plan branch;
     - the card's commit is in the merge. With `--task-sha <sha>`, that commit. Otherwise the tip of any task branch the card has, `task/<PP>/<card>` or one its row names, will do; with no task branch left, the first full SHA in the `--ready-proof` post. When the card's commit is none of these (a successor branch, a rewritten history), pass `--task-sha`;
     - an Actions `--run` is in the same repository and its `head_sha` is the merge or a descendant of it; a receipt comment (for local proof, or a venue without Actions) contains the full merge SHA.
   - On a plan branch it only warns, with the fix, when the Actions run failed or has not finished (confirm `0 new failures` by test id in `--claims-left`, and rerun), when it ran on a descendant of the merge (say what that commit adds), or when `--session` is not the plan's recorded role. Rerunning for the same merge updates the record and the MERGED post; it never adds a second one.
   - A card that landed by its own PR into `release/<N>/main` closes once, by its orchestrator or the Release Lead: `task close <plan> <card> --merge <the PR's merge sha> --pr <PR url> --run <proof> --as orchestrator|lead`. It refuses, and never warns past, a PR not merged into that branch with that merge, a moved head, or a failed, unfinished or missing proof. `--run` is the PR's trusted `landing / no-regressions` check run (`https://github.com/<owner>/<repo>/runs/<id>`) where the repository publishes one: the newest the publisher posted for that PR by the time it merged, a success whose summary begins `verdict_reason=ok`, bound to its exact base, head and tree. Where the policy cannot be read it refuses. Otherwise (a repository the policy does not list, a pack repository) it is a completed, successful Actions run on the exact PR head or the verified landing commit; a descendant of either is refused. A comment that names the merge is no proof. The MERGED post then unblocks dependents: no tick PR, second approval or repeat GO.
5. **Clean up.**
   - Delete the remote task branch, and any scratch branch made for this task, unless a standing rule says no session deletes branches. The command reads a kept task branch and records `branch retained at <sha>` when its tip is in the merge.
   - If the authorized landing used a retained scratch branch and there is no task branch, the recorded holder submits `READY-PROOF <card> <owner/repository> proof/<plan>/<name> <sha>` on the plan board. Use the numeric plan and one branch name starting with a letter or digit and containing only letters, digits, dots, underscores or hyphens. Include the focused proof run URL, tests and remaining claims. After the exact commit lands on the plan branch, pass `--branch-retained --ready-proof <comment-url> --merge <sha> --run <run-url>` to `task close`. The command verifies the holder, live scratch tip and successful `focused-proof.yml` run on that same repository, branch and SHA before recording `branch retained at <sha>`. This does not authorize a merge or change the branches `task accept` accepts.
   - Remove the worker's worktree, its environment folder (`<worktree>.env`), and the scratch merge and proof folders.
   - Once step 3 has copied what they back, delete the local logs.
   - Check the disk before the next dispatch. If less than a fifth of the session's allowance is free, clean further first; a full disk loses evidence and stalls every unit.
6. **Hand on.** The MERGED post from step 4 already unblocks dependents. Find the rows whose Depends this merge completes, dispatch the next one, and name any that still wait, with what they wait on, in the next STATUS.

## The closed line

The MERGED post's last line shows the steps ran:

```text
closed: proof <run or receipt link> (READY-PROOF <link or none>), review <--review text or "not recorded">, claims left: <--claims-left or "none stated">, branch deleted
```

When the task branch still exists, `branch deleted` reads `branch retained at <sha>`.

The transition writes this line, with the READY-PROOF link when one is given. A MERGED post without it is a task that was not closed. The Lead's health check counts them.

## Limits

- The command does not merge, run tests, delete branches or remove worktrees. You judge the evidence, review and cleanup in steps 1–3 and 5. A scratch READY-PROOF without a task branch requires `--branch-retained` and the checks above, even with `--task-sha`. For ordinary closes the command still reads the actual task branch state. `--review` records review text only. `--checkout`, `--branch-deleted` and `--worktree-removed` do not attest cleanup. No plan has its own close rule: Plan 38 cards close the same way, and native or other-OS proof goes in `claims left:` under the release's standing rule. Do not fabricate evidence to get past a refusal; escalate it.
- It closes one task. A plan closes by its review rows and its plan PR ([pipeline](../pipeline.md#branches-and-pull-requests)).
- It deletes only what this task made, never a shared clone, another task's worktree, or a branch someone else may still push.
- On a host whose `gh` is a broker overlay that serves only `POST …/issues/<n>/comments` and `PATCH …/issues/<n>` state, a re-close updates the row and `tasks.md` but not its existing MERGED post: a comment update has no equivalent there, so the board keeps the earlier `closed:` line. The row is what `plan complete`, `task ready` and `release status` read, so nothing is blocked; say so in the post and route the board repair to the host that can write it ([`#4076/8284524176`](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8284524176)).
