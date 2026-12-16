# TS-19b report: keep opaque clips and the black base in YUV through the FFmpeg overlay

Worktree `/root/r17w/work/ts19b`, branch `ts19b-x1`, base `release/17/plan-126` 7170207b. CPU only, ffmpeg 6.1.1. No push, no post. The first unit's (x1) uncommitted draft was read as untrusted: its fixture copy is byte-identical to `ts19` 51eb3ac4b (`cmp` on `build_fixture.py`, `structure.json`, `README.md`); its product change was re-run and re-measured here, its gate was narrowed (see 1), its bound test was re-designed (see 3), and one bug of its own (a test importing the package-level `support` function instead of the module) was fixed.

## Verdict

- The colour path is fixed: with tv BT.709 placeholders the real renderer's own filter graph now hands the encoder the source frames unchanged, 1269 of 1269 (frame md5 of the encoder input equals the builder's stream-copy export of the projection, sha256 `8edde48c4fe4dbf21eb1fb8b739c21358690757c9d25db748bdab823c7dc6017`, the same digest as TS-19 phase 6). On base 1095 of 1095 segment frames differ.
- **The card's acceptance as worded is not met and cannot be met by the colour path**: the real export (`libx264 -preset veryfast -crf 20`) is still outside the viewing-parity bound on every segment frame (1095/1095), because the encode alone is outside it. With the same graph encoded losslessly (crf 0) every export index 0-1268 is exactly its source frame on head, and 1085 of 1095 segment frames are outside the bound on base. A ruling is needed on the bound or the encode.

## 1. What changed (`renderers/ffmpeg/command.py`, `support.py`, `run.py`)

- `support.py`: new feature `yuv_spine`. It is true when every visual media clip's probe says `yuv420p`, `color_space=bt709`, and `color_range` is `tv` or undeclared (FFmpeg reads an undeclared YUV range as limited; verified below). One clip without that evidence makes it false for the whole spine.
- `command.py`: with `yuv_spine` the layered spine's black base is `color=c=black:s=..:r=..:d=..,format=yuva420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[layer0]` and each clip is `...,format=yuva420p,scale=...` instead of `format=rgba`. The `setparams` on the base is needed because overlay hands the main input's colour properties to its output, and the final `scale=out_color_matrix=bt709:out_range=tv` passes the spine through only when it reads as BT.709 limited. The tv conversion at the end of the graph is byte-for-byte the same string as before.
- `run.py`: the load-failure report carries `"yuv_spine": False`.

Cases that keep the RGBA spine, and why (the RGBA path does more than re-quantise them):

| Case | Why it keeps RGB |
| --- | --- |
| any text overlay | the overlays are RGBA with a fade alpha and blend in RGB |
| a source with an alpha plane, RGB (PNG), 10-bit or 4:2:2/4:4:4 | needs a real conversion to 8-bit 4:2:0 |
| full range (`pc`) | needs the range expanded to limited |
| a matrix other than BT.709 | needs a matrix conversion |
| **undeclared matrix** | FFmpeg reads it as BT.601, so the RGBA path converts it to BT.709. Keeping it in YUV would re-interpret its colour, not just remove a round trip: measured with a wider draft gate, the output of an undeclared `testsrc2` source then equals its BT.709 decode and differs from its FFmpeg-default decode by mean 8.7 and up to 41/255 at 640x360 and 1280x720. That is a colour decision for another card, so undeclared-matrix sources are left exactly as on base. |
| nv12 / nv21 | a plane copy was not verified (libx264 cannot write nv12 into mp4), so they keep the RGBA path |

The single-spine path (one contiguous track) never used the RGBA spine and is unchanged.

## 2. Commands

```
bash /home/user/astrid-dev/env/agent-pytest.sh -rA -s tests/packs/rendering/test_ffmpeg_colour_path.py
# 16 passed, 1 xfailed in 75.29s
```

Measurements were run with the same wiped environment as `agent-pytest.sh` (`/tmp/ts19b/py.sh`, a copy of its `env -i` line around `python <script>`), from the worktree root: `measure.py <label> <out>` (fixture, real `render` verb, comparisons), `untagged.py`, `edges.py`, `byte.py`. The base numbers come from the same scripts with the three product files checked out at 7170207b.

Entry point used: `renderers/ffmpeg/run.py`'s `main`, verbs `support` then `render`, on the fixture's Output-only projection (`Timeline.load(...).for_render().to_json_data()`, canvas 640x360@24, 1269 frames), as TS19-PHASE5-REPORT.md section 1/3 did. Both sides: `concat_copy: False`, `stream_copy: False`, `render_path: filter_graph`.

Filter graph, base: `color=c=black:s=640x360:r=24:d=52.875000,format=rgba[layer0]` and per clip `...,setpts=PTS-STARTPTS,format=rgba,scale=640:360:...`. Head: `...,format=yuva420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[layer0]` and per clip `...,format=yuva420p,scale=640:360:...`. Encoder and tags are the same on both sides: `-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`. Export sha256: base `0459498331bbac8215447d547afc052cf7588d1701aba4816373dc8f410597d4`, head `84a6e88796eea623904aadbb9e23feeeaa3baabc79805af37b0b8b361da1876a`.

## 3. Numbers: real export against its source frames, every index 0-1268

Source frame at an index = the builder's stream-copy export of the projection (placeholder frame at its authored index; black in the gaps [475, 571) and [891, 969)). Both sides decoded by the same ffmpeg to rgb24. Bound: at most 0.1% of a 640x360 frame (230 pixels) with a channel error above 2/255.

| Render | Segment frames within bound | Pixels over 2/255 per segment frame | Max channel error | Segment PSNR | Gap frames within bound |
| --- | --- | --- | --- | --- | --- |
| base, real export (crf 20) | 0 / 1095 | 3069-7724 | 51 | 43.84-47.57 dB | 174 / 174 (max error 1) |
| **head, real export (crf 20)** | **0 / 1095** | 2123-7208 | 39 | 46.95-58.51 dB | 174 / 174 (max error 1) |
| base, same graph, crf 0 | 10 / 1095 | 228-4934 | 42 | 44.89-48.06 dB | 174 / 174 (exact) |
| **head, same graph, crf 0** | **1095 / 1095 (exact)** | 0 | 0 | infinite | 174 / 174 (exact) |
| encoder input (frame md5 of the renderer's graph) | base: 1095 of 1095 segment frames differ; head: 0 of 1269 differ | | | | |

Where the remaining error on head comes from: encoding each output placeholder with the renderer's encoder settings and nothing else (`ffmpeg -i <placeholder> -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p`) puts 1971-7170 pixels of a frame above 2/255 (PSNR 47.74-57.36 dB); 0 of 13 placeholders have a frame within the bound. The export differs from those single-clip encodes only because its segments do not each start on a keyframe (export 2123-7208 pixels over). So after this card the export's difference from its sources is the encode, and the encode alone is 9-31 times the bound.

## 4. The test (`tests/packs/rendering/test_ffmpeg_colour_path.py`, new; fixture copied to `tests/fixtures/timeline-status/minkhole_structure/`)

- `test_real_export_graph_reproduces_every_source_frame_before_the_encode`: fails on base (1095 differing), passes on head (0).
- `test_lossless_export_of_the_real_graph_matches_every_source_frame_within_the_viewing_parity_bound`: the card's bound on every export index with the crf changed from 20 to 0 and nothing else; fails on base (1085 segment frames over), passes on head (1269 exact).
- `test_real_export_matches_every_source_frame_within_the_viewing_parity_bound`: the card's acceptance on the real crf 20 export. It fails on base and on head, so it is committed as `xfail(strict=True)` with the reason; it prints the head numbers above and turns into a failure the day the export meets the bound.
- `test_the_crf20_reencode_alone_also_exceeds_the_bound`: passes on base and head; records that the encoder alone is over the bound.
- The evidence and graph-shape tests (which sources give the evidence, undeclared range, every clip needed, graph with and without the evidence, text overlays keep RGBA) pass on head only where they name `yuv_spine`; the RGBA-spine assertions pass on base too.

## 5. Byte comparison: films with no limited-range BT.709 input are unchanged

Real `render` verb on base and on head; the filter graph string, the frame md5 of the export and the export file are compared.

| Film | Sources (ffprobe) | Spine on base / head | Filter graph sha256 | Export frame md5 sha256 | Export sha256 |
| --- | --- | --- | --- | --- | --- |
| Minkhole projection, `--range pc` placeholders | `yuvj420p, pc, bt709` | rgba / rgba | `11ff436e…` same | `256451df…` same | `9c434ceb…` same |
| two PNG stills | `rgb24, pc, gbr` | rgba / rgba | `9fb9e284…` same | `9a3e2d54…` same | `886e8ab5…` same |
| ProRes 4444 with alpha beside a tv BT.709 clip | `yuva444p12le, unknown, unknown` | rgba / rgba | `9fb9e284…` same | `52deecdf…` same | `0258fbf9…` same |
| tv BT.709 clip beside an undeclared-matrix clip | `yuv420p, unknown, unknown` | rgba / rgba | `9fb9e284…` same | `d354db84…` same | `d410291e…` same |

Full digests are in `/tmp/ts19b/byte/{base,head}/byte.json` (not committed). No difference in any of the four.

Films that do change, exactly: every film whose picture sources all declare BT.709 (tv or undeclared range) in `yuv420p` and that has no text overlay. For those the changes are (a) no RGB round trip: every frame handed to the encoder is the source frame, where base lost chroma detail at every edge (on a crf 8 `testsrc2` source at 640x360 the base output was 21% of pixels off by more than 2/255, up to 44); (b) a clip that is not at the canvas size is resampled in YUV 4:2:0 instead of RGB, so its chroma is resampled at half resolution. Letterbox bars stay exactly black (decoded RGB 0,0,0).

Other checks: a `yuv420p` source at the canvas size comes through the head graph with frame md5 equal to the source's (`781b6411c43e45eb…`, both for `range=tv` and `range=unspecified`, and the same two ranges give identical frames on the RGBA path); letterbox bars: 0 non-black bar pixels.

## 6. By-ID comparison

See `TS19B-COMPARE.md`: 1570 ids pass on both sides, 29 fail on both sides (none in the FFmpeg renderer), 0 new failures, 0 newly passing, 0 missing.

## 7. Not claimed

- That the real crf 20 export meets the bound against its sources: it does not (section 3).
- Anything about the App preview (TS-19a's side).
- nv12/nv21 plane copies, and a source file with BT.709 matrix and undeclared range (FFmpeg's encoders write `tv`; the undeclared-range case is verified with `setparams=range=unspecified` on a real file, not with such a file).
