# How a world and an overlay share one timeline

[Scope](plan.md) · [Work order](tasks.md) · [Evidence](inputs.md)

A creator puts a Python graphic on a track above a live world. Moving the camera updates the world immediately. Editing the graphic makes its last copy stale. The editor offers **Render clip** for the graphic. Export uses the saved composition, including the latest camera and graphic settings. Removing either pack leaves the other usable.

## Who owns each decision

| Question | Existing owner | What Plan 145 must demonstrate |
| --- | --- | --- |
| What can I use? | Pack inventory and Plan 142 selection | Settings, CLI, editor activation and renderer lookup agree on the installed and enabled owner. A bundled restore source alone grants no active contribution. |
| What did I edit? | Runtime timeline revision | Store the clip ID, authored parameters, media references and timing. Keep the saved data intact when the producer is missing. A preview is derived output. |
| What should I see? | App preview capability and Plan 128 | Keep an active live surface interactive. For a rendered element, show its current or stale copy and the appropriate action. A missing provider gives a restore hint. An unknown or disabled contribution never starts work. |
| What should run? | Plan 128 resolution and Plan 125 quality | Manual and automatic requests for the same saved clip and quality share one job. Respect the approved source and existing cancellation rules. Ignore a late result after an edit or removal. |
| What goes into the film? | Resolved renderer and FFmpeg assembly | Request delivery frames at the correct source times. Reuse only verified matching delivery output. Compose the two tracks once, preserving alpha and audio. Never substitute a stale preview or silently omit a missing layer. |

A live preview and a delivery renderer are separate capabilities. Keep editor controls available for a rendered element even when the browser cannot execute its renderer. Preserve the legacy export alias at the host boundary. Do not select the renderer from a package name, filename or UI label.

## What the code actually proves

These are inspection snapshots, not a joined build. Recheck the same boundaries on the proposed candidate.

- [Selection on Agent main](https://github.com/banodoco/astrid-agent/blob/071537de40df1e04005ede995447e1cf7b5fdc9b/astrid/core/pack/defaults.py#L70-L87) distinguishes removed and disabled add-ons. The [browser catalog generator](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/scripts/gen_editor_extension_catalog.py#L98-L115) writes static imports. Check both a clean build with no pack and removal on the same installed build, allowing restart.
- [TimelineRenderer](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/compositions/TimelineRenderer.tsx#L1539-L1552) checks preview capability. The [live scene operation port](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/runtime/liveSceneOperationPort.ts#L27-L35) checks the Three.js extension ID. Retain its authorization check. Prove removal disposes the handler and restore binds it once. A second pack must not need this identity.
- [Clip execution](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/actions/render/task_adapter.py#L744-L820) requires a saved revision and the pack runner. [World capture](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/threejs/element.py#L54-L73) draws a window for assembly. This evidence supports testing the manual action on the graphic. It does not establish a universal manual action for live clips.
- [Clip identity](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/actions/render/task_adapter.py#L681-L695) includes revision and checked sources. Verify the landed EA-2f quality split separately. A request tied to a revision and a reusable output cache entry serve different purposes.
- [The example journey](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/tests/fixtures/renderer_packs/renderer_example_journey.py#L30-L42) copies hello_renderer into a disposable source tree. Use it for discovery coverage. For the demo, stage it through the approved trusted distribution and inventory path. If that path cannot admit it, report the missing capability before claiming installed support.

## Decisive test for reuse

Use the existing hello_renderer fixture, including its color control, as the independent author example. Freeze the shared host first. Adding the example may change pack files and normal generated outputs only. Inspect the diff for handwritten App, Runtime or Agent routing changes. If a generic capability is missing, fix it under the owning interface and repeat on the new pinned host. Do not introduce a second registry, preview scheduler or pack-specific installer.

On one installed build use the following matrix. Keep one mixed project across transitions and a separate plain-film control. For isolated exports use a project containing only available layers.

| Active packs | Editor and render checks |
| --- | --- |
| Neither | Plain film opens and exports. The mixed project keeps both saved clips and explains what to restore. |
| World only | Camera and world export work. The absent graphic has no active controls or jobs. |
| Graphic only | The color control, clip preview and graphic export work. No live world handler remains. |
| Both | Start a graphic preview, change the camera, save and scrub. Verify no late result rewinds the edit. Compare preview then export against export without a preview. Remove and restore each pack independently, including while a preview is pending. |

Record the selected owners, build IDs, revision, effective dimensions, source frame times and job counts. On the final candidate rerun the mixed case after extraction, even if the earlier preview tests passed before the move.
