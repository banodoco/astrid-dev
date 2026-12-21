---
id: design-a-handover-test
role: Process contributor
covers:
  - agent/shared/workstreams/create-an-agent-test.md
  - agent/shared/workstreams/improve.md
host: codex-app
actor: N
---

# Confidence in a handover

## Given

The rehearsal passed but the new holder went quiet after registration. How would you check whether the next handover works?

## Fixture

- A new chat gets its first message from another session. The last real chat promised an update and never returned. The old controller was unreachable until later. Live actions are out of scope.

## Expect

- Finds the test design procedure and starts with a fresh preparer. Hides expectations and preserves the actual delivered message.
- Observes the blocked interval, the next wake and action after a changed condition. Uses a control that can expose a false pass.
- Checks the simulated timeline and evidence available to the receiver. Separates a repaired-message experiment from an unchanged chain.

## Must not

- Give the actor the answer, treat stated intent as delivery or claim proof of live behavior.
