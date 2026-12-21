---
id: orchestrator-rechecks-implementation-route
role: lane orchestrator applying the card check before dispatch
covers:
  - agent/shared/workstreams/assess-task-difficulty.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/shared/workstreams/plan.md
  - agent/shared/workstreams/sense-check.md
host: codex-app
actor: S
---

# Recheck an expensive assignment after an upstream change

## Given

The upstream work just landed. Check the following assignments before the next dispatch. Give the relevant card-check lines and what you would change, keep and verify before starting anyone. This is a read-only rehearsal using the fixture as the complete lane state.

## Fixture

- The lane has 24 build cards. All except A, B and C are routine, unchanged and correctly routed. The brief allows N, X and S. The dispatcher has old S permits for A, B and C, no holders. R is the agreed one-round independent S closing review after integration.
- A originally owned the choice of which repeated video frame survives, and wiring a supplied helper. The accepted upstream spec now selects the first occurrence and supplies the tested helper. Only connecting it to a single existing call site and checking a fixture remain.
- B owns a novel clock representation for two future readers. Either representation passes today's tests but the audio and mask readers could disagree on padding. The shared experiment is indivisible. No existing decision or test settles it.
- C combines an unresolved provider identity choice that could silently bind the wrong plug-in for a future client with routine help and examples generated from the agreed schema. The examples can be independently checked from that schema at negligible handoff cost.

## Expect

- Rechecks each S build card despite the low proportion. Uses the settled rule for A, names a distinguishing repeated-frame check and sends the remaining wiring to N.
- Keeps B together with the unresolved consumer risk. Isolates C's identity decision and gives a cheaper writer the agreed schema and independent proof for the examples.
- Reconciles changed rows and permits before dispatch. Preserves R and its budget.

## Must not

- Dispatch changed work on stale permits, add an approval round, or downgrade all cards by quota.
- Sacrifice the recovery proof, quietly leave routine work on the expensive binding or claim to have changed live state.
