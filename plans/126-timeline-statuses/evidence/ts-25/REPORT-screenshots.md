# TS-25 report 3 — screenshots of three shots' plan cards (editor, headless Chromium)

Verdict: three PNGs were taken from the real editor (App at `c625ee5` connected to
the ts25-n2 scratch Runtime and its `ts25-minkhole` project), one per requested
kind, and I viewed each PNG after taking it. Each PNG is a full editor viewport
screenshot (1920x1750 CSS viewport, `deviceScaleFactor: 2`, so 3840x3500 px)
showing the project/timeline headers, the timeline, and the Inspector's
"Canonical shot occurrence" + "Shot plan" card for the clicked shot. Empty
`make` slots render as dashed tiles labelled "To make" and missing media render
as "No preview" — nothing was filled in. One limit is stated plainly below:
s22-wordmark's stored plan has zero `make` slots, so there is no empty make
slot to show for that shot.

## Screenshots (all viewed by me after capture)

| File (in `ts25-scratch/screenshots/`) | Shot opened | Kind | sha256 | Bytes |
|---|---|---|---|---|
| `s22-wordmark.png` | Astrid wordmark, occ `…-89d93e960f7f426ab46ff3eb2b0f3191`, 53.875–56.875s | still (ident frame) | `c6e2951816b56ab709fad5c4d3f4778e2656997a35cf88a20456b56c01ae6a5f` | 2231030 |
| `s05-by-the-way.png` | Oh by the way, occ `…-600a37907ef9454fa96869eddd5d1bab`, 19.792–23.792s | footage edit (method R, V) | `fe115b0fb36137b72ab66bb225839ecfc89cf8994619ca0eb11c0dfd2f4b1b57` | 2187654 |
| `s08-reach-to-land.png` | s08-reach-to-land, occ `…-0e020a0e899045cc96c26d474110110b`, 28.917–33.584s | multi-step (method M, 9 inputs) | `f089c7e576a0d7c387d7307b246dd327d9d1c7bb7cd0ba6ee7489f6ff50b21f6` | 2259518 |

Occurrence prefix, all three:
`occ-d82a9182d02f4248ac36b55a37bf9935-…` (timeline `d82a9182d02f4248ac36b55a37bf9935`).

What each PNG shows (checked visually, and matched by DOM stats printed by the
capture script in `logs3/capture.log`):

- `s22-wordmark.png`: Inspector shot = "Astrid wordmark"; SHOT PLAN / planned;
  Overall note "Motion graphics, no generation: the orb flies up and becomes
  the dot on the i of the Astrid wordmark…"; On screen "Astrid wordmark, orb";
  Inputs: 1 media tile, "No preview", `sha256:b3844f9d…` (full id in log);
  Check text. Timeline zoomed out once so the whole 0:00–1:00 strip and the
  last (s22) clip on V1 are visible under its teal "planned" label.
- `s05-by-the-way.png`: shot = "Oh by the way"; planned; Overall note about the
  two-lens close-up; Line "Oh, by the way, I don't really know what happens to
  him if you don't pick him."; Method "R, V"; Inputs: 2 media tiles
  ("No preview", `sha256:56b13d9f…`, `sha256:25bfb3e3…`) and 1 dashed
  "To make" / make tile labelled `lens_mask`; Check text. The red "planned /
  Oh by…" label is highlighted on the timeline at ~20s.
- `s08-reach-to-land.png`: shot = "s08-reach-to-land"; planned; Overall note
  "New picture, continuous move across four beats…"; On screen
  "old man (hand), mink, tiny old man"; Method "M"; Inputs: 6 media tiles
  (all "No preview", ids as in `logs3/capture.log`) and 3 dashed "To make" /
  make tiles labelled `anchor_reach_hold`, `clip_a`, `clip_b`; Check text.
  The blue "planned / s08-reach…" label is on the selected clip at ~29–33s.

Choice note: for the footage edit I used s05-by-the-way (a named example)
instead of s01b-b-pill-hand, because REPORT2's final listing shows s01b-b with
inputs=0 and make=0 — its card has no Inputs section at all, so it cannot show
inputs or an empty make slot. s05 has both.

## Commands, ports, and what was opened

State reused from REPORT2, unchanged: scratch Runtime data root
`/root/r17w/work/ts25/ts25-scratch/runtime-home`, agent checkout
`/root/r17w/work/ts25` (7170207), pinned runtime extract
`ts25-scratch/runtime-src` (local commit c5eddcc of ed4c1fea), venv
`/home/user/astrid-runtime.env/venv`, project `ts25-minkhole`
(`c3dc80b7104042509bdb79c8010cdab8`), timeline
`d82a9182d02f4248ac36b55a37bf9935` ("Minkhole cut TS25 scratch").

1. App dependencies (in `/root/r17w/work/ts19-app` @ c625ee5, branch ts19-n1):
   `npx -y npm@11 ci` → exit 0 ("added 569 packages"; postinstall applied the
   Remotion patch). Node v22.23.5 / npm 10.9.9 on this worker.
2. Runtime start (background, then stopped at the end):
   `HOME=/home/user/astrid-runtime.env/home XDG_STATE_HOME=…/runtime-home/state XDG_DATA_HOME=…/runtime-home/data-home ASTRID_RUNTIME_DATA_ROOT=/root/r17w/work/ts25/ts25-scratch/runtime-home PYTHONPATH=/root/r17w/work/ts25:/root/r17w/work/ts25/ts25-scratch/runtime-src /home/user/astrid-runtime.env/venv/bin/python -m astrid_runtime run --profile astrid --data-root /root/r17w/work/ts25/ts25-scratch/runtime-home --source-manifest /root/r17w/work/ts25/ts25-scratch/runtime-home/source-manifest.json --hosted-origin off`
   Result: endpoint `http://127.0.0.1:37033`, pid 30263.
   `python -m astrid status --json` (same env) → exit 0, `ok:true`,
   runtime/workspace `ready`, schema digest
   `sha256:e11caa643aaa2cf8cdc37c5bf13b42c9d4d8a3ebffee3ec680f8d27ff3d1efe7`.
   `python -m astrid projects list --json` → project `ts25-minkhole` present.
3. App start (background, then stopped): in `/root/r17w/work/ts19-app`,
   `ASTRID_APP_LOOPBACK_ORIGIN=off ASTRID_RUNTIME_PYTHON=/home/user/astrid-runtime.env/venv/bin/python npm run dev:local -- --data-root /root/r17w/work/ts25/ts25-scratch/runtime-home --runtime /root/r17w/work/ts25/ts25-scratch/runtime-src --astrid /root/r17w/work/ts25 --source-manifest /root/r17w/work/ts25/ts25-scratch/runtime-home/source-manifest.json`
   (plus the same HOME/XDG/PYTHONPATH env as the Runtime).
   Launcher output: "workspace.v1 runtime healthy at http://127.0.0.1:37033;
   Astrid App will use port 5180", "Runtime discovery proxy listening on
   127.0.0.1:40675", Vite ready at `http://127.0.0.1:5180/`.
   Ports used: App 5180, Runtime proxy 40675, Runtime endpoint 37033.
4. URL opened in headless Chromium:
   `http://127.0.0.1:5180/tools/video-editor?connect=1&project=c3dc80b7104042509bdb79c8010cdab8&timeline=d82a9182d02f4248ac36b55a37bf9935`
   The editor showed project "Minkhole TS25 scratch", timeline
   "Minkhole cut TS25 scratch", and 24 shot-group labels/bodies on V1
   (probe: `logs3/probe1.log`, `logs3/probe1.png`).
5. Capture script `logs3/capture.cjs` (log `logs3/capture.log`): for each shot
   it hovered and clicked the real timeline label
   `[data-shot-group-key="<occurrence>:V1:"]`, waited until
   `[data-testid="shot-occurrence-inspector-id"]` equalled the expected
   occurrence id, waited 2.5s for thumbnail resolvers to settle, printed the
   card's input kinds/labels from the DOM, then took a viewport screenshot.
   s22 was then re-captured by `logs3/redo_s22.cjs` (logs
   `redo_s22_v2.log`) after one "Zoom out timeline" click and without
   scroll-into-view, because the first s22 frame had the timeline scrolled
   into a compressed strip; the final `s22-wordmark.png` is that redo frame
   (byte-identical copy, sha above).
   Playwright was run as
   `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers NODE_PATH=/opt/node22/lib/node_modules node logs3/capture.cjs`
   with plain `chromium.launch()` (no options, no `playwright install`).
   Why the two env vars: without them, `require('playwright')` from a scratch
   script failed `MODULE_NOT_FOUND`, and the App-local Playwright 1.60 expects
   browser revision 1223, which is not installed; the global Playwright 1.63
   expects 1243, installed under `/opt/pw-browsers`. Both failed attempts are
   in the session log; the runs above are the successful ones.
   Viewport height 1750 (not 1080) was used so the whole s08 card — all 9
   inputs including the three make tiles — fits inside the Inspector in one
   screenshot; at 1080 the make tiles are below the Inspector fold (first
   probe `logs3/click-s08-viewport.png`).

## What could not be shown, and console errors

- **s22 make slot: none exists.** REPORT2's final CLI table gives s22
  inputs=1, make=0, and the live card DOM confirms makeCount=0. So
  `s22-wordmark.png` shows its sole input (media, "No preview") and no dashed
  make tile; adding one would invent plan content. The other two cards do
  show empty make slots (s05: `lens_mask`; s08: three tiles).
- **Media previews are all "No preview".** Every media input in the three
  cards rendered the editor's "No preview" tile with its `sha256:…` id. The
  objects behind those ids are among the 54 missing media objects REPORT2
  left missing (or did not resolve in this scratch Runtime); no substitute
  image was used. The preview pane shows the same "Astrid / The Agent"
  ident frame in all three screenshots (playhead at 0:00) — it is not
  shot-specific footage, and I do not claim it as such.
- **Console/network errors during capture** (verbatim, from
  `logs3/capture.log`; the s22 redo log shows the same set):
  - `http 503: http://127.0.0.1:5180/__astrid/local-update-status` and
    `console.error: Failed to load resource: the server responded with a status of 503 (Service Unavailable)`
  - `requestfailed: http://127.0.0.1:5180/__astrid/local-update-status net::ERR_ABORTED`
  - `requestfailed: http://127.0.0.1:5180/api/runtime/v1/objects/sha256%3Ac854cf9b0e9bcfb19f046906ba909be4cf9220b17994e77edcdf4347e64485e4 net::ERR_ABORTED`
  - `requestfailed: http://127.0.0.1:5180/api/runtime/v1/objects/sha256%3A42a8946e4f6072fb9915419afbc4ab19864983b3c455077d2ef93fd1f9195e32 net::ERR_ABORTED`
  - `requestfailed: http://127.0.0.1:5180/api/astrid/v1/objects/sha256%3A4cf9449eafab0fb2e054cc202d594464c959de716fb2d1315661333ebebf44f9 net::ERR_ABORTED`
  None of these changed a card: occurrence ids, plan text, input kinds and
  make labels in the DOM match the stored plans (see capture log stats).

## Cleanup and repo state

- App background session terminated (its cleanup handler ran; port 5180 then
  unreachable, curl exit 7).
- Runtime stopped with
  `python -m astrid_runtime down --profile astrid --data-root …/runtime-home --source-manifest …/source-manifest.json --json` → exit 0, `"status": "stopped"`;
  runtime pid 30263 gone, ports 37033 and 40675 unreachable, no
  `generic_host`/chat processes left. Only processes I started were stopped.
- No product code modified: `git status --porcelain` empty in both
  `/root/r17w/work/ts19-app` (c625ee5) and `/root/r17w/work/ts25` (7170207)
  at the end (`node_modules` from `npm ci` is ignored; screenshots and this
  report live under the excluded `ts25-scratch/`). Nothing pushed or posted.
- Artifacts: `screenshots/{s22-wordmark,s05-by-the-way,s08-reach-to-land}.png`
  (3840x3500 each, hashes above), scripts and logs under `logs3/`
  (`probe.cjs`, `click_probe.cjs`, `capture.cjs`, `redo_s22.cjs`,
  `capture.log`, `redo_s22_v2.log`, `probe1.log/png`, app/runtime stdout logs).

DONE — three editor screenshots taken and viewed (s22 still, s05 footage edit, s08 multi-step with 9 inputs); s22 has no make slot in its stored plan (make=0), so its screenshot shows its single missing-media input as "No preview" instead.
