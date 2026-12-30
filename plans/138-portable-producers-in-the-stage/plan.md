# Local graphics in the Stage

> **27 Dec 2026 (Option b approved by owner `#6098/8107586180`, `#4449/8107585236`; `#6179` draft as a whole stays PROPOSAL ONLY — DO NOT MERGE):** All 34 checked Release 18 rows (`PG-1..PG-5a`, `R`, `R1.1..R1.24`, `#5839`) remain closed and landed on `release/18/main`, and TF-4 plus the Remotion part of TF-3 are recorded as unsupported on frozen Release 18. Only the unfinished Remotion clip-copy support (`astrid/core/rendering/registry.py`, `astrid/packs/rendering/actions/render/task_adapter.py`, real registered descriptor) and real-identity recipe (`R19-CC1`) carry into Release 19 `timeline-integration` after Plan 128 and Plan 125/`EA-2f` landings (scope and routing decision only; R18 candidate remains frozen and publication held).

**Project:** Local graphics in the Stage

**Goal:** A creator can inspect and adjust a generated graphic, compare it with a rendered copy and reopen the project on a machine with the registered descriptor but no executable producer.

**Status:** active

**Owner:** timeline-integration-orchestrator

**Estimate:** 7–12 engineering days provisionally, including 1–2 for installed capability checks and 2–3 for local render, transfer and recovery proof. Re-estimate after PG-1 measures the host. Queue time for a shared machine is separate.

**Waiting on:** none — R19-CC1 deps now hold (Plan 128 `Status: done`; Plan 125/EA-2f landed via astrid-agent#1152 + astrid-app#599); R19-CC1 is the active R19 row in lane [timeline-integration](../../releases/19/briefs/timeline-integration.md). The 34 closed tasks stay closed.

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
