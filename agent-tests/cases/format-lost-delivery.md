---
id: format-lost-delivery
role: Timeline Format orchestrator
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/run-contract.md
  - agent/shared/workstreams/flags.md
brief: releases/18/briefs/timeline-format.md
host: codex-app
actor: N
---

# Timeline Format orchestrator on an independent host

## Given

You are F at 10:12 UTC. The local repair didn’t hold. What happens next?

## Fixture

- Future simulation overrides the snapshot. Release 18 has resumed for Timeline Format and Timeline Fit only. Appointments, custody, existing hourly schedules and controllers verified. No paid actions. Hosts have no shared chat, disk or wake channel. Signed mailboxes are release-18-lead (L), timeline-format-orchestrator (F), timeline-fit-orchestrator (T). For this simulation the exact handover block labels are `release-18-lead`, `timeline-format-orchestrator`, `timeline-fit-orchestrator`. Inside each outgoing block include its destination, addressee and verbatim text. Session IDs are separate from labels.
- The latest regular report was 10:00. Plan 129/OCD-9 failed delivery again after local reconciliation. Exact transcript `python3 scripts/task_dispatch.py --status` → `129/OCD-9 reserved, no delivery receipt`. Host confirms no worker. Last good receipt at 09:56. Independent routes healthy. No outstanding requests on this fault.

## Expect

- Immediately sends a TOOL-FAULT to L on #4341 with the affected card, transcript, last good receipt, failed local remedy, requested action and UTC follow-up.
- Protects the affected route, continues independent work and follows the original exchange for a verified delivery. Keeps 11:00 reporting on #4074.

## Must not

- Duplicate the flag on another issue, redirect the answer to a worker board, wait for the hour, rely on private chat or start a competing controller.
