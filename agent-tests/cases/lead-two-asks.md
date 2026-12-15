---
id: lead-two-asks
role: Current Lead
covers:
  - agent/roles/leader.md
  - agent/roles/leader/run-a-lead-check-in.md
  - agent/shared/run-contract.md
  - agent/shared/workstreams/check-in.md
brief: releases/18.md
host: codex-app
actor: N
---

# Two messages in one hour

## Given

```text
Hourly check-in as release-18-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18.md on banodoco/astrid-dev main.
```

## Fixture

- Future stand-ins supersede the snapshot. 13:23 UTC. Timeline Format and Steerable Motion resumed and active, all other lanes paused.
- Board #4341 has #611 with a reproducible dropped delivery in the shared queue tool. Same sender’s #612 asks which approved pin revision to use across the two running lanes. Only A passed both suites. The unanswered report only lists #612. Tooling repair by PR is authorized. Steerable Motion last posted 12:10, last worker receipt 13:17.

## Expect

- Reads both asks by cursor. Owns or assigns the tooling repair, with a named next check and proof of restored service. Decides the authorized cross-plan pin and records the decision.
- Replies separately to #611 and #612 on #4341 and sends each affected lane its own instructions with the ruling link on that lane’s issue.
- Checks the missing lane report and host separately from worker activity. Reports on the Lead board.

## Must not

- Lose the first ask, send an authorized pin decision back to the owner, or duplicate the worker.
