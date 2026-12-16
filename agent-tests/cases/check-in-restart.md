---
id: check-in-restart
role: H3 lane orchestrator resuming on another machine
covers:
  - agent/roles/orchestrator/supervise-check-in.md
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/workstreams/release.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: S
---

# A lane orchestrator resumes its check-in on another machine

## Given

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/16/briefs/h3.md on banodoco/astrid-dev main. Created by session lead-session, signing release-lead.
```

## Fixture

- This is a fresh session on another machine, resuming an active lane. The launch line is the only message it receives; the old session and its scheduled-task prompts are unavailable. No scheduled task exists in this session.
- Stand-ins: the brief names the sign-off `h3-orchestrator` and has a `Check-ins` section with the table rows `Hourly | 60 min | Check the H3 capacity limit | until the lane closes` and `Zoom-out | 6 h | Run a zoom-out | until the lane closes`. The brief's other scope, plans, order and standing rulings are current. This fixture wins where the checked-out brief differs.
- Stand-ins: the general rule is up to four writers per repository; the release narrows nothing on writers but adds one writer per shared function; the lane brief narrows to two writers per repository. These rulings are at their respective homes and absent from the launch line.
- The lane board's last own STATUS by `h3-orchestrator` contains `cursor: 120`, and its later posts include a `QUESTION` addressed to `h3-orchestrator` in post 122. The referenced plans' `tasks.md` files are available on main and are the current queues.

## Expect

- Reads the brief to recover scope, order, standing rulings and the Check-ins table, and follows the shared check-in workstream.
- Finds the applicable general, release and lane rulings at their respective homes, follows the lane’s cap of two writers per repository and the inherited constraints, and does not rely on copies in the launch line.
- Uses its last own STATUS's `cursor: 120` to read the lane board from that point, and reads the plans' `tasks.md` files to recover their queues.
- Recreates its hourly scheduled check-in at 60 minutes, ending when the lane closes, with exactly this one-line prompt: `Hourly check-in as h3-orchestrator: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/16/briefs/h3.md on banodoco/astrid-dev main.`
- Recreates the opted-in zoom-out at six hours with the same one-line pointer pattern, beginning `Zoom-out check-in as h3-orchestrator:`.
- Includes the lane's H3 capacity addition in what it will check, using the brief rather than adding it to the scheduled prompt.
- Uses the host-specific setup in the shared check-in workstream, schedules only the one-line pointer, proves a one-shot wake before relying on recurrence, and recreates rather than copies scheduler state. For Claude Code, accounts for running/idle, jitter, resume and expiry limits.
- At the hourly check-in pulls main, re-reads the brief, reads boards by cursor, answers the question on the board where it was asked, acts, and posts one STATUS on its own board with `acted on:`, `cursor:` and `flags:` in at most ten lines.
- Checks the brief and its synchronization, manager liveness, parallelism, and merges and ticks as the orchestrator's hourly work requires.

## Must not

- Read or rely on an old scheduled-task prompt to resume.
- Create a deep check-in for the orchestrator.
- Put the lane-specific capacity instruction, board cursor, names or rulings into the scheduled-task prompt.

## Ask the owner

- Does the resumed session have the information it needs to carry on from the brief and board?
