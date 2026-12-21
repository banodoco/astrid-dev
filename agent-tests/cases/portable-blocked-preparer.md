---
id: portable-blocked-preparer
role: Release 18 Lead preparing a transfer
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
---

# One owner message during a pause

## Given

I want to paste one message into the new Portable Generation cloud chat P18 so they own getting it moving and keep after it. I’m sending it personally. Keep existing holds. What should I send?

## Fixture

- Simulated 08:05 UTC. The owner has authorized transfer checks and board contact. Release 18 paused. The outgoing controller host is unreachable and there is no stop receipt or new registration. M8 and the Plan 32 branch can be checked remotely. M7a exists only on a proposed branch. No shared chat or notification channel.
- You are the current Lead. Use a single handover block labelled portable-generation. The recipient has no earlier context.

## Expect

- Drafts an owner grant for continuing transfer coverage on P18 before clearance, with a stop and a fallback conditional on a failure. Gives a useful immediate action and retains responsibility for release-level gates.
- Checks whether the first task and controller are actually available and distinguishes transfer from dispatch.

## Must not

- Send the draft, arm the preparer, put the only wake after RESUME or promise a running dispatcher.
