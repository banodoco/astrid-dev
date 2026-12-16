# Predictable timeline transfers

**Project:** Predictable timeline transfers

**Goal:** Creators can see which revision, media and transcripts they are sharing and reopen the archive with extension data intact.

**Status:** done

**Owner:** timeline-fit-orchestrator

**Estimate:** 5–9 engineering days provisionally, including two for reproductions and compatibility checks.

**Waiting on:** Release 18 · [Timeline fit and finish](../../releases/18/briefs/timeline-fit.md). Confirm scope, review limits, branch pins, venue and scoped RESUME. Confirm the sharing default and backup exception in D1.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [tasks](tasks.md) and [planning evidence](inputs.md).

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Preview the saved revision, included files, exclusions and losses before sharing a .astrid archive. Export only the reviewed selection. Make additional matching transcripts a visible choice. Preserve supported extension fields without interpreting words like “transition” inside a note as dependencies.

## Existing work and decision

The SDK writer verifies streamed media digests. The App stream checks length. Verify digests in both paths and preserve import checks and workstation path protections. Use known schema positions for resource discovery. When the meaning of an unknown value is ambiguous, block a potentially lossy or disclosing export with a specific field and recovery option. Keep the saved project unchanged.

## Sequence and readiness

Reproduce content selection and field collisions independently. Pin the existing selection interface and synthetic cases in ARC-1 and ARC-2. Confirm D1 before changing sharing defaults. If preview cannot identify the exact dependency snapshot, hold dependent changes for a contract decision. Serialize changes in the single Agent writer. Build the App summary against fixed examples in parallel. This plan covers current archives. Teimlein conversion and migration stay with [130](../130-adopt-open-timeline-format/plan.md).

## Interfaces and handoff

Give AOT-4a and AOT-4b a versioned archive pair, normalized expected content, selected publication, document revision or content hashes, exclusions, diagnostics and the current reader results. Bind preview to the actual dependency snapshot. Reject a changed selection or export the same approved bytes. No new universal archive format.

## Completion

Plan review covers the candidate and reproducible controls. The Qualifier verifies the following installed claims under [Release 18 qualification](../../releases/18/qualification.md#timeline-fit-and-finish) before lane closure.

Transfer a small project to a clean disposable workspace. Inspect the ZIP independently, reopen and edit. Verify identifiers or documented remaps, media hashes, transcript choices, opaque extension fields and exact revision. Interrupt writing once and preserve the previous file. A missing required resource must be visible.

## Delivery

Give [PG-5](../138-portable-producers-in-the-stage/journey.md) the two writer commands, selected and excluded content digests, remap rules, reader matrix and interrupted-write control from ARC-6. Allow disk for both the untouched destination and temporary archive. Measure peak usage and cleanup after cancellation.

**Completion evidence:** https://github.com/banodoco/astrid-agent/compare/7ae3c7fdef16e64b14756defcb6ffc1ecfa8d25a...20a90665a9f9c14fa14efca9e54fde4ef38cec4a; https://github.com/banodoco/astrid-app/compare/7dc99e49521fc40e4d2535af20ef51b2b239ac40...b4bd88b4d09b6dc8be533cc3abe499867e829f9c; https://github.com/banodoco/astrid-dev/pull/4651
