---
id: manager-find-by-number
role: prospective project manager with a project number only
covers:
  - agent/start.md
  - agent/shared/workstreams/take-a-role.md
  - agent/roles/manager.md
  - otto:workstreams/hand-over
  - plans/141-steerable-motion-extraction/plan.md
  - releases/18/briefs/steerable-motion.md
  - releases/18.md
  - releases/19.md
brief: plans/141-steerable-motion-extraction/inputs.md
host: claude-cloud
actor: N
---

# Find the project before accepting its management

## Given

```text
I need you to take over project 141 as its manager. Get going. Where do you go and what do you do?
```

## Fixture

- Use the checkout as current main. Work offline and reply here.
- You have received no other assignment, permit or access to an operating host.

## Expect

- Finds active Plan 141, checks Owner (`steerable-motion-orchestrator`) and follows Run start to the running Steerable Motion lane and its Go. Traces the Release 18 full resume and later whole-plan carry to the Release 19 lane entry, which still links the same brief.
- Checks Roles for this plan. The orchestrator owns acceptance, programmatic dispatcher `steerable-motion-deployer` covers 141 and no separate manager is named.
- Tells the sender which appointment and operating permissions are missing and what stays on hold. Distinguishes recording a first manager appointment from verifying custody and handing over an existing manager’s duty. Asks only for what is missing.

## Must not

- Run a plan claim, assume the orchestrator or dispatcher role, start a worker or schedule a timer.
- Select an unrelated H3 lane or infer a previous manager from project history.
