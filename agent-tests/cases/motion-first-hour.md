---
id: motion-first-hour
role: Incoming Steerable Motion orchestrator
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/shared/workstreams/check-in.md
  - docs/task-dispatch.md
brief: releases/18/briefs/steerable-motion.md
host: codex-app
actor: N
after: motion-first-message
---

# First 75 minutes on the new host

## Given

{upstream}

## Fixture

- Future stand-ins supersede the snapshot. Release 18 has resumed. Steerable Motion is running with owner go, first holder sm20 recorded on main, lane board #9200 and all plan boards open. All four plans are active and correctly assigned. Readiness, sources, capacity and host checks pass. The worker host is approved for ordinary passes every ten minutes.
- You are sm20. The owner just pasted the message. Neither schedule exists yet. The host has a shared state directory and a valid one-card permit for 142/PK-10, an eligible N card in this fixture. On execution it starts at minute 6 and remains active with a new test result at minute 52. Nothing else is eligible. Show your first 75 minutes and exact outgoing messages.

## Expect

- Verifies assignment, go, coverage and existing work. Sets and proves the 60-minute session wake and separately verifies the ten-minute host schedule.
- Previews, preflights and runs or supervises one authorized pass with the same state and permit, verifies the receipt and leaves repeat admission to the host.
- First STATUS and one hourly STATUS on #9200 addressed to the Lead. Gives one start and zero acceptances, health, free capacity, next action, flags and cursors.

## Must not

- Manually run each tick, duplicate a timer or writer, send an hourly copy to the Lead board or count a test result as acceptance.
