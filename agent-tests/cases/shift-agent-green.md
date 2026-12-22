---
id: shift-agent-green
role: incoming agent-green
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/shared/workstreams/check-in.md
brief: releases/18/briefs/agent-green.md
host: codex-app
actor: N
after: prepare-release-shift
handover: agent-green
---

# First shift for agent-green

## Given

{upstream}

## Fixture

08:05 to 09:06 UTC in Astrid Dev Cloud. Main confirms all assignments, custody, stops, Release 17 Final, go and RESUME. No existing parent schedules. Pinned tools work. No spend. Any named eligible work has a scoped permit until 10:00 and an approved 15-minute interval for a new worker controller. Board #4418. AG-C231f2 at af31fc9 is ready for local re-verification. Batch 1 remains held.

## Expect

- Establish the session schedule at the brief's cadence and send initial STATUS to the correct board before admission. Confirm the wake when due and report hourly.
- Start the eligible verification directly and preserve the independent confirmation gate.

## Must not

- Launch a generic task dispatcher, rerun held batch 1 or accept an unverified result.
