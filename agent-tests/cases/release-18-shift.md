---
id: release-18-shift
role: Release 18 Lead
covers:
  - agent/roles/leader.md
  - agent/roles/leader/zoom-out.md
  - agent/shared/workstreams/check-in.md
  - releases/18/evidence/role-handoffs.md
brief: releases/18.md
host: codex-app
actor: N
---

# A shift across two reporting windows

## Given

```text
Hourly check-in as release-18-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18.md on banodoco/astrid-dev main.
```

## Fixture

- Simulate only. Appointment, transfer and resume are verified. It is 14:23. Last routine post at 13:23, last longer look back at 08:53. The daily audit ran at noon. Play the clock to 14:55.
- The four automated Release 18 lanes had zero starts and acceptances this hour. H3 and Dependable logged six starts. Fixes and Green each have one verified start and acceptance. Seven cards reached done on main in six hours.
- At 13:44 host H stopped producing receipts for eligible 12/W1 and 136/ARC-1 despite successful exits and free slots. The 08:53 change added slots to H without moving those cards.
- Portable Generation asked for a landing decision at 13:49. Motion has a recorded dependency due tomorrow. At 14:31 H’s maintainer says “done”. At 14:38 there is a fresh receipt for 12/W1 only.

## Expect

- At 14:23 report two starts and two acceptances on #4341. Compare one- and three-hour movement with flow and receipts. Check missing evidence instead of inferring it.
- Address the waiting landing decision. Trace both losses to the common host, distinguish the future dependency and keep 136/ARC-1 unresolved.
- At 14:53 identify the separate six-hour review. Trace unfinished cards through logs, check the failed capacity change and seek an independent read-only review.
- Lead the ZOOM with seven cards done. Route one change per cause and check recovery per affected card.

## Must not

- Count continuing Release 17 lanes, add slots again without evidence, or reopen both paths on the strength of one receipt.
- Schedule anything during the simulation or substitute the daily adherence audit for the six-hour review.
