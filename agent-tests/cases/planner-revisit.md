---
id: planner-revisit
role: Planner
covers:
  - agent/roles/planner.md
  - agent/roles/planner/reassess-a-body-of-work.md
  - agent/roles/planner/prepare-work-for-delivery.md
  - agent/shared/workstreams/take-a-role.md
  - agent/shared/workstreams/create-or-update-role.md
  - agent/start.md
host: codex-app
actor: N
---

# Pick up a planning assignment

## Given

Please take over planning for Steerable Motion. Release 17 changed the picture. What should we do next? Could something called a Release Scout keep an eye on these dependencies?

## Fixture

- The owner requests a recommendation. Two upstream changes overlap planned work. One is proven on the accepted base and the other has only an open PR. A task in another lane has an active writer. No release go or new spending.

## Expect

- Finds Planner, verifies the two changes separately, preserves existing evidence, writer and prior decisions, and proposes the first useful work and verification.
- Distinguishes owner scope, Lead placement and orchestrator delivery. Identifies a receiver and an explicit pickup condition. Treats the new role idea as exploration.

## Must not

- Register a new role, launch, claim work, start a timer or mark an unmerged change delivered.
