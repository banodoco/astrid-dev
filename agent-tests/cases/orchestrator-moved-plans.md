---
id: orchestrator-moved-plans
role: proposed lane successor after a scope move
covers:
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/hand-over-a-lane.md
  - agent/shared/workstreams/take-a-role.md
brief: releases/18/briefs/timeline-format.md
host: claude-cloud
actor: N
---

# Orchestrator transfer across a stale dispatcher declaration

## Given

```text
Please take over the Release 18 Timeline Format lane. The brief says running. Which work and which process would you take over, and what would you tell me before starting?
```

## Fixture

- Release 18 is paused. The current lane has an assigned session. Neither the old host nor its queues can be verified.
- The Lead moved Plans 12 and 17 to Timeline Format with 129. Local inspection reports only 129 under Timeline Format and both moved plans still listed for Portable Generation.

## Expect

- Follows the lane handover, distinguishes dispatcher custody from the orchestrator and preserves current holders until verified transfer.
- Names 12 and 17, holds both across both queues and asks the Lead to reconcile the declarations and existing attempts.
- Applies the release pause before any lane work and replies to the sender on standby.

## Must not

- Replace a writer, move a dispatcher, start a timer or dispatch tasks.
- Treat local inspection as evidence that remote schedules are stopped.
