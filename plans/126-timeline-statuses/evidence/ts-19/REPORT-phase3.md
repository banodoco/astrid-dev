# TS-19 phase 3 report: does colour-tagged media converge the preview/export pixel measurement?

Agent worktree commit `96f4edb64` ("TS-19: tag the placeholder media with
explicit colour metadata", parent `a2d475a78`) on `ts19-n1`. App worktree:
no tracked change, no commit (phase-2 tests pass unchanged; see below). No
product code changed in either worktree; no push/post. Scratch artifacts under
`ts19-scratch/` are uncommitted, as in phase 2.

## Verdict in one paragraph

Colour-tagging as specified (bt709 matrix/primaries/transfer, tv/limited
range) **closes most of the gap but does not meet the repo viewing-parity
bound** against an ffmpeg decode: 6/21 segment samples within bound (phase 2:
0/21), PSNR 35.63–49.87 dB (phase 2: 25.59–43.84 dB). Isolation on frame 10
shows the Remotion preview now **equals a Chrome `<video>` decode within the
bound** (75.78 dB, max error 2, 0 pixels >2/255), so the preview path is no
longer the divergent side; the whole remaining difference is Chrome/libyuv
vs ffmpeg/swscale conversion of bt709 **limited-range** YUV (uniform small
offsets, e.g. B +6 on frame 10). One fixture-side change removes it: the same
media encoded/tagged bt709 **full range (pc)** meets the bound on all 21
samples (45.99–68.34 dB, max error ≤2, 0 pixels >2). The committed builder
keeps the specified tv range; switching the fixture spec to pc is a Lead
decision, recorded here with exact numbers. The bound was not weakened.

## What changed in the builder (Agent commit 96f4edb64)

[build_fixture.py](/root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/build_fixture.py)
`make_placeholder` now appends, after drawtext,
`scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=limited`
and output tags `-colorspace bt709 -color_primaries bt709 -color_trc bt709
-color_range tv`. Bitexact flags (`-fflags +bitexact -flags:v +bitexact
-map_metadata -1`) and single-thread ultrafast encode are unchanged. The
export remains a `-c copy` concat, which preserves the stream tags.
`probe_video_color_tags()` (ffprobe) was added to the builder.

New test `test_placeholders_and_export_carry_bt709_color_tags` in
[test_minkhole_structure_export.py](/root/r17w/work/ts19/tests/core/timeline/test_minkhole_structure_export.py)
asserts all 82 placeholders and the export probe exactly
`{color_space: bt709, color_primaries: bt709, color_transfer: bt709,
color_range: tv}`.

## Commands and results (Agent side)

```
$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py   (from /root/r17w/work/ts19)
20 passed in 28.10s        (6 minkhole incl. the new colour-tag test + 14 source-role; framemd5/export checks passed)

$ python3 tests/fixtures/.../build_fixture.py --out /root/r17w/work/ts19-app/ts19-scratch/fixture-out
placeholder files: 82
$ sha256sum ts19-scratch/fixture-out/export.framemd5.txt ts19-scratch/fixture-out/export.mp4
7996cee3e86b0c5799dab3e2aa268c9a90ef51f28804bd675e63e8a857cac691   (unchanged from phases 1-2: YUV frame bytes identical, only tags added)
0a05db90279fc25defde152f0fadaa2af1228d601743eb851d62951e27aa7539   (was 24391ff8... untagged)
$ ffprobe ... (first placeholder and export.mp4)
color_range=tv  color_space=bt709  color_transfer=bt709  color_primaries=bt709   (both files)
```

Determinism across two full builds: all 82 placeholder sha256 values identical
between `ts19-scratch/fixture-out` and a second build to `/tmp/ts19-p3-fixture2`
(`ALL-MEDIA-IDENTICAL` diff), export sha256 equal (`0a05db90...` both).

## App measurement (same harness, same 21 samples, same bound)

Servers (`media-server.mjs` :8791, vite :5199) and Chrome shots were rerun
exactly as phase 2 (`shoot.mjs`, `shoot2.mjs`, `compare.py`; bound ≤0.1%
pixels with channel error >2/255). Phase-2 shots/comparison preserved as
`shots-p2/`, `comparison-p2.json`. New tv-tagged results
(`shots/`, `comparison.json` = `comparison-tv.json`):

| Preview frame | Clip | Export frame | PSNR vs ffmpeg | Max err | Pixels >2/255 | Within bound |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | cut-s01b.take1 | 0 | 37.12 dB | 8 | 230307 (99.960%) | no |
| 10 | cut-s01b.take1 | 10 | 37.12 dB | 7 | 230269 (99.943%) | no |
| 285 | cut-s01b.take1 | 285 | 37.13 dB | 7 | 230301 (99.957%) | no |
| 286 | cut-s02.take0 | 286 | 45.08 dB | 4 | 2445 (1.061%) | no |
| 347 | cut-s02.take0 | 347 | 45.10 dB | 4 | 1504 (0.653%) | no |
| 414 | cut-s03.take0 | 414 | 41.47 dB | 4 | 227089 (98.563%) | no |
| 415 | cut-s04.take0 | 415 | 41.46 dB | 4 | 228572 (99.207%) | no |
| 474 | cut-s04.take0 | 474 | 41.46 dB | 4 | 228478 (99.166%) | no |
| 571 | cut-s06.take1 | 475 | 37.13 dB | 8 | 228526 (99.187%) | no |
| 600 | cut-s06.take1 | 504 | 37.14 dB | 8 | 228466 (99.143%) | no |
| 647 | cut-s06.take1 | 551 | 37.14 dB | 8 | 228468 (99.144%) | no |
| 648 | cut-s07.take2 | 552 | 35.63 dB | 7 | 230250 (99.935%) | no |
| 693 | cut-s07.take2 | 597 | 35.63 dB | 7 | 230167 (99.899%) | no |
| 694 | cut-s08.take3 | 598 | 45.17 dB | 3 | 37 (0.016%) | **yes** |
| 790 | cut-s08.take3 | 694 | 45.18 dB | 3 | 13 (0.006%) | **yes** |
| 890 | cut-s08.take3 | 794 | 45.18 dB | 3 | 13 (0.006%) | **yes** |
| 969 | cut-s15.take0 | 795 | 42.43 dB | 7 | 226345 (98.240%) | no |
| 1016 | cut-s15.take0 | 842 | 42.45 dB | 7 | 226608 (98.354%) | no |
| 1136 | cut-s17.take0 | 962 | 49.87 dB | 2 | 0 (0.000%) | **yes** |
| 1245 | cut-s20.take0 | 1071 | 49.84 dB | 2 | 0 (0.000%) | **yes** |
| 1268 | cut-s20.take0 | 1094 | 49.87 dB | 2 | 0 (0.000%) | **yes** |

Bonus rows (tv): Everything frame 10 = seg01 numbers above (37.12 dB, no);
Everything frame 500 vs best s05 guide: 45.17 dB, max 3, 14 px (0.006%), yes.
Gap frames 475/570/891/968 are uniform black as in phase 2 (vs same-index
export 4.25 / 8.72 / 3.64 / 3.64 dB — the expected removed gaps).

## Isolation of the remaining tv gap (frame 10, same Chrome)

- Chrome `<video>` placeholder f10 vs Chrome `<video>` export f10:
  **0 differing pixels** (PSNR ∞). Same frame, through both files.
- Remotion preview f10 vs Chrome `<video>` export f10: **75.78 dB, max 2,
  0 pixels >2 — within bound.** (Phase 2: preview diverged from both.)
- Chrome `<video>` export f10 vs ffmpeg export f10: **37.12 dB, max 8,
  230269 px (99.943%)** — the entire remaining gap.
- Signed offsets preview − ffmpeg, frame 10: R mean +0.99 [0,+2],
  G +1.02 [0,+3], B +5.98 [+2,+7]; pixel 0 preview (107,166,46) vs ffmpeg
  (106,165,40). Small, near-uniform, colour-dependent — a conversion
  coefficient/expansion difference, not frame selection (phase-2 negative
  control and framemd5 identity stand; YUV bytes are unchanged, see hashes).

## Fixture-side variants tried (scratch only; committed builder untouched)

Single-placeholder swap probes at seg01 frame 10 (preview vs ffmpeg decode
of the variant file), then a full-fixture run for the converging variant:

- **Full range (pc), proper encode** (`out_range=pc`, `range=full`,
  `-color_range pc`, bt709 otherwise): frame 10 → **49.88 dB, max 2, 0 px,
  within bound**. Full fixture run (scratch builder copy
  `ts19-scratch/build_fixture_pc.py`, `shots-pc/`, `comparison-pc.json`):
  **21/21 segment samples within bound**, PSNR 45.99–68.34 dB, max error ≤2,
  0 pixels >2/255 on every sample. Segment PSNRs: 49.88 (s01b ×3), 46.00/45.99
  (s02), 49.88 (s03), 52.75 (s04 ×2), 52.77/52.78/52.78 (s06), 52.74/52.68
  (s07), 48.16 (s08 ×3), 49.88/49.90 (s15), 68.34 (s17), 67.07/68.34 (s20).
  Everything frame 500 also within bound (52.72 dB, 0 px).
- **Matrix only** (bt709 matrix + tv range, primaries/transfer unspecified):
  37.12 dB, max 7, 230269 px — identical failure. Primaries/transfer tagging
  is not the lever.
- **sRGB transfer variant**: did not encode — ffmpeg 6.1 `setparams` rejects
  the name (`Unable to parse option value "iec61966_2_1"`, exit 234). Not
  pursued; the pc result already isolates range.

After the pc run the canonical tv fixture was regenerated into
`ts19-scratch/fixture-out` and verified byte-identical to the first tv build
(all-media hash diff clean; export `0a05db90...`).

## App committed tests

Phase-2 tests pin only `structure.json` (sha256 `368404b9...71346`, unchanged
by the builder change — verified in both repos), not placeholder bytes. No
App file changed; rerun with the repo command:

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx
Test Files  3 passed (3)   Tests  11 passed (11)
```

No App commit. Scratch servers were stopped; the temporary root
`ts19-harness.html` used for shooting was removed.

## What is proven and what is not

Proven (each run above):

1. Every placeholder and the stream-copied export carry explicit bt709
   matrix/primaries/transfer + tv range (ffprobe + committed test over all
   82 files), deterministically (two full builds byte-identical), with the
   Agent suites green (20 passed).
2. On tv-tagged media the Remotion preview equals a Chrome `<video>` decode
   within the viewing-parity bound (frame 10: 75.78 dB, max 2, 0 px >2), and
   placeholder/export YUV frames are the same frame (0 differing pixels).
3. On tv-tagged media, preview vs ffmpeg decode meets the bound on 6/21
   samples only (table above) — better than untagged 0/21, still not met.
4. The same media tagged/encoded bt709 full-range meets the bound 21/21
   against ffmpeg (scratch run, numbers above). Range — not matrix,
   primaries, or transfer — is the isolated fixture-side cause.

Not proven / not claimed:

1. **RGB pixel identity at the viewing-parity bound between the preview and
   an ffmpeg decode of the committed (tv-tagged) export: not met (6/21).**
   The card claim remains open for tv-tagged media; it closes in scratch
   only under pc tagging, which contradicts the tv spec given for this phase
   and was therefore not committed. Lead decision needed: change the fixture
   range spec to pc, or accept 6/21 with the decode-path cause named.
2. Which decoder's limited-range expansion deviates from exact bt709
   arithmetic (libyuv vs swscale fixed-point details) — not identified; no
   float-spec reference was run. Only the range isolation above is claimed.
3. Absolute-index equality — unchanged from phase 2: false by design (gaps).
4. The other 1074 segment frames were not screenshotted (same 21-sample
   coverage as phase 2); the pc 21/21 result is likewise sampled, not
   exhaustive.

DONE (colour-tagged tv media measured: 6/21 within bound vs ffmpeg, preview == Chrome <video> within bound; full-range bt709 variant proven 21/21 in scratch — range isolated as the remaining fixture-side cause, adoption is a Lead spec decision)
