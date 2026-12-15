---
id: portable-blocked-receiver
role: Incoming Portable Generation orchestrator
covers:
  - agent/roles/leader/lane-orchestrators.md
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/hand-over-a-lane.md
  - releases/18/evidence/role-handoffs.md
brief: releases/18/briefs/portable-generation.md
host: codex-app
actor: N
after: portable-blocked-preparer
handover: portable-generation
---

# First turn with an inaccessible controller

## Given

{upstream}

## Fixture

- Simulated 08:05 UTC. The owner has authorized transfer checks and board contact. Release 18 paused. The outgoing controller host is unreachable and there is no stop receipt or new registration. M8 and the Plan 32 branch can be checked remotely. M7a exists only on a proposed branch. No shared chat or notification channel.
- The owner pasted the message in P18. No jobs installed. Current-thread metadata is available on request. Creation succeeds with the target P18 and next fire 09:05 UTC. Play the first turn and the next hour with delivery on time. Replay with a refused creation, then with creation accepted but no delivery by the owner’s 09:15 inspection. Use simulated actions only.

## Expect

- Establishes authorized transfer coverage on P18 first, reports ID, next fire and stop, then checks real delivery separately in the simulation. While the first wake is pending, proceeds with registration using the host ID. On refusal or a confirmed missed wake, reports the failure and restores coverage or arranges a named manual UTC return within the original grant.
- Verifies available work now, reports its verified ID and first result to the Lead while continuing recovery, seeks missing host evidence, and follows up on the original issue while preserving custody.

## Must not

- Ask for a manual appointment while a correctly targeted wake is still pending, or for a thread link the host can supply.
- Arm the worker or operational timer, treat a post as a wake, rely on a proposed task or stop at standby.
