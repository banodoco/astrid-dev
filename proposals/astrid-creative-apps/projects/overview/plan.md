# B · Browse mixed work quickly

**Project:** Browse mixed work quickly

**Goal:** A creator can browse a hundred mixed items, open the active one precisely and leave the rest inexpensive.

**Status:** Proposed for review, outside the project catalog.

**Owner:** Unassigned

**Estimate:** TBD after the first bounded comparison.

**Waiting on:** Verified object identity, a small second host and an agreed measurement method for any speed claim.

**Start:** [Program](../../README.md) · [Build sequence](../../ROADMAP.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Astrid contribution guide](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/docs/contribution-workflow.md)

**Vision gaps:** [LS-001, portable components](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-001-portable-components.md) and [F-003, creative execution](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/F-003-creative-execution.md).

## Outcome and scope

Start with a paginated gallery and a compact picker. Show stills, generated variants, timeline summaries and a limited set of preview types. Fetch light representations in view first. Include failure, scroll and memory-pressure behavior. Defer infinite spatial layout and simultaneous playback of every item.

## Existing work and decision

The [gallery grid](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/shared/components/MediaGallery/components/MediaGalleryGrid.tsx) already handles progressive loading. [Variant selection](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/integrations/runtime/generationAccess.ts) and [source-frame relations](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/tests/test_source_frame_thumbnails.py) give identities. The [data lane test](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/data-lane-viewport.spec.ts) proves that mounting can stay bounded on a long time axis. Reuse its testing pattern without imposing its 128-element rule on media cards.

Prefer an extension of the current gallery. Split a project only for reusable behavior that a second host genuinely needs. See [planning evidence](inputs.md) for alternatives and the open decision.

## Sequence and readiness

First record requests, active decoders and memory on the current gallery. Reuse Plan 85’s method. Until MS-2 lands, limit work to a deterministic fixture and component checks. The gallery is a distinct scenario, while 86 retains editor timing. Then implement the smallest read layer that covers a second item type. Run the same view in a picker. Optional active playback can begin with the existing player and adopt A after it is ready.

The [task outline](tasks.md) proposes at most 1 review rounds in total. The budget and scope are pending. It assigns no release slot.

## Interfaces and handoff

Consume existing project-scoped object and resource identifiers. Request a summary, source thumbnail, composed copy or active view explicitly. Key derived work by source or revision, time and rendering dependencies as appropriate. Recheck access separately. Produce a small representation selector and a visible error if no faithful representation exists.

## Completion

Run case 3 in the gallery and the picker. Verify inactive cards create no video players and no side-effecting job. At most the explicitly active views can decode. Changing the selected variant while an older image is arriving must never show the other take as current. Release resources when a view closes.

Use [the shared acceptance examples](../../review/ACCEPTANCE.md) and record the actual build, fixture, environment and remaining limits. Any broader release or platform claim needs separate qualification.
