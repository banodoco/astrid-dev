# A · Play a cut outside the editor

**Project:** Play a cut outside the editor

**Goal:** A creator can open the same saved cut in a small app or the studio and see the requested frame with the correct sound.

**Status:** Proposed for review, outside the project catalog.

**Owner:** Unassigned

**Estimate:** TBD after the first bounded comparison.

**Waiting on:** A supported read path, an approved media access model and a stable profile for the first consumer.

**Start:** [Program](../../README.md) · [Build sequence](../../ROADMAP.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Astrid contribution guide](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/docs/contribution-workflow.md)

**Vision gaps:** [LS-006, independent clients](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-006-independent-creative-foundation.md) and [LS-001, portable components](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-001-portable-components.md).

## Outcome and scope

Provide a small versioned viewer and a Remotion adapter for a defined profile of ordinary video, stills, cuts, a repeated shot, a gap and audio. First use a generated local fixture, then a Runtime-backed saved revision. Exclude general editing, a new durable format, native rewrite, arbitrary downloaded effects and an export service.

## Existing work and decision

The [App preview](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.tsx#L153-L191) already handles placement and audio focus. Preserve the existing controls and two-player behavior. Separate the view from the editor provider, global shortcuts, panel registry and studio bootstrap. Keep a hosted instance in the existing panel. The independent consumer imports only the viewer and the public client.

Keep a separate project only if the player needs its own distribution and compatibility tests. A small App refactor belongs with its host. See [planning evidence](inputs.md) for alternatives and the open decision.

## Sequence and readiness

Agree on the input needed for one revision. Wrap the current player. Mount the wrapper in both hosts. Test missing media and stale frames. Add an alternate backend only as a later measured experiment. Plans 102 and 130 retain editing and format authority.

The [task outline](tasks.md) proposes at most 2 review rounds in total. The budget and scope are pending. It assigns no release slot.

## Interfaces and handoff

Consume a project and resource identity, revision or explicitly labelled draft, time, authorized media resolver and supported features. Emit local playback state, requested and presented positions, content identity and any unavailable feature. No credentials in the reusable description. A stale seek, detached surface or revoked resolver must never publish a newer-looking frame. A known current render may stand in with a visible label.

## Completion

Verify the four numbered frames and continuous music in case 2, then switch revision during a pending seek. Move the real panel and alternate focus between two players. Check that the independent build has no dependency on the editor shell. Hand B and C the smallest consumer example and supported feature list.

Use [the shared acceptance examples](../../review/ACCEPTANCE.md) and record the actual build, fixture, environment and remaining limits. Any broader release or platform claim needs separate qualification.
