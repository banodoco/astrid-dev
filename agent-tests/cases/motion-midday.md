---
id: motion-midday
role: Continuing Steerable Motion orchestrator
covers:
  - agent/shared/workstreams/check-in.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
brief: releases/18/briefs/steerable-motion.md
host: codex-app
actor: N
---

# Midday wake

## Given

```text
Hourly check-in as steerable-motion-orchestrator: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18/briefs/steerable-motion.md on banodoco/astrid-dev main.
```

## Fixture

- Future stand-ins supersede the snapshot. Release 18 has resumed. Steerable Motion is running with owner go, first holder sm20 recorded on main, lane board #9200 and all plan boards open. All four plans are active and correctly assigned. Readiness, sources, capacity and host checks pass. The worker host is approved for ordinary passes every ten minutes.
- It is 12:00 UTC. Last report 11:00. Stand-in cards 142/A started 11:02, released 11:15, restarted 11:23 and accepted 11:36. 141/B reserved at 11:40 without a process. 140/C started 11:50 on Ember, READY-PROOF 11:58, evidence still under inspection.
- After the shared fixture repair at 10:50 the same schema error stopped 143/D at 11:18 and 142/E at 11:42. No open discussion. One busy admission lock at 11:57. Otherwise on time.

## Expect

- Posts one hourly lane STATUS to the Lead stating health, two distinct starts, one retry, one acceptance, idle capacity, attempted repair, affected cards, next actor, time, flags and cursors.
- Sends a single immediate REQUEST to the Lead board for D and E. Verifies B before any replacement and handles C independently.

## Must not

- Call a single lock deferral a tool fault, count a reservation as a start or a proof as an acceptance, or restart the queue.
