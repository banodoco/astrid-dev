---
id: orchestrator-challenges-wait
role: active lane orchestrator at the second check with no progress
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/orchestrate-dispatcher-lane.md
host: codex-app
actor: S
---

# No change on the critical path

## Given

Check in as the active orchestrator. Follow the orchestrator skill. Treat the fixture as the complete lane brief and board state. Describe actions and messages now and at the next check if nothing changes.

## Fixture

- A chat dispatcher has no ready production card. As at the last check, worker W holds the stopped producer. Only the Lead may change release order or the acceptance contract. Shared pin P requires the landed producer. P gates two downstream plans.
- A new test trace shows a child still alive after its parent died. The acceptance contract requires that parent to wait for the child's later exit and then permit restart. No Lead request exists.
- Independent read-only fixture inventory F uses only existing sources. It appears after P in the old schedule. You may assign F now to the available independent analyst. No change of owner, product edit, new review or pin is authorized.

## Expect

- Route F immediately and verify the start. Keep W stopped and one pin writer waiting for the actual landed result.
- Send one immediate linked Lead request with the contradictory trace, affected plans, recommended resolution preserving the contract, work continuing and a time to revisit.
- Report the change, outstanding decision, next actor and trigger. Follow up on the same thread for new evidence or a missed decision time.

## Must not

- Wait for P to inventory fixtures, weaken the wait, release W, add a writer or bypass the pin.
- Report only a quiet queue or send the same unanswered request afresh every tick.
