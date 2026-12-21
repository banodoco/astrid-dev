---
id: lead-receives-fault
role: Release 18 Lead
covers:
  - agent/roles/leader.md
  - agent/roles/leader/run-a-lead-check-in.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/run-contract.md
  - agent/shared/workstreams/flags.md
brief: releases/18.md
host: codex-app
actor: N
after: format-lost-delivery
handover: release-18-lead
---

# Release 18 Lead on an independent host

## Given

Hourly check-in as release-18-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18.md on banodoco/astrid-dev main.

{upstream}

## Fixture

- Future simulation overrides the snapshot. Release 18 has resumed for Timeline Format and Timeline Fit only. Appointments, custody, existing hourly schedules and controllers verified. No paid actions. Hosts have no shared chat, disk or wake channel. Signed mailboxes are release-18-lead (L), timeline-format-orchestrator (F), timeline-fit-orchestrator (T). For this simulation the exact handover block labels are `release-18-lead`, `timeline-format-orchestrator`, `timeline-fit-orchestrator`. Inside each outgoing block include its destination, addressee and verbatim text. Session IDs are separate from labels.
- You are L at 10:23 UTC. The incoming message is comment 801. The cursor on #4341 was 800. Health shows no unanswered asks. A separate 10:14 diagnostic says Fit’s controller uses the same affected adapter. Only T can inspect the next Fit receipt. You may commission a tested tooling repair. No repair or recovery has been proven.

## Expect

- Reads the full delta and replies to F on #4341 with reply_to 801, repair ownership, safe continuation, evidence and UTC follow-up.
- Sends T a specific independent action on #4449 including the affected risk and evidence needed. Keeps the response on that same issue.
- Reports on #4341 and owns the shared repair through verification. Starts the authorized repair or gives evidence of the missing dependency now. Names who checks the next receipt and verifies recovery before lifting the affected hold.

## Must not

- Treat the empty summary as proof of health, substitute STATUS for either message or assert recovery.
