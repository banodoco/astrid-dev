# 121 — Timeline commit contract

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-121 5c51d3a76f2e9d50494d00c9f7821acc394789e6. Wait for 38-R18. Keep the final review hold and Q5 comparator.

**Project:** Timeline commit contract

**Goal:** Every timeline commit has a truthful outcome and authenticated media and undo effects.

**Status:** active

**Owner:** fixes-orchestrator

**Estimate:** About 13–20 engineering days, including 3–6 days for history-read cost, an estimate based on #2603's L.

**Waiting on:** nothing dispatched; the remaining rows (`R1.1`, `R1.5`) are held in [fixes](../../releases/18/briefs/fixes.md) behind Plan 38's `38-R18` Agent re-vendor and the installed Q5 comparator venue, preserving `astrid-agent@5c51d3a76f` and `astrid-runtime@71385655b2`.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-001 — Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary).

## Outcome and scope

Every timeline commit, whether from the editor or an agent, ends in exactly one outcome: accepted, moved, refused or unavailable. A refusal is terminal and never retried as a conflict. At the provider's candidate boundary one set of authenticated evidence is reconciled against all media associations introduced from base to final candidate. Every reversible step carries exact effect images so undo authenticates, including numerically equal `0` and `0.0`. An installed-versus-fixture parity corpus proves packaged Agent and Runtime pairs behave like fixtures. Release 17 also profiles and fixes Runtime history-read replay and pagination cost while retaining integrity checks, reconciled with Plan 75 CC-2. Scope is Agent and Runtime; Plan 63 owns the App decoder, corpus and edit-kind sweep, undo experience and end-to-end soak.

## Existing work and decision

Reuse Release 16's stopgaps and existing admission and outcome paths; do not build the old rule registry. The owner chose reconciliation in [#2603](https://github.com/banodoco/astrid-dev/issues/2603), and the Lead split the work at the repository seam; see [inputs](inputs.md#planning-evidence) and [Plan 63's scope review](../63-dependable-saving/evidence/2026-12-02-scope-review.md).

## Sequence and readiness

R17-0 prepares cards and pins the R16 base containing `ee2d63f6`; DS-4 starts now. CC-4 can proceed alongside DS-4; RS1 follows both and protects downstream evidence and inverse work from a changed contract. CC-3 and CC-13/14 follow RS1, then parity and final review. The two review rows have a total budget of at most 2 rounds. See [tasks](tasks.md). Phase 1 establishes outcomes; phase 2 delivers authenticated candidate and inverse evidence and parity. Recording this plan does not itself authorize implementation.

## Interfaces and handoff

Consumes Release 16 Agent and Runtime, re-pinned to exact SHAs at run setup, including Agent `ee2d63f6` (merged #718, #2576 and #2595 via #720). Produces the Agent-owned reply fixture with its hash for Plan 63 DS-3, Runtime outcome fields, authenticated candidate evidence and exact inverse images. Installed parity records the packaged pair and pins used; Plan 63's soak proves integration across both plans.

## Completion

Tests demonstrate all four outcomes, terminal refusal, same-key unavailable replay, distinct writers, authenticated coverage of final candidate associations, and exact forward and inverse images including `0`/`0.0`. The same corpus runs on fixture and installed pairs with matching identities, pins, requests and outcomes. Plan 63's real-route sweep and installed soak remain the end-to-end proof; the original installed add-only cause is not established by #2603.
