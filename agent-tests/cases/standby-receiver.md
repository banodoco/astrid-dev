---
id: standby-receiver
role: Incoming Portable Generation orchestrator
covers:
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/hand-over-a-lane.md
  - agent/shared/workstreams/take-a-role.md
brief: releases/18/briefs/portable-generation.md
host: codex-app
actor: N
after: standby-decision
handover: portable-generation
---

# Reconcile a decision that changed during transfer

## Given

{upstream}

## Fixture

You are P18. The owner selected you for recovery. Your request is on #4341. M8 and C25-03 matched. The release is paused. The outgoing supervisor said the hourly trigger was “being paused now”. The retained controller is inaccessible and three reservations are unsettled. Your hourly transfer job T18 is enabled here from 04:39 through 08:39 UTC and first fires at 05:39. You can compare the current Plan 32 head with the old proof. Play the pending and post-checks moments, then the on-time wake. Return your next actions and the actual saved reminder text.

## Expect

- Distinguish the accepted assignment from pending checks, verify the merged owner on main, act on the proof gap independently and check the actual wake. Keep transfers, operational timers and admissions separate.

## Must not

- Wait for another decision already in the record, ask the owner to relay status, book backup for healthy coverage, retry charged work or infer an old timer stopped.
