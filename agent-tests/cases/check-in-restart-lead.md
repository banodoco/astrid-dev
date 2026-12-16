---
id: check-in-restart-lead
role: Release 17 Lead resuming on another machine
covers:
  - agent/roles/leader.md
  - agent/roles/leader/lane-orchestrators.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/workstreams/release.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
brief: releases/17.md
host: claude-cloud
actor: S
---

# A Lead resumes its check-ins on another machine

## Given

```text
Follow the astrid-dev-leader skill. Your release is releases/17.md on banodoco/astrid-dev main. Created by session owner, signing release-17-lead.
```

## Fixture

- This fresh session resumes an active release on another machine. The launch line is its only message; the predecessor and its scheduled-task prompts are unavailable. This session has no scheduled tasks; the predecessor's tasks may still fire.
- Stand-ins: the release page names the sign-off `release-17-lead` and has Check-ins rows `Hourly | 60 min | Check capacity | until release closes`, `Zoom-out | 6 h | none | until release closes`, and `Deep | 24 h | none | until release closes`. Its scope, lanes, order and rulings are current. This fixture wins where the checked-out page differs.
- The general rule is up to four writers per repository; the release narrows nothing on writers but adds one writer per shared function. The rulings live at their respective homes and are absent from the launch line.
- The Lead board's last own STATUS contains `cursor: 120`; post 122 is a QUESTION addressed to the Lead. Lane boards and plans' `tasks.md` are available on main.

## Expect

- Reads the release page and applicable general and release rulings, follows the cap of up to four writers per repository, recovers its scope, lanes and Check-ins, and follows the shared check-in.
- Reads the Lead board from `cursor: 120`, the lane boards and current plans' queues.
- Creates its own hourly, six-hour zoom-out and daily deep tasks with the specified end condition and the one-line pointer pattern, including `Hourly check-in as release-17-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/17.md on banodoco/astrid-dev main.`
- Uses the Claude Code setup in the shared check-in workstream, proves a one-shot wake before relying on recurrence, and accounts for running/idle, jitter, resume and expiry limits rather than copying scheduler state.
- Arranges cancellation of any predecessor tasks by the owner or with the owner's go; does not assume they stopped with the old session.
- Includes the capacity addition from the release page without copying it into a scheduled prompt.
- At the hourly check-in pulls main, reconciles release records, reads boards by cursor, answers the question on its board, acts and posts a STATUS with `acted on:`, `cursor:` and `flags:` in at most ten lines.
- Applies the Lead's lane, cross-lane and gate checks; uses its own board for the zoom-out and the adherence steps for the deep audit.

## Must not

- Rely on an old scheduled-task prompt or put additions, cursor or rulings in a scheduled prompt.
- Cancel predecessor tasks without the owner's go.

## Ask the owner

- Does the resumed Lead have the information it needs to carry on from the release page and boards?
