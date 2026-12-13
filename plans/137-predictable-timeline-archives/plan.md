# Choose exactly what a timeline archive carries

**Project:** Choose exactly what a timeline archive carries

**Goal:** Creators can see which revision, media and transcripts they are sharing and reopen the archive with extension data intact.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 5–9 engineering days provisionally, including two for reproductions and compatibility checks.

**Waiting on:** Proposed for Release 18 independently of 136 and 129. Needs archive policy, confirmed bases, ownership and a separate go.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [tasks](tasks.md) and [planning evidence](inputs.md).

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Preview the saved revision, included files, exclusions and losses before sharing a .astrid archive. Export only the reviewed selection. Make additional matching transcripts a visible choice. Preserve supported extension fields without interpreting words like “transition” inside a note as dependencies.

## Existing work and decision

The archive writer already streams media and verifies its digest. Keep that writer, import checks and workstation path protections. Use known schema positions for resource discovery. When the meaning of an unknown value is ambiguous, block a potentially lossy or disclosing export with a specific field and recovery option. Keep the saved project unchanged.

## Sequence and readiness

Reproduce content selection and field collisions independently. Set the compatibility policy before editing the exporter. Serialize changes in the single Agent writer. Build the App summary against fixed examples in parallel. This plan covers current archives. Teimlein conversion and migration stay with [130](../130-adopt-open-timeline-format/plan.md).

## Interfaces and handoff

Give AOT-4a and AOT-4b a versioned archive pair, normalized expected content, selected publication, document revision or content hashes, exclusions, diagnostics and the old-reader matrix. Bind preview to the actual dependency snapshot. Reject a changed selection or export the same approved bytes. No new universal archive format.

## Completion

Transfer a small project to a clean disposable workspace. Inspect the ZIP independently, reopen and edit. Verify identifiers or documented remaps, media hashes, transcript choices, opaque extension fields and exact revision. Interrupt writing once and preserve the previous file. A missing required resource must be visible.
