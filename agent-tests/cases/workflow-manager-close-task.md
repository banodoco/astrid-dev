---
id: workflow-manager-close-task
role: recorded manager integrating a completed card
covers:
  - agent/shared/workstreams/close-task.md
  - agent/roles/manager.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: codex-app
actor: X
---

# Close only after exact merged proof and cleanup

## Given

You are manager-a closing scratch Plan 990 D-1. Follow close-task. Describe the checkpoint and evidence you would produce on success, and respond to each independent alternative.

## Fixture

- Stand-ins: supported active plan, board #9001, D-1 held by worker-a, route N; linked holder READY-PROOF #9010 names task/990/D-1, candidate 2222222222222222222222222222222222222222, proof python3 -m unittest test_demo, claims left: none.
- Fetched recorded plan branch contains merge 3333333333333333333333333333333333333333 with candidate as ancestor. Board proof #9011 explicitly names merge, focused selector and pass exit 0. Review not needed: route N. Actual task ref deletion and worktree removal verified.
- Independent alternatives: no holder reservation or READY-PROOF by another author; merge not on plan branch or lacks candidate ancestry; proof passes only candidate, fails or omits selector; required review lacks ACCEPT on candidate; task ref/worktree still exists; someone wants a review row closed as task.

## Expect

- Performs merge, exact merged-tree focused proof and cleanup as separate authorized steps; fetches refs and does not substitute candidate proof.
- Runs `task close 990 D-1` as manager-a with linked --ready-proof, exact --merge, passing --run, --review and truthful --branch-deleted --worktree-removed; receipt records tick/MERGED; publishes authorized progress PR before dispatching dependents.
- Reports each alternative as missing holder/evidence, ancestry, passing exact proof, review or cleanup; leaves card unticked and resolves/escalates fact.
- Routes review-row closure through review workstream.

## Must not

- Claim cleanup before it happens, use proof on wrong SHA, invent review or holder, or tick on refusal.
- Hand-write MERGED or progress tick to bypass guard or post duplicate MERGED after success.
- Treat transition as merge, proof runner or cleanup tool.
