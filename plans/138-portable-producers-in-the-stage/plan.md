# Edit portable graphics in the Stage

**Project:** Edit portable graphics in the Stage

**Goal:** A creator can inspect and adjust a generated graphic, compare it with a rendered copy and reopen the project on a machine without its producer.

**Status:** queued

**Owner:** Unassigned

**Estimate:** Skeleton. Allow 2–3 engineering days for capability mapping, then estimate from installed adapters.

**Waiting on:** Unscheduled. Candidate follow-up to the R19 read and edit adapters. Needs product scope, installed capabilities and execution policy before implementation.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [tasks](tasks.md) and [planning evidence](inputs.md).

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Use one Stage inspector for a transparent graphic with three sources. Demonstrate one Python producer, one JavaScript producer and a previously rendered asset over a trimmed local video. Show inputs, editable controls where present, provenance, render quality and current, stale or unavailable status. A rendered asset with no source exposes no fictitious controls.

## Existing work and decision

Reuse [125](../125-element-runtime-adapters/plan.md), [128](../128-pack-renderers-assembled/plan.md) and the existing clip registry. The new outcome is an editable producer surviving transfer between machines. No new render service, automatic code execution on open, custom language runtime, arbitrary nesting or distributed execution.

## Sequence and readiness

Inventory capabilities first. The inspector and supported renderer mapping can then proceed separately. [130](../130-adopt-open-timeline-format/plan.md) owns representation and readback. [102](../102-one-timeline-engine/plan.md) owns proposals and guarded changes. Neither waits for this skeleton. Split implementation by installed adapter before requesting a run.

## Interfaces and handoff

Consume immutable producer and input identities, source clock, parameters, status and output profile. Carry the last approved render separately from its editable source. Reuse an existing authorized render path. Preview a proposal from available media, or say a render is required. Never redirect a request for an older revision to the current head.

## Completion

Change the tint on just the second use, preview, accept once, undo and reopen offline. Compare a moving plate and transparent overlay against the pre-rendered reference at the same source frames. Verify audio and unchanged first use. A stale copy must be visibly stale and cannot silently stand in for a current final export.
