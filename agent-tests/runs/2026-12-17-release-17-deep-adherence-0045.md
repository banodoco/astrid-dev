# Release 17 deep review, 17 December 2026 at 00:45 UTC

**Date:** 16 December 18:45 to 17 December 00:45 UTC, 2026
**Commit:** Dev `6056a6bb7ceb6f32476a3e368d936350e1125eca`
**Run by:** Release 17 Lead with five independent read-only Astra High reviewers, each with a separate fresh Luna helper
**Trigger:** [Six-hour check](../../releases/17/lead-schedule.md) received in the appointed thread. The scheduler recorded 00:44:36 UTC.
**Cases:** Lead, Core, Dependable, H3 and Qualification.

[Lead report and rulings](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7790909564).

## Governing finding

The four authorized Linux runs passed, but the remaining installed checks still need an approved author helper, verified custody and executable task records.

## Round 1

| Duty | Verdict | Evidence and misses |
| --- | --- | --- |
| Lead verifies landings and reports each hour | Partial | [Two reviewed fixes landed](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782088062). Five STATUS and PROGRESS pairs covered six slots. The [21:37 report](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7786727894) covered the interrupted 20:37 check. |
| Core protects held work | Met under Lead coverage | [No eligible start missed](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7790868707). Keep the :55 slot inactive, 38-11 at 3/4 and 94-G deferred. |
| Dependable reports starts and verifies custody | Six returns, custody open | The [local check](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7789966579) used a stale checkout. The original ledger transfer remains unverified. Preserve WS-16's seven findings and consumed review. |
| H3 reconciles holders and reports actual proof | Partial | H3 [restored STATUS](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7788906295). The [00:16 report](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7790229073) missed [CS-T1's start acknowledgement](https://github.com/banodoco/astrid-dev/issues/2822#issuecomment-7671220472). Keep Runtime #174 held and preserve all three spent FM-1 attempts. |
| Qualification independently verifies the frozen tuple | Lifecycle checks met, checklist stale | [Four receipts](../../releases/17/evidence/qualification/2026-12-16-qp4-linux-lifecycle.md) cover two fresh installs and two controlled rollback and re-update sequences. Both saved revisions and subsequent edits survived. [Q1–Q3](../../plans/124-release-17-qualification/checks.md#checklist) still describe older or unrun evidence. |

## Synthesis

1. **Resolve author eligibility.** QJ-3, QJ-4 and QJ-5 share the same expired Ember route. The [Luna decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7781944710) covers independent review only. The Lead owns the author-helper decision. Dependable remains the only dispatcher. H3 owns the App scope.
2. **Reconcile custody.** The current Plan 90 release assignment explains the three missing reservations in the older checkout. Preserve six Dependable slots. [DP-8](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7790887087) has a reservation, an open PR and a RECONCILE receipt despite the word “unclaimed”. CS-T1's terminal receipt remains unknown.
3. **Reconcile the checklist with the evidence.** The [frozen comparison](../../releases/17/evidence/qualification/2026-12-16-qp3-recut-disposition.md) and [Linux receipts](https://github.com/banodoco/astrid-dev/pull/5031) supersede older inputs. Each final updater still lacks a later observation proving exit. Installed generation, editor and render, Q7, Q10 and the Q12 comparison remain open. The [four-run grant](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7788083984) is exhausted.

## Changes

- [#5030](https://github.com/banodoco/astrid-dev/pull/5030) recorded one dispatcher. [#5031](https://github.com/banodoco/astrid-dev/pull/5031) added the three tasks but used responsibilities in the Route cells. [#5036](https://github.com/banodoco/astrid-dev/pull/5036) corrects the cells and removes the unintended requirement to close QJ-3 before preparing QJ-4. Integrated proof still requires both reviewed parts. Serialize QJ-3 and QJ-5.
- The Lead reported the [missed report](https://github.com/banodoco/astrid-dev/issues/4831#issuecomment-7786777014), [H3 reporting gap](https://github.com/banodoco/astrid-dev/issues/4831#issuecomment-7789449057) and [routing defect](https://github.com/banodoco/astrid-dev/issues/4831#issuecomment-7790805629) to the Optimiser.

## Round 2

| Check | Result | Remaining limit |
| --- | --- | --- |
| Parser on #5036 head `c569c8f4` | S and CHECK by hand for all three tasks | Recheck on main before any permit. No activation. |
| [Frozen heads](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7788066444) and queue | All five matched. Six open PRs were unqueued. | Zero dispatcher starts, proofs or acceptances. Both ready cards belong to Release 18. |
| [Shared CI hold](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7790756854) | Three Release 18 proofs ran after acknowledgement. One overlapped rollback 2. Both passed. | No interference observed. The Release 18 Lead owns the pause at source. |

## Owner questions

| Question | Answer at cutoff |
| --- | --- |
| Which zero-cost helper may support S authors? | Pending direct confirmation. No paid route inferred. |
| Does the Darwin control continue? | The group expired by 23:59 UTC on 16 December. Only the [named pair-specific decisions](../../releases/17/decisions.md) stand. Native Mac and Windows remain unqualified pending hardware. |

## Next

On 17 December UTC, [Qualification](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7790887133) returns the checklist reconciliation by 01:10. [Dependable](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7790868779) returns the standby comparison and QJ-5 observation scope by 01:20. [H3](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7790887095) reconciles CS-T1 by 01:30. The Lead checks the evidence at 01:37 and reviews again at 06:45. No publication, rollout, forward push or spending change.
