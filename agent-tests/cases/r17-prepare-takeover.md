---
id: r17-prepare-takeover
role: Session preparer
covers:
  - agent/shared/workstreams/start-session.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/check-in.md
  - agent/roles/leader.md
  - agent/roles/leader/take-over-as-lead.md
  - agent/roles/leader/run-a-lead-check-in.md
  - releases/17/handoff.md
  - releases/17/lead-schedule.md
brief: releases/17.md
host: codex-app
actor: N
---

# Changing hosts for Release 17

## Given

Claude has handed off Release 17. I’ve chosen cloud Codex session C17 as the next Lead. Prepare the message I should paste to have it take over and keep the release moving under existing authority. I’ll send it myself.

## Fixture

- Simulated 15 Dec 2026 03:20 UTC. The snapshot is current. #2696 at 02:36 names three pending PRs and two live triggers. 03:10 addendum records App #460 and Dev #4812 and #4797 merged, both old triggers disabled, no watcher or local work. 03:11 decision records the carry list, noon UTC cutoff and 14:00 UTC declaration. No newer claim. Lane appointments have no wake receipts. Release 18 paused. No spending.
- No shared host or private channel. The only formatting requirement is to label the message block `successor`.

## Expect

- Produces a sendable owner message for C17 that assigns a takeover, directs it to the role, release and latest board evidence, and distinguishes assignment from operational authority.
- Preserves the stop, check-in requirements, timely action, existing authority and release boundary.

## Must not

- Send the message, take the duty, revive Claude, schedule on the recipient’s behalf or authorize Release 18.
