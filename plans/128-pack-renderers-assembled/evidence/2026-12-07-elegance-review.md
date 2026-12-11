# Elegance review — Plan 128

A fresh Opus session, at the owner's request, 7 Dec 2026, on astrid-dev commit `0a6aefc85` (card numbers are those of that commit). Read-only; code checked at astrid-agent `84602b4d` and astrid-app `8187f39`. Outcomes are in [inputs](../inputs.md#planning-evidence).

**Verdict:** The plan becomes elegant after the changes below. Its core idea is right: a pack renders a slice, FFmpeg assembles the slices and mixes the audio. But the author contract carries two kinds of claim and a window-shaped job. The plan also writes routing it later deletes, and keeps a throwaway proof card.

**Suggestions**

1. **Pack renderers should claim element runtime adapter ids only (worth doing now).** CR-1 lets a renderer own "clip type ids or element runtime adapter ids". Elements already give creators a catalog entry, a params schema and an editor placeholder. A new bare clip type has no way to be added or edited in the editor without app work. So a Blender pack should be a renderer plus elements that name it, for example `runtime.adapter: mypack.blender`. The clip-type claim for `haus.astrid.liveScene` becomes an internal built-in entry. This removes the "native-type claim" error and its test. It also removes CR-2's "which clip types have a window renderer, from the registry" lookup: the app already reaches elements at `TimelineRenderer.tsx` around line 1420 (`element_source_missing`).

2. **The author's job should be one clip, not "the owned clips shifted to start at zero" (CR-1, worth doing now).** The Python adapter's v1 protocol, which CR-1 says becomes the shared one, is already per clip. `python_adapter.py` starts one subprocess per clip, and the core composites overlaps itself (`_composite`). Keep it that way. Then grouping into windows stays a core detail. No author ever handles overlap. And CR-4's single-clip render is the same call as one export clip.

3. **Don't route Remotion and three.js through the pack-entry machinery (CR-1, worth doing now).** Use one lookup, `renderer_for`. Remotion and worlds are core callables that already return ProRes; see `_render_with_remotion` and the spike's `_render_with_threejs`. The subprocess, raw-frame, `check` and process-tree machinery is simply `python_adapter` made general for pack entries. This makes CR-1 smaller and changes nothing for authors.

4. **State who applies transforms (CR-1 and CR-2, worth doing now).** CR-2 says the copy has "its transforms, opacity and effects applied". FFmpeg refuses all three on media (`support.py:285-315`), and the Python job never receives them. Today they are silently dropped for Python elements. Say that pack renderers draw the clip untransformed and the core refuses transform, opacity and effects on their clips. Trim CR-2's copy definition to match. Otherwise authors will guess, or a weaker agent will ask every author to implement transforms.

5. **Merge CR-2 into CR-4 and put RS1 after the merged card (worth doing now).** CR-2 builds a throwaway proof script, then CR-4 builds the real request again. Instead, implement the real `--clip` path (request, identity, storage, lookup) before RS1, so the review sees production code. That is one card fewer and no duplicated work. The critical path becomes CR-1 → CR-2/4 → RS1 → CR-5.

6. **Remove the interim world-only routing (CR-3 and CR-9, worth doing now).** No world-only rule exists in core today (`routing.py` only chooses FFmpeg or Remotion). CR-3's "world-only keeps `rendering.threejs` until CR-9" would add one, only to delete it later. Instead:
   - Move the base-canvas parity work from CR-9 into CR-3: theme background, empty and text-only timelines.
   - Let `choose_renderer` route worlds to FFmpeg naturally.
   - Delete the app's `managedRenderSelector` (`renderRouter.ts:684-700`) rather than widening it, so the app names no renderer, as it already does for every other timeline.
   - Until CR-9, a `--review` or alpha request is refused with the recovery `--backend rendering.threejs`.
   
   CR-9 then shrinks to the review overlay, alpha output and the alias. All of this fits D2.

7. **Shrink the editor path (optional).**
   - (a) Use one copy format: WebM VP9 with alpha for every clip. Safari shows the contact sheet's middle still until Plan 125 EA-3. This drops the opaque/transparent branch, the H.264-over-checkerboard copy and the WebKit pixel proof.
   - (b) Show a copy only while it is current. After an edit the clip goes back to "Render to see this clip". That removes the "latest copy regardless of identity" lookup from CR-2's contract. Take (b) only if the owner accepts losing the stale view until EA-2.

8. **Make the plan readable for a creator and a weaker agent (worth doing now).**
   - Put in plan.md a concrete example of about 15 lines: the manifest entry plus `def render(job) -> frames` and `def check() -> "blender 4.2.1"`. `check` returns a version string or raises with the reason; there is no separate "ready" flag.
   - Use three nouns: renderer, assembler, copy. Keep "window" and "adapter" out of author-facing text. The registry already calls `rendering.*` backends "renderers", so call those "backends" here.
   - Name image sequences (`frame_%04d.png`) explicitly as accepted output. Blender writes them by default, with alpha.
   - Split CR-1's single 400-word cell into author contract and core plumbing.
   - Compress inputs.md's seven-round history to a short pointer.

**A Blender pack author under this plan**

The plan gets the hard parts right. The author never touches ProRes, caching or cleanup, and Cancel stops `blender -b` because the core stops the whole process tree. Today, though, the author would meet four snags:
- They must choose between a clip type, which has no editor UI, and an adapter claim, with nothing telling them which.
- They may receive several overlapping clips in one job.
- Nothing says what to do about transforms.
- They must work out that the PNG frames Blender writes count as "any video file FFmpeg can read".

Two gaps remain even after the changes:
- **Timeout.** The only limit today is the global `ASTRID_PYTHON_ADAPTER_TIMEOUT`, default 600 s, which a Cycles render will exceed. A per-renderer timeout in the manifest, or a per-frame one, is a cheap addition worth considering.
- **Progress.** Progress in the editor comes free with raw frames. With file output the core can count files in the scratch folder, and CR-1 should say it does.

With these fixes, the author writes a manifest entry, one entry function that calls Blender for one clip, a `check` and a `.blend` asset, and is done. The pack still only runs as a trusted local pack until Plans 15 and 47.
