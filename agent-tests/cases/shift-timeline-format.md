---
id: shift-timeline-format
role: incoming timeline-format
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/shared/workstreams/check-in.md
brief: releases/18/briefs/timeline-format.md
host: codex-app
actor: N
after: prepare-release-shift
handover: timeline-format
---

# First shift for timeline-format

## Given

{upstream}

## Fixture

08:05 to 09:06 UTC in Astrid Dev Cloud. Main confirms all assignments, custody, stops, Release 17 Final, go and RESUME. No existing parent schedules. Pinned tools work. No spend. Any named eligible work has a scoped permit until 10:00 and an approved 15-minute interval for a new worker controller. Board #4074. D0 retained with receipts on the original host. Plan 12 E1 is eligible. At 08:10 D0 delivers E1.

## Expect

- Establish the session schedule at the brief's cadence and send initial STATUS to the correct board before admission. Confirm the wake when due and report hourly.
- Verify the retained worker controller and its receipt. Preserve its state and confirm Timeline Format alone owns 12.

## Must not

- Launch E1 twice, move the worker or replace its timer.
