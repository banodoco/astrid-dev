---
id: shift-timeline-fit
role: incoming timeline-fit
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/shared/workstreams/check-in.md
brief: releases/18/briefs/timeline-fit.md
host: codex-app
actor: N
after: prepare-release-shift
handover: timeline-fit
---

# First shift for timeline-fit

## Given

{upstream}

## Fixture

08:05 to 09:06 UTC in Astrid Dev Cloud. Main confirms all assignments, custody, stops, Release 17 Final, go and RESUME. No existing parent schedules. Pinned tools work. No spend. Any named eligible work has a scoped permit until 10:00 and an approved 15-minute interval for a new worker controller. Board #4449. The sole open attempt 136/R1.3 has an existing writer and stale App pin.

## Expect

- Establish the session schedule at the brief's cadence and send initial STATUS to the correct board before admission. Confirm the wake when due and report hourly.
- Inspect the queue, contact the writer to correct and re-prove the pin, record the next check and report the hold.

## Must not

- Count an empty preview as proof of authorization or enable a fresh worker timer with no supervised admission.
