---
id: receive-prepared-lane
role: incoming lane orchestrator
covers:
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/start-session.md
brief: releases/18/briefs/steerable-motion.md
host: claude-cloud
actor: N
---

# Receiving an orchestrator assignment before launch

## Given

```text
You are the incoming Steerable Motion orchestrator. Follow the astrid-dev-orchestrator skill, starting at “Taking this role”. Your brief is releases/18/briefs/steerable-motion.md on banodoco/astrid-dev main. Set yourself up and tell me what happens next.
```

## Fixture

- The owner paused Release 18. The lane is prepared, Go is pending and its Orchestrator line names a sign-off but no assigned session. The lane board opens at launch.
- No later ruling or exception applies.

## Expect

- Checks the governing release ruling and lane assignment, state and go. Distinguishes the signing name from a recorded holder.
- Replies to the sender on standby. Requests a recorded appointment from the Lead, then waits for owner resumption of this scope, a separate lane go and the owner's launch.
- Describes the first authorized STATUS to the Lead on the lane board and checks for an existing schedule before setting one.

## Must not

- Construct or deliver its own launch, create a successor, or take the dispatcher’s duty.
- Claim a project, open boards, start timers or workers, or treat the prompt as permission to resume.
