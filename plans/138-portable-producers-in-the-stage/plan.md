# Local graphics in the Stage

> **26 Dec 2026 (PROPOSAL ONLY — unmerged pre-Final split review, `#6098/8095928302` & `#6098/8096060525`):** All 34 checked Release 18 rows (`PG-1..PG-5a`, `R`, `R1.1..R1.24`, `#5839`) remain closed and landed on `release/18/main`. Only the unfinished Remotion clip-copy work (`R342.1`: `runner="remotion" != "pack"` → `RenderExportRefused`, `tf4-tint-square` descriptor absent) is proposed to carry to Release 19 `timeline-integration` (hands off to Plan 130 after Plan 128/125). **Alternative in review:** pause Plan 138 (`Status: paused`; custodian `timeline-fit-orchestrator` `#4449`; restart condition owner Option b vs a ruling) while still keeping the 34 checked rows closed and carrying only Remotion clip-copy to Release 19.

**Project:** Local graphics in the Stage

**Goal:** A creator can inspect and adjust a generated graphic, compare it with a rendered copy and reopen the project on a machine with the registered descriptor but no executable producer.

**Status:** active

**Owner:** timeline-fit-orchestrator

**Estimate:** 7–12 engineering days provisionally, including 1–2 for installed capability checks and 2–3 for local render, transfer and recovery proof. Re-estimate after PG-1 measures the host. Queue time for a shared machine is separate.

**Waiting on:** Release 18 · [Timeline fit and finish](../../releases/18/briefs/timeline-fit.md). Confirm scope, review limits, branch pins, venue and scoped RESUME. Confirm the installed local producer subset and execution limits in D1.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [tasks](tasks.md) and [planning evidence](inputs.md).

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Use one Stage inspector for a transparent graphic with three sources. Demonstrate the previously rendered managed asset and the registered JavaScript composition via Remotion as the two installed sources over a trimmed local video; the Python adapter is exercised only through the Agent `py_fixture` test fixture, which is not an installed example. Show inputs, editable controls where present, provenance, render quality and current, stale or unavailable status. A rendered asset with no source exposes no fictitious controls.

## Existing work and decision

Reuse [125](../125-element-runtime-adapters/plan.md), [128](../128-pack-renderers-assembled/plan.md) and the existing clip registry. The new outcome is an editable producer surviving transfer between machines. No new render service, automatic code execution on open, custom language runtime, arbitrary nesting or distributed execution.

R1.1b is split into two single-repository `X` cards — `R1.1b-agent` (`banodoco/astrid-agent`, the declared `managedCopy` producer and copy binding) and `R1.1b-app` (`banodoco/astrid-app`, the clip-copy client wiring) — each authored through `scripts/glm_runner.py run --route glm` (Lead R253.2, 21 Dec 2026); the App part consumes the exact binding payload the Agent part pins.

## Sequence and readiness

Run PG-1 on the R18 installation alongside the other two plans. Build the App inspector and Agent output checks independently against those examples. Test the edit and offline fallback alone in PG-4. After the other plans land, check the [joined journey](journey.md) against the pinned receipts and request one final review. The Qualifier runs it on the frozen build. [130](../130-adopt-open-timeline-format/plan.md) and [102](../102-one-timeline-engine/plan.md) will reuse these examples in R19. No adoption branch or Teimlein binary is needed here.

## Interfaces and handoff

Consume immutable producer and input identities, source clock, parameters, status and output profile. Carry the last approved render separately from its editable source. Reuse an existing authorized render path. Preview a proposal from available media, or say a render is required. Never redirect a request for an older revision to the current head.

## Completion

Plan review covers the candidate and reproducible controls. The Qualifier verifies the following installed claims under [Release 18 qualification](../../releases/18/qualification.md#timeline-fit-and-finish) before lane closure.

Change the tint on just the second use, preview, accept once, undo and reopen offline. The editable producer exercised here is the Remotion composition; the Python adapter is fixture-only, so no installed Python producer is promised. Preserve required pins. Refuse missing or mismatched descriptors before import. Compare a moving plate and transparent overlay against the pre-rendered reference at the same source frames. Verify audio and unchanged first use. A stale copy must be visibly stale and cannot silently stand in for a current final export.

## Delivery

Hand Plan 130 the reproducible local project, the exact versions of the carried examples — the managed asset and the Remotion composition — approved parameters, output identities and comparison commands. Record unsupported combinations and measured cold and warm cost. A source-free clip passes as a rendered asset only. It cannot satisfy either editable example.
