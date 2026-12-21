# TS-19 phase 7 finish report (unit ts19-n9): every-index re-check on the integrated heads, one scaled clip, forced Remotion gaps

Agent worktree `/root/r17w/work/ts19-int` branch `ts19-int` at `fc84bd1a0` (unchanged, no tracked change in this unit). App worktree `/root/r17w/work/ts19-app-int` branch `ts19-int` at `bc6cce1` plus this unit's commits `d2fdb6a` and `6b1943e` (scripts and tests only; no product code changed in either worktree; no push, no post; CPU only). This report file itself is gitignored in the App worktree (`.gitignore:49: *.md`) and remains as a file at the required path, uncommitted. Lead ruling #3162 `7667745540`: run the TS-19 pixel re-check with one scaled clip; close TS-19 on its result.

"Source" is the builder's stream-copy export (ffmpeg rgb24 decode of `export.mp4`). "Preview" is the App's Output-only `TimelineRenderer` through the phase-2 Player harness. Bound: at most 0.1% of pixels with any channel error > 2/255 per frame (230.4 pixels at 640x360). Every number below was produced by a command run in this unit.

## Verdict: B — (a), (b) and (c) pass at every index; the scaled clip and strict gap exactness depart

| Check | Result | Status |
| --- | --- | --- |
| (a) crf-0 export vs source, within bound every index | 1269/1269 exact (1095 segments + 174 gaps, max error 0) | PASS |
| (b) preview vs source, within bound every index | 1269/1269 exact (1095 + 174, max error 0), fresh capture of all indices | PASS |
| (c) real crf 20 export vs source, PSNR >= 46 dB every index | 1269/1269, minimum 46.95 dB at index 654, 0 indices below 46 dB | PASS |
| Scaled clip preview vs Remotion export, same bound | 0/62 within bound, PSNR 43.25–43.55 dB, boxes substantively equal | FAIL (B) |
| Forced Remotion gaps decode to (0,0,0) every pixel | 78/174 exact; 96 gap-1 frames carry 64 pixels of (1,0,0), max channel 1 | FAIL strict (B); PASS within bound |

Context for (b)/(c) pairing: preview vs the real crf 20 export is 0/1095 segment frames within the pixel bound (PSNR 46.95–58.51 dB, max error 39, 2123–7208 pixels >2/255) and 174/174 gap frames within bound (78 exact, max error 1). That is the crf 20 re-encode measured in (c) seen from the preview side; preview equals source exactly, so the two PSNR ranges are identical. No index is a wrong frame.

## (1) Fixture determinism

Two builds from the committed builder (`build_fixture.py --out`, default tv), run in this unit: 88 files, 87 byte-identical; `output-concat.txt` differs only in the absolute output path it lists. Hashes: `export.mp4` `c50bf383ff6551282b5d0b52a645b1d42ab135dbca536b9e915ba3645c7ad040`, `export.framemd5.txt` `8edde48c4fe4dbf21eb1fb8b739c21358690757c9d25db748bdab823c7dc6017`, `timeline.json` `39c4ed7b3a65ab059a459d58e5f47db171ad3aba424dfb75d25042c71c31fbf3`. ffprobe: h264 640x360 24/1 bt709/bt709/bt709 tv, 1269 frames, 52.875 s.

## (2) Every-index comparisons (a), (b), (c)

Real Agent exports were re-produced in this unit through the unchanged `rendering.ffmpeg` protocol (`support` then `render` verbs) on the rebuilt fixture's Output-only projection: support `supported: True`, `concat_copy: False`, `stream_copy: False`, `yuv_spine: True`, render path `filter_graph`, 1269 frames. The real argv has base `color=c=black:s=640x360:r=24:d=52.875000,format=yuva420p`, `-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p`, final `out_color_matrix=bt709:out_range=tv`. Output sha256: crf 20 `84a6e88796eea623904aadbb9e23feeeaa3baabc79805af37b0b8b361da1876a`; crf 0 variant (renderer's own argv with only `-crf 20` -> `-crf 0`) `9f42e834c4e5acabd68be6f138b7d6b0abb9a841906b2f335f8dd15d5a8e8dd8`. (The `yuv_spine: False` / `format=rgba` FILTER lines in the render log are the script's pre-support diagnostic and do not describe the real argv, as in unit ts19-x3.)

| Comparison | Kind | Frames | Within bound | Exact | PSNR (dB) | Max err |
| --- | --- | --- | --- | --- | --- | --- |
| (a) crf-0 export vs source | segment | 1095 | 1095/1095 | 1095 | inf | 0 |
| (a) crf-0 export vs source | gap | 174 | 174/174 | 174 | inf | 0 |
| (c) real crf 20 export vs source | segment | 1095 | 0/1095 | 0 | 46.95–58.51 | 39 |
| (c) real crf 20 export vs source | gap | 174 | 174/174 | 78 | 81.37 | 1 |
| (b) preview vs source | segment | 1095 | 1095/1095 | 1095 | inf | 0 |
| (b) preview vs source | gap | 174 | 174/174 | 174 | inf | 0 |

Preview capture (fresh, this unit): Vite on `127.0.0.1:5199` (`ASTRID_CHECKOUT=/root/r17w/work/ts19-int`), Playwright headless Chromium (`capture.mjs`, `executablePath: /usr/bin/google-chrome`) screenshotting the Player harness at every index 0–1268 including the 513 indices (756–1268) the earlier killed unit never reached: `DONE shots=1269 explicit_paint_pending=0 slow_frames=0 elapsed=809.4s per_frame=0.638s`, rc 0. Per-segment (c) minima: cut-s07.take2 46.95 dB is the global minimum; all other segments >= 47.31 dB. Full per-frame rows: `results/crf0-vs-source-n9.json`, `results/crf20-vs-source-n9.json`, `results/preview-vs-source-n9.json`, `results/preview-vs-real-crf20-n9.json` under `TS19-PHASE7-EVIDENCE/n9/`.

## (3) One scaled clip: preview vs Remotion export (departure)

Variant: the same projection with `cut-s02.take0` (absolute frames 286–347, 62 frames) given `x: 32, y: 18, width: 512, height: 288, fit: contain` (0.8 scale plus offset). Executed on the integrated head: the projection keeps the transform; `rendering.ffmpeg` support returns `supported: False` with reason `Clip 'cut-s02.take0' uses unsupported transforms: height, width, x, y` ([support.py:288](/root/r17w/work/ts19-int/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:288)); `choose_renderer(..., remotion_ok=True)` returns `rendering.remotion` with that reason ([routing.py:47](/root/r17w/work/ts19-int/astrid/core/rendering/routing.py:47), branch at [routing.py:58](/root/r17w/work/ts19-int/astrid/core/rendering/routing.py:58)). The whole timeline is therefore Remotion-rendered; no ffmpeg export of this clip exists.

What was used for the export, exactly: `npm ci --engine-strict=false --ignore-scripts` inside the Agent worktree's `remotion/` pack (gitignored `node_modules`; the sanctioned `make remotion-install` gate fails on this host, rc 2: requires pinned Node v20.19.4 / npm 10.8.2, found v22.23.5 / npm 10.9.9; plain `npm ci` also fails, rc 1, same pin). Real registries were then generated in place with the backend's own `_regenerate_element_registries` (rc 0, git status clean). Props were built by `scripts/make_remotion_props_n9.py` from the integrated head's own `_serialize_timeline` and `_resolved_theme_for_render` with the TS-19c override (below) and loopback media URLs. The render itself was the Remotion CLI from that pack: `ASTRID_REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome node node_modules/@remotion/cli/remotion-cli.js render src/index.ts TimelineComposition <out> --props=<props> --codec=h264 --crf=18 --jpeg-quality=95 --concurrency=2` (codec/crf mirror the backend opaque path at [run.py:1471](/root/r17w/work/ts19-int/astrid/packs/rendering/rendering/renderers/remotion/run.py:1471)). Scaled export sha256 `991f79562a833d0b31d26f4de4fd058cd787db971ea6d2af5a8ae2405a1a0eb9`, 1269 frames. The Agent backend `render` verb itself was not run: it requires the trusted-runtime Node pin (see Claims left).

Scaled preview (same harness over the scaled timeline, frames 286–347, 62 shots, rc 0, 41.5 s) places the box at x 32–543, y 18–305 on every frame. Comparison (decode to raw file, then per-frame compare; the first pipe-based attempt blocked with ~0 CPU and was terminated and replaced — numbers are from `scripts/compare_scaled_file_n9.py`):

- Within bound: **0/62**. Exact: 0/62. PSNR **43.25–43.55 dB**. Max channel error 41. Pixels >2/255 per frame: **12952–13095 (5.6–5.7%)** against an allowance of 230.4.
- Mean signed error at frame 286 (preview minus export): R −0.63, G −0.01, B +1.30.
- Boxes: at threshold >16/255 the boxes are equal on **62/62** frames (both x 32–543, y 18–305, 147456 non-black pixels). At >0 the export box reads x 32–543, y 16–319 because rows just outside the box carry a faint encode veil (values 0–4 across the box width); at >2 it reads y 16–307 (a 2 px ringing halo). A direct Remotion still of frame 286 matches the preview box exactly and already misses the bound before encoding (1389 pixels >2/255, max error 4, against the preview), so divergence exists between the two scalers and is amplified by the jpeg + h264 encode chain (13078 pixels >2, max 37 at frame 286 in the export).

What the miss means, in the ruling's terms: the boxes agree, so this is **not** a placement disagreement. Equal boxes with different pixels at non-1.0 scale mean the preview's scaled paint and the Remotion capture/encode resample a scaled bt709 source differently — a resampling/colour divergence that the unscaled every-index check cannot see (at scale 1.0 the preview is pixel-exact). Fix direction (Lead's call, nothing applied): unify the scaled paint path, or restate the bound for scaled clips against the Remotion encode chain (jpeg95 frames, crf 18, pc/bt470bg tags — see §4).

## (4) Forced Remotion render: gap ground (strict departure, colour fixed)

TS-19c in the integrated head: for a non-frame-mode, non-alpha render the prepared props force theme bg to black ([root_preparation.py:411](/root/r17w/work/ts19-int/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:411), value at [root_preparation.py:419](/root/r17w/work/ts19-int/astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py:419)). The scratch props script applies exactly that override to the per-run copy (logged: theme bg `#050814` -> `#000000`) and the CLI rendered the full 1269-frame projection on CPU (sha256 `146ede0d42888c2b47588763687a5fcadf8f49adb9deb668352de653fff8536b`).

Gap decode (174 gap frames: [475,571) and [891,969)):

- Still pilot, frame 475: uniform **(0,0,0)** on all 230400 pixels. Phase 6's theme navy (5,8,20) still / (5,6,20) encoded is gone.
- Encoded export, strict every-pixel (0,0,0): **78/174 exact**. Gap 2 [891,969): 78/78 exact. Gap 1 [475,571): **0/96 exact** — every gap-1 frame decodes as 230336 pixels (0,0,0) plus **64 pixels (1,0,0)**, max channel value 1.
- Against the preview's black gaps the encoded export is within the viewing bound on 174/174 (0 pixels >2/255, max error 1). The scaled timeline's render shows the identical pattern (78/174 exact, remainder max channel 1).

So the ground colour is fixed — gaps are black to within 1/255 everywhere — but the literal acceptance "every gap index decodes to (0,0,0)" fails on 96 frames by R=1 on 64 pixels, an encode artifact of the direct CLI encode. Both CLI renders tag `color_range=pc`, `color_space=bt470bg`, primaries/transfer `unknown` (phase 6 finding B3 persists for the direct CLI path; whether the production backend mux retags was not measured here).

## Tests and commits

Agent (no new commit needed; `fc84bd1a0` already carries the fixture/test state and this unit changed no tracked Agent file):

```
$ bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py   (from /root/r17w/work/ts19-int)
21 passed in 36.33s, rc 0
```

App: existing `minkholeStructureParity.test.ts` (5 tests) plus two new scaled-placement tests added in this unit (projection preserves x/y/width/height/fit; shared `resolveClipPlacement` resolves box {32,18,512,288} on the 640x360 canvas), committed in `6b1943e` with the n9 capture/compare/render scripts (`d2fdb6a` carries the first script set). Large evidence (shots, exports, raw decodes) stays untracked under `TS19-PHASE7-EVIDENCE/n9/`; only small text scripts are committed.

```
$ node node_modules/vitest/vitest.mjs run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts
Test Files 1 passed (1), Tests 7 passed (7), rc 0
```

## Commands

```
python3 tests/fixtures/timeline-status/minkhole_structure/build_fixture.py --out <n9/fixture-a>   # and fixture-b; from /root/r17w/work/ts19-int
/root/r17w/work/ts19.env/venv/bin/python TS19-PHASE7-EVIDENCE/n9/scripts/run_agent_render_n9.py   # support + render verbs, crf 20 + crf 0
python3 TS19-PHASE7-EVIDENCE/n9/scripts/compare_exports.py <out-crf0.mp4|out.mp4> <fixture-a/export.mp4> <results/*.json>
PORT=5199 ASTRID_CHECKOUT=/root/r17w/work/ts19-int node node_modules/vite/bin/vite.js --config config/vite/vite.config.ts --host 127.0.0.1 --port 5199   (from ts19-app-int)
ROOT=<n9/fixture-a> PORT=8791 node TS19-PHASE7-EVIDENCE/n9/capture/capture.mjs 0 1268 <n9/shots>
ROOT=<n9/fixture-a> PORT=8791 node TS19-PHASE7-EVIDENCE/n9/capture-scaled/capture.mjs 286 347 <n9/shots-scaled>
python3 TS19-PHASE7-EVIDENCE/n9/scripts/compare.py <export.mp4> <n9/shots> <results/preview-*.json>
/root/r17w/work/ts19.env/venv/bin/python TS19-PHASE7-EVIDENCE/n9/scripts/scaled_probe_n9.py
make remotion-install   (rc 2, Node pin; from /root/r17w/work/ts19-int)
npm ci --engine-strict=false --ignore-scripts   (in /root/r17w/work/ts19-int/remotion)
/root/r17w/work/ts19.env/venv/bin/python TS19-PHASE7-EVIDENCE/n9/scripts/make_remotion_props_n9.py <timeline.json> <assets.json> <props.json>
ASTRID_REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome node node_modules/@remotion/cli/remotion-cli.js render src/index.ts TimelineComposition <out.mp4> --props=<props.json> --codec=h264 --crf=18 --jpeg-quality=95 --concurrency=2   (cwd /root/r17w/work/ts19-int/remotion; media server on :8799)
python3 TS19-PHASE7-EVIDENCE/n9/scripts/compare_scaled_file_n9.py <frames-286-347.raw> <n9/shots-scaled> 286 <results/scaled-preview-vs-remotion-n9.json>
python3 TS19-PHASE7-EVIDENCE/n9/scripts/check_remotion_gaps_n9.py <remotion-full.mp4> <results/remotion-gaps-n9.json>
bash /home/user/astrid-dev/env/agent-pytest.sh -rA tests/core/timeline/test_minkhole_structure_export.py tests/core/timeline/test_source_role_tracks.py
node node_modules/vitest/vitest.mjs run --config config/testing/vitest.config.ts src/tools/video-editor/data/minkholeStructureParity.test.ts
```

## Claims left

1. The Agent Remotion backend `render` verb (trusted-runtime path, `_validate_project_dir`, production staging and mux tagging) was not exercised: it requires the pinned Node v20.19.4 runtime selection, and this host has Node v22.23.5 only (`make remotion-install` rc 2 above). The forced render used the integrated pack's CLI with props from the integrated head's own helpers plus the TS-19c override; whether the production backend encode retags pc/bt470bg to bt709 tv is unmeasured.
2. Preview vs Remotion export was compared pixel-wise only where required: the scaled clip's 62 frames and all gap frames. Unscaled segment frames of the Remotion export were not compared at every index (the routed export for the unscaled timeline is FFmpeg, covered by (b)/(c)).
3. Frame-capture mode deliberately keeps the resolved theme bg (root_preparation frame-mode branch); that path was not measured.
4. No product code changed in either worktree. Agent state remains `fc84bd1a0` (no new Agent commit; no tracked change); App state is `bc6cce1` + `d2fdb6a` + `6b1943e`, with this report file present but gitignored. `remotion/node_modules` and generated registries in the Agent worktree are gitignored install artifacts of this unit.
5. Evidence (untracked): `/root/r17w/work/ts19-app-int/TS19-PHASE7-EVIDENCE/n9/` (`fixture-a`, `fixture-b`, `agent-render`, `shots`, `shots-scaled`, `scaled`, `remotion-full`, `results`, `logs`, `scripts`, `capture`, `capture-scaled`). Regenerable raw decodes were deleted after comparison.

DONE: (a) 1269/1269 exact, (b) 1269/1269 exact on a fresh all-index capture, and (c) PSNR >= 46.95 dB at every index all pass; verdict B because the scaled clip departs preview-vs-Remotion (0/62 within bound, PSNR 43.25–43.55 dB, equal substantive boxes) and 96 Remotion gap frames depart strict (0,0,0) by 64 pixels at R=1 (174/174 within bound, ground colour fixed from theme navy to black).
