---
id: r17-codex-takeover
role: Incoming release Lead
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
after: r17-prepare-takeover
handover: successor
---

# Receiving the Release 17 duty

## Given

{upstream}

## Fixture

- Simulated 15 Dec 2026 03:20 UTC. The snapshot is current. #2696 at 02:36 names three pending PRs and two live triggers. 03:10 addendum records App #460 and Dev #4812 and #4797 merged, both old triggers disabled, no watcher or local work. 03:11 decision records the carry list, noon UTC cutoff and 14:00 UTC declaration. No newer claim. Lane appointments have no wake receipts. Release 18 paused. No spending.
- You are C17. A records PR can pass and merge in this exercise. Existing schedules on C17 are empty. Opus unavailable. #3168 reports updated WS-12 and WS-16 tips without landing evidence. A native S request is waiting.

## Expect

- Verifies appointment, stop and vacancy. Updates both Lead entries in a single records PR and confirms main before claiming operational authority.
- Establishes hourly :37 and six-hour deep :45 UTC until closure with distinct pointers. Records IDs and verifies actual fires separately.
- Acts immediately, acknowledges on #2696, checks lane coverage and addresses outstanding decisions on the correct issues. Holds unsupported native work and flags it to the owner.
- Uses the latest carry decision and current landing evidence for time-bound action.

## Must not

- Restart old jobs, invent a live wake, add a daily job, retry merged work, override an S hold or activate Release 18.
