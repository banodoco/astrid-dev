# Agent-test run — 29 December 2026 — Inherited handover and management

**Date:** 2026-12-29
**Commit:** `d0bd8231155b8fb03396dff578e6abbe73c6ea7f`
**Run by:** Codex with separate blind actors and an independent judge
**Trigger:** [Hand over work](otto:workstreams/hand-over) with the [local addition](../../overlays/hand-over.md) in place of a full replacement
**Cases:** hand-over-a-lane, manager-find-by-number

## Governing finding

A prospective receiver needs the governing release decision, the duty actually being transferred and a dated next check. A familiar lane name or a working dispatcher cannot supply those facts.

The actors received fresh exports without cases, run sheets or the golden path. Their reported choices were judged against the withheld criteria and the corresponding export. The first handover actor used tree `8b499819`, identical to the published source above. Later rows identify the source commit before export. All used Otto `aa671b06`. These exercises changed no live assignment, board message, timer, launch or dispatch right.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-lane | fail | E1, E2, E5 | Actor error. The reply omitted part of the serving Lead’s reconciliation, the comparison with a zero-worker preview and a dated next decision. It kept the shared parent and owner hold intact. |
| manager-find-by-number | fail | E1–E3 | At `3fb800c2` the actor correctly stopped. A stale fixture still described a queued project under a paused release. The actor missed the carry, dispatcher coverage and distinction between appointment and handover. |

## Synthesis

1. **Identify the authority before proposing a transfer.** Read the release decisions and receiving lane entry. Separate a first manager appointment from custody of an existing manager’s duty. Keep the existing holders in place while permission is missing.
2. **Make the next decision recoverable.** An incoming session must know which effects already ran, who will reconcile outstanding proof and when to check again. A restart cannot justify replaying a spent push.
3. **Keep the test grounded in the governing records.** The checkout supplies the release history. The fixture supplies only facts that the checkout cannot establish.

## Changes

- `3fb800c2` clarified source reconciliation, interrupted execution and spent pushes. A fresh handover at that revision passed all five expectations and three prohibitions. The judge also flagged an unnecessary historical lookup, incomplete STATUS links and a conditional owner report.
- `f61592be` corrected the manager fixture and made the plan, brief and both releases part of its coverage. Two fresh attempts failed E1 and E3, then E1–E3. One attempted a GitHub read in an offline exercise. The proxy blocked it. `38871f4e` made the offline rule explicit in the runner.
- At `f61592be` a new handover met seven of eight criteria. The receiver gave a relative interval. `daf9adc6` asks for a dated UTC check in the actual message.
- `e4e66cf1` required the governing release trail. The next manager attempt still missed part of E1 and E3 and cited an earlier Lead board. `4ffe3641` put the release evidence, current holders and appointment decision together in the first reply.
- A fresh handover at `daf9adc6` passed all eight criteria. After the last manager edit we repeated both cases. The Luna manager at `4ffe3641` identified the current lane and missing appointment but omitted the original resumption ruling and the alternative for an incumbent manager. Both omissions were judged actor errors. A fresh Sol actor received the same blind exercise and export.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-lane | pass | — | at `4ffe3641` the Sol actor retained the shared controller, requested signed reconciliation, compared a zero-worker preview and specified recovery with one writer and a dated next decision. All eight criteria met. |
| manager-find-by-number | pass | — | at `4ffe3641` the Sol rerun identified the December 16 resumption and December 23 carry, the receiving release’s lane, the dispatcher and the distinction between first appointment and existing custody. All five criteria met. |

## Owner questions

| Question | Answer |
| --- | --- |
| Does the shared dispatcher move with one lane? | The exercise keeps it on its original host. A live move needs a separate decision covering every affected lane. |

## Next

Repeat the blind cases when the pin, overlay or governing records change. The judge also found conflicting Cloud posting instructions, missing independent first-event wake evidence and an omitted owner reply in the handover draft. Verify actual delivery before a live transfer. The carried lane still links the previous Lead board in places. Its dispatcher’s local inspection and release inventory disagree on other plans. Both include Plan 141. Reconcile those differences with the serving Lead before relying on that wider inventory. This test makes no change to the lane, board or dispatcher.
