# Release 17 friction sweep

**Project:** Release 17 friction sweep
**Goal:** Existing advertised creative journeys work dependably: eliminate reproducible bounded failures, and route deeper causes to the right owner without patching symptoms.
**Status:** done
**Owner:** core-orchestrator
**Estimate:** None left.
**Waiting on:** —

**Vision role:** Foundational enabler — reliable everyday product journeys.

**Template:** sweep

## Release 17 closeout

Complete. The owner's [Release 17 publication ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7854644710) (18 Dec 2026) closed the release with the sweep listed in it: all 16 rows, both review rounds included, landed with their merged SHA and READY-PROOF and are in `release/17/main`. Frictions found after the freeze are filed through [Follow-up](../../agent/shared/workstreams/follow-up.md), and a still-broken supported journey stays a Plan 124 gate rather than a new sweep row.

## Outcome and scope

Run the [manager sweep workstream](../../agent/roles/manager/sweep.md) on the twelve recorded items and the [shipping issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md); verify on installed Release 16 before fixing, with each check made red first. Stop dispatch at Release 17 freeze; route unfinished work and close out Later before the plan PR. The whole sweep is not a shipping gate; reproduced failures blocking a supported 0.1 journey are, through [Plan 124](../124-release-17-qualification/checks.md). Do not defer harm merely because a freeze was reached. Intake is refreshed through [Triage](../../agent/shared/workstreams/triage.md). Owned issues go to their existing task; only independent bounded fixes enter the four rolling slots. Larger causes get a cause note, independent sense check, owner disposition and named scope; never weaken custody or save checks. Already-fixed reports are verified and closed, not reimplemented. The separate Qualifier feeds new observed failures back into triage and judges the integrated candidate.

## Existing work and decision

Reuse existing product paths and tests, and the earlier partial fixes recorded in [triage](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md). The owner accepted the sweep and routing; see [inputs](inputs.md).

## Sequence and readiness

On the core orchestrator's GO, the manager runs SW-0a/SW-0b/SW-0c from current `release/16/main`, recording the available installed baseline, intake, named dispositions and checked proof kinds. After Release 16 Final and the `release/17/main` cut, pin the exact installed baseline and refresh the fixed checks before dispatching SW-1 by the existing sweep procedure: four rolling slots within hardening's shared capacity cap, red first, one writer per overlapping function, escalation by evidence from N through X/S to high judgment, then cause or defer. Compare the integrated plan to the release base after about four merges and before its PR. SW-2 routes Later, then the existing R review. The `down` authority question goes to the owner before any such change.

## Interfaces and handoff

Consume the release's pinned Agent, Runtime and App sources; record exact revisions before dispatch. Produce tested fixes and evidence on the corresponding plan branches for integration into Release 17. Reclassify a contract change as a cause.

## Completion

Each item is landed or reclassified with red-to-green or already-fixed evidence, every cause and owned issue has a linked destination, Later is closed out, and the release-branch comparison is recorded. Any still-broken supported journey remains an open Plan 124 Tier 1 gate, even if it leaves this sweep at freeze. Tests use disposable fixtures; they do not establish live-install or platform coverage beyond their stated contexts.
