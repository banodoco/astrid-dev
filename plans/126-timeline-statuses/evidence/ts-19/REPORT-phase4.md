# TS-19 phase 4 report: full-range bt709 placeholders adopted; dense preview/export parity re-proved

Agent worktree commit `405232c49` ("TS-19: encode the placeholders
full-range bt709 so preview and export decode alike", parent
`96f4edb64`) on `ts19-n1`. App worktree: no tracked change, no commit
(the phase-2 committed tests pass unchanged; see below). No product
code changed in either worktree; no push/post. Scratch artifacts under
`ts19-scratch/` are uncommitted, as in phases 2–3. CPU only.

## Verdict in one paragraph

The fixture-side fix isolated in phase 3 is adopted in the committed
builder: placeholders are now encoded/tagged bt709 full range (pc).
Against an ffmpeg decode of the regenerated export, the Remotion
preview meets the repo viewing-parity bound (≤0.1% pixels with channel
error >2/255) on **130/130 segment samples** — PSNR
45.99–68.34 dB, max channel error
2, 0 pixels >2/255 on every
sample — including **21/21 of the original phase-2/3 samples**. No
sample failed, so no failure case had to be reported and no re-shoot
was needed. The export's framemd5 still equals the segment-aligned
source placeholders frame for frame (1095/1095). Absolute-index
equality remains false by design: the preview keeps two black gaps of
174 frames the gapless export removes. The bound was not weakened and
no product code changed.

## (1) Agent builder change (commit 405232c49)

[build_fixture.py](/root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/build_fixture.py)
`make_placeholder` now states full range consistently in all three
places: `scale=in_color_matrix=bt709:in_range=pc:out_color_matrix=bt709:out_range=pc`,
`format=yuv420p`, `setparams=...:range=full`, and output tag
`-color_range pc`. Bitexact flags (`-fflags +bitexact -flags:v +bitexact
-map_metadata -1`) and the single-thread ultrafast encode are
unchanged; the export remains a `-c copy` concat. The colour-tag test
in [test_minkhole_structure_export.py](/root/r17w/work/ts19/tests/core/timeline/test_minkhole_structure_export.py)
now expects `color_range: pc` (matrix/primaries/transfer stay bt709).
The fixture [README.md](/root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/README.md)
gains a "Colour range (authored choice)" paragraph recording that the
range is the fixture author's choice (the card requires only
deterministic labelled placeholders of the same duration) and why:
phase-3 measured tv 6/21 within bound (PSNR 35.63–49.87 dB) vs pc
21/21 (PSNR 45.99–68.34 dB, max error ≤2, 0 pixels >2/255), because
Chrome/libyuv and ffmpeg/swscale expand limited-range YUV
differently.

Two facts established while adopting, stated plainly:

- Phase 3's report text described the pc probe as `out_range=pc`;
  its scratch full-fixture builder actually kept scale tv/tv and
  changed only `setparams` + tag. Probed this phase on the seg01
  placeholder, the matching-filters chain (in/out pc) and the
  label-only chain (in/out tv, full label) produce **byte-identical
  files** (seg01 placeholder sha256
  `cbd1f275344680a8377b74477cb1a1c75321d7b6dd0b6d10fc72c983a8d575ee`
  both ways), so the adopted builder reproduces phase 3's measured
  pc bytes exactly. A third chain (in tv, out pc) differs in bytes
  and also passed the frame-10 Chrome probe below; it was not adopted
  because it is not the chain phase 3 measured end-to-end.
- Decoded YUV values did not change: `export.framemd5.txt` sha256 is
  `7996cee3e86b0c5799dab3e2aa268c9a90ef51f28804bd675e63e8a857cac691`,
  identical to phases 1–3 (seg01 frame-10 framemd5
  `b1eba13da659a42c6ecd3cfeca490377` in both tv and pc encodes). The
  range change acts through the declared params/tags that decoders
  key their conversion on, which is the mechanism phase 3 isolated.
  The export container sha256 changed with the tags:
  `a861b88cdfd17ee6f99805d8b35bf1cb3aec3aa2de93bb6ba06d078eda283402`
  (tv was `0a05db90279fc25defde152f0fadaa2af1228d601743eb851d62951e27aa7539`).

Frame-10 Chrome `<video>` vs ffmpeg decode probe this phase (scratch,
isolates the two decoders without the preview): adopted pc chain
49.87 dB, max error 3, 28 pixels (0.012%) — within bound; tv control
37.12 dB, max error 8, 230269 pixels (99.943%) — reproduces phase 3's
isolation exactly. (The `<video>` probe path differs slightly from
the Remotion WebCodecs preview path, hence 28 pixels here vs 0 in the
preview table below; both are within bound.)

```
$ python3 tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out /tmp/ts19-p4-build1   (and again to /tmp/ts19-p4-build2)
placeholder files: 82   (both builds)
$ sha256 comparison build1 vs build2: all 82 media identical; export.mp4 a861b88c… equal; framemd5.txt 7996cee3… equal
$ ffprobe (placeholder and export): color_range=pc color_space=bt709 color_transfer=bt709 color_primaries=bt709

$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py   (from /root/r17w/work/ts19)
20 passed in 28.04s   (6 minkhole incl. updated colour-tag test + 14 source-role; TS19_EXPORT_FRAMES=1095, framemd5 sha 7996cee3…, export sha a861b88c…)
```

## (2) App regeneration and dense comparison

```
$ python3 /root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out /root/r17w/work/ts19-app/ts19-scratch/fixture-out
placeholder files: 82
$ sha256sum ts19-scratch/fixture-out/export.framemd5.txt ts19-scratch/fixture-out/export.mp4 ts19-scratch/fixture-out/timeline.json
7996cee3e86b0c5799dab3e2aa268c9a90ef51f28804bd675e63e8a857cac691  (unchanged from phases 1–3)
a861b88cdfd17ee6f99805d8b35bf1cb3aec3aa2de93bb6ba06d078eda283402  (matches Agent builds)
39c4ed7b3a65ab059a459d58e5f47db171ad3aba424dfb75d25042c71c31fbf3
```

Same harness as phases 2–3 (`harness-entry.tsx` Player +
`TimelineRenderer`, media server :8791, vite :5199, Chrome 158
screenshots at 640×360; scratch `shoot-p4.mjs`), same bound ported in
`compare-p4.py`. Sample design (`gen-p4.py` manifest): per segment,
evenly spaced frames including first and last (count ∝ duration, min
5), plus the middle frame, unioned with the 21 original phase-2/3
segment samples: **130 segment samples** over all 13 segments
(seg01 32, seg02 8, seg03 7, seg04 7, seg05 10 in phase-2 naming
cut-s06.take1, seg06 6, seg07 24, seg08 5, seg09 7, seg10 7, seg11 7,
seg12 5, seg13 5; first/middle/last of every segment asserted in the
manifest). Screenshots: `ts19-scratch/shots-p4/` (130 segment + 4 gap
+ 2 Everything). Results (`ts19-scratch/comparison-p4.json`):
**130/130 within bound**, PSNR 45.99–68.34 dB,
overall max channel error 2,
max pixels >2/255 = 0.
Originals subset: 21/21 within bound.

| Segment | Clip | Samples | Within bound | PSNR range (dB) | Max ch. err | Max pixels >2/255 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | cut-s01b.take1 | 32 | 32/32 | 49.88–49.88 | 2 | 0 |
| 2 | cut-s02.take0 | 8 | 8/8 | 45.99–46.00 | 2 | 0 |
| 3 | cut-s03.take0 | 7 | 7/7 | 49.88–49.88 | 2 | 0 |
| 4 | cut-s04.take0 | 7 | 7/7 | 52.75–52.75 | 2 | 0 |
| 5 | cut-s06.take1 | 10 | 10/10 | 52.77–52.78 | 2 | 0 |
| 6 | cut-s07.take2 | 6 | 6/6 | 52.68–52.74 | 2 | 0 |
| 7 | cut-s08.take3 | 24 | 24/24 | 48.16–48.16 | 2 | 0 |
| 8 | cut-s15.take0 | 5 | 5/5 | 49.88–49.90 | 2 | 0 |
| 9 | cut-s16.take0 | 7 | 7/7 | 67.07–68.34 | 1 | 0 |
| 10 | cut-s17.take0 | 7 | 7/7 | 67.07–68.34 | 1 | 0 |
| 11 | cut-s18.take0 | 7 | 7/7 | 67.07–68.34 | 1 | 0 |
| 12 | cut-s19.take0 | 5 | 5/5 | 67.07–68.34 | 1 | 0 |
| 13 | cut-s20.take0 | 5 | 5/5 | 67.07–68.34 | 1 | 0 |

Original 21 samples (subset of the 130; * marks them in the full
table below):

| Preview frame | Clip | Export frame | PSNR vs ffmpeg (dB) | Max ch. err | Pixels >2/255 | Within bound |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | cut-s01b.take1 | 0 | 49.88 | 2 | 0 (0.000%) | yes |
| 10 | cut-s01b.take1 | 10 | 49.88 | 2 | 0 (0.000%) | yes |
| 285 | cut-s01b.take1 | 285 | 49.88 | 2 | 0 (0.000%) | yes |
| 286 | cut-s02.take0 | 286 | 46.00 | 2 | 0 (0.000%) | yes |
| 347 | cut-s02.take0 | 347 | 45.99 | 2 | 0 (0.000%) | yes |
| 414 | cut-s03.take0 | 414 | 49.88 | 2 | 0 (0.000%) | yes |
| 415 | cut-s04.take0 | 415 | 52.75 | 2 | 0 (0.000%) | yes |
| 474 | cut-s04.take0 | 474 | 52.75 | 2 | 0 (0.000%) | yes |
| 571 | cut-s06.take1 | 475 | 52.77 | 2 | 0 (0.000%) | yes |
| 600 | cut-s06.take1 | 504 | 52.78 | 2 | 0 (0.000%) | yes |
| 647 | cut-s06.take1 | 551 | 52.78 | 2 | 0 (0.000%) | yes |
| 648 | cut-s07.take2 | 552 | 52.74 | 2 | 0 (0.000%) | yes |
| 693 | cut-s07.take2 | 597 | 52.68 | 2 | 0 (0.000%) | yes |
| 694 | cut-s08.take3 | 598 | 48.16 | 2 | 0 (0.000%) | yes |
| 790 | cut-s08.take3 | 694 | 48.16 | 2 | 0 (0.000%) | yes |
| 890 | cut-s08.take3 | 794 | 48.16 | 2 | 0 (0.000%) | yes |
| 969 | cut-s15.take0 | 795 | 49.88 | 2 | 0 (0.000%) | yes |
| 1016 | cut-s15.take0 | 842 | 49.90 | 2 | 0 (0.000%) | yes |
| 1136 | cut-s17.take0 | 962 | 68.34 | 1 | 0 (0.000%) | yes |
| 1245 | cut-s20.take0 | 1071 | 67.07 | 1 | 0 (0.000%) | yes |
| 1268 | cut-s20.take0 | 1094 | 68.34 | 1 | 0 (0.000%) | yes |

Gap and Everything extras (not counted in the 130):

| Preview frame | Case | Reference | PSNR (dB) | Max ch. err | Pixels >2/255 | Within bound |
| --- | --- | --- | --- | --- | --- | --- |
| 475 | gap vs same-index export (expected fail) | export-same-index | 4.56 | 255 | 230400 (100.000%) | no |
| 570 | gap vs same-index export (expected fail) | export-same-index | 8.59 | 240 | 230400 (100.000%) | no |
| 891 | gap vs same-index export (expected fail) | export-same-index | 4.02 | 245 | 230400 (100.000%) | no |
| 968 | gap vs same-index export (expected fail) | export-same-index | 4.02 | 245 | 230400 (100.000%) | no |
| 10 | Everything vs seg01 placeholder f10 | everything-vs-output-placeholder | 49.88 | 2 | 0 (0.000%) | yes |
| 500 | Everything gap vs s05 guide 25bfb3e3 f25 | everything-vs-s05-guide:25bfb3e3 | 52.72 | 2 | 0 (0.000%) | yes |

Gap frames are uniform black (1 distinct sampled value each), as in
phases 2–3; their same-index "failures" are the two removed gaps, by
design. Everything frame 500 shows s05 guide content where
Output-only is black, within bound against the best guide
(`25bfb3e3…`, frame 25) at 52.72 dB — identical to phase 3's pc run,
as are the per-segment PSNRs above, confirming the committed-builder
bytes equal phase 3's scratch pc bytes.

Full 130-sample table (* = original phase-2/3 sample):

| Preview frame | Clip | Export frame | PSNR vs ffmpeg (dB) | Max ch. err | Pixels >2/255 | Within bound |
| --- | --- | --- | --- | --- | --- | --- |
| 0 * | cut-s01b.take1 | 0 | 49.88 | 2 | 0 (0.000%) | yes |
| 10 * | cut-s01b.take1 | 10 | 49.88 | 2 | 0 (0.000%) | yes |
| 19 | cut-s01b.take1 | 19 | 49.88 | 2 | 0 (0.000%) | yes |
| 28 | cut-s01b.take1 | 28 | 49.88 | 2 | 0 (0.000%) | yes |
| 38 | cut-s01b.take1 | 38 | 49.88 | 2 | 0 (0.000%) | yes |
| 48 | cut-s01b.take1 | 48 | 49.88 | 2 | 0 (0.000%) | yes |
| 57 | cut-s01b.take1 | 57 | 49.88 | 2 | 0 (0.000%) | yes |
| 66 | cut-s01b.take1 | 66 | 49.88 | 2 | 0 (0.000%) | yes |
| 76 | cut-s01b.take1 | 76 | 49.88 | 2 | 0 (0.000%) | yes |
| 86 | cut-s01b.take1 | 86 | 49.88 | 2 | 0 (0.000%) | yes |
| 95 | cut-s01b.take1 | 95 | 49.88 | 2 | 0 (0.000%) | yes |
| 104 | cut-s01b.take1 | 104 | 49.88 | 2 | 0 (0.000%) | yes |
| 114 | cut-s01b.take1 | 114 | 49.88 | 2 | 0 (0.000%) | yes |
| 124 | cut-s01b.take1 | 124 | 49.88 | 2 | 0 (0.000%) | yes |
| 133 | cut-s01b.take1 | 133 | 49.88 | 2 | 0 (0.000%) | yes |
| 142 | cut-s01b.take1 | 142 | 49.88 | 2 | 0 (0.000%) | yes |
| 143 | cut-s01b.take1 | 143 | 49.88 | 2 | 0 (0.000%) | yes |
| 152 | cut-s01b.take1 | 152 | 49.88 | 2 | 0 (0.000%) | yes |
| 162 | cut-s01b.take1 | 162 | 49.88 | 2 | 0 (0.000%) | yes |
| 171 | cut-s01b.take1 | 171 | 49.88 | 2 | 0 (0.000%) | yes |
| 180 | cut-s01b.take1 | 180 | 49.88 | 2 | 0 (0.000%) | yes |
| 190 | cut-s01b.take1 | 190 | 49.88 | 2 | 0 (0.000%) | yes |
| 200 | cut-s01b.take1 | 200 | 49.88 | 2 | 0 (0.000%) | yes |
| 209 | cut-s01b.take1 | 209 | 49.88 | 2 | 0 (0.000%) | yes |
| 218 | cut-s01b.take1 | 218 | 49.88 | 2 | 0 (0.000%) | yes |
| 228 | cut-s01b.take1 | 228 | 49.88 | 2 | 0 (0.000%) | yes |
| 238 | cut-s01b.take1 | 238 | 49.88 | 2 | 0 (0.000%) | yes |
| 247 | cut-s01b.take1 | 247 | 49.88 | 2 | 0 (0.000%) | yes |
| 256 | cut-s01b.take1 | 256 | 49.88 | 2 | 0 (0.000%) | yes |
| 266 | cut-s01b.take1 | 266 | 49.88 | 2 | 0 (0.000%) | yes |
| 276 | cut-s01b.take1 | 276 | 49.88 | 2 | 0 (0.000%) | yes |
| 285 * | cut-s01b.take1 | 285 | 49.88 | 2 | 0 (0.000%) | yes |
| 286 * | cut-s02.take0 | 286 | 46.00 | 2 | 0 (0.000%) | yes |
| 296 | cut-s02.take0 | 296 | 45.99 | 2 | 0 (0.000%) | yes |
| 306 | cut-s02.take0 | 306 | 45.99 | 2 | 0 (0.000%) | yes |
| 316 | cut-s02.take0 | 316 | 45.99 | 2 | 0 (0.000%) | yes |
| 317 | cut-s02.take0 | 317 | 45.99 | 2 | 0 (0.000%) | yes |
| 327 | cut-s02.take0 | 327 | 45.99 | 2 | 0 (0.000%) | yes |
| 337 | cut-s02.take0 | 337 | 45.99 | 2 | 0 (0.000%) | yes |
| 347 * | cut-s02.take0 | 347 | 45.99 | 2 | 0 (0.000%) | yes |
| 348 | cut-s03.take0 | 348 | 49.88 | 2 | 0 (0.000%) | yes |
| 359 | cut-s03.take0 | 359 | 49.88 | 2 | 0 (0.000%) | yes |
| 370 | cut-s03.take0 | 370 | 49.88 | 2 | 0 (0.000%) | yes |
| 381 | cut-s03.take0 | 381 | 49.88 | 2 | 0 (0.000%) | yes |
| 392 | cut-s03.take0 | 392 | 49.88 | 2 | 0 (0.000%) | yes |
| 403 | cut-s03.take0 | 403 | 49.88 | 2 | 0 (0.000%) | yes |
| 414 * | cut-s03.take0 | 414 | 49.88 | 2 | 0 (0.000%) | yes |
| 415 * | cut-s04.take0 | 415 | 52.75 | 2 | 0 (0.000%) | yes |
| 425 | cut-s04.take0 | 425 | 52.75 | 2 | 0 (0.000%) | yes |
| 435 | cut-s04.take0 | 435 | 52.75 | 2 | 0 (0.000%) | yes |
| 445 | cut-s04.take0 | 445 | 52.75 | 2 | 0 (0.000%) | yes |
| 454 | cut-s04.take0 | 454 | 52.75 | 2 | 0 (0.000%) | yes |
| 464 | cut-s04.take0 | 464 | 52.75 | 2 | 0 (0.000%) | yes |
| 474 * | cut-s04.take0 | 474 | 52.75 | 2 | 0 (0.000%) | yes |
| 571 * | cut-s06.take1 | 475 | 52.77 | 2 | 0 (0.000%) | yes |
| 582 | cut-s06.take1 | 486 | 52.78 | 2 | 0 (0.000%) | yes |
| 593 | cut-s06.take1 | 497 | 52.78 | 2 | 0 (0.000%) | yes |
| 600 * | cut-s06.take1 | 504 | 52.78 | 2 | 0 (0.000%) | yes |
| 604 | cut-s06.take1 | 508 | 52.78 | 2 | 0 (0.000%) | yes |
| 609 | cut-s06.take1 | 513 | 52.78 | 2 | 0 (0.000%) | yes |
| 614 | cut-s06.take1 | 518 | 52.78 | 2 | 0 (0.000%) | yes |
| 625 | cut-s06.take1 | 529 | 52.78 | 2 | 0 (0.000%) | yes |
| 636 | cut-s06.take1 | 540 | 52.78 | 2 | 0 (0.000%) | yes |
| 647 * | cut-s06.take1 | 551 | 52.78 | 2 | 0 (0.000%) | yes |
| 648 * | cut-s07.take2 | 552 | 52.74 | 2 | 0 (0.000%) | yes |
| 659 | cut-s07.take2 | 563 | 52.68 | 2 | 0 (0.000%) | yes |
| 670 | cut-s07.take2 | 574 | 52.68 | 2 | 0 (0.000%) | yes |
| 671 | cut-s07.take2 | 575 | 52.68 | 2 | 0 (0.000%) | yes |
| 682 | cut-s07.take2 | 586 | 52.68 | 2 | 0 (0.000%) | yes |
| 693 * | cut-s07.take2 | 597 | 52.68 | 2 | 0 (0.000%) | yes |
| 694 * | cut-s08.take3 | 598 | 48.16 | 2 | 0 (0.000%) | yes |
| 703 | cut-s08.take3 | 607 | 48.16 | 2 | 0 (0.000%) | yes |
| 713 | cut-s08.take3 | 617 | 48.16 | 2 | 0 (0.000%) | yes |
| 722 | cut-s08.take3 | 626 | 48.16 | 2 | 0 (0.000%) | yes |
| 731 | cut-s08.take3 | 635 | 48.16 | 2 | 0 (0.000%) | yes |
| 741 | cut-s08.take3 | 645 | 48.16 | 2 | 0 (0.000%) | yes |
| 750 | cut-s08.take3 | 654 | 48.16 | 2 | 0 (0.000%) | yes |
| 759 | cut-s08.take3 | 663 | 48.16 | 2 | 0 (0.000%) | yes |
| 769 | cut-s08.take3 | 673 | 48.16 | 2 | 0 (0.000%) | yes |
| 778 | cut-s08.take3 | 682 | 48.16 | 2 | 0 (0.000%) | yes |
| 787 | cut-s08.take3 | 691 | 48.16 | 2 | 0 (0.000%) | yes |
| 790 * | cut-s08.take3 | 694 | 48.16 | 2 | 0 (0.000%) | yes |
| 792 | cut-s08.take3 | 696 | 48.16 | 2 | 0 (0.000%) | yes |
| 797 | cut-s08.take3 | 701 | 48.16 | 2 | 0 (0.000%) | yes |
| 806 | cut-s08.take3 | 710 | 48.16 | 2 | 0 (0.000%) | yes |
| 815 | cut-s08.take3 | 719 | 48.16 | 2 | 0 (0.000%) | yes |
| 825 | cut-s08.take3 | 729 | 48.16 | 2 | 0 (0.000%) | yes |
| 834 | cut-s08.take3 | 738 | 48.16 | 2 | 0 (0.000%) | yes |
| 843 | cut-s08.take3 | 747 | 48.16 | 2 | 0 (0.000%) | yes |
| 853 | cut-s08.take3 | 757 | 48.16 | 2 | 0 (0.000%) | yes |
| 862 | cut-s08.take3 | 766 | 48.16 | 2 | 0 (0.000%) | yes |
| 871 | cut-s08.take3 | 775 | 48.16 | 2 | 0 (0.000%) | yes |
| 881 | cut-s08.take3 | 785 | 48.16 | 2 | 0 (0.000%) | yes |
| 890 * | cut-s08.take3 | 794 | 48.16 | 2 | 0 (0.000%) | yes |
| 969 * | cut-s15.take0 | 795 | 49.88 | 2 | 0 (0.000%) | yes |
| 981 | cut-s15.take0 | 807 | 49.90 | 2 | 0 (0.000%) | yes |
| 993 | cut-s15.take0 | 819 | 49.90 | 2 | 0 (0.000%) | yes |
| 1004 | cut-s15.take0 | 830 | 49.90 | 2 | 0 (0.000%) | yes |
| 1016 * | cut-s15.take0 | 842 | 49.90 | 2 | 0 (0.000%) | yes |
| 1017 | cut-s16.take0 | 843 | 67.07 | 1 | 0 (0.000%) | yes |
| 1027 | cut-s16.take0 | 853 | 68.34 | 1 | 0 (0.000%) | yes |
| 1037 | cut-s16.take0 | 863 | 68.34 | 1 | 0 (0.000%) | yes |
| 1047 | cut-s16.take0 | 873 | 68.34 | 1 | 0 (0.000%) | yes |
| 1056 | cut-s16.take0 | 882 | 68.34 | 1 | 0 (0.000%) | yes |
| 1066 | cut-s16.take0 | 892 | 68.34 | 1 | 0 (0.000%) | yes |
| 1076 | cut-s16.take0 | 902 | 68.34 | 1 | 0 (0.000%) | yes |
| 1077 | cut-s17.take0 | 903 | 67.07 | 1 | 0 (0.000%) | yes |
| 1087 | cut-s17.take0 | 913 | 68.34 | 1 | 0 (0.000%) | yes |
| 1097 | cut-s17.take0 | 923 | 68.34 | 1 | 0 (0.000%) | yes |
| 1107 | cut-s17.take0 | 933 | 68.34 | 1 | 0 (0.000%) | yes |
| 1116 | cut-s17.take0 | 942 | 68.34 | 1 | 0 (0.000%) | yes |
| 1126 | cut-s17.take0 | 952 | 68.34 | 1 | 0 (0.000%) | yes |
| 1136 * | cut-s17.take0 | 962 | 68.34 | 1 | 0 (0.000%) | yes |
| 1137 | cut-s18.take0 | 963 | 67.07 | 1 | 0 (0.000%) | yes |
| 1147 | cut-s18.take0 | 973 | 68.34 | 1 | 0 (0.000%) | yes |
| 1157 | cut-s18.take0 | 983 | 68.34 | 1 | 0 (0.000%) | yes |
| 1167 | cut-s18.take0 | 993 | 68.34 | 1 | 0 (0.000%) | yes |
| 1176 | cut-s18.take0 | 1002 | 68.34 | 1 | 0 (0.000%) | yes |
| 1186 | cut-s18.take0 | 1012 | 68.34 | 1 | 0 (0.000%) | yes |
| 1196 | cut-s18.take0 | 1022 | 68.34 | 1 | 0 (0.000%) | yes |
| 1197 | cut-s19.take0 | 1023 | 67.07 | 1 | 0 (0.000%) | yes |
| 1209 | cut-s19.take0 | 1035 | 68.34 | 1 | 0 (0.000%) | yes |
| 1221 | cut-s19.take0 | 1047 | 68.34 | 1 | 0 (0.000%) | yes |
| 1232 | cut-s19.take0 | 1058 | 68.34 | 1 | 0 (0.000%) | yes |
| 1244 | cut-s19.take0 | 1070 | 68.34 | 1 | 0 (0.000%) | yes |
| 1245 * | cut-s20.take0 | 1071 | 67.07 | 1 | 0 (0.000%) | yes |
| 1251 | cut-s20.take0 | 1077 | 68.34 | 1 | 0 (0.000%) | yes |
| 1257 | cut-s20.take0 | 1083 | 68.34 | 1 | 0 (0.000%) | yes |
| 1262 | cut-s20.take0 | 1088 | 68.34 | 1 | 0 (0.000%) | yes |
| 1268 * | cut-s20.take0 | 1094 | 68.34 | 1 | 0 (0.000%) | yes |

Framemd5 segment check on the regenerated fixture (builder functions,
independent of the pytest build): export digests **equal** the
concatenation of the 13 output placeholders' digests in order —
1095/1095 frames (286+62+67+60+77+46+197+48+60+60+60+48+24). All
output placeholders and the export probe `{color_space: bt709,
color_primaries: bt709, color_transfer: bt709, color_range: pc}`.

## (3) Committed App tests

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx
Test Files  3 passed (3)   Tests  11 passed (11)
```

No App file changed and no App commit was made: the tests pin only
`structure.json` (sha256 `368404b9…71346`, byte-identical in both
repos, verified this phase), not placeholder bytes, so the pc
re-encode does not affect them.

## What is proven and what is not

Proven (each run above):

1. Everything view with chips: the phase-2 committed
   `MinkholeEverything`/`MinkholeStatusChips` tests pass unchanged
   (11/11 with the parity test) on this fixture structure.
2. Output-only preview lists exactly the 13 output clips (same
   committed parity test: 13 output ids, starts/durations/gaps as
   phase 2), and the Agent export report lists the same 13
   (`for_render()` test, 20 passed).
3. Segment-aligned frame parity within the viewing-parity bound over
   **130 samples**: 130/130 preview screenshots equal the
   segment-aligned ffmpeg-decoded export frames within bound
   (PSNR 45.99–68.34 dB, max error ≤2, 0 pixels
   >2/255 every sample), including 21/21 originals, first/middle/last
   of every segment.
4. Export framemd5 equals the segment-aligned source frames
   (1095/1095, App-side regeneration), placeholders+export carry
   explicit bt709 pc tags (82 files + export), deterministically
   (two full builds byte-identical).
5. Absolute-index equality is false by design because the preview
   keeps two black gaps of 174 frames (96 + 78; re-shot uniform black
   this phase) that the gapless export removes: 1269 preview frames
   vs 1095 export frames.

Not proven / not claimed:

1. **Any frame not sampled**: 965 of 1095 segment frames were not
   screenshotted. Placeholders are static labelled images, so all
   frames inside a segment share one image and each segment's PSNR
   is constant across its samples; unsampled frames rest on the
   framemd5 identity (all 1095) plus the committed timing/selection
   tests, not on individual screenshots. No motion or per-frame
   variation claim is made or possible on static placeholders.
2. Which decoder deviates from exact bt709 arithmetic on
   limited-range media (libyuv vs swscale) — unchanged from phase 3;
   no float-spec reference was run. Only the range isolation and the
   pc convergence above are claimed.
3. Harness fidelity beyond phases 2–3: browser shots mount
   `Player`+`TimelineRenderer` with a stub element host (fixture has
   no element clips), not the full `RemotionPreview` chrome; that
   surface is covered by the committed component tests.
4. Audio parity: fixture audio lanes are empty in both views; no
   audio claim made.

Failures this phase: none. No sample fell outside the bound; no
re-shoot was required. Scratch servers were stopped and the temporary
root `ts19-harness.html` was removed.

DONE (full-range bt709 adopted in Agent commit 405232c49 with determinism and 20/20 Agent tests; dense App re-proof 130/130 segment samples within the unchanged viewing-parity bound incl. 21/21 originals, framemd5 identity 1095/1095, App tests 11/11 unchanged with no App commit; absolute-index equality false by design over the 174-frame gaps, unsampled frames not claimed)
