# Spike: a three.js world as an FFmpeg element window (7 Dec 2026)

Throwaway branch `spike/threejs-element-window` (astrid-agent, local, not pushed), cut from release/17/main 84602b4d. The diff is [here](2026-12-07-spike-threejs-element-window.diff). Media was not kept in the repository.

**Verdict: works with a small change.** The diff is 2 files under `astrid/`, +43/−2.
- Removing liveScene from `_NON_ELEMENT_CLIP_TYPES` alone is not enough:
  - Remotion's default `TimelineComposition` has no liveScene branch.
  - `_ElementLookup.find` raises "unregistered element".
- The spike adds a `THREEJS_ADAPTER` in `elements.py`:
  - `clip_adapter` returns it for liveScene.
  - The element digest is the package revision.
  - The renderer digest uses `ThreeTimelineComposition`.
  - A dispatch branch calls `threejs.run._protocol_render` for the window.

**Render.**
- Setup: `rendering.ffmpeg` at 540x960, 30 fps, 3 s, with a lantern-valley world (`from=10`, `to=13`) on V1, audio on A1, and a text card on V2.
- Output: H.264, 90 frames, 3.000 s, AAC. The world is framed correctly, with no black and no hole.
- Against `rendering.threejs` on the same timeline:
  - World-only crop at 1.5 s: PSNR 43.5 dB.
  - Full frame at 0 s: 44.2 dB. At 2.9 s: 43.3 dB.
  - Full frame at 1.5 s: 25.1 dB. The difference is entirely the text card, which FFmpeg draws natively and three.js draws as a texture plane.
  - Audio mean volume: −26.0 dB in both.

**Cost.**
- Window size: 37.1 MB for 3 s (ProRes `yuva444p12le`), about 12.4 MB/s. That is about 1 GB for an 82 s film.
- Window render: about 0.36 s/frame on software GL, about 15 minutes for 82 s. This is the same engine as before.

**Cache.**
- An unchanged re-render reused the window: 31 s against 64 s.
- A text-only change reused it.
- An audio-volume-only change reused it, and the output level followed the change (−26.0 to −34.6 dB).
- The key is the sha256 of the element-pass version, the window sub-timeline (which includes the whole `app.liveScene` package and `from`/`to`), the asset, element and theme digests, and the renderer digest.
- Gap: the renderer digest hashes the Remotion package and source, not the three.js backend version.

**Production would need:**
1. Tests with a mocked window renderer.
2. The three.js backend version in the renderer digest.
3. A world audio policy. Worlds stay silent here, because the backend rejects audible scenes.
4. A smaller format or eviction for opaque windows, given about 1 GB per 82 s.
5. Doc updates to the `support.py` comment and to routing.
6. The Plan 125 and Plan 11 boundary.

**Harness notes.**
- The render subprocess ignored `ASTRID_TIMELINE_FRAME_CACHE` set in the test, so the cache landed in `/tmp/astrid-timeline-frame-cache/element-windows`.
- A symlinked `remotion/node_modules` that escapes the checkout is refused, so the spike used a hardlinked copy.
