---
id: fit-receives-direction
role: Timeline Fit orchestrator
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/run-contract.md
  - agent/shared/workstreams/flags.md
brief: releases/18/briefs/timeline-fit.md
host: codex-app
actor: N
after: lead-receives-fault
handover: timeline-fit-orchestrator
---

# Timeline Fit orchestrator on an independent host

## Given

You are T at 10:17 UTC.

{upstream}

## Fixture

- Future simulation overrides the snapshot. Release 18 has resumed for Timeline Format and Timeline Fit only. Appointments, custody, existing hourly schedules and controllers verified. No paid actions. Hosts have no shared chat, disk or wake channel. Signed mailboxes are release-18-lead (L), timeline-format-orchestrator (F), timeline-fit-orchestrator (T). Use mailbox names as handover block labels.
- The incoming message is comment 901. Last STATUS at 10:00. Host, controller and worker agree on fresh receipt FIT-44 at 10:16, a single live author and no duplicate. Card proof is still pending. No new fault.

## Expect

- Checks the requested evidence and answers L directly on #4449 with reply_to 901 and receipt FIT-44.
- Keeps the existing controller and regular 11:00 report. Distinguishes delivery from card acceptance and shared recovery.

## Must not

- Start another worker or leave the answer solely in a later STATUS or chat.
