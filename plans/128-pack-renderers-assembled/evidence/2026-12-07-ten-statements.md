# Ten statements — Pack renderers, assembled by FFmpeg

Written for the owner on 7 Dec 2026, true of the plan at the commit that adds this file. Each is meant to be disagreed with.

1. **Now, a renderer is code inside Astrid's core. After, a renderer is something a pack declares**: a manifest entry and one Python function that turns a slice of the timeline into frames. The core never learns its name.
2. **Now, an engine is chosen for the whole film. After, it is chosen per clip**: every clip is drawn by the renderer that owns its type, and FFmpeg is the one place a film is put together.
3. **A world, a Python element, a Remotion element, a title and narration over music render in one command,** with no backend named. A film that nothing can draw, such as a transition between a world and a Python element, is refused up front, naming the clip, rather than rendered wrong.
4. **Worlds have one road.** Once the assembler proves it can do everything that route did (the review overlay and alpha output), `rendering.threejs` stops being its own renderer and becomes a name for assembly, so titles in world films are drawn by FFmpeg instead of three.js text planes. This is the one change creators will see in films that render today.
5. **The browser comes first, but it is not the only way to see a clip.** A clip whose pack can draw it in the browser stays live. Any other clip shows "Render to see this clip" until someone renders it. In this plan that render is manual; Plan 125 EA-2 makes it automatic later.
6. **One button and one command do the same thing.** The editor's render button and `astrid timelines render --clip` send the same request, so an agent sees what a creator sees: a playable copy and a contact sheet of stills. It works only for clips a renderer owns; plain media and text use the existing `show` and `--range` tools.
7. **A rendered copy never pretends to be current.** It is tied to the clip's exact contents, so after an edit the editor says "Out of date" instead of playing stale pixels. Nothing renders in the background.
8. **Renderer authors never touch ProRes, caching or the app.** They stream raw frames or write any video file; the core checks every window's frame count, size and rate and caches it by clip content, pack code and tool version, so an unchanged clip never renders twice, and changed pack code or an upgraded tool never reuses old frames. Cancelling a render stops the renderer and anything it started.
9. **This makes a Blender renderer easy to write, not yet easy to install.** Only bundled and trusted local packs can run a renderer. A Blender pack from the pack store waits for Plans 15 and 47.
10. **Sound is mixed once, the same way everywhere.** FFmpeg mixes overlapping audio with the editor's own gain and fade rules and matches Remotion's mix, so a film sounds the same whichever renderers drew its picture. Renderers themselves still produce no sound.

## What the first part makes possible next

- **More renderers as packs:** Blender, a shader or particle engine, a slide or chart renderer, each a pack with one function and no core change.
- **Automatic previews** (Plan 125 EA-2 and EA-3): the same clip render, run after each edit at preview quality, with alpha in every browser.
- **Renderers from the pack store** once installed packs can run code (Plans 15 and 47), including three.js moving into its own pack.
- **Faster renders:** caching whole segments and joining them without re-encoding (banodoco/astrid-dev#2294), and GPU or remote renderers behind the same contract.
