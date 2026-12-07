# Pack renderers, assembled by FFmpeg

**Project:** Pack renderers, assembled by FFmpeg

**Goal:** Anyone can add a renderer for a clip type in a pack; a film mixing clips from several renderers renders in one command, each clip drawn by its own renderer and assembled by FFmpeg with a proper audio mix; and any one clip can be rendered on its own, by an agent or from the editor, and then shows in the editor.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 14–17 engineering days.

**Waiting on:** Owner decision D1 in [inputs](inputs.md#owner-decisions); the sense-check re-check; placement in Release 17 by the Lead.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary), [LS-003 — Full-stack contributions](../../vision/gaps/LS-003-full-stack-contributions.md), [LS-004 — Cross-modal foundations](../../vision/gaps/LS-004-cross-modal-foundations.md).

## Outcome and scope

Today FFmpeg is already the default render whenever a timeline is structurally supported (`choose_renderer`, astrid-agent `astrid/core/rendering/routing.py:46-59`). Its element pass already renders pieces with other engines and overlays them: Remotion-drawn elements and, since Plan 125 stage 1, Python elements (`ffmpeg/elements.py`). But the engines that can draw a piece are a closed list of two in core (`elements.py:511-516`). A three.js world can only be rendered as a whole film by `rendering.threejs`, so a film that mixes a world with a Python element cannot render at all. And a clip the browser cannot draw, such as a Python element, has no way to show in the editor.

After this plan:

- **A renderer is a pack contribution.** A pack registers a *window renderer*: which clip types or element runtimes it draws, and an entry point. The core hands it a window, meaning its clips shifted to start at zero plus the canvas, fps, frame count and assets, and gets back exactly that many frames in the written intermediate format. The built-in `remotion` and `python` adapters become the first two registrations. A clip type that a registered renderer owns counts as supported in the existing FFmpeg routing; nothing else about routing changes.
- **Mixed films render in one command.** The three.js world clip type is the first registration that is not an element. A film with a world, a Python element, a Remotion element and a title renders with `timelines render` and no backend named. An unchanged world is reused from cache.
- **Any clip can be rendered on its own.** `astrid timelines render --clip <id>` renders that one clip alone, through its owning renderer (or FFmpeg for plain media and text), and keeps a browser-playable copy for it. An agent uses it to see what a clip looks like. The editor uses the same path:
  - A clip the browser can draw live stays live, as Remotion clips and the reviewed three.js live editor do today.
  - Any other clip shows "Render to see this clip", with a button that starts the same clip render.
  - Once rendered, the editor plays the copy for as long as the clip is unchanged.
  - After an edit, the clip shows the old copy marked out of date, until it is rendered again.
- **A proper audio mix.** FFmpeg mixes overlapping audio (music under narration), with clip volume, mute and fades, instead of refusing it, and sums the same way Remotion does.
- **A short author guide** shows how to add a renderer, with a tiny example pack whose clip type shows in the editor with no app change.

Automatic preview renders after every change stay with [Plan 125](../125-element-runtime-adapters/plan.md)'s EA-2 (preview proxies) and EA-3 (transparency in browsers), in Release 18. They reuse this plan's clip render and copy. See D1.

Included:
- the window-renderer registration and its lookup
- the two built-in adapters on it
- three.js worlds as a registered window renderer
- routing that counts owned clip types as supported, across the CLI, host, export task and app export gate
- the FFmpeg audio mix
- the single-clip render, its copy and the editor's placeholder, out-of-date state and render button
- the author guide

Deferred:
- Automatic previews, preview quality, the cache's move to the runtime data root with eviction, and Safari alpha: Plan 125 EA-2 and EA-3.
- Running untrusted or installed (non-source) pack code: Plans 15 and 47. This plan keeps Plan 125's trusted-local rule.
- Audio from window renderers (stems); GPU and remote renderers.
- Cross-renderer transitions inside one window.
- Stream-copy joining and segment caching: banodoco/astrid-dev#2294 stays an idea.
- Moving three.js into its own pack: [Plan 11](../11-threejs-pack/plan.md) (D2).

## Existing work and decision

This generalises the element pass and Plan 125's adapter seam rather than adding a second mechanism: the same window grouping, ProRes 4444 intermediates, content-keyed cache and FFmpeg overlay. Routing keeps `choose_renderer` and its structural checks, so what renders today keeps its route.

Rejected:
- **A new default-backend mechanism.** FFmpeg is already the default for supported timelines; widening what counts as supported is enough.
- **Pack whole-film renderers.** They cannot mix engines in one film.
- **A segment planner.** Removed in 026ffe18 (31 Aug). The owner's 21 Oct entry in astrid-agent `docs/development/testing-plan.md:380` kept host renderer selection and said per-segment mixing would need a new planner. A planner joins spans end to end; it cannot by itself stack layers from different engines at the same moment.
- **A shared MP4 output contract** (#3278) as the fix for mixing. Windows are internal intermediates, so the contract that matters here is the intermediate one. #3271 and #3278 stay open as compatibility issues for final output.

Evidence and alternatives: [inputs](inputs.md#planning-evidence).

## Sequence and readiness

1. The registration, with the built-in adapters moved onto it (CR-1), then a proof of one real clip render from request to stored copy (CR-2).
2. A review stop (RS1) on both, since every later card and every future renderer pack builds on them.
3. Three.js worlds registered and routing across every entry point (CR-3), alongside the single-clip render with its copy (CR-4). The audio mix (CR-8) runs in parallel from the start.
4. The editor display (CR-5), the author guide (CR-6), the joined proof (CR-7), then the final review.

Cards are in [tasks.md](tasks.md). Planning authorizes no run.

Overlaps:
- **Plan 125.** Its stage 1 is merged (astrid-agent#745, `d4904ca60`); its RS1 stays its own. This plan takes over EA-4 (pack-contributed adapters), and EA-2 and EA-3 build on CR-4 (D1).
- **Plan 11.** It keeps the three.js pack move, public capture host and compatibility alias. CR-3 registers the world renderer where three.js lives today and uses its existing capture entry (D2).
- **Plans 13 and 83.** They edit `generic_host.py`. CR-3 changes only the renderer selection there, so release placement orders them.
- **Plan 87.** Its real-render harness is reused for CR-7.

## Interfaces and handoff

**Consumes:**
- astrid-agent `release/<N>/main` with Plan 125 stage 1 (astrid-agent#741, #745).
- `docs/contracts/render-backend-v1.md`.
- The app's per-clip dispatch in `TimelineRenderer.tsx` and the material states in `VisualClip.tsx`.

**Produces:**
- The `window-renderer` pack contribution, with a versioned schema and a written intermediate contract.
- `renderer_for(clip)`.
- `astrid timelines render --clip <id>` and the clip's playable copy, stored and found by the contract CR-2 proves.
- The editor's placeholder, out-of-date state and render button.
- "Add a renderer to Astrid", with an example pack.

Plan 125 EA-2 runs the same clip render automatically and at preview quality.

## Completion

On a generated fixture timeline holding a three.js world, a Python element, a Remotion element, narration over music, and a text title:

- **One command.** `timelines render` with no backend produces the film. Each piece comes from its registered renderer, and the world region matches `rendering.threejs` within the bar set in CR-3.
- **Sound.** The narration and music are both heard at their authored gains, matching a Remotion render of the same audio.
- **Reuse.** A second render after a text-only change re-renders no world or element window.
- **One clip.** `timelines render --clip <python element>` produces a playable copy. The editor plays it after reopening the project. After an edit, it shows the copy marked out of date, and the button re-renders it.
- **Live stays live.** The world clip keeps its live preview and never shows the placeholder.

Negative cases:
- A clip type no renderer owns, in a film that no backend fully supports, is refused before rendering. The refusal names the clip, the missing renderer and the recovery.
- A window renderer that returns the wrong frame count, size or format fails the render, naming the renderer.
- A renderer from a pack origin that is not execution-eligible is refused, with the reason.
- A failed clip render leaves the export result and the last good copy untouched, and the clip shows the error.

Limits: Linux and macOS workers, trusted local packs only, software GL timing. The joined proof runs on Linux; macOS is the release's qualification row.
