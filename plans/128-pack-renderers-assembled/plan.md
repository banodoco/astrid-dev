# Pack renderers, assembled by FFmpeg

**Project:** Pack renderers, assembled by FFmpeg

**Goal:** Anyone can add a renderer for a clip type in a pack; a film mixing clips from several renderers renders in one command, each clip drawn by its own renderer and assembled by FFmpeg with a proper audio mix; and any one clip can be rendered on its own, by an agent or from the editor, and then shows in the editor.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 16–19 engineering days.

**Waiting on:** The owner's acceptance of the final scope; placement in Release 17 by the Lead.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary), [LS-003 — Full-stack contributions](../../vision/gaps/LS-003-full-stack-contributions.md), [LS-004 — Cross-modal foundations](../../vision/gaps/LS-004-cross-modal-foundations.md).

## Outcome and scope

Today FFmpeg is already the default render whenever a timeline is structurally supported (`choose_renderer`, astrid-agent `astrid/core/rendering/routing.py:46-59`). Its element pass already renders pieces with other engines and overlays them: Remotion-drawn elements and, since Plan 125 stage 1, Python elements (`ffmpeg/elements.py`). But the engines that can draw a piece are a closed list of two in core (`elements.py:511-516`), and three.js worlds are not one of them: they have their own renderer, `rendering.threejs` (which can already render a window of frames), outside FFmpeg's element pass, so a film that mixes a world with a Python element cannot render at all. A clip the browser cannot draw, such as a Python element, has no way to show in the editor.

**The end state is one idea.** A *renderer* is something a pack registers: given a slice of the timeline, it returns frames. FFmpeg assembles the slices and mixes the audio. The editor draws a clip live when its pack ships a browser preview, and otherwise plays the clip's rendered copy. Adding a renderer, for Blender or anything else, needs no change to core or the app.

After this plan:

- **A renderer is a pack contribution, and an easy one to write.** A pack declares a *window renderer*: the clip types or element runtimes it owns, an entry (a Python function in the pack) and optionally a `check` that says whether it can run here (for example, whether Blender is installed) and which version of the tool it will use, so a tool upgrade re-renders instead of reusing old frames. The core hands the entry one job, meaning its clips shifted to start at zero plus the canvas, fps, frame count, asset paths and a scratch folder. The entry streams raw RGBA frames or writes any video file FFmpeg reads. The core checks the frames, makes the intermediate, and stops the renderer and anything it started when a render is cancelled, so no renderer needs to know about ProRes, caching or cleanup. The built-in `remotion` and `python` adapters, and three.js worlds, are registrations of this same contract.
- **One render path for worlds.** A world is assembled like every other piece, whether the film holds only worlds or mixes them with elements. `rendering.threejs` becomes a name for assembly, and the assembler takes over what the whole-film three.js route did: the review overlay and alpha output. World-only films switch over only once that is proved. Titles in world films are drawn by FFmpeg.
- **Mixed films render in one command.** A film with a world, a Python element, a Remotion element, narration over music and a title renders with `timelines render` and no backend named. An unchanged world is reused from cache.
- **A proper audio mix.** FFmpeg mixes overlapping audio with the editor's gain, mute and fade rules, summing the way Remotion does, instead of refusing it.
- **Any rendered clip can be seen on its own.** `astrid timelines render --clip <id>` renders one clip that a renderer owns, alone, and prints the paths of a playable copy and a contact sheet of stills. An agent uses it to see what a clip looks like. The editor uses the same request:
  - A clip the browser can draw live stays live, as Remotion clips and the reviewed three.js live editor do today.
  - Any other clip with a renderer shows "Render to see this clip", with a button that starts the clip render.
  - Once rendered, the editor plays the copy for as long as the clip is unchanged.
  - After an edit, the clip shows the old copy marked out of date, until it is rendered again.
- **An author guide and example pack,** proved end to end: discovered as an ordinary pack, its clip added, exported in a mixed film, and rendered and shown from the editor's button, with no core or app change.

Automatic preview renders after every change stay with [Plan 125](../125-element-runtime-adapters/plan.md)'s EA-2 (preview proxies) and EA-3 (transparency in browsers), in Release 18. They reuse this plan's clip render and copy. See D1.

Included:
- the window-renderer contract, its schema, lookup and `check`
- the built-in adapters and three.js worlds on it
- routing that counts owned clip types as supported, across the CLI, host, export task and app export gate
- the review overlay and alpha output in the assembler, and `rendering.threejs` as an alias
- the FFmpeg audio mix
- the single-clip render, its copy and contact sheet, and the editor's placeholder, out-of-date state and render button
- the author guide and example pack

Deferred:
- Automatic previews, preview quality, the cache's move to the runtime data root with eviction, and true Safari alpha: Plan 125 EA-2 and EA-3.
- Running untrusted or installed (non-source) pack code, which a Blender pack from the pack store would need: Plans 15 and 47. This plan keeps Plan 125's trusted-local rule.
- Rendering native media and text clips on their own: `timelines show --clip` and `timelines render --range` already let an agent see them.
- Audio from window renderers (stems); GPU and remote renderers.
- Cross-renderer transitions inside one window.
- Stream-copy joining and segment caching: banodoco/astrid-dev#2294 stays an idea.
- Moving three.js code into its own pack: banodoco/astrid-dev#3319, tied to Plans 15 and 47 (D5).

## Existing work and decision

This generalises the element pass and Plan 125's adapter seam rather than adding a second mechanism: the same window grouping, ProRes 4444 intermediates, content-keyed cache and FFmpeg overlay, and the Python adapter's raw-frame protocol as the shared one. Routing keeps `choose_renderer` and its structural checks; worlds move from their own whole-film route into assembly.

Rejected:
- **A new default-backend mechanism.** FFmpeg is already the default for supported timelines; widening what counts as supported is enough.
- **Pack whole-film renderers.** They cannot mix engines in one film.
- **A segment planner.** Removed in 026ffe18 (31 Aug). The owner's 21 Oct entry in astrid-agent `docs/development/testing-plan.md:380` kept host renderer selection and said per-segment mixing would need a new planner. A planner joins spans end to end; it cannot by itself stack layers from different engines at the same moment.
- **A shared MP4 output contract** (#3278) as the fix for mixing. Windows are internal intermediates, so the contract that matters here is the intermediate one. #3271 and #3278 stay open as compatibility issues for final output.

Evidence and alternatives: [inputs](inputs.md#planning-evidence).

## Sequence and readiness

1. The renderer contract, with the built-in adapters moved onto it (CR-1), then a proof of one real clip render from request to stored copy (CR-2). The audio mix (CR-8) runs in parallel from the start.
2. A review stop (RS1) on both, since every later card and every future renderer pack builds on them.
3. The single-clip render (CR-4) and the editor display (CR-5), alongside worlds in assembly (CR-3) and the assembler taking over the whole-film three.js route (CR-9).
4. The author guide and example pack proved end to end (CR-6), the joined proof (CR-7), then the final review.

Cards are in [tasks.md](tasks.md). Planning authorizes no run.

Overlaps:
- **Plan 125.** Its stage 1 is merged (astrid-agent#745, `d4904ca60`); its RS1 stays its own. This plan takes over EA-4 (D1) (pack-contributed adapters), and EA-2 and EA-3 build on CR-4.
- **Plan 11.** This plan supersedes its export route and app routing: worlds become a renderer on this contract, and the app uses the shared lookup. Plan 11 is cancelled (D5); moving the three.js code into its own pack is an issue tied to Plans 15 and 47.
- **Plans 13 and 83.** They edit `generic_host.py`. CR-3 changes only the renderer selection there, so release placement orders them.
- **Plan 87.** Its real-render harness is reused for CR-7.

## Interfaces and handoff

**Consumes:**
- astrid-agent `release/<N>/main` with Plan 125 stage 1 (astrid-agent#741, #745).
- `docs/contracts/render-backend-v1.md`.
- The app's per-clip dispatch in `TimelineRenderer.tsx` and the material states in `VisualClip.tsx`.

**Produces:**
- The `window-renderer` pack contribution: a versioned schema, the job an entry receives, raw frames or a video file back, and `check`.
- `renderer_for(clip)`.
- `rendering.threejs` as an alias for assembly, with the review overlay and alpha output in FFmpeg.
- `astrid timelines render --clip <id>`, with the clip's playable copy (stored and found by the contract CR-2 proves) and a contact sheet.
- The editor's placeholder, out-of-date state and render button.
- "Add a renderer to Astrid", with an example pack.
- An FFmpeg audio mix that matches Remotion's.

Plan 125 EA-2 runs the same clip render automatically and at preview quality.

## Completion

On a generated fixture timeline holding a three.js world, a Python element, a Remotion element, narration over music, and a text title:

- **One command.** `timelines render` with no backend produces the film. Each piece comes from its registered renderer, and the world region matches the old `rendering.threejs` output within the bar set in CR-3.
- **One path for worlds.** A world-only film, with `--review` and with alpha output, renders through assembly, including when `rendering.threejs` is named.
- **Sound.** The narration and music are both heard at their authored gains, matching a Remotion render of the same audio.
- **Reuse.** A second render after a text-only change re-renders no world or element window.
- **One clip.** `timelines render --clip <python element>` prints a playable copy and a contact sheet. The editor plays the copy after reopening the project. After an edit, it shows the copy marked out of date, and the button re-renders it.
- **Live stays live.** The world clip keeps its live preview and never shows the placeholder.
- **A new renderer needs nothing else.** The example pack's clip type is discovered, exported and shown from the editor's button with no core or app change.

Negative cases:
- A clip type no renderer owns, in a film that no backend fully supports, is refused before rendering. The refusal names the clip, the missing renderer and the recovery.
- A window renderer that returns the wrong frame count, size or format fails the render, naming the renderer.
- A renderer whose `check` fails stops the render before any work, with its reason.
- A renderer from a pack origin that is not execution-eligible is refused, with the reason.
- A failed clip render leaves the export result and the last good copy untouched, and the clip shows the error.

Limits: Linux and macOS workers, trusted local packs only, software GL timing. The joined proof runs on Linux; macOS is the release's qualification row.
