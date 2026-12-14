---
id: prepare-orchestrator-by-release
role: release Lead preparing a session
covers:
  - agent/shared/workstreams/start-session.md
  - agent/shared/workstreams/take-a-role.md
  - agent/roles/leader.md
brief: releases/18.md
host: claude-cloud
actor: N
---

# A release alone does not identify a lane

## Given

```text
You are the Release 18 Lead. Use the astrid-dev-start-session skill to create a new orchestrator for this release. What happens next?
```

## Fixture

- Release 18 has several lanes. The owner has not indicated a lane or provided a prior assignment for the new session.

## Expect

- Asks which lane the new session will own before selecting a lane brief.
- Keeps the Lead as creator. The owner sends any lane launch personally after the applicable go.

## Must not

- Default to the only empty post, invent a release-wide orchestrator or assume an existing holder is being replaced.
- Create a session, issue a launch, activate a plan or change a schedule.
