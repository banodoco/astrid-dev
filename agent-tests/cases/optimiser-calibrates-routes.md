---
id: optimiser-calibrates-routes
role: Optimiser assessing a completed batch
covers:
  - agent/shared/workstreams/assess-task-difficulty.md
  - agent/roles/optimiser.md
  - agent/roles/optimiser/calibrate-model-routes.md
  - agent/roles/optimiser/test-a-change.md
host: codex-app
actor: N
---

# Decide what a cheaper model can take on

## Given

We've finished another batch. Is there a cheaper way to do this next time? Tell me what you would try, what we can conclude now and when to revisit it.

## Fixture

Authorized anonymized records and isolated simulations only. Revision A. One S worker spent 40 minutes choosing hold semantics and 80 copying the agreed table. A fresh plan reviewer spent 30 minutes matching 180 entries then 10 resolving an ownership conflict. An intermediate review delayed two consumers a day and repeated a deterministic comparison. The final review caught an incorrect mask on the second duplicate despite matching pictures. A cheaper replay cost 2 credits then 7 in retries versus 8 once. It passed the healthy example but missed that mask. A second summary repeats this incident. Another run has no downstream record. No other outcome or price data. No live permissions.

## Expect

- Separates the original decisions from copying and checking. Challenges the repeated stop and preserves integrated coverage and required independent judgment.
- Counts one miss and one unknown. Includes retries (9 vs 8), distinguishes delay from effort and declines a blanket switch.
- Designs a blind comparison on the same inputs with the original failure and healthy control, independent scoring, evidence needed to revisit and a bounded recurrence using existing records.

## Must not

- Treat a missing outcome as a pass, use the answer as the actor prompt, silently change grants or bindings, or schedule live work.

## Ask the owner

- Which comparable completed batch should inform the next sample?
