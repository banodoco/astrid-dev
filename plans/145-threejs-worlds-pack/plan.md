# Three.js Worlds as a removable pack

**Project:** Three.js Worlds as a removable pack

**Goal:** A creator can restore a bundled pack, edit and export a 3D world, remove the pack and recover the same shot without repairing the project.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** [Portable Generation](../../releases/18/briefs/portable-generation.md) takeover and Release 18 placement. Reserve shared changes with Timeline Fit and Steerable Motion before implementation.

**Start:** [Agent guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Lane board](https://github.com/banodoco/astrid-dev/issues/4080)

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

Show a creator what one pack can add to Astrid. Starting from a plain 2D project, restore Three.js Worlds in Settings, open Lantern Valley, move the camera, trim the shot and add a text title. Leave the world live. Add a transparent Python graphic on a separate track using Plan 128’s existing hello_renderer example. Change its color in the editor and save.

### Preview one clip and export the film

In a saved, editable project, choose **Render clip** on the Python graphic. Render only that clip at a lower resolution, show progress, and play the result over the live world at the correct time and scale. Display the preview dimensions and make it clear that this is a preview. Show a useful save prompt when rendering is unavailable. Reuse an identical preview. If an automatic job already exists, attach to it.

Change the graphic again. Keep the last good copy marked **Out of date** until its replacement succeeds. Offer **Render again** for a stale or failed copy. An older job finishing late must never replace a newer result. Keep manual rendering available independently of automatic scheduling. Use the supported browser fallback where transparent playback is unavailable.

Export the mixed film through the normal Render button. Use the same source, timing and adapter at the requested output resolution. Render again whenever a verified matching full-quality result is absent, even with a current preview. Never upscale a preview for delivery. If final rendering fails, report the failure. Keep the preview available for editing.

Remove the pack, restart and reopen. Preserve the world and its settings, explain how to restore it and allow an unrelated title edit. Refuse an incomplete export that would drop the world. Restore the pack and show the saved camera, trim and new title in the export. Deliver the example project, a short recording and a guide that identifies what the pack contributes.

Ship a trusted, bundled default with independent inventory and removal. Keep store distribution and execution of downloaded renderer code open under [#3319](https://github.com/banodoco/astrid-dev/issues/3319). Exclude a new execution framework, paid rendering and a timeline format migration.

## Existing work and decision

Use the [existing renderer work](../128-pack-renderers-assembled/plan.md) and [pack relationships](../142-pack-relationships/plan.md). The [earlier extraction](../11-threejs-pack/plan.md) was cancelled. This scope covers the remaining bundled extraction and its installed demonstration. See [evidence and tradeoffs](inputs.md#planning-evidence).

## Sequence and readiness

1. At lane intake, pin the current build and prepare fixtures alongside the existing Portable Generation queue. Reuse [47 IP1](../47-pack-stress-tests/tasks.md) for the installer baseline. It covers fixtures only.
2. Keep the existing 128 sequence. Portable Generation owns RS1.3a and CR-9, subject to the outstanding product-fix decision. Timeline Fit owns CR-10 and review. Use the landed result after replay on the consumer branch. Keep [25 RT1](../25-cloud-assist-v1/tasks.md) free to proceed under its existing conditions.
3. Prove a second trusted pack can own the world before moving the implementation. Join [142 PK-10 and PK-8](../142-pack-relationships/tasks.md) for staging and selection, then PK-2, PK-9 and PK-3 for CLI and Settings. Coordinate installer writers with 47. Repeat lifecycle checks using 47 IP3 cases on the joined build.
4. Prove the manual preview and export path alongside the extraction. Reuse [128 CR-3, CR-3d, CR-5 and CR-6](../128-pack-renderers-assembled/tasks.md) and [125 EA-2f](../125-element-runtime-adapters/tasks.md). Exercise EA-2g and EA-2h automatic refresh when available. Coordinate missing shared functionality with its owners. Keep one clip request path and one cache policy across packs.
5. Target the installed demo before final candidate qualification if those inputs land. Preserve the existing IP4, MIX and Q3 order. If a dependency misses the cut, report the exact missing proof to the Lead and carry the demo forward. A visibility toggle cannot satisfy removal.

## Interfaces and handoff

Follow the [code map and two-pack acceptance matrix](architecture.md). Before moving Three.js, demonstrate that the Python example needs only pack files and normal catalog generation on the pinned host. Prove installed removal separately from source discovery. Keep clip preview capability independent of the delivery renderer.

The pack owns world registration, capture composition, shared scene surface, editor, sample, docs and exclusive dependencies. Regenerate the browser catalog and refresh the App build. The host retains FFmpeg assembly, shared capture, validation and caching. Preserve `haus.astrid.liveScene`, `haus.astrid.threejs-live-editor` and the public `rendering.threejs` assembly alias. Supply a missing-world fixture to [138](../138-portable-producers-in-the-stage/plan.md) for reuse.

## Completion

On a pinned installed candidate, show CLI and Settings agreement across removal, restart, upgrade and restoration. Verify a clean build omitting the pack can export 2D. Compare the same world frames and audio before and after restoration with identical inputs. Verify the title edit separately, one active owner after restoration, correct cache invalidation and recovery from interrupted update. Record build IDs, inventories, results and remaining limitations with the demo. Include the editor action and a cold full export after a warm preview. Record actual renderer input dimensions and frame times, job scope and cache decisions. A full-size output file alone cannot prove full-resolution rendering.
