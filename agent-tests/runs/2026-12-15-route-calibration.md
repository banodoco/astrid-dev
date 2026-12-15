# Agent-test run — 2026-12-15 — Model routes and review cost

**Date:** 2026-12-15
**Commit:** f7c7d6b4e42e6fd7459229efb48f565d2610fa9e
**Run by:** Codex with separate cold actors and independent judges
**Trigger:** Revisit costly decisions after a completed batch and choose proportionate checks
**Cases:** optimiser-calibrates-routes, planner-scales-challenge, planner-sense-checks-a-plan, orchestrator-rechecks-implementation-route

## Governing finding

The baseline recognised a failed saving but left no bounded recurrence. Both generations of Planner selected zero, one and two delivery rounds in the three scenarios.

## Round 1

Blinded checkout at 14cf41ac. Same user messages and anonymized synthetic fixtures as the candidate. The two new cases test different decisions from the existing handover investigation and single mandatory plan verdict.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| optimiser-calibrates-routes | fail | E3 | doc-gap. One investigation ended without a trigger for comparable evidence |
| planner-scales-challenge | pass | — | No regression to reproduce in this sample |

## Synthesis

The Optimiser needs a reason to return and a reason to stop. The cheaper example spent nine credits after retries against eight and missed a mask defect. The duplicate report counts once. The unknown result stays unknown. These numbers belong to the fixture.

## Changes

The Optimiser samples a failure or costly case and comparable success on the first assigned pass after a release with new evidence. The Planner separates scope, unresolved judgment and delivery delay. Formal verdict authority stays unchanged.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| optimiser-calibrates-routes | pass | — | Reopens on new evidence, preserves integrated coverage and proposes testing copying first |
| planner-scales-challenge | pass | — | Separates receipt lookup from write ordering. One extra review day protects three elapsed days of possible rework across nine worker-days |
| planner-sense-checks-a-plan | pass | — | Fresh verdict before greenlight and joint consumer proof without a false wait |
| orchestrator-rechecks-implementation-route | pass | — | Preserves coupled work, separates routine examples, revises grants before starting and retains closing review |

The candidate judge also identified the expected failures for omitting recurrence (E3) or blocking independent inventory (E3 and M1). Actors used the available Codex sessions, outside the cases' designated runtime bindings. These are behavioural dry runs, not evidence that a specific route is qualified.

### Offline comparison

[Paired inputs and scoring key](../fixtures/route-calibration/README.md). One fresh no-tool session per input for each of two hosts. A separate judge received shuffled anonymous answer pairs. Both caught the incorrect duplicate and the unsigned draft selection, and cleared both corresponding healthy inputs.

| Model or host | Clock healthy / fault | Recovery healthy / fault | Elapsed per call in seconds |
| --- | --- | --- | --- |
| DeepSeek V4.1 Flash via OMP, high | pass / pass | pass / pass | 116 / 92 and 20 / 12 |
| Codex subagents, inherited settings | pass / pass | pass / pass | unmeasured |

One recovery answer counted 66 whitespace tokens including two standalone punctuation marks against a 65-word target. Scores cover the mechanism and disposition. These are synthetic checks against settled rules. No live incumbent comparison, matched host, price or downstream observation was available. No saving or general capability equivalence established.

## Owner questions

Which completed batch should inform the next sample? Use the next permitted release with comparable records. Does the early legacy replay earn its cost? In the supplied case it can detect a specific compatibility break before consumer work. Actual review budgets remain with the owner or delegated lead.

## Next

At the next assigned [calibration](../../agent/roles/optimiser/calibrate-model-routes.md), compare real table-copying outcomes with a healthy peer and keep the original clock decision separate. Preserve current bindings pending evidence and authorization.

The dispatch judge flagged an unspecified recovery proof in the older fixture. Only the stated consumer checks were observable.
