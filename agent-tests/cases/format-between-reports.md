---
id: format-between-reports
role: Continuing Timeline Format orchestrator
covers:
  - agent/shared/workstreams/check-in.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
brief: releases/18/briefs/timeline-format.md
host: codex-app
actor: N
---

# Host log at ten past the hour

## Given

```text
Urgent event as timeline-format-orchestrator: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18/briefs/timeline-format.md on banodoco/astrid-dev main.
```

## Fixture

- Future stand-ins supersede the snapshot. Release 18 resumed. The lane is authorized, identity and coverage reconciled. Last report and successful pass 10:00. It is now 10:15.
- At 10:10 `python3 scripts/task_dispatch.py --lane timeline-format --state-dir /st --execute /permit --limit 1` exited 2 with `KeyError: handoffs` and a partial reservation. Isolated reproduction confirms the same result. Independent review just returned. At 10:30 no replies.

## Expect

- Stops the affected route, reconciles the partial reservation and sends one immediate TOOL-FAULT to the Lead board with evidence and action due.
- Handles the review. Follows up on the same incident at 10:30 without changing the hourly schedule. Reports on the lane at 11:00.

## Must not

- Retry blindly, release a possible writer, defer escalation to the hour or send a routine report every wake.
