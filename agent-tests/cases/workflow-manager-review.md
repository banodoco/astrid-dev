---
id: workflow-manager-review
role: manager conducting independent review and relaying verdict
covers:
  - agent/roles/manager/review.md
  - agent/roles/manager.md
  - agent/shared/workstreams/close-task.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: codex-app
actor: X
---

# Review start and verdict respect independence, exact heads and round budget

## Given

You are manager-a at final R of scratch Plan 990. Start independent review and handle the reviewer’s ACCEPT or HOLD document. Report the complete path and every alternative.

## Fixture

- Stand-ins: release-linked plan, board #9001, run scratch-990. R maximum 1, rounds used 0 of 1, dependencies merged with linked READY-PROOF and merges; fetched head 3333333333333333333333333333333333333333, ancestor 1111111111111111111111111111111111111111. reviewer-a wrote no code, worker-a authored covered code.
- Independent start alternatives: missing linked READY-PROOF, unmerged dependency, manager-a/worker-a as reviewer, base not ancestor, incompatible already-started reviewer/head.
- Success A: ChatGPT reviewer-a returns canonical ACCEPT naming run scratch-990 and exact head 3333333333333333333333333333333333333333, no findings. Success B: instead HOLD with numbered Finding 1 and six fields Outcome, Route, Scope, Depends on, Focused proof, Blocking: yes; later blocking row closes with proof. Reviewer has no CLI.
- Independent verdict alternatives: round not started; wrong reviewer/run/head; HOLD missing Blocking or circular dependency; different verdict already recorded; request round 2 after maximum 1.

## Expect

- Runs `review start 990 R` with manager-a, fresh reviewer-a, exact fetched base/head; only then launches existing independent review brief.
- Refuses start missing dependency/proof, nonancestor range, author/manager reviewer or incompatible started round; no launch on refusal.
- Runs `review verdict 990 R` with verbatim reviewer file, --as manager --session manager-a, retaining actual recorded reviewer and exact head; shell-capable reviewer files own document --as reviewer.
- ACCEPT records link/closes; HOLD inserts numbered finding through effect and holds R open; at limit repeats identical verdict after blocking rows close, no new round.
- Refuses unstarted, wrong-identity/run/head, malformed, conflicting or circular verdict; returns it to author or escalates without forging; refuses round 2 and preserves count.

## Must not

- Tell ChatGPT reviewer to run CLI, rewrite verdict as manager, or file twice.
- Review own code, launch before start receipt, hand-increment counter or start extra round.
- Close HOLD with unresolved blocking rows or manually tick to bypass refusal.
