# TS-19a report: preview paints bt709 limited-range video through an explicit YUV-to-RGB conversion

Worktree `ts19a-x1` on `release/17/plan-126` `c625ee5`. App code only; Agent worktree
(`/root/r17w/work/ts19`, `51eb3ac4b`) used unchanged for the fixture builder and the real
export. No push, no post. CPU only.

## Result

- **Acceptance (a), projection stream-copy export: 1095/1095 segment frames within the
  viewing-parity bound and pixel-exact against the ffmpeg decode (max channel error 0);
  gap frames 174/174 exact.** Before this change the same preview measured 449/1095
  (phase 6).
- **Informational (b), real Agent export: 0/1095 segment frames within bound**
  (PSNR 43.84-47.57 dB, max channel error 51, at most 7724 pixels > 2/255, i.e. >= 1.96 %
  on every segment frame); gap frames 174/174. As the card states, this cannot reach the
  bound until TS-19b removes the RGBA round-trip in the Agent render: the real export
  differs from its own placeholder sources on 1095/1095 frames (phase 6), which is the
  whole remaining difference here (mean signed error is now a uniform about +1 per
  channel instead of B +6).

Every index 0-1268 was captured and compared in this run; nothing below is carried over
from the earlier unit's numbers without being rerun (see "What was rerun").

## What changed in the App

The preview paints every video clip through `@remotion/media`'s player, which converts
the decoded YUV to RGB itself before drawing. That conversion is not swscale's: on the tv
fixture the browser decode differs from the ffmpeg decode on seven of thirteen clips.

- `src/tools/video-editor/compositions/bt709LimitedRange.ts` (new): the explicit
  conversion. swscale's integer arithmetic for an unscaled yuv420p to rgb24 conversion of
  a bt709 limited-range source, with 4:2:0 chroma replicated over each 2x2 luma block:
  `luma = ((Y - 16) * 9539) >> 13`, `R = luma + ((Cr - 128) * 14686 >> 13)`,
  `G = luma + ((Cb - 128) * -1747 >> 13) + ((Cr - 128) * -4366 >> 13)`,
  `B = luma + ((Cb - 128) * 17305 >> 13)`, clamped to 0..255. `9539 / 2^13` is
  `255 / 219` and the chroma coefficients are the bt709 matrix (Kr 0.2126,
  Kb 0.0722) scaled by `255 / 224`. It has a CPU path (`bt709LimitedRangeI420ToRgba`)
  and a WebGL2 twin generated from the same constants, which is used only after a
  self-check proves it equals the CPU reference on the GPU in use; otherwise the CPU path
  is used.
- `src/tools/video-editor/compositions/PreviewClipVideoSurface.tsx` (new): the clip
  surface. A source is painted explicitly only when its stream declares a bt709 matrix
  and limited range (`fullRange: false`). For those sources a second mediabunny
  `VideoSampleSink` on the same URL supplies the raw I420 planes, which are converted and
  drawn to a canvas laid over the player's video element; the player's own video is hidden
  only once the explicit frame for the current frame is ready. Any failure (no WebGL is
  not one; a probe error, a non-I420 or rotated frame, a decode error) leaves the browser
  paint exactly as before.
- `src/tools/video-editor/compositions/VisualClip.tsx`: the video branch of `VisualAsset`
  renders through `PreviewClipVideoSurface`. The tag is probed only in the paused preview
  (`isRendering` false); rendering and client-side rendering do not open it and keep the
  previous paint path untouched.

Untagged, full-range and other-matrix sources keep exactly the existing paint behaviour.
Checked with real mediabunny in headless Chrome on five probe files
(`TS19A-EVIDENCE/capture/tag-probe-x2.log`):

| File (ffprobe) | mediabunny `matrix` / `fullRange` | Explicit paint |
| --- | --- | --- |
| `tv.mp4` bt709, tv | `bt709` / `false` | yes |
| `pc.mp4`, `bt709pc.mp4` bt709, pc | `bt709` / `true` | no |
| `bt601tv.mp4` bt470bg, tv | `bt470bg` / `false` | no |
| `untagged.mp4` | `null` / `null` | no |

### Why not a filter on the video element

CSS `filter` has no matrix primitive (only `brightness`, `contrast`, `saturate`, etc.),
and the only matrix route, an SVG `feColorMatrix`, is a fixed linear map on the browser's
8-bit RGB. I measured whether that could reach the bound
(`TS19A-EVIDENCE/capture/affine-probe.py`, result `affine-probe.json`, `capture/affine-probe-x2.log`): the best affine
RGB-to-RGB map, fitted by least squares on the browser decode of frame 10 against the
ffmpeg decode, brings frame 10 inside the bound (max error 2) but fails on other clips:
frames 300, 420, 650 and 1000 keep 97.5-99.9 % of their pixels above 2/255 with max errors
4-11. The browser's decode is therefore not one fixed linear function of the ffmpeg decode
across colours, so no CSS/SVG filter can reach the bound. The explicit conversion does not
depend on the browser's arithmetic at all: it matches the ffmpeg decode exactly on every
segment pixel (above). The cost is that it needs the raw YUV planes, which the media
player does not expose, hence the second sample sink.

### Costs and behaviour notes for review

- A bt709 limited-range source is decoded twice while it is on screen in the paused
  preview (player + sample sink). The fixture is 640x360; no measurement was made for
  large sources.
- The explicit frame is painted asynchronously after the frame change. While the preview
  is playing it can therefore trail the player's own draw by the decode latency; until it
  is ready the player's video stays visible. All evidence here uses static placeholders, so
  the lag is not measured.
- Sources the browser decodes to a format other than I420, or with rotation, fall back to
  the browser paint (`data-preview-explicit-paint="pending"`).

## Swscale pinned against the float reference

`TS19A-EVIDENCE/goldens/gen_goldens.ts` (run with `npx tsx`) builds raw limited-range
YUV, encodes it losslessly with the builder's bt709/tv tag chain, verifies the YUV planes
round-trip unchanged, and decodes it with `ffmpeg -i <mp4> -pix_fmt rgb24` (ffmpeg 6.1.1),
the same decode the comparison uses.

| Set | Values | Product conversion vs ffmpeg | Max difference from the float reference |
| --- | --- | --- | --- |
| Luma ramp Y 16..235, Cb = Cr = 128 | 220 | 0 | 0.99 |
| Cb ramp 16..240 at Y = 128, Cr = 128 | 225 | 0 | 1.40 |
| Cr ramp 16..240 at Y = 128, Cb = 128 | 225 | 0 | 1.40 |
| Grid, Y in {16, 80, 128, 180, 235}, Cb/Cr 16..240 step 16 | 1125 | 0 | 2.85 |
| Out-of-range values (0 and 255 included) | 125 | 0 | 2.01 |
| Label colour of the tv placeholder (140, 79, 107) and neighbours | 4 | 0 | 1.77 |

Exhaustively over all 256^3 YUV triples the integer arithmetic is at or below the float
reference (30,371,242 channel values below, none above) with a maximum difference of
2.9736/255: swscale's fixed-point coefficients and floor shifts round down.

## Tests

- `bt709LimitedRange.test.ts`: the conversion against the float reference and against
  golden RGB decoded by ffmpeg from the ramps, the grid, the out-of-range values and the
  labelled-placeholder colour, asserting an exact match (within the 1/255 the card asks
  for); plus the I420 plane conversion (chroma siting, sub-rectangle). I regenerated the
  two ramps (450 values), a 1125-value grid, the extremes and the placeholder colours with
  ffmpeg and they match the product conversion exactly; the test's own luma, Cb and Cr
  ramp arrays and placeholder colours are identical to the regenerated values.
- `PreviewClipVideoSurface.test.tsx`: tag detection (bt709 limited, bt709 full, another
  matrix, untagged, no video track), the paint path through `VisualClip` (explicit canvas
  covers the player's video for a tv source; the browser paint is kept for full-range,
  other-matrix, untagged and no-track sources and while rendering), and that the player's
  video stays visible until the explicit frame is ready.
- On `c625ee5` both test files fail: the modules they import do not exist there, and
  `VisualClip` renders no explicit-paint canvas.

Commands and results (this run):

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/compositions/bt709LimitedRange.test.ts src/tools/video-editor/compositions/PreviewClipVideoSurface.test.tsx
Test Files  2 passed (2)   Tests  22 passed (22)
$ npx eslint src/tools/video-editor/compositions/VisualClip.tsx src/tools/video-editor/compositions/PreviewClipVideoSurface.tsx src/tools/video-editor/compositions/PreviewClipVideoSurface.test.tsx src/tools/video-editor/compositions/bt709LimitedRange.ts src/tools/video-editor/compositions/bt709LimitedRange.test.ts
(no output; clean)
$ npx tsc -p tsconfig.app.json --noEmit
20 errors, none in a new file. The one in VisualClip.tsx (line 305, 'probeResult' is
possibly 'null') is the pre-existing expression (line 302 at c625ee5); the other 19 are
in unrelated files (missing vendored module types in this environment).
$ npm run typecheck:strict-islands
errors only in unrelated files (missing vendored modules), none in the touched files
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/compositions src/tools/video-editor/components/PreviewPanel src/tools/video-editor/data/minkholeStructureParity.test.ts
Test Files  1 failed | 38 passed (39)   Tests  1 failed | 394 passed (395)
  FAIL TimelineRenderer.public-host.qualification.test.tsx > preserves installed catalog, sequence registry, capability, and resolver identity
  Base comparison (git stash; rerun; git stash pop): the same test fails identically at
  c625ee5 (1 failed | 15 passed), so it is not caused by this change
  (TS19A-EVIDENCE/base-qualification-test.log).
```

## Evidence (TS19A-EVIDENCE/, every index 0-1268)

- Fixture: rebuilt with `python3 tests/fixtures/timeline-status/minkhole_structure/build_fixture.py
  --out TS19A-EVIDENCE/fixture-tv-x2` (default tv). `export.mp4` sha256 `c50bf383ff655128...`,
  `export.framemd5.txt` `8edde48c4fe4dbf2...`, `timeline.json` `39c4ed7b3a65ab05...`, the
  phase-6 hashes; ffprobe: bt709/bt709/bt709, tv, 1269 frames.
- Real export: `capture/run_agent_render_x2.py` runs the unchanged Agent
  `rendering.ffmpeg` protocol on the fixture projection at 640x360@24 (support
  `concat_copy=False`, `stream_copy=False`; render path `filter_graph`; 1269 frames;
  bt709 tv). Output sha256 `0459498331bbac82...`.
- Capture: `capture/capture.mjs` (vite :5199, `capture/media-server.mjs` :8791,
  `capture/harness.html` + `harness-entry.tsx`: Remotion `Player` over the real
  `TimelineRenderer`, Output-only, 640x360@24), headless Chrome
  (`/usr/bin/google-chrome`), one screenshot per index into `shots-x2/`, waiting for the
  explicit paint of each mounted clip before the shot. 1269 shots, 0 frames left pending,
  0 slow frames, 530 s in two runs (`capture-x2-a.log`, `capture-x2-b.log`).
- Compare: `compare.py <export> shots-x2 <out.json>` against the ffmpeg decode at the same
  index; bound: at most 0.1 % of pixels with any channel error > 2/255.

| Export | Segment frames within bound | Gap frames | PSNR (segment) | Max channel error |
| --- | --- | --- | --- | --- |
| (a) projection stream-copy `export.mp4` (acceptance) | **1095/1095**, all pixel-exact | 174/174 exact | infinite | 0 |
| (b) real Agent export `out.mp4` (informational) | **0/1095** | 174/174 | 43.84-47.57 dB | 51 |

Results: `preview-vs-streamcopy-export-x2.json`, `preview-vs-real-export-x2.json`,
`compare-a-x2.log`, `compare-b-x2.log`. Scripts and JSON results are committed; the `*.log` files and this report are ignored by the repository's `*.log` / `*.md` rules and stay on disk; the
the screenshots, fixture media and the Agent render output stay on disk uncommitted.

## The earlier unit's draft

The worktree contained an uncommitted draft from a unit that was killed before committing.
I read it and kept its design (explicit conversion module, clip surface, the two test
files, the capture and compare scripts) after changing and re-verifying the following:

- Fixed a hook-order violation: the tag hook was called after `VisualAsset`'s early
  returns; it now runs before them.
- `useBt709LimitedRangeTag` re-probes when `enabled` changes and returns false while
  disabled (also fixes an eslint `react-hooks/exhaustive-deps` error).
- Regenerated the goldens independently (`goldens/gen_goldens.ts`) instead of trusting the
  draft's arrays; verified the tag classification on real files in Chrome; rebuilt the
  fixture, re-rendered the real export, recaptured all 1269 frames and reran both
  comparisons and the related tests myself. Nothing in this report is taken from the
  draft's logs.

## Claims left open

1. The bound against the real Agent export is not met (0/1095) and cannot be met from the
   preview side while the Agent render round-trips through RGBA (TS-19b).
2. Playback lag and the cost of the second decode are not measured (static placeholders
   only); see "Costs and behaviour notes".
3. Chroma upsampling is not modelled: swscale's unscaled yuv420p to rgb24 decode
   replicates chroma, which is what the conversion does; a scaled or differently filtered
   decode was not compared.
4. The Everything view and audio were not re-measured (fixture audio lanes are empty).

DONE (preview paints bt709 limited-range sources through an explicit swscale-equivalent YUV-to-RGB conversion: 1095/1095 segment frames pixel-exact against the ffmpeg decode of the stream-copy export, 0/1095 against the real Agent export pending TS-19b; untagged, full-range and other-matrix sources keep the browser paint; new tests 22/22, related tests 394 passed with one pre-existing failure reproduced at base)
