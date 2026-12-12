# TS-19 phase 5 report: which side is off for s05/s14 — the harness was

Branch `ts19-n1` in both worktrees. Test-only commits ("TS-19: compare
preview and export at every index"): Agent `2ae5aa898` (parent
`d29b3a579`), App `e4a6fbf0` (parent `85a294d`). No product code
changed in either worktree; no push/post. Scratch artifacts under
`/tmp/ts19-p5/` (Agent side) and `ts19-scratch/` (App side) are
uncommitted. CPU only.

## Verdict in one paragraph

The Lead's three numbers at 24 fps: **App preview 1269 frames**, **real
Agent export 1269 frames**, and the length the Output-only projection
implies is also **1269** (`max(round(at·fps) + round(hold·fps))` over
the 13 output clips; segment frames sum to 1095, gaps 96 + 78 = 174).
For s05 and s14 the **phase-1 test harness was off, not either
product**: its gapless `-c copy` concat (1095 frames) is the test's own
construction in `build_fixture.py`, which the real Agent renderer
refuses for this timeline (its stream-copy cut list requires clips
tiling the frame line from 0 without gap). The routed real renderer
(`rendering.ffmpeg`, filter-graph path) renders a black base of the
full authored duration and places every clip at its authored start, so
the gaps are black at [475, 571) and [891, 969) in the export exactly
as in the preview. Frame-for-frame equality at every absolute index
now holds for timing and frame selection on both sides; pixel-level
numbers, including where the repo viewing-parity bound does and does
not hold against the re-encoded real export, are in §3. No App fix
card is needed.

## (1) What the real Agent render path does with the gaps

Chain, each link read in source:

- Projection only filters, never retimes.
  `Timeline.for_render()` (banodoco_composer.py:271) returns a view
  whose `to_json_data()` applies `_exclude_source_tracks`
  (banodoco_composer.py:127): clips whose effective status does not
  render are dropped (banodoco_composer.py:156); `at`/`hold` are
  copied unchanged. Probe this phase: rendered clips = 13 output ids,
  `at`/`hold` identical to stored for all 13.
- Routing picks FFmpeg for this timeline.
  `choose_renderer` (astrid/core/rendering/routing.py:47) returns
  `rendering.ffmpeg` whenever the FFmpeg structural check accepts the
  config (routing.py:54). Probe: `remotion_routing_reasons == []`,
  `choose_renderer(rendered, remotion_ok=True) == ('rendering.ffmpeg', None)`.
- FFmpeg support refuses the gapless fast paths here.
  `concat_copy` comes from `_whole_media_cut_list`
  (renderers/ffmpeg/support.py:902), whose contract is "the clips must
  tile the frame line from 0 without gap or overlap" (support.py:911)
  enforced at support.py:950; the pc-range placeholders also fail its
  colour-state gate (support.py:895). Measured support features for
  the projection: `concat_copy: False`, `stream_copy: False`.
- The filter graph keeps authored positions over black.
  `build_filter_graph` (renderers/ffmpeg/command.py:176) detects the
  non-contiguous spine (command.py:274: `clip_start_frame != cursor`
  ⇒ not legacy) and takes the layered path (command.py:291): a
  `color=c=black` base of `max(clip_end_frame)/fps` seconds
  (command.py:296), each clip `setpts=PTS-STARTPTS+{start_frame}/{fps}/TB`
  (command.py:318) under an enable window at its authored
  start/end (command.py:320). Measured graph for the fixture:
  `color=c=black:s=640x360:r=24:d=52.875000`, clip 4 at `+571/24/TB`
  (cut-s06), clip 7 at `+969/24/TB` (cut-s15). Output duration =
  last clip end = 1269 frames; gaps are the black base showing
  through. The legacy sequential-concat graph (command.py:325) is
  only built when `legacy` is true, i.e. contiguous from 0.
- Remotion agrees (read, not run — see §4). The Agent Remotion
  backend serializes through the same `_serialize_timeline`
  (shared/rendering_backend/__init__.py:56), and the composition's
  `calculateMetadata` (remotion/src/Root.tsx:199) durations by
  `getTimelineDurationInFrames` = max of `round(at·fps)` + clip
  frames (timeline-composition 0.0.19 dist chunk-BEWVSWLL.js:24),
  with each clip's Sequence at `Math.round(clip.at * fps)`
  (dist chunk-EO2KD7WO.js prepareScene) over the theme background
  (dist index.js:639; builtin bg `#050814`,
  astrid/core/theme/_schema.py:174). No collapsing anywhere; the
  Python mirror says the same (`timeline_export_duration_frames`,
  astrid/core/timeline/duration.py:193; `clip_start_frame`,
  duration.py:145).

Ran the real renderer (protocol entry
`renderers/ffmpeg/run.py:506`, `render` verb) on the fixture
projection on CPU: supported, `render_path: filter_graph`,
`duration_frames: 1269`, ffprobe `nb_read_frames=1269`, 52.875 s,
640×360@24 bt709 tv. §3 gives per-index pixel evidence; the
committed test (§5) re-runs this path in miniature assertions.

Canvas note: the fixture timeline carries no `output` block, so the
Agent default canvas is 1920×1080@30 (builtin theme,
_schema.py BUILTIN_DEFAULT_THEME canvas; profile probe:
`resolve_render_profile` → 1920×1080 (30,1)). At that canvas the same
projection implies/verifies **1586 frames** (gaps [594, 714) and
[1114, 1211) at 30 fps; real render measured 1586 frames, black base
`d=52.866667`). The frame-for-frame comparison with the App preview
uses the authored-equivalent canvas both harnesses choose,
640×360@24 (App harness config `output: {resolution: '640x360', fps: 24}`;
Agent probe adds the same explicit `output` block): fps only rescales
the same authored seconds, it does not close gaps on either side.

## (2) The length the projection implies

From the projected placements at 24 fps (`round(at·fps)`,
`round(hold·fps)`, half toward +infinity as `Math.round`):

| Measure | Frames |
| --- | --- |
| Sum of 13 clip durations | 1095 |
| Gap over s05 [475, 571) | 96 |
| Gap over s14 [891, 969) | 78 |
| Implied total (last clip end, 1245 + 24) | **1269** |
| App preview (phase 2–4; `getTimelineDurationInFrames`, config-utils) | **1269** |
| Real Agent export (`rendering.ffmpeg`, measured §1/§3) | **1269** |
| Phase-1 harness concat (`build_fixture.py` old `export_output_video`) | 1095 |

Spans at 24 fps: starts `[0,286,348,415,571,648,694,969,1017,1077,1137,1197,1245]`,
durations `[286,62,67,60,77,46,197,48,60,60,60,48,24]`. Independent
routes agree: `timeline_duration_frames` /
`timeline_export_duration_frames` / `timeline_render_duration_frames`
all return 1269 at 24 fps and 1586 at 30 fps over the projection.

## (3) Pixel comparison at every index

Full, not sampled: every preview index 0–1268 was screenshotted
(headless Chrome, real `TimelineRenderer` via the phase-2 harness;
1269 shots, 506.5 s at 0.399 s/frame including a 30-frame pilot whose
frame 10 is pixel-identical to phase 4's) and compared at the same
absolute index against two decoded exports. Bound ported from the
repo viewing-parity rule (≤0.1% of pixels with any channel error
>2/255). Each comparison streamed in ~12 s.

Against the **real Agent export** (`rendering.ffmpeg` filter-graph
re-encode, bt709 tv, crf 20):

| Kind | Frames | Within bound | PSNR range | Max channel err |
| --- | --- | --- | --- | --- |
| Segment | 1095 | **0/1095** | 37.75–51.26 dB | 46 |
| Gap (s05+s14) | 174 | **174/174** | ≥88.47 dB | 1 |

Segment frames miss the bound everywhere (~99.8% of pixels off by
>2/255, typically small): the real export converts the pc-range
placeholders through RGBA to limited-range tv YUV and re-encodes
(command.py:494, :497), a systematic range-quantisation shift, not a
frame-selection error — PSNR 37.75 dB worst-case here versus ~7 dB
for a wrong segment (phase-2 negative control). Gap frames are black
within 1/255 on both gaps (96 frames of gap 1 carry V=129 chroma
residue from the re-encode; gap 2 is exact), and content resumes
exactly at 571 and 969. The committed Agent test pins the same
boundaries on the Y plane (Y=16 at 475/570/891/968, content at
474/571/890/969).

Against the **projection stream-copy export** (new builder export:
segment packets copied unchanged, black segments in the gaps; this
is the phase-4 pc comparison extended to every index):

| Kind | Frames | Within bound | PSNR range | Max channel err |
| --- | --- | --- | --- | --- |
| Segment | 1095 | **1093/1095** | 45.99–68.34 dB | 22 |
| Gap | 174 | **174/174** | exact (∞) | 0 |

The two segment exceptions are preview indices 230 and 236
(cut-s01b.take1): 2.68% of pixels >2/255, max err 22, PSNR 47.98 dB.
Both shots are pixel-identical to preview frame 0 (same static
labelled image; within-segment preview captures vary slightly by
seek parity), while the copied export frames at those indices
drifted in the text area during the original placeholder encode.
Frame selection is unaffected; the bound miss is recorded, not
hidden. Per-segment: every segment except seg01 is 100% within
bound at every index (seg01 284/286), improving on phase 4's
130-sample proof to all 1095 segment frames plus all 174 gap frames.

Agent export vs its own sources (real renderer, per index, 11 s):
segment frames match the placeholder at the authored index with
PSNR 40.84–51.50 dB (re-encode + range conversion; max 8858 pixels
>2/255 in seg01 text), gap frames black within 1/255, boundaries
exact (474 content / 475 black / 570 black / 571 content; 890 / 891 /
968 / 969 likewise), total exactly 1269 with no extra frames. Within
a segment the placeholders are static, so a within-segment offset
would be invisible to pixels; segment lengths rest on the filter
graph's `trim=end_frame` counts (command.py:317) plus the exact gap
boundaries and total.

Black-segment construction note: the first phase-5 cut encoded
black through the placeholder chain's `in_range=pc` assertion on the
lavfi limited-range source, landing at Y=30 (RGB 16 grey; gap
comparison 0/174, err 16). Fixed by going through RGB first
(`format=rgb24` before the pc scale; Y=16/U=V=128 frames, framemd5
`5af5b690…`, RGB-decode exact black). The committed builder carries
the fixed chain; placeholders are untouched (their bytes are pinned
by phases 1–4 and the CLI rebuild still matches: framemd5 sha
`605fca30…`, export sha `7be63c40…`, 1269 frames, digests equal to
the pytest build).

## (4) Commands and results

```
$ python3 tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out /tmp/ts19-p5/fixture-gap   (Agent worktree builder, updated)
placeholder files: 82; export framemd5 sha 605fca30… (1279 lines = 10 header + 1269), export.mp4 sha 7be63c40…, nb_read_frames=1269

$ /root/r17w/work/ts19.env/venv/bin/python /tmp/ts19-p5/run_agent_render.py 24    (real rendering.ffmpeg protocol, support+render verbs)
supported=True (concat_copy=False, stream_copy=False); render_path=filter_graph; duration_frames=1269; render 3.3 s
$ … run_agent_render.py 30    (same projection, no output block → default 1920×1080@30)
duration_frames=1586; nb_read_frames=1586; render 25.3 s

$ python3 /tmp/ts19-p5/compare_export_vs_projection.py     (real export vs placeholders+black, every index, 11.0 s)
1269 compared, 0 extra; gaps black ≤1/255 at [475,571) and [891,969); segment PSNR 40.84–51.50 dB
$ node ts19-scratch/shoot-p5.mjs                            (App worktree scratch; servers :5199/:8791 foreground-managed, stopped after)
DONE shots=1269 elapsed=506.5s per_frame=0.399s
$ python3 /tmp/ts19-p5/compare_p5.py <real export> /tmp/ts19-p5/preview-vs-real-export.json
segment 0/1095 within bound (PSNR 37.75–51.26 dB); gap 174/174 (max err 1)
$ python3 /tmp/ts19-p5/compare_p5.py <stream-copy export> /tmp/ts19-p5/preview-vs-streamcopy-export.json
segment 1093/1095 within bound (PSNR 45.99–68.34 dB; exceptions 230/236 in seg01); gap 174/174 exact
```

Fixture regeneration checksums this phase (pre-fix builder, identical
media): framemd5 `7996cee3…`, export `a861b88c…`, timeline `39c4ed7b…`
— all matching phase 4.

## (5) Committed test changes (test-only, both run green)

Agent `2ae5aa898` — `build_fixture.py` (projection spans/gaps helpers,
true-black segments, gap-preserving stream-copy export),
`test_minkhole_structure_export.py` (every-index framemd5 expectation:
segment digests at authored indices, one black digest
`5af5b6905bf44af50794241a1acb0c36` in gaps, total 1269; new
real-renderer test pinning routing, `concat_copy=False`,
filter-graph black base `d=52.875000`, authored `+571/24`/`+969/24`
offsets, 1269-frame output and Y=16 gap frames), fixture README.

```
$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py   (from /root/r17w/work/ts19)
21 passed in 33.23s   (7 minkhole incl. TS19_EXPORT_FRAMES=1269 + 14 source-role)
$ ruff check <the two edited Python files>   (All checks passed; ruff format was already non-clean on HEAD versions, left as-is)
```

App `e4a6fbf0` — `minkholeStructureParity.test.ts` only: the
segment-aligned (gapless) describe/test replaced by an absolute-index
test assigning every index 0–1268 to `clipId#sourceOffset` or a black
gap (1095 + 174).

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx
Test Files 3 passed (3)  Tests 11 passed (11)
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/timelineOutputProjection.test.ts src/tools/video-editor/components/PreviewPanel/RemotionPreview.playback.test.tsx
Test Files 2 passed (2)  Tests 36 passed (36)   (neighbouring regression)
$ npx eslint src/tools/video-editor/data/minkholeStructureParity.test.ts   (clean)
```

Scratch servers were stopped and the temporary root
`ts19-harness.html` was removed. Phase 2–4 scratch scripts that
assumed the gapless builder export (segment-aligned export offsets)
are superseded by the absolute-index comparison above; they remain
uncommitted scratch.

## (6) Claims left (named, not claimed)

1. **Viewing-parity bound vs the real (re-encoded) Agent export**:
   not met on segment frames (0/1095; PSNR 37.75–51.26 dB). Cause is
   the renderer's by-design pc→tv range conversion plus lossy
   re-encode (command.py:487), measured here at every index rather
   than sampled. Whether the Remotion-routed export (not run, item 2
   below) converges inside the bound is untested.
   Timing/selection/gap identity vs the real export is proven by
   count, boundaries, gap blackness and PSNR; pixel identity inside
   the bound is proven against the stream-copy projection export
   (1093/1095 + 174/174).
2. **Remotion real export not executed**: `remotion/node_modules` is
   absent in this worktree, so the Remotion composition could not be
   rendered on CPU here. Its gap behaviour is established by reading
   the duration/placement code (§1) and the Python mirror, not by a
   rendered file. The routed renderer for this timeline is FFmpeg
   in any case (routing.py:54).
3. **Within-segment frame offsets**: placeholders are static images,
   so pixels cannot distinguish offset k from k+1 inside a segment.
   Segment lengths rest on graph `trim=end_frame` counts, exact gap
   boundaries and totals, and the stream-copy framemd5 sequence
   (which does pin per-index source frames in YUV space).
4. **Preview capture variants**: within a segment, preview screenshots
   take a handful of pixel variants (seek-parity/repaint differences
   in the drawn text, ≤22/255). Two frames (230/236) fall outside the
   bound against the stream-copy export for this reason plus encode
   drift; recorded above, not re-shot to cherry-pick.
5. **Gap colour across renderers**: FFmpeg gaps decode to RGB black
   (≤1/255); the Remotion composition ground is theme bg `#050814`
   (near-black, not pure black) by code reading. A Remotion-routed
   timeline with gaps would therefore differ from the App preview's
   pure-black ground by up to (5, 8, 20)/255 in gap frames — outside
   the bound — if the theme is the builtin default. Untested by
   execution (item 2); flagged for the Lead as a possible separate
   card, not changed here (no product code).
6. Audio parity: fixture audio lanes are empty in both views; no
   audio claim made.

DONE (real Agent export keeps s05/s14 gaps black at authored positions: preview 1269 = projection-implied 1269 = real export 1269 at 24 fps, 1586 at the fixture's default 30 fps canvas; the 1095-frame gapless concat was the phase-1 harness's construction and is replaced in committed tests on both sides — Agent 21/21 pytest, App 11/11 + 36/36 vitest; full-index pixel proof recorded with bound exceptions named in §3/§6)
