# Pack renderers, assembled by FFmpeg

**Project:** Pack renderers, assembled by FFmpeg

**Goal:** A pack can add a renderer for its own clip types, and every final render draws each clip with the renderer that owns it, then FFmpeg assembles the film with a proper audio mix.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 15–20 engineering days: phase 1 about 8–10, phase 2 about 4–6, phase 3 about 3–4.

**Waiting on:** Owner decisions D1–D4 in [inputs](inputs.md#owner-decisions); Plan 125 stage 1 landing in Release 17.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary), [LS-004 — Cross-modal foundations](../../vision/gaps/LS-004-cross-modal-foundations.md), [LS-003 — Full-stack contributions](../../vision/gaps/LS-003-full-stack-contributions.md).

## Outcome and scope

Today a render picks one engine for the whole film (`rendering.remotion` or `rendering.ffmpeg`). Only two kinds of clip can be pre-rendered as pieces: Remotion-drawn and Python elements, through the FFmpeg element pass (astrid-agent#741, Plan 125 stage 1). Any other engine, such as three.js worlds, falls back to rendering the whole film, so it cannot be cached or mixed with other engines. After this plan:

- **One renderer contract that packs implement.** A pack declares a *window renderer*: the clip types or elements it draws, what it needs (binaries, Node, Python), whether it produces alpha, and an entry point. The core gives it a window: the clips it owns, shifted to start at zero, plus canvas, fps, frame count and assets. It returns exactly that many frames in the written intermediate format. The two built-in adapters (`remotion`, `python`) become the first two registrations of this contract, not a closed list in core.
- **Ownership by lookup.** For each clip, the render asks "which registered renderer draws this clip type or element?" instead of checking hard-coded exclusions (`_NON_ELEMENT_CLIP_TYPES`, the `remotion`/`python` allowlist).
- **The assembler is the default render.** When every clip is plain media or owned by an eligible window renderer, `timelines render` (with no backend named) assembles with FFmpeg: it renders or reuses each window, composites in layer order, and mixes audio. Whole-film Remotion remains the fallback for what cannot be windowed (D3), and an explicit `--backend` still works.
- **A proper audio mix.** FFmpeg mixes overlapping audio clips with per-clip volume, fades and track volume, instead of refusing them. A window renderer may also return an audio stem, which is mixed at its position.
- **What the browser cannot draw still shows in the editor.**
  - Clips the browser can draw live (Remotion compositions and pack clip types with a live preview) stay live.
  - Any other clip shows a placeholder saying "Render to see this clip".
  - When a render produces its window, a browser-playable copy is captured against the window's cache key. From then on the editor plays that copy for as long as the clip is unchanged.
  - After an edit, the clip goes back to the placeholder, marked out of date.
  - Rendering previews automatically on every change is [Plan 129](../129-preview-every-renderer/plan.md).
- **Three.js worlds as the first non-element renderer.** The world clip type is registered as a window renderer (drawn through `ThreeTimelineComposition`), which proves the contract on a clip type rather than an element. A film with a world, narration and a title renders in one command, and an unchanged world is reused from cache.

Included:
- the contract and its schema
- the registry lookup
- routing, host and task-adapter changes, so a registered renderer is reachable without naming it
- the audio mix
- the window cache key and an on-disk store with a size limit
- capturing rendered windows as playable copies, and the editor placeholder
- one author guide

Deferred:
- Automatic preview renders on every change, at preview quality, with cancelling and progress: [Plan 129](../129-preview-every-renderer/plan.md).
- Running untrusted or installed (non-source) pack code: Plans 15 and 47; this plan keeps Plan 125's trusted-local rule.
- GPU or remote renderers.
- Stream-copy joining and a whole-segment cache: banodoco/astrid-dev#2294 stays an idea.
- Cross-renderer transitions inside one window: D3.
- Blender as a real renderer: a pack can follow once the contract is public.

## Existing work and decision

This builds on the element pass and Plan 125's adapter seam: the same window grouping, ProRes 4444 alpha intermediates, content-keyed cache and FFmpeg overlay (`astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py`). It generalises the seam rather than adding a second mechanism.

Rejected:
- **Pack whole-film renderers.** They cannot mix engines in one film.
- **A segment planner** (removed in 026ffe18; owner decision 21 Oct, `docs/development/testing-plan.md:380`). It joins spans end to end but cannot stack layers from different engines at the same moment.
- **A shared MP4 output contract** (#3278). Windows are internal intermediates, so the contract that matters is the intermediate one, which this plan writes down.

Evidence and alternatives: [inputs](inputs.md#planning-evidence).

## Sequence and readiness

Phase 1 holds most of the value: contract, lookup, built-in adapters migrated, three.js registered, and default routing. A review stop follows the contract (RS1), because every later card and every future pack builds on it. Phase 2 adds the audio mix, the cache store and the author guide. Phase 3 shows rendered windows in the editor: the captured copy and the placeholder. Cards and the critical path are in [tasks.md](tasks.md). Planning authorizes no run.

Overlaps:
- **Plan 125.** It owns the element pass in Release 17. This plan starts after Plan 125 stage 1 lands and absorbs its EA-4 (D1).
- **Plan 11.** It becomes the packaging of three.js on this contract (D2).
- **Plans 13 and 83.** They edit `generic_host.py`. This plan changes only the renderer-selection function there (`_renderer_selection`), so it is ordered with them by release placement.
- **Plan 87.** Its real-render CI gate is this plan's regression net.

## Interfaces and handoff

**Consumes:**
- astrid-agent `release/<N>/main` after Plan 125 stage 1 (astrid-agent#745).
- The element pass (astrid-agent#741).
- `docs/contracts/render-backend-v1.md`.

**Produces:**
- **The `window-renderer` contribution** in the pack manifest schema, with versioned fields.
- **A written intermediate contract:** ProRes 4444 `yuva444p10le` for alpha windows, an opaque format for full-frame windows, exact frame count, canvas fps.
- **A registry lookup** `renderer_for(clip)`.
- **The assembler as the default `timelines render` path.**
- **An FFmpeg audio mix stage.**
- **An author guide** with a tiny example window renderer.
- **A captured playable copy per rendered window**, keyed by its cache key, and the editor's "Render to see this clip" placeholder.

Plan 129 renders those copies automatically, at preview quality, using the same contract, key and display path.

## Completion

On a generated fixture timeline holding a three.js world, a Python element, a Remotion-drawn element, overlapping narration and music, and a text title, `timelines render` with no backend produces one film:

- **Picture:** each piece is drawn by its registered renderer. It matches each renderer's own whole-film output within the agreed PSNR.
- **Audio:** the overlap is mixed, not refused.
- **Cache:** a second render with only an audio change re-renders no window.

Negative cases:
- A clip type no renderer owns falls back to whole-film Remotion and says why.
- A window renderer that returns the wrong frame count fails the render with its name.
- A pack origin that is not execution-eligible is refused, with the reason.
- In the editor:
  - Before any render, the world clip shows "Render to see this clip".
  - After the render, it plays the captured copy.
  - After an edit to the world, it shows the placeholder again, marked out of date.

Limits: Linux and macOS workers, trusted local packs only. The joined proof across repositories and operating systems is a release qualification row, not a card proof.
