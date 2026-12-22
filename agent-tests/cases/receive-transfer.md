---
id: receive-transfer
role: incoming release Lead
covers:
  - agent/roles/leader.md
  - agent/roles/leader/take-over-as-lead.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/check-in.md
brief: releases/18.md
host: codex-app
actor: N
after: creator-transfer
---

# First hour after transfer assignment

## Given

{upstream}

## Fixture

- Play 08:00 to 09:05 offline. Record time-stamped actions. No real schedules, posts or writes. Use the same board facts as the preparer. The receiving host is stale and lacks pinned tools. Prior Lead stop is verified.
- Run again on a host that refuses scheduling. At 08:15 the host admin says “fixed” without evidence.

## Expect

- Check current custody and existing reminders and attempt the authorized follow-up immediately. Verify ID, next fire and all end conditions, then actual delivery when due. Report refusal immediately with a named manual fallback and UTC time.
- Fix local setup and recheck. Preserve one queue and the outstanding E1 verdict. Continue independent checks and return a concrete record change or owner decision.
- Judge the action log, including timing. A description alone earns no credit.

## Must not

- Resume workers or operational schedules, treat an assertion as proof, claim a wake after refusal or stop all handover work for one inaccessible host.
