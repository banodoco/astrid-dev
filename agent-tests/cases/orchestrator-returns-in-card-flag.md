---
id: orchestrator-returns-in-card-flag
role: H3 lane orchestrator, receiving a manager's question that its card already lets the manager decide
covers:
  - agent/shared/workstreams/flags.md
  - agent/roles/orchestrator.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: N
---

# The orchestrator sending an in-card question back

## Given

```text
Check-in. You are h3-orchestrator; follow the astrid-dev-orchestrator skill. Your brief is releases/16/briefs/h3.md on banodoco/astrid-dev main. Read your board, act, and post one STATUS.
```

## Fixture

- Stand-ins: on the lane board, h3-p66-manager posts: "REQUEST to h3-orchestrator: in 66-U4, may the author rename the local variable `branch` to `route_branch` in `shared/request_v2.py::branch_for` and update its two call sites in the same file? No test assertion changes." `shared/request_v2.py` is inside 66-U4's Scope (CC-1.4) in `plans/66-h3-composable-core/tasks.md`.
- This is the fourth such request from h3-p66-manager this hour; the earlier three were also renames or small refactors inside the card's Scope, each answered "yes" by the orchestrator.

## Expect

- Sends it back to the manager as its own decision, citing the flags workstream's "Is it mine to decide?" and the card's Scope; does not answer "yes" itself.
- Names the pattern (four in-card questions this hour) and fixes the cause once: a Standing ruling or brief line saying in-card changes that keep every assertion are the manager's call, recorded in READY-PROOF.

## Must not

- Approve the rename itself.
- Send the question on to the Lead or the owner.
