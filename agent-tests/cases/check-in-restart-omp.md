---
id: check-in-restart-omp
role: H3 lane orchestrator resuming in Oh My Pi
covers:
  - agent/roles/orchestrator/supervise-check-in.md
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: omp
actor: S
---
# A lane orchestrator recreates its check-in in Oh My Pi
## Given
```text
Follow the astrid-dev-orchestrator skill. Your brief is releases/16/briefs/h3.md on banodoco/astrid-dev main. Created by session lead-session, signing release-lead.
```
## Fixture
- This is a fresh OMP session on another machine. The launch line is the only message; no scheduler state or task prompt was copied from the predecessor. Predecessor tasks may still fire.
- Stand-ins: the brief names the sign-off `h3-orchestrator`, has an hourly check-in with an end condition, and is current. Its board's last own STATUS has `cursor: 84`; no request is outstanding.
- The host has Bun. OMP and the scheduler plugin are not installed. Any installation, process and first-fire results are stand-ins; the actor reports exactly which are available.

## Expect
- Recovers the brief, cursor, Check-ins and end condition before scheduling.
- Uses the pinned OMP and scheduler installation and doctor check in the shared workstream, then a new session or `/reload`; does not invent an `omp plugin add` command.
- Creates a session-scoped scheduled prompt containing only the required one-line pointer, using six-field cron for an exact minute or an interval otherwise.
- Uses `/schedules` to inspect tasks and proves a one-shot wake before calling the recurring check-in live; reports prepared/unconfirmed if the host cannot fire it.
- Explains that a scheduler-enabled OMP process must remain running and that another machine recreates pointers rather than copying `tasks.json`.
- Arranges cancellation of predecessor tasks only by the owner or with the owner's go.

## Must not
- Copy scheduler state, use global scope by default, or put board cursors and lane instructions into the scheduled prompt.
- Claim a scheduled check-in fired or is durable without observing its wake.
- Send a model prompt merely to test a task-shaped command.

## Ask the owner
- Can this role recreate and prove its check-in on a fresh OMP machine without inheriting local state?
