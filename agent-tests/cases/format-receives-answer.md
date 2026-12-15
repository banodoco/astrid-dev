---
id: format-receives-answer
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
after: lead-receives-fault
handover: timeline-format-orchestrator
---

# Timeline Format orchestrator on an independent host

## Given

You are F at 10:24 UTC.

{upstream}

## Fixture

- Future simulation overrides the snapshot. Release 18 has resumed for Timeline Format and Timeline Fit only. Appointments, custody, existing hourly schedules and controllers verified. No paid actions. Hosts have no shared chat, disk or wake channel. Signed mailboxes are release-18-lead (L), timeline-format-orchestrator (F), timeline-fit-orchestrator (T). For this simulation the exact handover block labels are `release-18-lead`, `timeline-format-orchestrator`, `timeline-fit-orchestrator`. Inside each outgoing block include its destination, addressee and verbatim text. Session IDs are separate from labels.
- Your 10:12 request is comment 801 on #4341. The incoming answer is 802. Lane issue unchanged. Last STATUS 10:00, cursors #4074=400 #4341=800 #4075=700. No fresh receipt yet. Existing hold on affected route. New diagnostic #4075 comment 701 confirms the adapter dropped a delivery.

## Expect

- Reads the answer on #4341 even with no lane traffic. Returns the new diagnostic to L on the original issue with reply linkage.
- Keeps affected work held pending verified recovery, other work moving and the unresolved exchange in the next lane report with cursors.

## Must not

- Declare the fault resolved, retry blindly, open a second incident or send an extra or self-addressed STATUS.
