# Pack renderers, assembled by FFmpeg

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-128 d7fce4e35ece5bbc618c51fbf279a8f984b1157a. Land shared changes first under 128. Keep RS1.3a at 5/5 and retain CR-9 before CR-10.

**Project:** Pack renderers, assembled by FFmpeg

**Goal:** Anyone can add a renderer to Astrid in a pack; a film mixing clips from several renderers renders in one command, each clip drawn by its own renderer and assembled by FFmpeg with a proper audio mix; and any one clip can be rendered on its own, by an agent or from the editor, and then shows in the editor.

**Status:** done

**Owner:** `dependable-orchestrator` (no-manager fallback; Lead replacement ruling, 10 Dec 2026)

**Estimate:** About 15–18 engineering days.

**Waiting on:** Release 17 task CR-10 is blocked on the CR-9 editor test in Release 18. The Release Lead and dependable orchestrator need to resolve the order before dispatch (D6).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary), [LS-003 — Full-stack contributions](../../vision/gaps/LS-003-full-stack-contributions.md), [LS-004 — Cross-modal foundations](../../vision/gaps/LS-004-cross-modal-foundations.md).

## Outcome and scope

Today FFmpeg is already the default render whenever a timeline is structurally supported (`choose_renderer`, astrid-agent `astrid/core/rendering/routing.py:46-59`). Its element pass already has other engines draw some clips and overlays them: Remotion-drawn elements and, since Plan 125 stage 1, Python elements (`ffmpeg/elements.py`). But those engines are a closed list of two in core (`elements.py:511-516`). Three.js worlds have their own backend, `rendering.threejs`, outside that pass, so a film that mixes a world with a Python element cannot render at all. And a clip the browser cannot draw, such as a Python element, has no way to show in the editor.

**The end state uses three nouns.**
- A **renderer** turns one clip into frames.
- The **assembler** (FFmpeg) puts every clip of a film together and mixes the audio.
- A **copy** is a clip rendered on its own, which the editor plays when the browser cannot draw the clip live.

Packs add renderers. Adding one, for Blender or anything else, needs no change to core or the app.

A pack renderer, in full (an illustration of the shape; CR-1 fixes the field names):

```yaml
# pack.yaml
renderers:
  - id: mypack.blender
    entry: render.py
    timeout_seconds: 3600
elements:
  - id: mypack.blender_scene
    runtime: {adapter: mypack.blender}
```

```python
# render.py
def check():                      # optional: say what will run, or why not
    return blender_version()      # e.g. "blender 4.2.1"; raise to refuse

def render(job):                  # one clip, untransformed
    run_blender(job.params["scene"], frames=job.frame_count,
                size=(job.width, job.height), fps=job.fps,
                out=job.scratch / "frame_%04d.png")
```

Astrid does the rest: it checks the frames, makes the intermediate, caches by clip, pack code and the `check` version, stops Blender on cancel, and shows progress.

After this plan:

- **Renderers are pack contributions, and easy to write.** A pack declares a renderer for an element runtime, and its elements name it, so a new renderer arrives with the editor entry, settings and placeholder that elements already have. The renderer gets one clip and returns frames: streamed raw frames, an image sequence or a video file. The built-in `python` adapter becomes the first renderer of this contract. Remotion elements and three.js worlds stay built-in renderers in the same lookup.
- **One render path for worlds.** A world is assembled like every other clip, whether the film holds only worlds or mixes them. The app stops naming a backend for world films. The assembler takes over the review overlay and alpha output from the old three.js route, and then `rendering.threejs` becomes a name for assembly. Titles in world films are drawn by FFmpeg.
- **Mixed films render in one command.** A film with a world, a Python element, a Remotion element, narration over music and a title renders with `timelines render` and no backend named. An unchanged world is reused from cache.
- **A proper audio mix.** FFmpeg mixes overlapping audio with the editor's gain, mute, fade and speed rules, summing the way Remotion does, instead of refusing it.
- **Any rendered clip can be seen on its own.** `astrid timelines render --clip <id>` renders one clip that a pack or built-in renderer draws, alone, and prints the paths of its copy and a contact sheet of stills. An agent uses it to see what a clip looks like, and the editor's button sends the same request:
  - A clip the browser can draw live stays live, as Remotion clips and the reviewed three.js live editor do today.
  - Any other rendered clip shows "Render to see this clip", with the button.
  - Once rendered, the editor plays the copy. After an edit, it plays the latest copy marked "Out of date" until the clip is rendered again.
  - Chrome and Firefox play copies with transparency. Safari shows a still until Plan 125 EA-3.
- **An author guide and example pack,** proved end to end: discovered as an ordinary pack, its element added, exported in a mixed film, and rendered and shown from the editor's button, with no core or app change.

Automatic preview renders after every change stay with [Plan 125](../125-element-runtime-adapters/plan.md)'s EA-2 (preview proxies) and EA-3 (transparency in browsers), in Release 18. They reuse this plan's clip render and copy (D1).

Included:
- the pack renderer contract, its schema, `check`, timeout and trust rule
- one renderer lookup and the runner (process cleanup, progress, frame checks)
- three.js worlds as a built-in renderer, assembled
- the review overlay and alpha output in the assembler, and `rendering.threejs` as an alias
- the FFmpeg audio mix
- the single-clip render, its copy and contact sheet, and the editor's placeholder, out-of-date state and render button
- the author guide and example pack
- one internal interface for running clip renderers (CR-10, Release 17). Remotion, Three.js and pack renderers each report what they support and which runtime they need. Each prepares a window, identifies and verifies its inputs for caching, and draws it on a cache miss. FFmpeg groups windows, manages the cache and assembles the film. Pack authors keep the same `check()` and `render(job)` API.

Deferred:
- Automatic previews, preview quality, the cache's move to the runtime data root with eviction, and transparency in Safari: Plan 125 EA-2 and EA-3.
- Running untrusted or installed (non-source) pack code, which a Blender pack from the pack store would need: Plans 15 and 47. This plan keeps Plan 125's trusted-local rule.
- Transforms, opacity and effects on pack-rendered clips: refused with a reason for now; the assembler can apply them later.
- Rendering native media and text clips on their own: `timelines show --clip` and `timelines render --range` already let an agent see them.
- Bare clip types as pack renderers (they have no editor entry); audio from renderers; GPU and remote renderers.
- Cross-renderer transitions inside one window.
- Stream-copy joining and segment caching: banodoco/astrid-dev#2294 stays an idea.
- Moving three.js code into its own pack: banodoco/astrid-dev#3319, tied to Plans 15 and 47 (D5).

## Existing work and decision

This generalises the element pass and Plan 125's adapter seam rather than adding a second mechanism: the same per-clip Python protocol, window grouping, ProRes 4444 intermediates, content-keyed cache and FFmpeg overlay. Routing keeps `choose_renderer` and its structural checks; worlds move from their own backend into assembly.

Rejected:
- **A new default-backend mechanism.** FFmpeg is already the default for supported timelines; widening what counts as supported is enough.
- **Pack whole-film renderers.** They cannot mix engines in one film.
- **A segment planner.** Removed in 026ffe18 (31 Aug). The owner's 21 Oct entry in astrid-agent `docs/development/testing-plan.md:380` kept host renderer selection and said per-segment mixing would need a new planner. A planner joins spans end to end; it cannot by itself stack layers from different engines at the same moment.
- **A shared MP4 output contract** (#3278) as the fix for mixing. Windows are internal intermediates, so the contract that matters here is the renderer's. #3271 and #3278 stay open as compatibility issues for final output.

Evidence and alternatives: [inputs](inputs.md#planning-evidence).

## Sequence and readiness

1. The renderer contract (CR-1), the lookup and runner (CR-2), and the clip render (CR-3). The audio mix (CR-7) runs in parallel from the start.
2. A review stop (RS1) on those three, since every renderer pack and both editor paths build on them.
3. Worlds assembled (CR-4) beside the editor display (CR-5); then the review overlay, alpha output and the alias (CR-8), after CR-4 and CR-7.
4. Prove the example pack (CR-6). In Release 18, resolve RS1.3a and pass the joined editor proof (CR-9) to establish the baseline.
5. **Scheduling conflict (D6).** CR-10 targets Release 17 but needs the passing baseline from step 4. Hold it until the Lead resolves the dependency. After unifying clip renderer execution, repeat the CR-9 comparison before the existing final review. Three.js and Remotion stay bundled. Packaging Three.js separately remains [#3319](https://github.com/banodoco/astrid-dev/issues/3319).

Cards are in [tasks.md](tasks.md). Planning authorizes no run.

Overlaps:
- **Plan 125.** Its stage 1 is merged (astrid-agent#745, `d4904ca60`); its RS1 stays its own. This plan takes over EA-4 (D1), and EA-2 and EA-3 build on CR-3.
- **Plan 11.** Cancelled (D5): this plan replaces its export route and app routing.
- **Plans 13 and 83.** They edit `generic_host.py`. CR-4 changes only the renderer selection there, so release placement orders them.
- **Plan 87.** Its real-render harness is reused for CR-9.

## Interfaces and handoff

**Consumes:**
- astrid-agent `release/<N>/main` with Plan 125 stage 1 (astrid-agent#741, #745).
- `docs/contracts/render-backend-v1.md`.
- The app's per-clip dispatch in `TimelineRenderer.tsx` and the material states in `VisualClip.tsx`.

**Produces:**
- The pack renderer contribution: a versioned schema, the one-clip job, frames back as a stream, images or a video, `check`, timeout.
- `renderer_for(clip)` and the runner.
- `rendering.threejs` as an alias for assembly, with the review overlay and alpha output in FFmpeg.
- `astrid timelines render --clip <id>`, with the clip's copy (stored and found by timeline, clip and render identity) and a contact sheet.
- The editor's placeholder, out-of-date state and render button.
- An FFmpeg audio mix that matches Remotion's.
- "Add a renderer to Astrid", with an example pack.

Plan 125 EA-2 runs the same clip render automatically and at preview quality.

## Completion

On a generated fixture timeline holding a three.js world, a Python element, a Remotion element, narration over music, and a text title:

- **One command.** `timelines render` with no backend produces the film. Each clip comes from its renderer, and the world region matches the old `rendering.threejs` output within the bar set in CR-4.
- **One path for worlds.** A world-only film, with `--review` and with alpha output, renders through assembly, including when `rendering.threejs` is named.
- **Sound.** The narration and music are both heard at their authored gains, matching a Remotion render of the same audio.
- **Reuse.** A second render after a text-only change re-renders no world or element.
- **One clip.** `timelines render --clip <python element>` prints a copy and a contact sheet. The editor plays the copy after reopening the project. After an edit, it shows the copy marked out of date, and the button re-renders it.
- **Live stays live.** The world clip keeps its live preview and never shows the placeholder.
- **A new renderer needs nothing else.** The example pack's element is discovered, exported and shown from the editor's button with no core or app change.
- **A fourth runner plugs in by registration alone.** A test runner with a new identifier works through the same support checks, rendering and cache as the three existing implementations. Neither routing nor assembly needs a case for it. Changing its source invalidates its windows. A cache hit still verifies the inputs.
- **No regression after CR-10.** The orchestrator repeats CR-9 on the same host and fixture with the same App and Runtime. Compare frames and audio against the passing baseline using the existing tolerances. Check the same windows are reused and compare cold and warm timings and cache size. Investigate any repeatable slowdown or extra renders before closing.

Negative cases:
- A clip no renderer can draw, in a film that no backend fully supports, is refused before rendering. The refusal names the clip, what is missing and the recovery.
- A renderer that returns the wrong frame count, size or format fails the render, naming the renderer.
- A renderer whose `check` fails stops the render before any work, with its reason.
- A renderer from a pack origin that is not execution-eligible is refused, with the reason.
- A transformed pack-rendered clip is refused, with the reason.
- A failed clip render leaves the export result and the last good copy untouched, and the clip shows the error.

Limits: Linux and macOS workers, trusted local packs only, software GL timing. The joined proof runs on Linux; macOS is the release's qualification row.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/1105; https://github.com/banodoco/astrid-app/pull/567; https://github.com/banodoco/astrid-runtime/pull/198
