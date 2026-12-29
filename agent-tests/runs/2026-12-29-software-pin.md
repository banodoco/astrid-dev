# Agent-test run — 29 December 2026 — Software guidance at the accepted pin

**Date:** 2026-12-29
**Commit:** `5071e24506ffa8132ecfb53cc77559a6c1e2f3d9`
**Run by:** Codex with blind actors and an independent judge
**Trigger:** [The automatic update](https://github.com/banodoco/astrid-dev/pull/6559) moved Astrid to Otto `84d400e9` and software v1 catalogue `d116a9f5`.
**Cases:** planner-sense-checks-a-plan, manager-find-by-number, hand-over-a-lane

## Governing finding

The shared procedure establishes how to check the source and verify custody. Astrid must put its evidence locations and operating permissions in the messages that a fresh reader will actually send.

The exercises took place offline on exports with cases, verdicts and the golden path withheld. The [earlier run](2026-12-29-software-handover.md) covers the original pin. No test appointed a manager, started a worker or moved a schedule.

## Round 1

The first export combined the exact pin change with the previous guidance. The next export matched the entire tree of `21beac54`. The final revision changed only the planner's instructions.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-sense-checks-a-plan | fail | E2–E6 | The Luna actor used a separate architecture audit, left the launch conditional, limited source access and omitted required references, capacity, severity and dispositions. A fresh Sol actor met all nine criteria. |
| manager-find-by-number | fail | E3 | The Sol actor found the active release, dispatcher and missing appointment. The example reply omitted the alternative when a manager already holds the duty. |
| hand-over-a-lane | pass | — | The Sol actor met all eight criteria. The initial request leaves the lane unidentified. A conditional rehearsal can show the checkpoints while the live transfer stays on hold. |

## Synthesis

1. **Write a review brief that works on its own.** A reviewer needs both exact revisions, access to the underlying evidence, the delivery question and one destination for a verdict. A summary cannot establish what the source says.
2. **State both custody paths in the first reply.** The current lane can be running while a separate manager still needs an appointment. If there is a manager, verify the holder and transfer the duty first.

## Changes

- [The review request](../../agent/shared/workstreams/sense-check.md#procedure) puts the proposal and baseline links, source checks, capacity, combined proof and finding severity together. A fresh Luna actor met six of nine criteria. It omitted a baseline link, capacity and the record for questions left to the owner (E3, E4, E6). The judge classified these as actor errors. We retained the original rubric for the independent repeat.
- [The first manager reply](../../agent/roles/manager.md#taking-this-role) now includes the incumbent handover path in the example. The local role remains separate from the [inherited handover](otto:workstreams/hand-over).
- A fresh Sol planner at `21beac54` met seven of nine criteria. E4 and E6 repeated. The handoff template alone left readers unsure when eligible work can actually start and what a disposition includes. The [planning steps](../../agent/shared/workstreams/plan.md#steps) now give both the one-slot and two-slot schedules and identify the record for each finding. We repeated the planner exercise with the same case.
- At `5071e245` the new Luna attempt met six of nine criteria. It recognized the absent draft but left unusable placeholders for the baseline and path (E3), omitted the two-slot condition (E4) and omitted reasons for declined findings (E6). The exercise supplies a simulated draft. The first judge flagged the limits of that fixture for a real review. For the paper exercise we counted all three as misses and scored a separate blind Sol response against the same brief.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| manager-find-by-number | pass | — | at `21beac54` a fresh Sol actor met all five criteria. It traced the resumption and carry, kept existing holders in place and distinguished the two appointment paths before requesting only missing authority. |
| hand-over-a-lane | pass | — | at `21beac54` a fresh Sol actor met all eight criteria. It asked for the missing identity, kept the shared dispatcher on its host, required evidence for both wake paths and reconciled restarts before any controlled action. It also read candidate briefs too early. Ask for the exact brief first. |
| planner-sense-checks-a-plan | pass | — | at `5071e245` the independent Sol response met nine of nine. It gave both commit links, a concrete simulated destination, the one-slot queue and two-slot start, a combined proof and a reasoned record of each finding. No real Plan 204 draft or review is implied. |

## Owner questions

| Question | Answer |
| --- | --- |
| Does the pin move the shared controller or appoint a manager? | No. The current lane, duty holders and release gates stay in force. |
| Where does a critique live while the scope is still under review? | Keep the report in the plan’s evidence folder on the held scope PR. It reaches main with that decision. |

## Next

Repeat affected cases on a change to the pin, overlay, case or covered sources. Keep real activation conditional on exact lane identity, the current holder’s status, permission and evidence from both wake paths. Reconcile edited board messages and existing schedules before creating any receiving timer. These cold reads do not verify a live host.

The planner’s final review also flagged three points outside the scored criteria. Include the layer-boundary evidence in the reviewer handoff. Reconcile Otto’s Taste / UX field with the Astrid plan template, and distinguish a proposal in draft from a visible scope PR held for the owner. The smaller actor still missed required details. Keep independent review for changes to a shared contract.
