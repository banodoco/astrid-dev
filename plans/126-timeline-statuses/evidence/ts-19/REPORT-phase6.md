# TS-19 phase 6 report: limited-range (tv) placeholders by default; every-index compare vs the real Agent export and a Remotion CLI render

Branch `ts19-n1` in both worktrees. Agent commit `51eb3ac4b`
("TS-19: limited-range placeholders by default, every-index compare",
parent `2ae5aa898`). App worktree: no tracked change, no commit
(the phase-2 committed tests pass unchanged; see §5). No product code
changed in either worktree; no push/post. Scratch artifacts under
`/tmp/ts19-p6/` (Agent side) and `ts19-scratch/` (App side) are
uncommitted. CPU only.

## Verdict: (B) — not everything is within the bound

Against the **real Agent export** (`rendering.ffmpeg`, declared bt709
tv) the tv preview meets the viewing-parity bound on **0/1095 segment
frames** (PSNR 33.83–43.14 dB) and **174/174 gap frames**. Against the
projection **stream-copy** export it meets it on **449/1095 segments**
(PSNR 35.63–49.87 dB) and **174/174 gaps** (exact). A forced Remotion
CLI render of the same projection (executed on CPU in a scratch copy,
§4) puts **theme bg `#050814`** in every gap frame — decoded
`(5, 6, 20)` after encode — while the App preview's gap ground is
pure black `(0, 0, 0)`: **0/174 gap frames within bound** against the
Remotion render. Timing/frame selection still agree everywhere (1269
frames, gaps at [475, 571) and [891, 969) on all three sides). The
bound is not met, so per the Lead's ruling this is result (B): the
fix-card candidates, with file:line and proposed minimal patches as
text only, are in §6. No product code was changed.

## (1) Builder: range option, tv by default

[build_fixture.py](/root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/build_fixture.py)
gains `COLOR_RANGES = {"tv": …, "pc": …}` and
`DEFAULT_COLOR_RANGE = "tv"`. `make_placeholder(…, color_range="tv")`,
`build_fixture(…, color_range="tv")`,
`make_black_segment(…, color_range="tv")` and
`export_output_video(…, color_range=None)` (defaults to the built
range) all take the option; CLI `--range {tv,pc}` (default tv).
Unknown ranges raise `ValueError`. The tv chain is phase 3's
(commit `96f4edb64`): scale `in_range=tv:out_range=tv`, setparams
`range=limited`, `-color_range tv`. The pc chain is byte-identical to
HEAD (phase 4): scale pc/pc, setparams `range=full`, `-color_range pc`.
Black gap segments carry the chosen range, so the stream-copy concat
stays one coherent stream (tv black digest
`bc68d328e87549cdd8c7b39021d94c1b`; pc keeps phase 5's `5af5b690…`;
both encode Y=16/U=V=128 planes through RGB).

Determinism (two full CLI builds per range, all media + export +
framemd5 + timeline sha256 compared): **tv identical, pc identical**.
Hashes this phase:

```
tv first build:  export.mp4 c50bf383ff6551282b5d0b52a645b1d42ab135dbca536b9e915ba3645c7ad040
                 export.framemd5.txt 8edde48c4fe4dbf21eb1fb8b739c21358690757c9d25db748bdab823c7dc6017
pc first build:  export.mp4 7be63c406d19e31605ca1a679c7e8db363dc3f92f7d766e448c06fb209a0856d
                 export.framemd5.txt 605fca30cb53e55be037326e77a2135f9fbea10f9e7e392b1322a8a834953ede
pc == phase-5 fixture-gap bytes: True (export and framemd5)
timeline.json (all ranges) 39c4ed7b3a65ab059a459d58e5f47db171ad3aba424dfb75d25042c71c31fbf3
ffprobe tv: all 82 placeholders + export + black segments {bt709, bt709, bt709, tv}; export nb_read_frames=1269
```

The fixture [README.md](/root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/README.md)
"Colour range" section now records tv as the real-media default and
pc as the phase-4 experiment (why it was adopted, why phase 5's
real-export measurement reversed it), citing the phase-3/5 numbers.

## (2) Every-index comparison on tv (same harness, same bound)

The App preview was re-shot for tv media: every index 0–1268
screenshotted (`ts19-scratch/shots-p6/`, 1269 shots, 504.2 s — the
phase-2 Player + `TimelineRenderer` harness, fixture regenerated
into `ts19-scratch/fixture-out` from the tv build above). Pilot
frame 10 corner pixel is `(107, 166, 46)`, exactly phase 3's tv
preview value. Bound unchanged: ≤0.1% of pixels with any channel
error >2/255. Each comparison streamed the decoded export in ~12 s.

Against the **real Agent export** (protocol `rendering.ffmpeg` on the
tv projection at 640×360@24; support: `concat_copy=False`,
`stream_copy=False`; render path `filter_graph`, black base
`color=c=black:s=640x360:r=24:d=52.875000`, authored offsets
`+571/24/TB` / `+969/24/TB`, final scale
`out_color_matrix=bt709:out_range=tv`, setparams bt709/`range=tv`;
probe bt709 tv, 1269 frames):

| Kind | Frames | Within bound | PSNR range (dB) | Max ch. err |
| --- | --- | --- | --- | --- |
| Segment | 1095 | **0/1095** | 33.83–43.14 | 55 |
| Gap (s05+s14) | 174 | **174/174** | ≥80.46 | 1 |

Per segment (real export): cut-s01b.take1 0/286, 35.02–35.23 dB;
cut-s02.take0 0/62, 41.50–41.74; cut-s03.take0 0/67, 38.00–38.16;
cut-s04.take0 0/60, 37.82–38.06; cut-s06.take1 0/77, 37.37–37.50;
cut-s07.take2 0/46, 33.83–33.85; cut-s08.take3 0/197, 40.32–40.49;
cut-s15.take0 0/48, 41.04–41.27; cut-s16/s17/s18.take0 0/60 each,
42.62–42.72; cut-s19.take0 0/48, 42.62–43.14; cut-s20.take0 0/24,
43.02–43.13. Minimum pixels >2/255 over segment frames: 4514
(≥1.96% — over the 0.1% bound everywhere, no near misses).

Against the **projection stream-copy export** (tv placeholders +
tv black segments, packets copied unchanged):

| Kind | Frames | Within bound | PSNR range (dB) | Max ch. err |
| --- | --- | --- | --- | --- |
| Segment | 1095 | **449/1095** | 35.63–49.87 | 8 |
| Gap | 174 | **174/174** | exact (∞) | 0 |

Per segment (stream-copy): within bound are exactly cut-s08.take3
(197/197, 45.17–45.18 dB) and cut-s16–s20.take0 (60/60, 60/60, 60/60,
48/48, 24/24; 49.84–49.87 dB). The other seven segments are 0%
within bound at every index with per-segment PSNRs identical to
phase 3's tv table (s01b 37.12–37.13, s02 45.08–45.10, s03
41.47–41.48, s04 41.46, s06 37.13–37.14, s07 35.63, s15 42.43–42.45;
99.9% of pixels off by >2/255, max error 8). This reproduces phase
3's isolation at every index instead of 21 samples: the preview
equals a Chrome `<video>` decode of tv media within the bound, and
the whole stream-copy gap is Chrome/libyuv vs ffmpeg/swscale
limited-range expansion.

Decomposition (real export vs its own placeholder sources, ffmpeg
decode both sides, every index): segment frames match the placeholder
at the authored index with PSNR 43.84–47.57 dB, max error 51, and
**1095/1095 frames over the bound by pixel count** (max 7724 pixels
>2/255, in the drawn text); gap frames black within 1/255; total
exactly 1269, no extra frames. So the real re-encode alone (RGBA
round-trip at command.py:315 plus the tv conversion at
command.py:497, crf 20) already breaks the bound on every segment
frame, and the preview's tv-expansion divergence breaks it on seven
segments even without any re-encode. Combined: 0/1095.

## (3) Routing, and what exists for a Remotion render here

Routing (executed this phase on the tv projection):
`remotion_routing_reasons == []` and
`choose_renderer(rendered, remotion_ok=True) == ('rendering.ffmpeg', None)`
([routing.py:47](/root/r17w/work/ts19/astrid/core/rendering/routing.py:47),
the FFmpeg branch at [routing.py:54](/root/r17w/work/ts19/astrid/core/rendering/routing.py:54));
also `('rendering.ffmpeg', None)` with `remotion_ok=False`. This
timeline is never Remotion-routed by the rule; a Remotion export of
it must be forced.

What exists on this machine, exactly:

- Agent worktree: `remotion/` project present (composition `Root.tsx`,
  package.json pinning `@remotion/cli`/`@remotion/renderer` 4.0.509,
  `@banodoco/timeline-composition` via
  `artifacts/banodoco-timeline-composition-0.0.19.tgz`), but
  `remotion/node_modules` **absent**.
  `remotion_runtime_status()` executed:
  `available=False, reason='Remotion node_modules is missing:
  /root/r17w/work/ts19/remotion/node_modules; run npm ci in
  /root/r17w/work/ts19/remotion with Node v20.19.4 on PATH'`.
  The Agent Remotion backend's `_validate_project_dir`
  ([run.py:278](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/run.py:278))
  raises that reason, so the routed Agent Remotion path cannot run
  in this worktree as-is.
- Node on PATH: v22.23.5 / npm 10.9.9 (`/usr/local/bin/node`); the
  project requires `node =20.19.4`, `npm =10.8.2`. No Node 20 found
  (`/opt` has node22/node24 only).
- App worktree: `node_modules` present with `remotion` 4.0.509 core,
  `@remotion/player`, `@remotion/media`, `@remotion/web-renderer`
  and `@banodoco/timeline-composition` 0.0.19 installed — but **no**
  `@remotion/cli`, `@remotion/renderer` or `@remotion/bundler`, and
  no `remotion/` project directory. The App preview composition is
  its own `TimelineRenderer`, not the Agent composition.

## (4) Remotion CLI render executed in a scratch copy (gap ground)

A real Remotion CLI render was produced on CPU from a copy of the
Agent `remotion/` project under `/tmp/ts19-p6/tryroot/remotion`
(worktrees untouched). Steps and the exact obstacles met:

1. `npm ci` plain: failed `EBADENGINE` (node v22.23.5/npm 10.9.9 vs
   required =20.19.4/=10.8.2). With `--engine-strict=false`: added
   282 packages in 8 s, CLI present. (`--ignore-scripts` used, so
   the darwin postinstall patch did not run; irrelevant on Linux.)
2. Bare copy bundle failed: `Can't resolve
   '@astrid-rendering/ui/threejs-live-editor/SceneSurface'`. The
   webpack alias ([webpack-alias.mjs](/tmp/ts19-p6/tryroot/remotion/webpack-alias.mjs))
   resolves `@astrid-rendering` to `astrid/packs/rendering` relative
   to the remotion root's parent, so the copy was placed under a
   scratch root with `astrid/` and `scripts/` symlinked to the Agent
   worktree. Bundle then failed on missing
   `src/effects.generated.ts` (and animations/transitions).
3. Registry generation could not run in the copy: the generator
   resolves the real checkout root and demands
   `/root/r17w/work/ts19/remotion/node_modules/@banodoco/timeline-composition/package.json`
   (missing, per §3); a collateral rewrite of the Agent worktree's
   `remotion/src/types.generated.ts` from that attempt was reverted
   with `git checkout` and is not committed. In the copy only,
   `src/{effects,animations,transitions}.generated.ts` were stubbed
   as empty objects — the fixture clips use no
   effects/animations/transitions, and `host-registries.ts` only
   spreads these maps (lines 4–6).
4. Props mirrored the Agent prepared-root shape
   ([root_preparation.py:347](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:347)):
   `timeline` = `_serialize_timeline` projection (13 output clips,
   authored `output` 640×360@24) plus, in assets only, loopback
   media-server URLs and `resolution: 640x360` (the composition
   refuses asset entries without resolution); `theme` = the resolved
   builtin theme (`builtin_theme()`, bg `#050814` at
   [_schema.py:177](/root/r17w/work/ts19/astrid/core/theme/_schema.py:177)).
   Browser: system Google Chrome via the config's
   `ASTRID_REMOTION_BROWSER_EXECUTABLE` env (shared-browser.mjs).
   Encode args mirrored the Agent opaque path: `--codec=h264
   --crf=18` ([run.py:1471](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/run.py:1471)),
   concurrency 2 (Agent uses 1 for its invocation asset server).

Executed results:

- CLI `still` frame 475: uniform RGB **(5, 8, 20)** — exactly
  `#050814`, 1 unique colour. The composition paints theme bg, not
  black.
- CLI full render (`remotion-full.mp4`, sha256
  `fc43ef0b75472c1b085ea451ea593e5fc023afd0309780b5ca116a25a31a1916`):
  1269 frames rendered+encoded. Probe tags: `color_range=pc`,
  `color_space=bt470bg`, primaries/transfer `unknown` — i.e. this
  CLI encode does **not** declare the film's bt709 tv
  (contrast [command.py:491](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:491)).
- Every gap frame decoded: uniform **(5, 6, 20)** on 230352 pixels
  plus (5, 6, 22) on 48 pixels (encode shifted G 8→6 from the still).
- Against the App preview at the same indices (preview gap frames
  are uniform (0, 0, 0)): **0/174 within bound**, PSNR 26.26 dB on
  every gap frame, max channel error 22, 100.000% of pixels >2/255.
  Boundary segment frames 474/571/890/969 are also out of bound vs
  the preview (~3.2–3.5% of pixels, PSNR 40.22–45.85 dB); segment
  frames were not compared at every index for Remotion (only gaps
  were required).

Code evidence, agreeing with the execution: the composition's
ground is `backgroundColor: props.theme?.visual.color.bg ??
DEFAULT_THEME.visual.color.bg` (timeline-composition 0.0.19
`dist/index.js:638`; DEFAULT_THEME bg `#050814` at
`dist/chunk-4KBZDERD.js:24`, both in the Agent artifact tgz and the
App's installed package), durations/placements by
`getTimelineDurationInFrames` / `Math.round(at·fps)`
(`dist/chunk-BEWVSWLL.js:23`, prepareScene in `chunk-EO2KD7WO.js`),
selection in [Root.tsx:162](/root/r17w/work/ts19/remotion/src/Root.tsx:162)
`calculateMetadata`. The Agent renderer passes the builtin theme in
props ([root_preparation.py:346](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:346)).
The App preview's ground is `'black'` at
[TimelineRenderer.tsx:1786](/root/r17w/work/ts19-app/src/tools/video-editor/compositions/TimelineRenderer.tsx:1786)
(also the live-frame surface at line 1097), with the resolved theme
already in scope (`runtimeTheme.color = theme.visual.color`, line
1636). The FFmpeg export's ground is black too
([command.py:296](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:296)
`color=c=black`), which is why preview gaps match the real export
(174/174) but not the Remotion render (0/174): **the two exports
disagree with each other on gap colour, and the preview matches the
routed one.**

## (5) Committed tests (test-only, both run green)

Agent `51eb3ac4b` — `build_fixture.py` (range option, tv default),
fixture `README.md` (range section), and
`test_minkhole_structure_export.py`: the colour-tag test now asserts
`builder.DEFAULT_COLOR_RANGE == "tv"` and expects the tags for the
range actually built (placeholders, export, and black segments);
the determinism test additionally encodes one placeholder twice in
pc (identical sha256, `color_range=pc` probe) and asserts an unknown
range raises `ValueError`. No other test changed; the real-renderer
test passes unchanged on tv media (its Y=16 gap assertions and
`concat_copy=False` still hold — the tiling refusal, not the colour
gate, is what forces the filter-graph path now).

```
$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py   (from /root/r17w/work/ts19)
21 passed in 33.89s   (7 minkhole incl. TS19_EXPORT_FRAMES=1269, framemd5 sha 8edde48c…, export sha c50bf383…, black digest bc68d328… — identical to the CLI tv builds; 14 source-role)
$ ruff check <the two edited Python files>   (All checks passed)
```

App: no tracked file changed and no App commit (the phase-2 tests
pin only `structure.json`, sha256 `368404b9…71346`, byte-identical
in both repos and unchanged by range; placeholder bytes are not
pinned there).

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx
Test Files 3 passed (3)   Tests 11 passed (11)
```

Scratch servers were stopped and the temporary root
`ts19-harness.html` / `ts19-remotion.html` were removed.

## (6) Verdict (B) — fix-card candidates (text only, nothing applied)

The bound is not met on segment frames against the real export
(0/1095) nor on gap frames against the Remotion render (0/174), so
this is not result (A). Timing/selection/gap-position parity holds
everywhere; the misses are colour-conversion and gap-ground misses.
Three separable candidates:

**B1 — Segments: preview decode departs from the ffmpeg decode of
the declared bt709 tv stream.** The export declares bt709 limited
([command.py:491](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:491)
`_COLOUR_SCALE`, [command.py:494](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:494)
`_COLOUR_FRAMES`, tags at [command.py:498](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:498)), and ffmpeg/swscale decodes it
one way; Chrome/libyuv — which the preview paints through — expands
limited range differently (phase 3 frame-10 isolation: preview ==
Chrome `<video>` decode at 75.78 dB, B channel +6 mean vs ffmpeg;
phase 6 stream-copy table reproduces those offsets at every index).
On top of that, the real export's own re-encode breaks the bound
against its sources (1095/1095 over, §2), so even a perfect preview
decode would miss against the real export today. Proposed minimal
patches (text only; Lead to choose the side):
(a) App side — paint tv-tagged sources through an explicit bt709
limited-range YUV→RGB conversion with fixed coefficients
(Kr 0.2126, Kb 0.0722; `Y' = (Y−16)·255/219`, chroma scaled by
255/224) instead of the browser's default video paint, in the media
clip paint path of
[TimelineRenderer.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/compositions/TimelineRenderer.tsx)
(near line 1786's clip layer); first pin swscale's integer
arithmetic against a float reference (not done here, see §7).
(b) Agent side — avoid the RGB round-trip for opaque full-frame
clips: at [command.py:315](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:315)
convert clips and the black base ([command.py:296](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:296))
to `yuva420p` instead of `format=rgba`, so overlay blending does
not quantise luma/chroma through RGB before the
[command.py:497](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:497)
tv conversion. (b) alone cannot restore the bound (stream-copy
shows 449/1095 remains), and (a) alone cannot either while the
re-encode stands (1095/1095 over vs sources); the card should state
both or explicitly re-scope the bound to one decoder pairing.

**B2 — Gap ground: black (preview + FFmpeg export) vs theme bg
`#050814` (Remotion export).** Preview:
[TimelineRenderer.tsx:1786](/root/r17w/work/ts19-app/src/tools/video-editor/compositions/TimelineRenderer.tsx:1786)
`backgroundColor: 'black'`. FFmpeg export:
[command.py:296](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:296)
`color=c=black`. Remotion composition: theme bg (dist
`index.js:638`, DEFAULT_THEME `#050814`), theme supplied by
[root_preparation.py:346](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:346);
executed gap colour (5, 8, 20) still / (5, 6, 20) encoded, vs
preview (0, 0, 0) — 0/174 within bound. The routed renderer for this
timeline is FFmpeg ([routing.py:54](/root/r17w/work/ts19/astrid/core/rendering/routing.py:54)),
so today the preview matches the export that actually happens;
the disagreement bites any timeline forced to Remotion. Proposed
minimal patch (text only, either direction — Lead's call):
(i) unify on theme bg: line 1786 becomes
`backgroundColor: runtimeTheme.color.bg` (theme already resolved at
line 1636; `color.bg` is `#050814` for the builtin theme) and
[command.py:296](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:296)
becomes `color=c=0x050814` from the resolved theme; or
(ii) unify on black: in the Remotion prepared props
([root_preparation.py:347](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:347))
override `theme.visual.color.bg` to `"black"` for film timelines —
the same per-run props mutation the alpha path already does at
root_preparation.py:409–411. Direction (i) changes what viewers see
in FFmpeg-export gaps (near-black blue instead of black); direction
(ii) changes only forced-Remotion renders. Not applied here.

**B3 — Remotion CLI encode tags depart from the declared film
format.** The executed CLI render tags `pc`/`bt470bg`/unknown
(§4), where the FFmpeg film contract declares bt709 tv
([command.py:491](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:491)).
A decoder honouring those tags expands the encoded frames
differently from a bt709 tv decode (gap G already shifted 8→6 in
the encode). Proposed minimal patch (text only): in the Agent
Remotion encode path set the output pixel format and colour tags
explicitly (`yuv420p` with bt709 primaries/transfer/matrix and
limited range) instead of accepting CLI defaults — the exact knob
(remotion config vs CLI flags vs ffmpeg override hook in
`remotion.config.ts`) is for that card to pin against a production
prepared-root render; our scratch CLI invocation is evidence of
the default, not of the production staging (§7).

## (7) Commands and results

```
$ python3 tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out /tmp/ts19-p6/fixture-tv1 [--range pc → fixture-pc1; each built twice]
placeholder files: 82 (range tv/pc); tv export c50bf383…, framemd5 8edde48c…; pc export 7be63c40… == phase-5 bytes; all-media sha256 equal across the two builds per range

$ /root/r17w/work/ts19.env/venv/bin/python /tmp/ts19-p6/run_agent_render.py 24    (real rendering.ffmpeg protocol, support+render, tv fixture)
supported=True (concat_copy=False, stream_copy=False); render_path=filter_graph; duration_frames=1269; render 3.7 s; probe bt709 tv, nb_read_frames=1269

$ node ts19-scratch/shoot-p6.mjs    (App worktree scratch; servers :5199/:8791, stopped after)
DONE shots=1269 elapsed=504.2s per_frame=0.397s
$ python3 /tmp/ts19-p6/compare_p6.py <real export> /tmp/ts19-p6/preview-vs-real-export.json
segment 0/1095 within bound (PSNR 33.83–43.14 dB); gap 174/174 (PSNR ≥80.46, max err 1)
$ python3 /tmp/ts19-p6/compare_p6.py <stream-copy tv export> /tmp/ts19-p6/preview-vs-streamcopy-export.json
segment 449/1095 within bound (PSNR 35.63–49.87 dB); gap 174/174 exact (∞)
$ python3 /tmp/ts19-p6/compare_export_vs_projection.py    (real export vs placeholders, both ffmpeg)
1095/1095 segment frames over bound by pixel count (PSNR 43.84–47.57 dB); gaps black ≤1/255; 1269 compared, 0 extra

$ <routing/runtime probe, venv python>   choose_renderer(tv projection, remotion_ok=True) == ('rendering.ffmpeg', None); remotion_runtime_status available=False (node_modules missing, Node v20.19.4 required; PATH node v22.23.5)
$ npm ci --engine-strict=false (in /tmp/ts19-p6/tryroot/remotion copy)   added 282 packages in 8s (plain npm ci: EBADENGINE)
$ ASTRID_REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome node node_modules/@remotion/cli/remotion-cli.js still src/index.ts TimelineComposition /tmp/ts19-p6/remotion-still-475.png --frame=475 --props=/tmp/ts19-p6/remotion-cli-props.json
Rendered 1/1; frame 475 uniform (5, 8, 20)
$ … remotion-cli.js render src/index.ts TimelineComposition /tmp/ts19-p6/remotion-full.mp4 --props=… --codec=h264 --crf=18 --concurrency=2
Encoded 1269/1269; probe pc/bt470bg/unknown, nb_read_frames=1269, sha256 fc43ef0b…
$ python3 /tmp/ts19-p6/compare_remotion_gaps.py
gap 0/174 within bound vs preview (PSNR 26.26 dB, max err 22, decoded gap colour (5, 6, 20) vs preview (0, 0, 0))
```

Failures encountered (all in scratch, none in committed tests):
plain `npm ci` EBADENGINE; bundle alias and registry-generation
failures in the bare copy (§4 steps 2–3, the latter also briefly
rewrote the Agent `types.generated.ts`, reverted uncommitted);
CLI still without `--props` (duration 1 — my flag omission);
full render without asset `resolution` (composition refuses).
Each was fixed in the copy except registry generation, which was
stubbed empty in the copy only (fixture uses no registries).
No comparison sample had to be re-shot.

## (8) Claims left (named, not claimed)

1. **Viewing-parity bound vs the real Agent export on tv media:
   not met (0/1095 segments; gaps 174/174).** This is the (B)
   outcome above. §2's decomposition into preview-decoder and
   re-encode contributions is measured; which of libyuv/swscale
   matches exact bt709 limited-range arithmetic remains
   unidentified (carried from phase 3 — no float-spec reference
   was run this phase either).
2. **Production Remotion-routed render not executed through the
   Agent service.** `_validate_project_dir`
   ([run.py:278](/root/r17w/work/ts19/astrid/packs/rendering/rendering/renderers/remotion/run.py:278))
   cannot pass in this worktree (node_modules absent, Node
   v20.19.4 absent). The executed CLI render is a scratch copy on
   Node 22 with empty stub registries, loopback media-server asset
   URLs instead of the invocation asset server, and no prepared-root
   staging (normal-audio preparation, pack-root env, review props).
   The gap-ground finding (theme bg, measured in still and encoded
   video) does not depend on those differences; segment-frame
   pixel numbers and the pc/bt470bg tags from this CLI render are
   **not** claimed as production Remotion renderer output — they
   are the CLI defaults under the mirrored opaque args.
3. **Remotion segment frames at every index vs preview: not
   measured** (only the 174 gap frames, plus 4 boundary frames,
   were compared for the Remotion render, per the phase brief).
4. **Within-segment frame offsets**: placeholders are static
   images, so pixels cannot distinguish offset k from k+1 inside
   a segment (carried from phase 5). Segment lengths rest on the
   filter-graph `trim=end_frame` counts, exact gap boundaries,
   totals, and the stream-copy framemd5 sequence.
5. **Preview capture variants**: within a segment, preview
   screenshots vary slightly by seek parity (phase 5). On tv
   stream-copy the within/out pattern is segment-clean (449 =
   whole segments s08+s16–s20, 0 scattered exceptions this phase),
   so no frame-level cherry-picking arises; recorded nonetheless.
6. **Everything view, audio**: not re-measured this phase (fixture
   audio lanes empty in both views; Everything was covered by the
   committed component tests, §5). No audio claim.
7. The B1(a) proposed conversion patch and B1(b) yuva420p patch
   are untested proposals (text only, per brief); neither was
   prototyped. B2 direction is a Lead/product decision.

DONE (tv is now the builder default in Agent commit 51eb3ac4b — deterministic for tv and pc, 21/21 Agent pytest, 11/11 App vitest with no App commit; every-index tv proof: vs real Agent export segments 0/1095 within bound PSNR 33.83–43.14 dB and gaps 174/174, vs stream-copy segments 449/1095 PSNR 35.63–49.87 dB and gaps 174/174 exact; Remotion CLI render executed in a scratch copy puts theme bg #050814 (encoded (5,6,20)) in all 174 gap frames vs preview black (0/174 within bound), while the Agent-service Remotion path itself remains unexecutable here for the exact reasons in §3–§4 — verdict (B), fix-card candidates in §6, no product code changed)


