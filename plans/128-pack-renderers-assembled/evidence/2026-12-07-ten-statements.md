# Ten statements — Pack renderers, assembled by FFmpeg

Written for the owner on 7 Dec 2026, true of the plan at the commit that adds this file. Each is meant to be disagreed with.

1. **Now, the pieces FFmpeg can have drawn by another engine come from a closed list of two in core. After, any bundled or trusted local pack can add one**: a manifest entry and one Python function that turns a slice of the timeline into frames. The core never learns its name.
2. **Now, a film with a world goes to one engine for the whole film. After, FFmpeg puts the film together, and each clip a renderer owns is drawn by that renderer.** FFmpeg still draws plain media and titles itself, and whole-film Remotion remains for what FFmpeg cannot assemble.
3. **A world, a Python element, a Remotion element, a title and narration over music render in one command,** with no backend named. A film that nothing can draw, such as a transition between a world and a Python element, is refused up front, naming the clip, rather than rendered wrong.
4. **Worlds get one road.** Once the assembler proves it renders what the old three.js route did (the review overlay, alpha output, the theme background, empty and title-only films), `rendering.threejs` becomes a name for assembly. Titles in world films are then drawn by FFmpeg instead of three.js text planes. Every case the switch is tested on must render the same, or the owner approves the difference before the switch.
5. **The browser comes first, but it is not the only way to see a clip.** A clip whose pack can draw it in the browser stays live. A clip that has a renderer but no browser preview shows "Render to see this clip" until someone renders it; disabled, blocked and unknown clips keep their existing placeholders. In this plan that render is manual; Plan 125 makes it automatic later.
6. **One button and one command do the same thing.** The editor's render button and `astrid timelines render --clip` send the same request, so an agent sees what a creator sees: a playable copy and a contact sheet of stills. It works only for clips a renderer owns; plain media and text use the existing `show` and `--range` tools.
7. **A rendered copy is never mistaken for current.** It is tied to the clip's resolved render inputs, so after an edit that changes them the editor still plays the old copy but marks it "Out of date" until someone renders again. Nothing renders in the background.
8. **Renderer authors never touch ProRes, caching, cleanup or the app.** They stream raw frames or write a video file FFmpeg can read; the core checks every window's frames, and caches by clip content, pack code and the tool version the renderer reports, so an unchanged clip is not rendered twice while its copy exists, and changed pack code or a reported tool upgrade re-renders. Cancelling or timing out a render stops the renderer and anything it started.
9. **This makes a Blender renderer easy to write, not yet easy to install.** Only bundled and trusted local packs can run a renderer. A Blender pack from the pack store waits for Plans 15 and 47.
10. **Sound is mixed once, the same way everywhere.** Within the audio rules the plan specifies (offsets, trims, gain, mute, fades and speed, with duration set by the picture), FFmpeg mixes overlapping audio with the editor's own gain and fade rules and matches Remotion's mix, so a film sounds the same whichever renderers drew its picture. Renderers themselves still produce no sound.

## What the first part makes possible next

- **More renderers as packs:** Blender, a shader or particle engine, a slide or chart renderer, each a pack with one function and no core change.
- **Automatic previews** (Plan 125 EA-2 and EA-3): the same clip render, run after each edit at preview quality, with transparency in the browsers Plan 125 targets.
- **Renderers from the pack store** once installed packs can run code (Plans 15 and 47), including three.js moving into its own pack.
- **Faster renders:** caching whole segments and joining them without re-encoding (banodoco/astrid-dev#2294), and GPU or remote renderers behind the same contract.
