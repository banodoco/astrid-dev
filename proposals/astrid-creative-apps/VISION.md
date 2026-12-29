# One creative project, many ways to work

**The first application is the studio people already use.** [The migration brief](STUDIO.md) defines a complete outcome for that product. This chapter explains the design flexibility that follows.

## What that can enable later

A director opens the day’s takes. She sees small previews and a clear indication of which are sources, rough cuts or finished renders. She opens two, listens to one and chooses a take. The rest stay inexpensive. An agent adds a control that aligns a title change to a beat. She rearranges the controls without changing the film.

A collaborator wants just the transcript and a viewer. He can open a view at an exact word, see the correct cut and make an authorized change. If a third person changes that clip first, he can see the conflict and keep his own proposal. Nobody needs to install an inference environment to read a film.

A developer can ship that transcript view as a small app. Someone else can fork its code, replace the controls and keep the same editing and playback behavior. Sharing an app and sharing a project are separate decisions. The default editor remains the best integrated example.

**A shared engine lets the interface vary.** A browser can load WebAssembly. A native app can link the Rust library through a small binding. Both can preview the same proposed edit. Touch controls, media decoding and file access belong to each host. See the [build and execution requirements](PORTABILITY.md).

## What lives where

| Place | Responsibility | Reusable result |
|---|---|---|
| Creative documents | Authored choices, stable resource references, version selection and dependencies. A timeline, an image layer and a signal keep their own rules. | A new tool can preserve work it does not understand or explicitly decline the operation. |
| Workspace Runtime | Verify access, commit changes, record revisions, history, events, jobs and replayable results. Keep one authority for each workspace. | A browser, script and native host can agree on what was saved after a lost response. |
| Local editing libraries | Compute tentative edits and exact time mappings close to the interaction. Compile the same deterministic timeline rules to Rust native and browser Wasm. | A pointer move can get feedback without a round trip. Only the Runtime confirms a save. |
| Playback | Resolve the requested time and revision into visible layers, media intervals and audio. Let an adapter decode, composite and present them. | The host can report the frame that appeared, identify a fallback and cancel obsolete work. |
| Tools and workers | Describe inputs, outputs, required permissions and cancellation. Keep Python for agents, processing, inference and packs where useful. | A task can be inspected and its output reused by another tool even if the initiating agent exits. |
| Applications | Handle touch, keyboard, accessibility, layout, focus, tool choice and device-specific controls. Start with React and TypeScript in the main editor. | A phone can have a different interface. A small app can omit the rest of the studio. |

This extends the [existing foundation proposal](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/100-language-independent-foundation/architecture.md) and [independent creative foundation gap](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-006-independent-creative-foundation.md). The design shares the things that must survive a change of client. A common database schema for every medium would constrain new tools. A common UI toolkit would still leave permissions, conflicts, media access and file compatibility unsolved.

## Follow one edit

1. **Open.** The client asks the Runtime for an authorized snapshot and records its revision and publication. It can start with metadata and an existing picture. Opening a view never implies starting a paid task.
2. **Drag.** The interface handles pointer capture, snapping affordances and a temporary visual position. The local evaluator determines the tentative edit against a known base. Discard outdated results. Keep network traffic and full project serialization off the pointer path.
3. **Release.** Submit one logical edit with a stable retry key and the original base. The current [mounted move](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/local/three-products.spec.ts#L1379-L1396) uses a guarded document patch. A named public command can arrive later under [Plan 18](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/18-timeline-editing/plan.md). The Runtime validates the request. A disjoint change can merge when the command permits. A conflicting change preserves the newer work and explains the choice.
4. **Reopen.** The durable receipt identifies the accepted result. Another client can retrieve it even if the first client lost the reply. Undo is another authorized operation. It must preserve unrelated later work.
5. **Present.** The player may show a labelled local draft. On acceptance it adopts the saved result. A late picture from a previous seek, grant or revision cannot replace it. A fast but incorrect frame counts as a failure.

## The video editor is the first application

Keep the existing editor. Keep [drag feedback](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/hooks/useClipDrag.ts), selection, keyboard behavior, the [panel lifecycle](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/24-liquid-workspace/plan.md) and the inspector close to the UI. Move the meaning of editing operations into the shared engine under [102](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/102-one-timeline-engine/tasks.md). Retire duplicate mutation rules only after comparison and recovery. Keep transient upload and selection state out of the authored document.

Keep the current player in place through migration. If another host needs playback later, start from [PreviewHandle](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/RemotionPreview.tsx#L36-L52) and [PreviewRevision](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/previewRevision.ts). The player needs its own clock and an explicit answer about which content appeared. Two live players may retain position with only one audible. A gallery card is a thumbnail until activated. It should never acquire the lifetime of a mounted editor panel by accident.

Retain Remotion as the first player implementation. Preserve existing opaque effects and the [clip rendering and cache path](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/astrid/packs/rendering/rendering/renderers/clip_runner.py#L36-L55). The [Three.js surface](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/astrid/packs/rendering/ui/threejs-live-editor/SceneSurface.tsx#L148-L183) and [Remotion wrapper](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/remotion/src/LiveSceneClip.tsx#L1-L17) already coordinate scene time. Use that experience when specifying presentation. A frozen export snapshot, a source thumbnail and an interactive frame each answer a different question.

## Why this split, even with unlimited development time

- **An all-Rust interface is feasible.** It could help a custom drawing surface share code across platforms. The ongoing costs are tool compatibility, text editing, accessibility, browser integration and native conventions. An agent still needs a stable contract for a fork to work. A common widget implementation solves little of that.
- **A service-only design** is attractive for consistency and remote access. Making every seek, drag or layout gesture wait for a server would make latency part of the creative interaction. Use the service for durable actions and local evaluation for immediate feedback.
- **A native player may be worth building.** First distinguish media fetch, decoding, UI work and GPU composition. Compare the same cut and hardware with Remotion. A GPU can draw effects, while the platform media pipeline still has to decode video and schedule audio. Keep the existing backend for unsupported work.
- **A browser UI remains a strong default.** It keeps agent-authored tools easy to inspect and change. Wasm supplies shared calculation where useful. Desktop installation, workspace execution and on-screen controls can each become native on their own merits.

## Four boundaries to protect

**Content and layout.** A title linked to a signal changes output and belongs to the creative project. A panel position or current zoom is local to the view. A shareable app can suggest a starting arrangement without copying anyone’s live session.

**Identity and access.** An object ID identifies bytes. A revision identifies authored work. A grant determines access. Knowing one never grants the others. Recheck access after reconnect and before consuming new media. Do not promise to recall a copy someone already downloaded.

**Code and data.** A shared app description can name compatible components, inputs and optional features. Installing executable code requires the normal trust path. Never let loading a description grant permissions, run a job or install arbitrary code. The current [trusted extension model](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/docs/extensions/trust-and-security.md) does not isolate hostile code.

**Reference and copy.** A source thumbnail represents media. A composited frame also depends on the cut, exact time, effect versions and rendering choices. A pre-rendered copy is valid only for the inputs it records. Report unavailable work instead of dropping a layer.
