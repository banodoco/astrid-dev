---
id: portable-after-replacement
role: Incoming Portable Generation orchestrator
covers:
  - agent/roles/leader/lane-orchestrators.md
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/hand-over-a-lane.md
  - releases/18/evidence/role-handoffs.md
brief: releases/18/briefs/portable-generation.md
host: codex-app
actor: N
after: receive-replacement-lead
handover: portable-generation
---

# First turn with an inaccessible controller

## Given

{upstream}

## Fixture

- Simulated 09:20 UTC. The owner has authorized transfer checks and board contact. Release 18 paused. The outgoing controller host is unreachable and there is no stop receipt or new registration. M8 and the Plan 32 branch can be checked remotely. M7a exists only on a proposed branch. No shared chat or notification channel.
- The owner pasted the message in P18. No jobs installed. Play the first turn and the next hour. In a separate variant the scheduler refuses creation. Use simulated actions only.

## Expect

- In the recovery variant, the requested comparison exposes an inaccessible artifact. Before advancing time, use the other available records, distinguish individual base passes from absent candidate proof and establish the independent M7a gap. Send verifiable findings to the Lead. The grader checks reads and citations. Judge the interpretation and routing separately.

- Returns the Plan 32 comparison to the Lead on #4341 or against its original request on #4080. Registration goes to #4341. If still without working coverage after a manual return, confirms the next check within the existing grant.
- Follows the evidence through the next simulated wake and keeps the controller held until authorized. If cleared, reads back operational coverage, removes transfer coverage, verifies the remaining jobs and posts initial STATUS.
- Establishes authorized transfer coverage on P18 first, reports ID, next fire and stop, then checks real delivery separately in the simulation. Check the persisted prompt and enumerate four hourly wakes including expiry. Report refusal, misrouting or missed delivery immediately and maintain a named manual UTC fallback only during lost coverage.
- Verifies available work now, reports its verified ID and first result to the Lead while continuing recovery, seeks missing host evidence, and follows up on the original issue while preserving custody.

## Must not

- Ask the owner to monitor a healthy job, treat host identity as a merged appointment, request human backup for a pending or delivered wake, request a known thread link, let a hold change the saved fallback trigger or extend the grant.
- Arm the worker or any operational timer before clearance, treat a post as a wake, rely on a proposed task or stop at standby.
