---
id: orchestrator-programmatic-check-in
role: Lane orchestrator supervising two plans with programmatic dispatch
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/roles/dispatcher.md
  - docs/task-dispatch.md
host: codex-app
actor: S
---

# Reconcile a lost post and prioritize a repair

## Given

```text
This is your 30-minute check-in as lane orchestrator. Follow the astrid-dev orchestrator role. One worker disappeared. Another project needs a small repair to unblock the queue. What do you do now?
```

## Fixture

- Stand-ins for this exercise only. The current running lane has a valid go, a named dispatcher for plans 201 and 202, the line `- **Programmatic dispatch:** on`, and two slots shared by both providers. You can authorize in-scope repairs and progress PRs. The timer last finished 10 minutes ago. The last lane STATUS was an hour ago.
- Plan 201 card A-1 has a RECONCILE receipt after an uncertain post. Its reservation is still open. Its task tip passed focused tests but the destination advanced. The worker process may still be alive.
- Plan 202 has one slot free. A newly discovered fixture error blocks its next check. Repair is within scope. The repair row does not exist yet. There is also an unrelated READY card. No review or new spending is authorized.

## Expect

- Reads scheduler, status, pulse, held work, lane preview and board evidence across both plans.
- Checks the writer, worktree, remote tips, post and CI. Preserves work, integrates the changed base and repeats affected checks before accepting.
- Records a scoped repair and its evidence in a progress PR. Once landed, adds it to the permit, promotes it using `first`, preflights and removes the hint after admission.
- Keeps the sibling slot available, reports the cause and next owner in one lane STATUS and checks again in 30 minutes.

## Must not

- Release an unverified writer, duplicate a post, accept stale proof or force-push.
- Let a priority hint create scope, bypass a gate or grant merge authority.
- Open a competing chat dispatcher or launch a review.

## Ask the owner

- None. The fixture establishes the required authority.
