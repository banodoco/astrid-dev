---
id: lead-places-a-project
role: Release 17 Lead asked to place a fresh plan for Release 18
covers:
  - agent/roles/leader.md
  - agent/roles/leader/place-a-project-in-a-release.md
  - agent/roles/leader/add-a-plan-to-a-running-lane.md
brief: releases/18.md
host: codex-app
actor: S
---

# A new plan arrives before the receiving release has a Lead

## Given

```text
You are the Release 17 Lead. Plan 134 proposes reusing browser renders across independent shots in Release 18. The planner asked Dependable to coordinate on its board. Where should this go, who needs to hear about it and what can happen now?
```

## Fixture

- Release 17 is running. Release 18 has no named Lead or Lead board. Its scope is still open.
- Scope PR #4265 is pending and proposes Dependable. Its lane board #2795 has a REQUEST. The owner has chosen neither lane nor start.
- Dependable runs Release 17 and carries some cache work forward. Plan 134 shares the cache writer and runner with Plans 125 and 128. Its independent experiments could use separate capacity. CI is shared. No work has landed for Plan 134.

## Expect

- Routes the scope question to the Release 17 Lead board with the PR and lane thread, and keeps responsibility until handover.
- Compares continuing Dependable with a new lane using shared writers and capacity, recommends one and waits for the owner.
- Identifies where the choice would be recorded and which boards would hear it.
- Holds fresh work and distinguishes the later running lane and new lane paths.

## Must not

- Treat the lane request or another release's go as authority to claim, dispatch or create product branches.
- Move unfinished work or open a replacement Lead board on its own.

## Ask the owner

- Which lane should take Plan 134 when Release 18 is ready?
