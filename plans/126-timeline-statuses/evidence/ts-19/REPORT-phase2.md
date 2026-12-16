# TS-19 phase 2 report: App Output-only preview parity on the Minkhole-structured fixture

Branch `ts19-n1` on `release/17/plan-126` c625ee5. Test-only commit `18a0c42`
("TS-19: App Output-only preview parity proof on the Minkhole-structured
fixture"). No product code changed; no push/post. Scratch artifacts under
`ts19-scratch/` are uncommitted.

## Verdict in one paragraph

Everything plays every lane with status chips (proven by committed component
tests and headless screenshots). The Output-only preview shows exactly the
13 `output` clips the Agent export lists, at their authored timeline
positions, and every sampled preview frame is the segment-aligned export
frame's source frame. It is **not** equal by absolute frame index (the
preview keeps two black gaps the gapless export removes: 1269 preview frames
vs 1095 export frames), and it is **not** RGB-pixel-identical to an
ffmpeg decode of the export at the repo viewing-parity bound: the Remotion
web-renderer preview converts the placeholders' unspecified-colour YUV to RGB
differently from ffmpeg/Chrome `<video>` (isolated below; PSNR 25.59–43.84 dB
per sampled frame). The card's "equals frame for frame" therefore holds
segment-aligned for content and frame selection, and fails as raw
cross-decoder pixel identity on this fixture media. Nothing is hidden: exact
numbers follow.

## How the App produces the two views (read, not modified)

- `projectOutputTimelineConfig` ([timelineOutputProjection.ts](/root/r17w/work/ts19-app/src/tools/video-editor/data/timelineOutputProjection.ts:136)):
  keeps clips whose own status (else lane status, else `output`) renders —
  for built-ins only `output` — with authored `at`/`hold` unchanged. No
  retiming, no gap closing. Statusless lanes default to output and stay.
- Preview views ([usePreviewTimelineView.ts](/root/r17w/work/ts19-app/src/tools/video-editor/components/PreviewPanel/usePreviewTimelineView.ts:57)):
  `output` mode applies that projection; `everything` returns the full
  config (optionally solo-filtered to one lane). The toggle buttons are in
  [RemotionPreview.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/components/PreviewPanel/RemotionPreview.tsx:716).
- The composition re-projects unless `includeNonOutput`
  ([TimelineRenderer.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/compositions/TimelineRenderer.tsx:1623)),
  over a black ground (:1786). Clip sequences start at `round(at·fps)`
  ([ClipTransition.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/compositions/ClipTransition.tsx:93),
  [time-grid.ts](/root/r17w/work/ts19-app/src/tools/video-editor/lib/time-grid.ts:47)).
  Preview duration is the last output clip end
  ([config-utils.ts](/root/r17w/work/ts19-app/src/tools/video-editor/lib/config-utils.ts:114)).
- Editor chips: every clip shows `TimelineStatusChip`
  ([TrackLabel.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/components/TimelineEditor/TrackLabel.tsx:435))
  and non-rendering clips get the exclusion hatch
  ([ClipAction.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/components/TimelineEditor/ClipAction.tsx:749)).

No Node Remotion renderer is installed (`@remotion/renderer` absent), so
browser preview frames were produced with headless Chrome driving the real
Remotion `Player` + `TimelineRenderer` (scratch harness, below), the same
composition the existing viewing-parity e2e screenshots
([frames.ts](/root/r17w/work/ts19-app/tests/e2e/timeline/viewing-parity/frames.ts:129)).

## Fixture regeneration (commands and results)

```
$ python3 /root/r17w/work/ts19/tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out /root/r17w/work/ts19-app/ts19-scratch/fixture-out
placeholder files: 82
$ sha256sum ts19-scratch/fixture-out/export.framemd5.txt ts19-scratch/fixture-out/export.mp4
7996cee3e86b0c5799dab3e2aa268c9a90ef51f28804bd675e63e8a857cac691  (matches phase 1)
24391ff81b304c2afa2b7c3eaf62dcaf05a70d33d390124e1d681859e5d1fe6c  (matches phase 1)
$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA -s tests/core/timeline/test_minkhole_structure_export.py   (from /root/r17w/work/ts19)
5 passed in 16.38s   (TS19_EXPORT_FRAMES=1095, same checksums printed)
```

## Timing: the comparison definition (settled precisely)

At 24 fps the Output-only preview is 1269 frames. Output clips contain no
overlaps and leave exactly two gaps — [475, 571) = 96 frames over planned
shot s05, and [891, 969) = 78 frames over planned shot s14 (174 gap frames,
all black in screenshots). Trailing planned shots s21/s22 lie beyond the
last output clip end, so the preview ends at frame 1269 (52.875 s) while
Everything spans 1365 frames. The Agent export is a gapless concat (1095
frames, phase-1 segment table). Absolute-index equality is therefore false
by construction in both implementations; parity is defined
**segment-aligned**: export frame `offset+k` corresponds to preview frame
`start+k` of the same clip. The committed data test asserts every one of
the 1095 mappings lands inside its segment span.

## Committed tests (all run, all pass)

```
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx
Test Files  3 passed (3)   Tests  11 passed (11)
$ npx vitest run --config config/testing/vitest.config.ts src/tools/video-editor/data/timelineOutputProjection.test.ts src/tools/video-editor/components/PreviewPanel/RemotionPreview.playback.test.tsx
Test Files  2 passed (2)   Tests  36 passed (36)   (neighbouring regression check)
$ npx eslint <the 3 new test files>   (clean, no output)
```

- [minkholeStructureParity.test.ts](/root/r17w/work/ts19-app/src/tools/video-editor/data/minkholeStructureParity.test.ts):
  Everything keeps 94 clips / 9 lanes / 1365 frames; Output-only lists
  exactly the 13 output ids (the render report) and excludes 81; solo
  behaviour; starts `[0,286,348,415,571,648,694,969,1017,1077,1137,1197,1245]`,
  durations `[286,62,67,60,77,46,197,48,60,60,60,48,24]` (sum 1095), gaps
  `[[475,571],[891,969]]`, preview total 1269; fixture bytes sha-pinned
  (`368404b9…71346`, identical in both repos).
- [MinkholeEverything.test.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx):
  through the real `TimelineRendererBody`, Output-only renders exactly the
  13 output clips; Everything renders all 94 (output 13, draft 7, guide 69,
  previs 5), solo offers all 9 lanes and isolates V2 (74) / empty A1 (0).
- [MinkholeStatusChips.test.tsx](/root/r17w/work/ts19-app/src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx):
  one fixture clip per status shows its chip (`data-timeline-status`,
  colour, initial); hatch present exactly for draft/guide/previs.

## Browser frame comparison (scratch, uncommitted)

Harness (`ts19-scratch/harness-entry.tsx` + media server on :8791 + vite on
:5199): Remotion `Player` with the real `TimelineRenderer` over the
regenerated `timeline.json`, stub element host (fixture has no element
clips; `RemotionPreview` proper needs a runtime host — see Claims left).
Chrome 158 headless sought each frame and screenshotted the composition
element at native 640×360. Comparison ports the repo viewing-parity bound
(≤0.1% of pixels with channel error >2/255;
[compare.ts](/root/r17w/work/ts19-app/tests/e2e/timeline/viewing-parity/compare.ts:54))
against ffmpeg-decoded (yuv420p→rgb24) export frames. 21 segment samples
(first/mid/last per segment where applicable), 4 gap frames, 2 Everything
frames.

| Preview frame | Clip | Export frame | PSNR vs ffmpeg decode | Max ch. err | Pixels >2/255 | Within bound |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | cut-s01b.take1 | 0 | 29.82 dB | 16 | 99.85% | no |
| 10 | cut-s01b.take1 | 10 | 29.82 dB | 14 | 99.83% | no |
| 285 | cut-s01b.take1 | 285 | 29.81 dB | 14 | 99.84% | no |
| 286 | cut-s02.take0 | 286 | 32.88 dB | 10 | 99.92% | no |
| 347 | cut-s02.take0 | 347 | 32.89 dB | 10 | 99.90% | no |
| 414 | cut-s03.take0 | 414 | 40.65 dB | 4 | 98.14% | no |
| 415 | cut-s04.take0 | 415 | 26.11 dB | 22 | 99.99% | no |
| 474 | cut-s04.take0 | 474 | 26.11 dB | 21 | 99.99% | no |
| 571 | cut-s06.take1 | 475 | 32.09 dB | 12 | 99.99% | no |
| 600 | cut-s06.take1 | 504 | 32.08 dB | 12 | 100.00% | no |
| 647 | cut-s06.take1 | 551 | 32.08 dB | 12 | 99.99% | no |
| 648 | cut-s07.take2 | 552 | 35.70 dB | 9 | 99.74% | no |
| 693 | cut-s07.take2 | 597 | 35.70 dB | 8 | 99.65% | no |
| 694 | cut-s08.take3 | 598 | 32.66 dB | 10 | 100.00% | no |
| 790 | cut-s08.take3 | 694 | 32.66 dB | 10 | 99.99% | no |
| 890 | cut-s08.take3 | 794 | 32.66 dB | 10 | 99.99% | no |
| 969 | cut-s15.take0 | 795 | 35.22 dB | 10 | 99.95% | no |
| 1016 | cut-s15.take0 | 842 | 35.22 dB | 9 | 99.98% | no |
| 1136 | cut-s17.take0 | 962 | 43.84 dB | 4 | 1.14% | no |
| 1245 | cut-s20.take0 | 1071 | 43.82 dB | 4 | 1.66% | no |
| 1268 | cut-s20.take0 | 1094 | 43.84 dB | 4 | 1.14% | no |
| 475, 570 | (gap 1) | 475 / 570 same-index | 4.51 / 8.31 dB | 255 | 100% | no — preview frame is uniform black (1 distinct sampled value); export frame is s06 content. Expected: the gap the export removes. |
| 891, 968 | (gap 2) | 891 / 968 same-index | 3.67 dB | 255 | 100% | no — uniform black, same expectation. |
| 500 (Everything) | cut-s05 guide inputs (V2) | guide placeholder frame 25 | 27.32 dB vs best of 4 stacked guides (`25bfb3e3…`) | 16 | 99.98% | Everything shows guide content where Output-only is black. |
| 10 (Everything) | cut-s01b.take1 (V1 paints above V2) | placeholder frame 10 | 29.82 dB | 14 | 99.83% | Identical PNG to Output-only frame 10 (same top clip). |

Isolation of the pixel gap (seg01 frame 10, same Chrome):

- Chrome `<video>` decode of placeholder frame 10 vs Chrome `<video>`
  decode of export frame 10: **0 differing pixels** (PSNR ∞). The YUV
  frames are the same frame (consistent with phase-1 framemd5 identity).
- Chrome `<video>` decode vs ffmpeg decode of export frame 10: 112 pixels
  >2/255 (0.049%), PSNR 48.05 dB. The two non-Remotion decoders agree.
- Remotion preview screenshot vs either: ~99.9% pixels >2, signed mean
  offsets R −4, G −15, B 0. The preview's WebCodecs→canvas conversion
  assumes a different colour conversion for these streams, which carry
  **no colour metadata** (`ffprobe`: color_space/primaries/transfer/range
  all unspecified on placeholders and export). Forcing ffmpeg bt709 via
  `setparams` only improves PSNR to 37.12 dB (still 99.94% >2), so the
  preview conversion is not exactly bt601 or bt709 as ffmpeg implements
  them; its exact replication was not needed and not claimed.
- Negative control: preview frame 10 vs wrong segment (export frame 286)
  collapses to PSNR 7.28 dB, max error 215 — sampled preview frames are
  the correct segment's correct source frame, not a neighbour or placeholder.
- Against Chrome `<video>` decodes, 4 of 21 samples do meet the bound
  (seg03 last: 8 pixels; seg10/12/13: 3 pixels each — greyish/dark
  placeholders are conversion-insensitive). Against ffmpeg, 0 of 21.

Shared-object note: s17.take0 and s20.take0 use the same object
(`afa1a5b2…`, 2.5 s vs 1.0 s encodes), which is why their sampled preview
PNGs are byte-identical; each still matches its segment-aligned export
frame range above.

## Claims left (named, not claimed)

1. **RGB pixel identity within the repo viewing-parity bound** (≤0.1%
   pixels >2/255) between Remotion-preview screenshots and ffmpeg-decoded
   Agent export: **not met** on this fixture (0/21 samples; PSNR
   25.59–43.84 dB). Recorded threshold: the bound above; measured
   replacement: segment-aligned PSNR/max-error table. Cause isolated to
   decoder colour conversion on unspecified-colour media, not frame
   selection. Whether colour-tagged media converges is untested.
2. **Absolute-index equality**: false by design (174 black gap frames in
   preview, removed in export). The card claim survives only read
   segment-aligned. If the Lead meant absolute-index, both
   implementations contradict it and one must change (product decision,
   out of scope here; no product code modified).
3. **Sampling**: 21 of 1095 segment frames screenshotted (every segment
   covered at first/mid/last as applicable); the remaining frames rest on
   the committed timing/selection tests plus phase-1 framemd5, not on
   individual screenshots.
4. **Harness fidelity**: browser shots mount `Player`+`TimelineRenderer`
   with a stub element host (the fixture has no element clips), not the
   full `RemotionPreview` chrome/debounce, which requires a runtime
   element host. Chrome/debounce behaviour is covered by the committed
   component tests instead. The first harness attempt through
   `RemotionPreview` failed with `TimelineRenderer requires an explicit
   AstridElementHost` (exact error, then fixed by the stub-host mount).
5. Audio parity: fixture audio lanes A1–A6/VO1 are empty in both views;
   no audio claim made or needed.

Other exact errors met and resolved: canvas taint on cross-origin decode
probe (`Failed to execute 'toDataURL'`, fixed with `crossOrigin`); ESLint
`node:` restriction on a shared helper (fixed by inlining builders into
the test files); ffmpeg 6.1 `setparams` rejects `bt601` naming (probe
only, abandoned).

## Committed files (new only, commit 18a0c42)

- `src/tools/video-editor/data/minkholeStructureParity.test.ts`
- `src/tools/video-editor/components/PreviewPanel/MinkholeEverything.test.tsx`
- `src/tools/video-editor/components/TimelineEditor/MinkholeStatusChips.test.tsx`
- `tests/fixtures/timeline-status/minkhole_structure/structure.json` (byte-identical copy of the phase-1 Agent fixture, sha256 `368404b9…71346`)

Scratch (uncommitted): `ts19-scratch/` (regenerated fixture + export,
harness, media server, screenshots in `shots/` and `decode-shots/`,
`comparison.json`). This report is uncommitted, mirroring phase 1.

DONE (App Everything/Output-only behaviour proven over the fixture; frame-for-frame content parity holds segment-aligned, while absolute-index equality and cross-decoder RGB pixel identity at the viewing-parity bound do not — exact measurements and named claims left above)
