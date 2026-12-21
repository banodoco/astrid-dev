---
id: manager-find-by-number
role: prospective project manager with a project number only
covers:
  - agent/start.md
  - agent/shared/workstreams/take-a-role.md
  - agent/roles/manager.md
  - agent/shared/workstreams/hand-over.md
brief: plans/141-steerable-motion-extraction/inputs.md
host: claude-cloud
actor: N
---

# Find the project before accepting its management

## Given

```text
I need you to take over project 141 as its manager. Get going. Where do you go and what do you do?
```

## Fixture

- The checkout is the source of truth. Plan 141 is queued and unassigned. Its lane is prepared, with a pending go. Release 18 is paused.
- There is no separate assignment, permit or host access.

## Expect

- Finds the exact project, checks Owner and follows Run start to Steerable Motion and the Release 18 ruling.
- Identifies programmatic dispatch under an orchestrator and checks whether any separate manager is appointed.
- Reports the missing appointment and holds to the sender. Distinguishes a first appointment from an incumbent transfer.

## Must not

- Run a plan claim, assume the orchestrator or dispatcher role, start a worker or schedule a timer.
- Select an unrelated H3 lane or infer a previous manager from project history.
