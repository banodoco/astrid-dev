# Plan 86 TF-3 — the first measurement (results)

Card `TF-3` of [Plan 86](../plans/86-the-timeline-feels-fast/plan.md), release 19, lane `timeline-integration`. These are records and raw output only: no product code is changed here.

## Method

- **Build / launch route.** Every scenario boots the astrid-app **development server** (`npm run dev -- --mode test --host 127.0.0.1`) plus the **fake Runtime** (`tests/e2e/fake-runtime/launch.mjs --serve`) via the shared harness `scripts/perf/tf2-harness.mjs` (`boot()`), driven by Playwright's bundled Chromium. This is the same venue TF-1/TF-2/TF-2.1/TF-2.2 proved on.

- **Project.** The **control** is the seeded demo project (`demo-project-id` / timeline `demo-timeline`). The **heavy project** (Plan 77's SL-7 restore fixture) is **not exercised** by this venue: every manifest's `limitations` says so, and the harness has no restore/compiled path. That is the card's own rule — what could not be measured is said plainly, not substituted.

- **Compiled editor.** Not measured. The venue serves the Vite dev server, not a compiled build; the manifests name this limitation. TF-0's compiled/restore route is what would measure it.

- **Runs.** Each scenario file runs its own `RUNS=5` measured iterations (the defaults in each file); TF-1/TF-2.1/TF-2.2 run five at each of their five kinds of point. Memory is the card's single sustained run, not five short ones.

- **Host.** AWS EC2 `i-0696339a7844f2720`, `nproc` = 2 (Intel Xeon Platinum 8259CL), Ubuntu 24.04, Node v22.24.0. One scenario file at a time on an otherwise idle host ("a quiet machine"); the load at each scenario's start is in its raw `meta.txt`.

- **Elapsed and processor time are kept separately**: `elapsed` is the wall-clock time of the whole `node --test` invocation (all five runs plus boot), from `/usr/bin/time -v`; `cpu` is that run's user+system processor time, likewise.

- **Raw output.** Under [`raw/<scenario>/`](raw/): `junit.xml` (the `node --test` JUnit report), the scenario's manifest `<name>.json` (per-run raw figures), `console.txt`, `time.txt` (`/usr/bin/time -v`), and `meta.txt` (commit, file, start time, cores, load).

- **astrid-app commit:** `0e89f06cee2006db8aaeaaf63c5efa66012af94e` (`origin/release/19/plan-86`). **Date:** 2026-12-30 (UTC).

## Summary

| scenario | card | kind | runs | elapsed | cpu | junit |
| --- | --- | --- | --- | --- | --- | --- |
| [tf1](#tf1) | TF-1 | — | 5 | 2:10.55 | 64.25 s | [junit](raw/tf1/junit.xml) |
| [tf21](#tf21) | TF-2.1 | — | 5 | 3:07.85 | 105.18 s | [junit](raw/tf21/junit.xml) |
| [tf22](#tf22) | TF-2.2 | — | 5 | 3:27.74 | 123.97 s | [junit](raw/tf22/junit.xml) |
| [open](#open) | TF-2 | — | 5 | 3:59.59 | 171.50 s | [junit](raw/open/junit.xml) |
| [play](#play) | TF-2 | measure | 5 | 2:09.00 | 27.44 s | [junit](raw/play/junit.xml) |
| [tf2-drag](#tf2-drag) | TF-2 | measure | 5 | 1:52.22 | 25.86 s | [junit](raw/tf2-drag/junit.xml) |
| [zoom-scroll](#zoom-scroll) | TF-2 | measure | 5 | 1:10.33 | 21.89 s | [junit](raw/zoom-scroll/junit.xml) |
| [add-file](#add-file) | TF-2 | conditional | 5 | 5:57.44 | 50.25 s | [junit](raw/add-file/junit.xml) |
| [undo-redo](#undo-redo) | TF-2 | conditional | 5 | 2:01.22 | 28.49 s | [junit](raw/undo-redo/junit.xml) |
| [export](#export) | TF-2 | conditional | 5 | 0:51.87 | 18.57 s | [junit](raw/export/junit.xml) |
| [memory](#memory) | TF-2 | measure | — | 11:09.04 | 102.05 s | [junit](raw/memory/junit.xml) |

## Ranking (worst first) — TF-4

The evidence, put to the owner worst first. Every figure was taken in **one venue**: the astrid-app development server (`npm run dev -- --mode test --host 127.0.0.1`) plus the fake Runtime, driven by Playwright's bundled Chromium, on the **seeded control** (`demo-project-id` / `demo-timeline`), five runs each, on AWS `i-0696339a7844f2720` (nproc 2, quiet). `elapsed` and `cpu` are the whole `node --test` invocation (boot plus five runs plus controls) from `/usr/bin/time -v`; the **figure** is the wait a person feels in that scenario. Ranked by the figure, worst first.

**Venue limitation, stated plainly and not substituted.** This venue measures **no compiled editor and no heavy project**: it serves the Vite development server on the small seeded control. The compiled and restore route — the heavy 300- and 616-clip projects and the compiled bundle — is **TF-0/R20**, is not measured here, and no number from another venue is put in its place. Every manifest's `limitations` says so.

| # | scenario | kind | figure (the wait) | elapsed | cpu | where the time goes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | open | measure | 13.24 s to usable (2.06 s to quiet) | 3:59.59 | 171.50 s | usable and quiet are disjoint; a 4 s injected busy control moved quiet 2.24 s to 4.77 s ([raw](raw/open/tf2-open.json)) |
| 2 | drag | measure | 2.20 s to settle after release (1.49 s gesture; 35 redraws) | 1:52.22 | 25.86 s | React commits over the drag window; the counter-off control reads 0 ([raw](raw/tf2-drag/manifest.json)) |
| 3 | preview click (TF-2.2) | measure | 1.76 s first (1.53 s repeated) | 3:27.74 | 123.97 s | the picture wait is inside the figure (median 3 to 6.5 ms), one drag attempt; the normal pane has no click-to-seek at this base ([raw](raw/tf22/tf22-preview-click.json)) |
| 4 | playhead seek (TF-1) | measure | 1.05 s repeated, 0.98 s first — an upper bound at the 100 ms poll | 2:10.55 | 64.25 s | five kinds of point, first and repeated; a 400 ms injected delay moved the figure 0.89 s to 1.30 s ([raw](raw/tf1/tf1-playhead-seek.json)) |
| 5 | keyboard seek (TF-2.1) | measure | 0.75 s repeated, 0.70 s first | 3:07.85 | 105.18 s | the key press alone (the park is unmeasured); an unbound key reads as not moved ([raw](raw/tf21/tf21-keyboard-seek.json)) |
| 6 | play | measure | 0.672 s to start (rate 1.00x) | 2:09.00 | 27.44 s | the delay at the 20 ms poll; the no-press control advances 0 ([raw](raw/play/tf2-play.json)) |
| 7 | add a file | conditional, measure | 0.280 s to appear | 5:57.44 | 50.25 s | the thumbnail and waveform figures are a stand-in (the poll ceiling), not arrivals ([raw](raw/add-file/tf2-add-file.json)) |
| 8 | redo | conditional, measure | 0.024 s | (with undo) | (with undo) | the clip's own box reaches its target from the key press ([raw](raw/undo-redo/tf2-undo-redo.json)) |
| - | undo | **stand-in** | 8.04 s — the test's own ceiling, not a reversion time | 2:01.22 | 28.49 s | the venue refuses the write, so the history never settles; not a measured wait ([raw](raw/undo-redo/tf2-undo-redo.json)) |
| - | export | **stand-in** | no number | 0:51.87 | 18.57 s | the bundled Chromium exposes no H.264 WebCodecs encoder, so the App's own refusal is recorded ([raw](raw/export/tf2-export.json)) |
| - | zoom and scroll | **different unit** | 11 redraws (zoom), 3 (scroll) | 1:10.33 | 21.89 s | redraw counts, not a wall time ([raw](raw/zoom-scroll/tf2-zoom-scroll.json)) |
| - | memory | **different unit** | +1.085 MB/min (10.59 MB over the run) | 11:09.04 | 102.05 s | retained JS heap after a forced GC; within the venue's stated 8 MB/min bound, so not ranked ([raw](raw/memory/tf2-memory.json)) |

**Worst first, plainly:** opening (13.24 s) then dragging (2.20 s), preview click (1.76 s), playhead seek (1.05 s), keyboard seek (0.75 s), play start (0.672 s), add a file (0.280 s), redo (0.024 s). The stand-ins (undo, export) and the different-unit results (zoom and scroll, memory) sit below the line and are **not** ranked against a wait.

**Owner's times (D1).** TF-4 proposes a time for each scenario in [`plans/86-the-timeline-feels-fast/inputs.md`](../plans/86-the-timeline-feels-fast/inputs.md#owner-decisions). That proposal is **pending the owner's decision** and is not decided here.

## tf1

**TF-1 playhead seek (ruler seek)** — card TF-1.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf1-playhead-seek.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.07 1.78 1.67 1/193 2021785`
- start (UTC): 2026-12-30T16:48:46Z  ·  exit: 0
- **elapsed (wall):** 2:10.55  ·  **processor time (user+sys):** 64.25 s (user 51.49 + sys 12.76)  ·  CPU%: 49%
- kind: ``  ·  runs: 5

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-1 moving the playhead",
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "project": {
    "id": "demo-project-id",
    "timeline": "demo-timeline",
    "note": "the small several-clip control"
  },
  "fps": 30,
  "runs": 5,
  "imageThreshold": 0.25,
  "records": [
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 45223.89999997616,
      "observedTime": 7,
      "inputToPixelMatchMs": 1013.3999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 46502.5,
      "observedTime": 7,
      "inputToPixelMatchMs": 1050.1999999284744,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 48230.5,
      "observedTime": 7,
      "inputToPixelMatchMs": 984.2999999523163,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 49466.699999928474,
      "observedTime": 7,
      "inputToPixelMatchMs": 945.6000000238419,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 51095.799999952316,
      "observedTime": 7,
      "inputToPixelMatchMs": 975.2999999523163,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 52325.699999928474,
      "observedTime": 7,
      "inputToPixelMatchMs": 1137.7000000476837,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 54221.199999928474,
      "observedTime": 7,
      "inputToPixelMatchMs": 1006.6000000238419,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 55492.699999928474,
      "observedTime": 7,
      "inputToPixelMatchMs": 972.3999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 57238.59999990463,
      "observedTime": 7,
      "inputToPixelMatchMs": 976.6000000238419,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 58530.59999990463,
      "observedTime": 7,
      "inputToPixelMatchMs": 1132.5,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 60437.799999952316,
      "observedTime": 1,
      "inputToPixelMatchMs": 887.1000000238419,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 61617.299999952316,
      "observedTime": 1,
      "inputToPixelMatchMs": 982.2000000476837,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 63342.89999997616,
      "observedTime": 1,
      "inputToPixelMatchMs": 904.1999999284744,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 64507.699999928474,
      "observedTime": 1,
      "inputToPixelMatchMs": 938.7000000476837,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 66357.19999992847,
      "observedTime": 1,
      "inputToPixelMatchMs": 912.2000000476837,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 67570.19999992847,
      "observedTime": 1,
      "inputToPixelMatchMs": 892.2000000476837,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 69233,
      "observedTime": 1,
      "inputToPixelMatchMs": 904.8999999761581,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 70414.39999997616,
      "observedTime": 1,
      "inputToPixelMatchMs": 919.1999999284744,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 72244.69999992847,
      "observedTime": 1,
      "inputToPixelMatchMs": 896.7000000476837,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 73414,
      "observedTime": 1,
      "inputToPixelMatchMs": 920.2999999523163,
      "rmse": 0.08081696532343813,
      "wrongRmse": 0.6010577482027307,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 75062.39999997616,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 976,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 76289.59999990463,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 976.9000000953674,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 78099.89999997616,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 961.5,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 79338.69999992847,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 1045.8999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 81254.69999992847,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 967.3999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 82474.89999997616,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 1014.1000000238419,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 84330.09999990463,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 969.9000000953674,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 85628.19999992847,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 981.5,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 87402.09999990463,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 979,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 88615.69999992847,
      "observedTime": 6.5,
      "inputToPixelMatchMs": 939.2000000476837,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 90329,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 968.1999999284744,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 91618.39999997616,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 1012.3999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 93309.19999992847,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 1087.8999999761581,
      "rmse": 0.07952888988623309,
      "wrongRmse": 0.602767153135287,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 94743.5,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 952,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 96494.59999990463,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 974.1000000238419,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 97741.29999995232,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 997.7000000476837,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 99441.39999997616,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 941.3999999761581,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 100623.69999992847,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 1013.8999999761581,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 102355.89999997616,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 962.6000000238419,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 103620.19999992847,
      "observedTime": 7.5,
      "inputToPixelMatchMs": 952,
      "rmse": 0.07952930337392777,
      "wrongRmse": 0.6027669256123478,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 105306.59999990463,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 885.1000000238419,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 106454.69999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 907.3000000715256,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 108023.69999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 1013.2000000476837,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 109323.19999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 857,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 110890.29999995232,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 913.7999999523163,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 112074.89999997616,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 928.1000000238419,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 113735.19999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 888.7000000476837,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 114960.29999995232,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 890.8999999761581,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 116521.19999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 936.5,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 117723.19999992847,
      "observedTime": 0.5,
      "inputToPixelMatchMs": 945.3000000715256,
      "rmse": 0.08081501696984739,
      "wrongRmse": 0.6010578228930465,
      "matched": true
    }
  ],
  "summaryByKind": {
    "not-yet-loaded": {
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "firstMs": [
        1013.3999999761581,
        984.2999999523163,
        975.2999999523163,
        1006.6000000238419,
        976.6000000238419
      ],
      "repeatedMs": [
        1050.1999999284744,
        945.6000000238419,
        1137.7000000476837,
        972.3999999761581,
        1132.5
      ],
      "medianFirstMs": 984.3,
      "medianRepeatedMs": 1050.2
    },
    "inside-a-clip": {
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "firstMs": [
        887.1000000238419,
        904.1999999284744,
        912.2000000476837,
        904.8999999761581,
        896.7000000476837
      ],
      "repeatedMs": [
        982.2000000476837,
        938.7000000476837,
        892.2000000476837,
        919.1999999284744,
        920.2999999523163
      ],
      "medianFirstMs": 904.2,
      "medianRepeatedMs": 920.3
    },
    "on-a-cut": {
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "firstMs": [
        976,
        961.5,
        967.3999999761581,
        969.9000000953674,
        979
      ],
      "repeatedMs": [
        976.9000000953674,
        1045.8999999761581,
        1014.1000000238419,
        981.5,
        939.2000000476837
      ],
      "medianFirstMs": 969.9,
      "medianRepeatedMs": 981.5
    },
    "inside-a-shot": {
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "firstMs": [
        968.1999999284744,
        1087.8999999761581,
        974.1000000238419,
        941.3999999761581,
        962.6000000238419
      ],
      "repeatedMs": [
        1012.3999999761581,
        952,
        997.7000000476837,
        1013.8999999761581,
        952
      ],
      "medianFirstMs": 968.2,
      "medianRepeatedMs": 997.7
    },
    "on-a-transition": {
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "firstMs": [
        885.1000000238419,
        1013.2000000476837,
        913.7999999523163,
        888.7000000476837,
        936.5
      ],
      "repeatedMs": [
        907.3000000715256,
        857,
        928.1000000238419,
        890.8999999761581,
        945.3000000715256
      ],
      "medianFirstMs": 913.8,
      "medianRepeatedMs": 907.3
    }
  },
  "controls": {
    "injectedDelay": {
      "injectDelayMs": 400,
      "plainMs": 889.3000000715256,
      "delayedMs": 1300.1999999284744,
      "plain": {
        "inputStartedAt": 119402.59999990463,
        "observedTime": 1,
        "inputToPixelMatchMs": 889.3000000715256,
        "rmse": 0.08081501696984739,
        "wrongRmse": 0.6010578228930465,
        "matched": true
      },
      "delayed": {
        "inputStartedAt": 121041.5,
        "observedTime": 1,
        "inputToPixelMatchMs": 1300.1999999284744,
        "rmse": 0.08081501696984739,
        "wrongRmse": 0.6010578228930465,
        "matched": true
      }
    },
    "unchanged": {
      "aMs": 897.4000000953674,
      "bMs": 889.0999999046326,
      "runA": {
        "inputStartedAt": 123086.09999990463,
        "observedTime": 1,
        "inputToPixelMatchMs": 897.4000000953674,
        "rmse": 0.08081501696984739,
        "wrongRmse": 0.6010578228930465,
        "matched": true
      },
      "runB": {
        "inputStartedAt": 124694.5,
        "observedTime": 1,
        "inputToPixelMatchMs": 889.0999999046326,
        "rmse": 0.08081501696984739,
        "wrongRmse": 0.6010578228930465,
        "matched": true
      }
    }
  },
  "limitations": [
    "inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)",
    "the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)",
    "the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it",
    "references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)
- the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)
- the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it
- references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/tf1/`](raw/tf1/)

## tf21

**TF-2.1 keyboard seek** — card TF-2.1.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf21-keyboard-seek.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.52 2.11 1.55 1/188 2068600`
- start (UTC): 2026-12-30T17:46:37Z  ·  exit: 0
- **elapsed (wall):** 3:07.85  ·  **processor time (user+sys):** 105.18 s (user 85.06 + sys 20.12)  ·  CPU%: 55%
- kind: ``  ·  runs: 5

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2.1 keyboard seek",
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "project": {
    "id": "demo-project-id",
    "timeline": "demo-timeline",
    "note": "the small several-clip control"
  },
  "keys": [
    {
      "name": "arrow-right",
      "key": "ArrowRight",
      "deltaSeconds": 1,
      "note": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)"
    },
    {
      "name": "arrow-left",
      "key": "ArrowLeft",
      "deltaSeconds": -1,
      "note": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0"
    }
  ],
  "unboundKey": "q",
  "handler": "src/tools/video-editor/hooks/useKeyboardShortcuts.ts arrow branch (seekRelative \u00b11 s), wired at TimelineEditorShellCore.tsx:488",
  "fps": 30,
  "runs": 5,
  "imageThreshold": 0.25,
  "records": [
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "first",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 46638,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 94.89999997615814,
      "inputToPixelMatchMs": 787.6999999284744,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 48129.39999997616,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 142.39999997615814,
      "inputToPixelMatchMs": 923.3999999761581,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "first",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 49812.39999997616,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 58.60000002384186,
      "inputToPixelMatchMs": 679.7999999523163,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 51196.799999952316,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 58.300000071525574,
      "inputToPixelMatchMs": 709.5,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "first",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 52637.5,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 61.89999997615814,
      "inputToPixelMatchMs": 679.6000000238419,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 54040.89999997616,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 53.799999952316284,
      "inputToPixelMatchMs": 646,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "first",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 55604.799999952316,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 72.60000002384186,
      "inputToPixelMatchMs": 671.2000000476837,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 57002.799999952316,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 67.89999997615814,
      "inputToPixelMatchMs": 685.5,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "first",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 58404.799999952316,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 48.800000071525574,
      "inputToPixelMatchMs": 689.5,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 6,
      "inputStartedAt": 59764,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 58.39999997615814,
      "inputToPixelMatchMs": 755.1000000238419,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "first",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 61243.10000002384,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 62.39999997615814,
      "inputToPixelMatchMs": 657.1999999284744,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 62575.39999997616,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 42.89999997615814,
      "inputToPixelMatchMs": 672.8999999761581,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "first",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 63966.199999928474,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 53.90000009536743,
      "inputToPixelMatchMs": 589.9000000953674,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 65263.5,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 39.799999952316284,
      "inputToPixelMatchMs": 607.1999999284744,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "first",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 66601.60000002384,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 41,
      "inputToPixelMatchMs": 690.0999999046326,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 68114.79999995232,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 41.200000047683716,
      "inputToPixelMatchMs": 638.3999999761581,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "first",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 69472.89999997616,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 38.700000047683716,
      "inputToPixelMatchMs": 611.5,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 70745.29999995232,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 39.700000047683716,
      "inputToPixelMatchMs": 672.8000000715256,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "first",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 72149.29999995232,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 44.39999997615814,
      "inputToPixelMatchMs": 647.6000000238419,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "parkTime": 8,
      "inputStartedAt": 73636.10000002384,
      "observedTime": 7,
      "positionReached": true,
      "positionMs": 47.699999928474426,
      "inputToPixelMatchMs": 763,
      "rmse": 0.0795079916737839,
      "wrongRmse": 0.6001712385577195,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "first",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 75107.39999997616,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 49.700000047683716,
      "inputToPixelMatchMs": 766.5,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 76599.89999997616,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 48.39999997615814,
      "inputToPixelMatchMs": 743,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "first",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 78016,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 47.699999928474426,
      "inputToPixelMatchMs": 675.6000000238419,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 79403.89999997616,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 75.79999995231628,
      "inputToPixelMatchMs": 947.6000000238419,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "first",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 81087.60000002384,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 41.89999997615814,
      "inputToPixelMatchMs": 726.2999999523163,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 82483,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 63.799999952316284,
      "inputToPixelMatchMs": 749.7999999523163,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "first",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 83963.19999992847,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 51.5,
      "inputToPixelMatchMs": 695.8000000715256,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 85342.89999997616,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 75.10000002384186,
      "inputToPixelMatchMs": 1179,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "first",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 87235.19999992847,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 42.700000047683716,
      "inputToPixelMatchMs": 675.8000000715256,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 0,
      "inputStartedAt": 88585.29999995232,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 41.700000047683716,
      "inputToPixelMatchMs": 664.3999999761581,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "first",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 90003.29999995232,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 65.5,
      "inputToPixelMatchMs": 666.8999999761581,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 91435.79999995232,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 73.80000007152557,
      "inputToPixelMatchMs": 798,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "first",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 92999.89999997616,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 53.799999952316284,
      "inputToPixelMatchMs": 628,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 94380.79999995232,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 65,
      "inputToPixelMatchMs": 823.3999999761581,
      "rmse": 0.028821795676632768,
      "wrongRmse": 0.6005858702559979,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "first",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 96326.5,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 64.10000002384186,
      "inputToPixelMatchMs": 683.5,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 97755.69999992847,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 59.200000047683716,
      "inputToPixelMatchMs": 751.1000000238419,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "first",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 99227.5,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 107.10000002384186,
      "inputToPixelMatchMs": 681,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 100676.10000002384,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 66.19999992847443,
      "inputToPixelMatchMs": 676.0999999046326,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "first",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 102089.5,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 54.299999952316284,
      "inputToPixelMatchMs": 660.6000000238419,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "parkTime": 2,
      "inputStartedAt": 103496.69999992847,
      "observedTime": 1,
      "positionReached": true,
      "positionMs": 59,
      "inputToPixelMatchMs": 656.6000000238419,
      "rmse": 0.028816787386042916,
      "wrongRmse": 0.6005859362478444,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "first",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 104896.10000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 46.39999997615814,
      "inputToPixelMatchMs": 652.5,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 106258.69999992847,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 48.300000071525574,
      "inputToPixelMatchMs": 662.3000000715256,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "first",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 107633.60000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 54.39999997615814,
      "inputToPixelMatchMs": 641.1999999284744,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 109009.89999997616,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 57.60000002384186,
      "inputToPixelMatchMs": 638,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "first",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 110389.10000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 45.799999952316284,
      "inputToPixelMatchMs": 778.7999999523163,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 111932.10000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 54.699999928474426,
      "inputToPixelMatchMs": 676.7999999523163,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "first",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 113346.19999992847,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 53.800000071525574,
      "inputToPixelMatchMs": 640.4000000953674,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 114657.19999992847,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 49.5,
      "inputToPixelMatchMs": 685.4000000953674,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "first",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 116052.29999995232,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 54.700000047683716,
      "inputToPixelMatchMs": 842.8000000715256,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 5.5,
      "inputStartedAt": 117697.5,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 109.29999995231628,
      "inputToPixelMatchMs": 771.7999999523163,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "first",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 119186.10000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 43.59999990463257,
      "inputToPixelMatchMs": 618.5999999046326,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 120530.29999995232,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 37.200000047683716,
      "inputToPixelMatchMs": 794.8999999761581,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "first",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 122234,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 73.19999992847443,
      "inputToPixelMatchMs": 697.3999999761581,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 123906.19999992847,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 44.700000047683716,
      "inputToPixelMatchMs": 617.6000000238419,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "first",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 125178.19999992847,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 47.5,
      "inputToPixelMatchMs": 702.4000000953674,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 126552.39999997616,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 38.10000002384186,
      "inputToPixelMatchMs": 637.7999999523163,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "first",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 127928.60000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 40.799999952316284,
      "inputToPixelMatchMs": 612,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 129319.60000002384,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 46.59999990463257,
      "inputToPixelMatchMs": 680.5999999046326,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "first",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 130704,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 43,
      "inputToPixelMatchMs": 652.3999999761581,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "parkTime": 7.5,
      "inputStartedAt": 132040,
      "observedTime": 6.5,
      "positionReached": true,
      "positionMs": 99.89999997615814,
      "inputToPixelMatchMs": 684.1999999284744,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "first",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 133485.19999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 39,
      "inputToPixelMatchMs": 619.4000000953674,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 134753.19999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 38.40000009536743,
      "inputToPixelMatchMs": 724.7000000476837,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "first",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 136297.19999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 37.700000047683716,
      "inputToPixelMatchMs": 605.4000000953674,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 137619.29999995232,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 47.60000002384186,
      "inputToPixelMatchMs": 633.7000000476837,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "first",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 138972.29999995232,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 38.800000071525574,
      "inputToPixelMatchMs": 589.3000000715256,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 140221.10000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 37.699999928474426,
      "inputToPixelMatchMs": 624,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "first",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 141516.69999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 42.800000071525574,
      "inputToPixelMatchMs": 877.6000000238419,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 143107.69999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 36.90000009536743,
      "inputToPixelMatchMs": 608,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "first",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 144435.89999997616,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 41,
      "inputToPixelMatchMs": 612.7000000476837,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-right",
      "phase": "repeated",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 6.5,
      "inputStartedAt": 145788.10000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 39.09999990463257,
      "inputToPixelMatchMs": 605.8999999761581,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "first",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 147110.79999995232,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 39,
      "inputToPixelMatchMs": 650.1000000238419,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 148606.5,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 39.299999952316284,
      "inputToPixelMatchMs": 617.1999999284744,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "first",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 149894.89999997616,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 39.39999997615814,
      "inputToPixelMatchMs": 672.1000000238419,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 151311.10000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 49.799999952316284,
      "inputToPixelMatchMs": 633.2999999523163,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "first",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 152621.10000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 40.699999928474426,
      "inputToPixelMatchMs": 671.8999999761581,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 154040.69999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 56.700000047683716,
      "inputToPixelMatchMs": 733.3000000715256,
      "rmse": 0.07950791995754902,
      "wrongRmse": 0.6001710220586066,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "first",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 155698.10000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 170.29999995231628,
      "inputToPixelMatchMs": 756.3999999761581,
      "rmse": 0.07950756759146038,
      "wrongRmse": 0.6001708440413381,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 157136.29999995232,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 78.70000004768372,
      "inputToPixelMatchMs": 617.8999999761581,
      "rmse": 0.07950756759146038,
      "wrongRmse": 0.6001708440413381,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "first",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 158478.69999992847,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 42.300000071525574,
      "inputToPixelMatchMs": 594.6000000238419,
      "rmse": 0.07950756759146038,
      "wrongRmse": 0.6001708440413381,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "parkTime": 8.5,
      "inputStartedAt": 159726.60000002384,
      "observedTime": 7.5,
      "positionReached": true,
      "positionMs": 37.59999990463257,
      "inputToPixelMatchMs": 790.5,
      "rmse": 0.07950756759146038,
      "wrongRmse": 0.6001708440413381,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-right",
      "phase": "unreachable",
      "run": null,
      "note": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps); 0.5s is not reachable by this key (park would be -0.5s)"
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "first",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 161172.69999992847,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 51.5,
      "inputToPixelMatchMs": 543,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 162435.10000002384,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 46.799999952316284,
      "inputToPixelMatchMs": 539,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "first",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 163719.29999995232,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 47.800000071525574,
      "inputToPixelMatchMs": 585.6000000238419,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 165040.10000002384,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 46.199999928474426,
      "inputToPixelMatchMs": 562.2999999523163,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "first",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 166373.19999992847,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 73.90000009536743,
      "inputToPixelMatchMs": 627.1000000238419,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 167719,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 55.89999997615814,
      "inputToPixelMatchMs": 563.2999999523163,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "first",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 168947.29999995232,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 82.70000004768372,
      "inputToPixelMatchMs": 616.2000000476837,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 170283.5,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 48.199999928474426,
      "inputToPixelMatchMs": 568.3999999761581,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "first",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 171509.10000002384,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 65.29999995231628,
      "inputToPixelMatchMs": 569.2999999523163,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "key": "arrow-left",
      "phase": "repeated",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "parkTime": 1.5,
      "inputStartedAt": 172987.89999997616,
      "observedTime": 0.5,
      "positionReached": true,
      "positionMs": 47,
      "inputToPixelMatchMs": 579.7000000476837,
      "rmse": 0.028812977410349036,
      "wrongRmse": 0.6005859385937298,
      "matched": true
    }
  ],
  "summaryByKindAndKey": {
    "not-yet-loaded/arrow-right": {
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "keyNote": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)",
      "targetTime": 7,
      "firstMs": [
        787.6999999284744,
        679.7999999523163,
        679.6000000238419,
        671.2000000476837,
        689.5
      ],
      "repeatedMs": [
        923.3999999761581,
        709.5,
        646,
        685.5,
        755.1000000238419
      ],
      "medianFirstMs": 679.8,
      "medianRepeatedMs": 709.5
    },
    "not-yet-loaded/arrow-left": {
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "keyNote": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0",
      "targetTime": 7,
      "firstMs": [
        657.1999999284744,
        589.9000000953674,
        690.0999999046326,
        611.5,
        647.6000000238419
      ],
      "repeatedMs": [
        672.8999999761581,
        607.1999999284744,
        638.3999999761581,
        672.8000000715256,
        763
      ],
      "medianFirstMs": 647.6,
      "medianRepeatedMs": 672.8
    },
    "inside-a-clip/arrow-right": {
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "keyNote": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)",
      "targetTime": 1,
      "firstMs": [
        766.5,
        675.6000000238419,
        726.2999999523163,
        695.8000000715256,
        675.8000000715256
      ],
      "repeatedMs": [
        743,
        947.6000000238419,
        749.7999999523163,
        1179,
        664.3999999761581
      ],
      "medianFirstMs": 695.8,
      "medianRepeatedMs": 749.8
    },
    "inside-a-clip/arrow-left": {
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "keyNote": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0",
      "targetTime": 1,
      "firstMs": [
        666.8999999761581,
        628,
        683.5,
        681,
        660.6000000238419
      ],
      "repeatedMs": [
        798,
        823.3999999761581,
        751.1000000238419,
        676.0999999046326,
        656.6000000238419
      ],
      "medianFirstMs": 666.9,
      "medianRepeatedMs": 751.1
    },
    "on-a-cut/arrow-right": {
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "keyNote": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)",
      "targetTime": 6.5,
      "firstMs": [
        652.5,
        641.1999999284744,
        778.7999999523163,
        640.4000000953674,
        842.8000000715256
      ],
      "repeatedMs": [
        662.3000000715256,
        638,
        676.7999999523163,
        685.4000000953674,
        771.7999999523163
      ],
      "medianFirstMs": 652.5,
      "medianRepeatedMs": 676.8
    },
    "on-a-cut/arrow-left": {
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "keyNote": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0",
      "targetTime": 6.5,
      "firstMs": [
        618.5999999046326,
        697.3999999761581,
        702.4000000953674,
        612,
        652.3999999761581
      ],
      "repeatedMs": [
        794.8999999761581,
        617.6000000238419,
        637.7999999523163,
        680.5999999046326,
        684.1999999284744
      ],
      "medianFirstMs": 652.4,
      "medianRepeatedMs": 680.6
    },
    "inside-a-shot/arrow-right": {
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "keyNote": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)",
      "targetTime": 7.5,
      "firstMs": [
        619.4000000953674,
        605.4000000953674,
        589.3000000715256,
        877.6000000238419,
        612.7000000476837
      ],
      "repeatedMs": [
        724.7000000476837,
        633.7000000476837,
        624,
        608,
        605.8999999761581
      ],
      "medianFirstMs": 612.7,
      "medianRepeatedMs": 624
    },
    "inside-a-shot/arrow-left": {
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "keyNote": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0",
      "targetTime": 7.5,
      "firstMs": [
        650.1000000238419,
        672.1000000238419,
        671.8999999761581,
        756.3999999761581,
        594.6000000238419
      ],
      "repeatedMs": [
        617.1999999284744,
        633.2999999523163,
        733.3000000715256,
        617.8999999761581,
        790.5
      ],
      "medianFirstMs": 671.9,
      "medianRepeatedMs": 633.3
    },
    "on-a-transition/arrow-right": {
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "keyNote": "ArrowRight \u2192 seekRelative(+1): one second forward (frame +30 at 30 fps)",
      "targetTime": 0.5,
      "firstMs": [],
      "repeatedMs": [],
      "medianFirstMs": null,
      "medianRepeatedMs": null
    },
    "on-a-transition/arrow-left": {
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "keyNote": "ArrowLeft \u2192 seekRelative(-1): one second back, clamped at 0",
      "targetTime": 0.5,
      "firstMs": [
        543,
        585.6000000238419,
        627.1000000238419,
        616.2000000476837,
        569.2999999523163
      ],
      "repeatedMs": [
        539,
        562.2999999523163,
        563.2999999523163,
        568.3999999761581,
        579.7000000476837
      ],
      "medianFirstMs": 585.6,
      "medianRepeatedMs": 563.3
    }
  },
  "controls": {
    "injectedDelay": {
      "injectDelayMs": 400,
      "plainMs": 733.9000000953674,
      "delayedMs": 940.6000000238419,
      "plain": {
        "inputStartedAt": 174293.19999992847,
        "observedTime": 2,
        "positionReached": true,
        "positionMs": 62.200000047683716,
        "inputToPixelMatchMs": 733.9000000953674,
        "rmse": 0.028812977410349036,
        "wrongRmse": 0.6005859385937298,
        "matched": true
      },
      "delayed": {
        "inputStartedAt": 175789,
        "observedTime": 2,
        "positionReached": true,
        "positionMs": 435,
        "inputToPixelMatchMs": 940.6000000238419,
        "rmse": 0.028812977410349036,
        "wrongRmse": 0.6005859385937298,
        "matched": true
      }
    },
    "ignoredKey": {
      "key": "q",
      "parkTime": 1,
      "parkedAt": 1,
      "inputStartedAt": 177453,
      "observedTime": 1,
      "positionReached": false,
      "positionMs": 2564.399999976158,
      "inputToPixelMatchMs": null,
      "rmse": 0.6005859385937298,
      "wrongRmse": null,
      "matched": false
    }
  },
  "limitations": [
    "inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)",
    "the measured input is a real key press on the editor shell root; the playhead is parked first with the ruler move (unmeasured set-up), so the figure is the key press alone",
    "one arrow press seeks \u00b11 second (seekRelative(\u00b11) in useKeyboardShortcuts.ts), not \u00b11 frame; the plan's intended \u2190/\u2192 = \u00b11 frame with Shift = \u00b11 s and its J/K/L shuttle are not in the code at this base",
    "the unmeasured park is one second from the target, as a real \u00b11 s arrow press requires; where the park and the target share one picture (a still-image clip), the picture cannot change on the press, so that record's move is proved by the position reaching the target frame and the picture check still rejects the wrong reference",
    "the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)",
    "the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it",
    "references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)
- the measured input is a real key press on the editor shell root; the playhead is parked first with the ruler move (unmeasured set-up), so the figure is the key press alone
- one arrow press seeks ±1 second (seekRelative(±1) in useKeyboardShortcuts.ts), not ±1 frame; the plan's intended ←/→ = ±1 frame with Shift = ±1 s and its J/K/L shuttle are not in the code at this base
- the unmeasured park is one second from the target, as a real ±1 s arrow press requires; where the park and the target share one picture (a still-image clip), the picture cannot change on the press, so that record's move is proved by the position reaching the target frame and the picture check still rejects the wrong reference
- the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)
- the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it
- references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/tf21/`](raw/tf21/)

## tf22

**TF-2.2 preview click** — card TF-2.2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf22-preview-click.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.10 2.39 1.91 2/169 2077756`
- start (UTC): 2026-12-30T17:53:54Z  ·  exit: 0
- **elapsed (wall):** 3:27.74  ·  **processor time (user+sys):** 123.97 s (user 105.14 + sys 18.83)  ·  CPU%: 59%
- kind: ``  ·  runs: 5

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2.2 preview click",
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "project": {
    "id": "demo-project-id",
    "timeline": "demo-timeline",
    "note": "the small several-clip control"
  },
  "control": {
    "measured": "the preview pane's own fullscreen transport scrubber/thumb (PreviewTransport.tsx:322-363), reached by the transport's Full screen button: the preview-carried pointer-to-time path at this base",
    "normalPane": "no click-to-seek: PreviewPanel.tsx:159 only sets context/inspector target and clears selection",
    "fullscreenPicture": "a click on the picture plays or pauses (RemotionPreview.tsx:830-838), which is why every press is aimed at the scrubber's thumb and guarded by elementFromPoint"
  },
  "fps": 30,
  "runs": 5,
  "imageThreshold": 0.25,
  "records": [
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 47857.799999952316,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1687.5,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 0,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 49965.60000002384,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1445.1999999284744,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 53537.199999928474,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1928.4000000953674,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 1,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 55875.799999952316,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1533.5,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 59416.5,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 6,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1684.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 2,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 61711.699999928474,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1425,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 65379,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 2034.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 3,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 67956.29999995232,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1445.8000000715256,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "first",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 71374.79999995232,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 9,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1682,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "not-yet-loaded",
      "phase": "repeated",
      "run": 4,
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "inputStartedAt": 73619.79999995232,
      "targetFrame": 210,
      "frame": 210,
      "drawnFrame": null,
      "observedTime": 2.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1641.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 77286.10000002384,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 7,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1547.5999999046326,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 0,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 79250.19999992847,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 5,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1295.8000000715256,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 82752.29999995232,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 13,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1650.2000000476837,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 1,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 84801.60000002384,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 6,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1382.5999999046326,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 88241.39999997616,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 8,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1609,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 2,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 90212.19999992847,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1320.3000000715256,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 93800.89999997616,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 13,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1745.3999999761581,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 3,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 96010.10000002384,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1348.6999999284744,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "first",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 99634.79999995232,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 7,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1586.6000000238419,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "inside-a-clip",
      "phase": "repeated",
      "run": 4,
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "inputStartedAt": 101618.19999992847,
      "targetFrame": 30,
      "frame": 30,
      "drawnFrame": 45,
      "observedTime": 5.5,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1274.6000000238419,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 104877.39999997616,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1661.2999999523163,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 0,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 106915.5,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1485.1999999284744,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 110407,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1777.6999999284744,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 1,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 112542.60000002384,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1550,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 116167.79999995232,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 31,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1805.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 2,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 118424.79999995232,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 2,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1436.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 121845.29999995232,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 5,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1760.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 3,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 124040.39999997616,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1510.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "first",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 127570.89999997616,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1613.2000000476837,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-cut",
      "phase": "repeated",
      "run": 4,
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "inputStartedAt": 129703.89999997616,
      "targetFrame": 195,
      "frame": 195,
      "drawnFrame": null,
      "observedTime": 2.3666666666666667,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1468.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 133175.89999997616,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 17,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1686.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 0,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 135275.60000002384,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 9,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1530,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 138838.89999997616,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1738.5,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 1,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 140986.89999997616,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1609.8999999761581,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 144713.69999992847,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1655.8000000715256,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 2,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 146774.79999995232,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 4,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1560.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 150344.89999997616,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1658.2000000476837,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 3,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 152397.19999992847,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1451.8000000715256,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "first",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 156274.89999997616,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1609.6000000238419,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "inside-a-shot",
      "phase": "repeated",
      "run": 4,
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "inputStartedAt": 158382.5,
      "targetFrame": 225,
      "frame": 225,
      "drawnFrame": null,
      "observedTime": 2.6333333333333333,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 0,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1469.1999999284744,
      "rmse": 0.0487172578688774,
      "wrongRmse": 0.6022097326732387,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 161996.29999995232,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 7,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1567.3999999761581,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 0,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 163958.19999992847,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1303,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 167388.89999997616,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 8,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1679.6000000238419,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 1,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 169473.10000002384,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 2,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1290,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 173037.5,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 10,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1595.2999999523163,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 2,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 175080.5,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1242.6999999284744,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 178465.79999995232,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": null,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 122,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1665.6000000238419,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 3,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 180559.69999992847,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1273,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "first",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 184020.5,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 7,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1719.8999999761581,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    },
    {
      "kind": "on-a-transition",
      "phase": "repeated",
      "run": 4,
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "inputStartedAt": 186146.89999997616,
      "targetFrame": 15,
      "frame": 15,
      "drawnFrame": 45,
      "observedTime": 5.366666666666666,
      "aimSignal": "scrubber-value",
      "dragAttempts": 1,
      "presses": [
        "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
      ],
      "perFrame": 4.5217,
      "geometricPerFrame": 4.5217,
      "playingBefore": false,
      "playingAfter": false,
      "pictureWaitMs": 3,
      "picture": {
        "pictures": 1,
        "visiblePictures": 1,
        "videos": 0,
        "canvases": 1,
        "mediaStates": [
          "img[ready]"
        ],
        "decodedFrames": [
          "true/45"
        ],
        "surfaceBox": [
          902,
          542
        ],
        "loadingPlaceholder": false,
        "seekHold": false
      },
      "captureAttempts": 1,
      "inputToPixelMatchMs": 1237.7000000476837,
      "rmse": 0.017683259412819768,
      "wrongRmse": 0.6035120953786197,
      "matched": true
    }
  ],
  "aim": {
    "signal": "scrubber-value: the control's own frame (`PreviewScrubber` feeds its slider Remotion's `frameupdate`), read back after every attempt and required to equal the target frame before the picture check",
    "beside": "the editor's `data-current-time` is recorded per record as `editorTime` and never used to aim (it trails the drawn frame); the player's own `data-preview-presented-frame` is recorded as `drawnFrame` where its media publishes one",
    "fallback": "current-time-fallback, recorded per record, when the control is not in the DOM"
  },
  "summaryByKind": {
    "not-yet-loaded": {
      "note": "a region whose image has not been fetched yet; run first, before any other seek, so its first run is genuinely cold",
      "targetTime": 7,
      "firstMs": [
        1687.5,
        1928.4000000953674,
        1684.6000000238419,
        2034.6000000238419,
        1682
      ],
      "repeatedMs": [
        1445.1999999284744,
        1533.5,
        1425,
        1445.8000000715256,
        1641.6000000238419
      ],
      "medianFirstMs": 1687.5,
      "medianRepeatedMs": 1445.8,
      "medianPictureWaitMs": 3.5,
      "maxPictureWaitMs": 9,
      "capturesRetried": 0
    },
    "inside-a-clip": {
      "note": "strictly inside the hero image clip (V1, [0,4)), clear of every edge",
      "targetTime": 1,
      "firstMs": [
        1547.5999999046326,
        1650.2000000476837,
        1609,
        1745.3999999761581,
        1586.6000000238419
      ],
      "repeatedMs": [
        1295.8000000715256,
        1382.5999999046326,
        1320.3000000715256,
        1348.6999999284744,
        1274.6000000238419
      ],
      "medianFirstMs": 1609,
      "medianRepeatedMs": 1320.3,
      "medianPictureWaitMs": 6.5,
      "maxPictureWaitMs": 13,
      "capturesRetried": 0
    },
    "on-a-cut": {
      "note": "exactly the title\u2192detail clip boundary (frame 195), where two clips abut",
      "targetTime": 6.5,
      "firstMs": [
        1661.2999999523163,
        1777.6999999284744,
        1805.6000000238419,
        1760.8999999761581,
        1613.2000000476837
      ],
      "repeatedMs": [
        1485.1999999284744,
        1550,
        1436.8999999761581,
        1510.8999999761581,
        1468.8999999761581
      ],
      "medianFirstMs": 1760.9,
      "medianRepeatedMs": 1485.2,
      "medianPictureWaitMs": 3.5,
      "maxPictureWaitMs": 31,
      "capturesRetried": 0
    },
    "inside-a-shot": {
      "note": "inside the detail image clip (V1, [6.5,10.5)); the control carries no nested shot, so this is the representative media position",
      "targetTime": 7.5,
      "firstMs": [
        1686.8999999761581,
        1738.5,
        1655.8000000715256,
        1658.2000000476837,
        1609.6000000238419
      ],
      "repeatedMs": [
        1530,
        1609.8999999761581,
        1560.6000000238419,
        1451.8000000715256,
        1469.1999999284744
      ],
      "medianFirstMs": 1658.2,
      "medianRepeatedMs": 1530,
      "medianPictureWaitMs": 3,
      "maxPictureWaitMs": 17,
      "capturesRetried": 0
    },
    "on-a-transition": {
      "note": "the point just before the V2 clip cuts in over V1; the control carries no crossfade element",
      "targetTime": 0.5,
      "firstMs": [
        1567.3999999761581,
        1679.6000000238419,
        1595.2999999523163,
        1665.6000000238419,
        1719.8999999761581
      ],
      "repeatedMs": [
        1303,
        1290,
        1242.6999999284744,
        1273,
        1237.7000000476837
      ],
      "medianFirstMs": 1665.6,
      "medianRepeatedMs": 1273,
      "medianPictureWaitMs": 5,
      "maxPictureWaitMs": 122,
      "capturesRetried": 0
    }
  },
  "controls": {
    "injectedDelay": {
      "injectDelayMs": 400,
      "plainMs": 1547.0999999046326,
      "delayedMs": 1900.3000000715256,
      "plain": {
        "inputStartedAt": 189507.10000002384,
        "targetFrame": 30,
        "frame": 30,
        "drawnFrame": 45,
        "observedTime": 5.5,
        "aimSignal": "scrubber-value",
        "dragAttempts": 1,
        "presses": [
          "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
        ],
        "perFrame": 4.5217,
        "geometricPerFrame": 4.5217,
        "playingBefore": false,
        "playingAfter": false,
        "pictureWaitMs": 5,
        "picture": {
          "pictures": 1,
          "visiblePictures": 1,
          "videos": 0,
          "canvases": 1,
          "mediaStates": [
            "img[ready]"
          ],
          "decodedFrames": [
            "true/45"
          ],
          "surfaceBox": [
            902,
            542
          ],
          "loadingPlaceholder": false,
          "seekHold": false
        },
        "captureAttempts": 1,
        "inputToPixelMatchMs": 1547.0999999046326,
        "rmse": 0.017683259412819768,
        "wrongRmse": 0.6035120953786197,
        "matched": true
      },
      "delayed": {
        "inputStartedAt": 193329.69999992847,
        "targetFrame": 30,
        "frame": 30,
        "drawnFrame": null,
        "observedTime": 5.5,
        "aimSignal": "scrubber-value",
        "dragAttempts": 1,
        "presses": [
          "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
        ],
        "perFrame": 4.5217,
        "geometricPerFrame": 4.5217,
        "playingBefore": false,
        "playingAfter": false,
        "pictureWaitMs": 5,
        "picture": {
          "pictures": 1,
          "visiblePictures": 1,
          "videos": 0,
          "canvases": 1,
          "mediaStates": [
            "img[ready]"
          ],
          "decodedFrames": [
            "true/45"
          ],
          "surfaceBox": [
            902,
            542
          ],
          "loadingPlaceholder": false,
          "seekHold": false
        },
        "captureAttempts": 1,
        "inputToPixelMatchMs": 1900.3000000715256,
        "rmse": 0.017683259412819768,
        "wrongRmse": 0.6035120953786197,
        "matched": true
      }
    },
    "unchanged": {
      "aMs": 1668,
      "bMs": 1391.9000000953674,
      "runA": {
        "inputStartedAt": 197386.29999995232,
        "targetFrame": 30,
        "frame": 30,
        "drawnFrame": null,
        "observedTime": 5.5,
        "aimSignal": "scrubber-value",
        "dragAttempts": 1,
        "presses": [
          "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
        ],
        "perFrame": 4.5217,
        "geometricPerFrame": 4.5217,
        "playingBefore": false,
        "playingAfter": false,
        "pictureWaitMs": 114,
        "picture": {
          "pictures": 1,
          "visiblePictures": 1,
          "videos": 0,
          "canvases": 1,
          "mediaStates": [
            "img[ready]"
          ],
          "decodedFrames": [
            "true/45"
          ],
          "surfaceBox": [
            902,
            542
          ],
          "loadingPlaceholder": false,
          "seekHold": false
        },
        "captureAttempts": 1,
        "inputToPixelMatchMs": 1668,
        "rmse": 0.017683259412819768,
        "wrongRmse": 0.6035120953786197,
        "matched": true
      },
      "runB": {
        "inputStartedAt": 201240.19999992847,
        "targetFrame": 30,
        "frame": 30,
        "drawnFrame": 45,
        "observedTime": 5.5,
        "aimSignal": "scrubber-value",
        "dragAttempts": 1,
        "presses": [
          "div.h-3.w-3.rounded-full.bg-[var(--video-editor-stage-fg)].shadow-[0_1px_3px_rgb(0_0_0/0.35)].outline-none.transition-opacity.duration-150.focus-visible:ring-2.focus-visible:ring-[color:var(--video-editor-stage-handle-border)].opacity-0.group-hover/stage-slider:opacity-100.group-focus-within/stage-slider:opacity-100.group-data-[dragging]/stage-slider:opacity-100 < div.relative.h-[3px].w-full.rounded-full.bg-[var(--video-editor-stage-ghost-border)].shadow-[0_1px_1px_rgb(0_0_0/0.25)].transition-[height].duration-150.group-hover/stage-slider:h-[5px].group-data-[dragging]/stage-slider:h-[5px] < div.flex.h-full.w-full.cursor-pointer.items-center < div.group/stage-slider.pointer-events-auto.relative.flex.touch-none.select-none.items-center.h-5.min-w-0.flex-1"
        ],
        "perFrame": 4.5217,
        "geometricPerFrame": 4.5217,
        "playingBefore": false,
        "playingAfter": false,
        "pictureWaitMs": 4,
        "picture": {
          "pictures": 1,
          "visiblePictures": 1,
          "videos": 0,
          "canvases": 1,
          "mediaStates": [
            "img[ready]"
          ],
          "decodedFrames": [
            "true/45"
          ],
          "surfaceBox": [
            902,
            542
          ],
          "loadingPlaceholder": false,
          "seekHold": false
        },
        "captureAttempts": 1,
        "inputToPixelMatchMs": 1391.9000000953674,
        "rmse": 0.017683259412819768,
        "wrongRmse": 0.6035120953786197,
        "matched": true
      }
    }
  },
  "limitations": [
    "the input measured is the preview pane's own fullscreen transport scrubber, not a click on the picture: at this base the normal pane has no click-to-seek (PreviewPanel.tsx:159 only sets context/inspector target and clears selection) and a click on the fullscreen picture plays or pauses (RemotionPreview.tsx:830-838), so the scrubber's thumb is the preview's pointer-to-time path",
    "inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)",
    "the player can briefly replace the picture while it catches up with a seek (Remotion's loading placeholder) or hold the previous one over the stage (the paused-seek hold, usePausedSeekHold.ts); the probe waits those out, records the wait as pictureWaitMs, and never photographs the hold, so the figure includes the wait and the pixel check still sees only the frame the player drew",
    "the normal preview pane has no click-to-seek (PreviewPanel.tsx:159 clears selection only); the measured control is the preview pane's fullscreen scrubber (PreviewTransport.tsx:322-363), reached through the transport's Full screen button",
    "the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)",
    "the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it",
    "references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- the input measured is the preview pane's own fullscreen transport scrubber, not a click on the picture: at this base the normal pane has no click-to-seek (PreviewPanel.tsx:159 only sets context/inspector target and clears selection) and a click on the fullscreen picture plays or pauses (RemotionPreview.tsx:830-838), so the scrubber's thumb is the preview's pointer-to-time path
- inputToPixelMatchMs is an upper bound: the probe polls every 100 ms (the source probe's cadence)
- the player can briefly replace the picture while it catches up with a seek (Remotion's loading placeholder) or hold the previous one over the stage (the paused-seek hold, usePausedSeekHold.ts); the probe waits those out, records the wait as pictureWaitMs, and never photographs the hold, so the figure includes the wait and the pixel check still sees only the frame the player drew
- the normal preview pane has no click-to-seek (PreviewPanel.tsx:159 clears selection only); the measured control is the preview pane's fullscreen scrubber (PreviewTransport.tsx:322-363), reached through the transport's Full screen button
- the control is the seeded demo timeline; it carries no nested shot and no crossfade element, so those two kinds are exercised at the nearest representative media position (see each record's note)
- the preview is image-only here: the demo's V2 clip is H.264, which Playwright's bundled Chromium cannot decode, so no target lands on it
- references are decoded and compared with ffmpeg + a pure-JS RMSE; ImageMagick is not installed by focused-proof.yml
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/tf22/`](raw/tf22/)

## open

**TF-2 open (time to usable / time to quiet)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-open.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `1.53 2.25 1.28 1/192 2021074`
- start (UTC): 2026-12-30T16:37:57Z  ·  exit: 0
- **elapsed (wall):** 3:59.59  ·  **processor time (user+sys):** 171.50 s (user 138.20 + sys 33.30)  ·  CPU%: 71%
- kind: ``  ·  runs: 5

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 open",
  "scenario": {
    "id": "open",
    "title": "Open \u2014 until it can be used, and until the editor is quiet",
    "kind": "measure",
    "measures": [
      "time to usable: navigation \u2192 the Render control is usable",
      "time to quiet: usable \u2192 no DOM mutation and no in-flight request for the quiet window"
    ]
  },
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "quietWindowMs": 750,
  "pollMs": 50,
  "runs": 5,
  "records": [
    {
      "run": 0,
      "phase": "open",
      "timeToUsableMs": 12977,
      "timeToQuietMs": 2022,
      "quietMutations": 109,
      "quietRequests": 13
    },
    {
      "run": 1,
      "phase": "open",
      "timeToUsableMs": 13242,
      "timeToQuietMs": 2324,
      "quietMutations": 109,
      "quietRequests": 13
    },
    {
      "run": 2,
      "phase": "open",
      "timeToUsableMs": 13541,
      "timeToQuietMs": 2174,
      "quietMutations": 109,
      "quietRequests": 11
    },
    {
      "run": 3,
      "phase": "open",
      "timeToUsableMs": 13762,
      "timeToQuietMs": 1591,
      "quietMutations": 36,
      "quietRequests": 7
    },
    {
      "run": 4,
      "phase": "open",
      "timeToUsableMs": 13021,
      "timeToQuietMs": 2060,
      "quietMutations": 86,
      "quietRequests": 6
    }
  ],
  "summary": {
    "medianUsableMs": 13242,
    "medianQuietMs": 2060,
    "usableSpreadMs": 785,
    "quietSpreadMs": 733
  },
  "controls": {
    "injectedBusy": {
      "injectBusyMs": 4000,
      "base": {
        "timeToUsableMs": 12759,
        "timeToQuietMs": 2241,
        "quietMutations": 109,
        "quietRequests": 9
      },
      "busy": {
        "timeToUsableMs": 13265,
        "timeToQuietMs": 4771,
        "quietMutations": 336,
        "quietRequests": 15
      }
    },
    "unchanged": {
      "runs": [
        {
          "timeToUsableMs": 12670,
          "timeToQuietMs": 2011,
          "quietMutations": 109,
          "quietRequests": 12
        },
        {
          "timeToUsableMs": 12291,
          "timeToQuietMs": 2485,
          "quietMutations": 109,
          "quietRequests": 26
        },
        {
          "timeToUsableMs": 12211,
          "timeToQuietMs": 2315,
          "quietMutations": 109,
          "quietRequests": 20
        }
      ],
      "medianUsableMs": 12291,
      "medianQuietMs": 2315,
      "usableSpreadMs": 459,
      "quietSpreadMs": 474,
      "closestUsable": {
        "a": 12291,
        "b": 12211,
        "delta": 80
      },
      "closestQuiet": {
        "a": 2485,
        "b": 2315,
        "delta": 170
      },
      "quietBandMs": 1157.5
    }
  },
  "limitations": [
    "time to usable is measured from document start to the Render control being usable; time to quiet is measured from that moment, so the two figures do not overlap",
    "both figures are upper bounds at the poll cadence (50 ms): a mutation or request is seen at most one poll late",
    "the quiet window (750 ms) is a measuring choice, not an app contract: it defines \"stopped changing\", and is stated so a reader can re-derive the figure",
    "the first navigations after the dev server compiles are warm-up and are not part of the five measured runs; the spread guards are stated as a floor and a fraction of the median rather than an absolute band (usable: max(2000 ms, 35%); quiet: max(1000 ms, 50%)) because the quiet figure is the editor\u2019s own settle tail and varies run to run on a shared runner \u2014 the hosted venue\u2019s two unchanged control runs read 1453 ms and 2879 ms apart",
    "documents, workers and the ServiceWorker are not counted; only the editor page\u2019s DOM mutations and the page\u2019s own requests are"
  ]
}
```

**What this does not cover (from the manifest):**
- time to usable is measured from document start to the Render control being usable; time to quiet is measured from that moment, so the two figures do not overlap
- both figures are upper bounds at the poll cadence (50 ms): a mutation or request is seen at most one poll late
- the quiet window (750 ms) is a measuring choice, not an app contract: it defines "stopped changing", and is stated so a reader can re-derive the figure
- the first navigations after the dev server compiles are warm-up and are not part of the five measured runs; the spread guards are stated as a floor and a fraction of the median rather than an absolute band (usable: max(2000 ms, 35%); quiet: max(1000 ms, 50%)) because the quiet figure is the editor’s own settle tail and varies run to run on a shared runner — the hosted venue’s two unchanged control runs read 1453 ms and 2879 ms apart
- documents, workers and the ServiceWorker are not counted; only the editor page’s DOM mutations and the page’s own requests are

Raw output: [`raw/open/`](raw/open/)

## play

**TF-2 play (delay to start / holds / sound-picture stand-in)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-play.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `3.23 1.92 0.85 1/200 2019978`
- start (UTC): 2026-12-30T16:33:47Z  ·  exit: 0
- **elapsed (wall):** 2:09.00  ·  **processor time (user+sys):** 27.44 s (user 22.34 + sys 5.10)  ·  CPU%: 21%
- kind: `measure`  ·  runs: 5
- measures: delay to start: pressing Play → the picture advances to the next frame; holds over ten seconds: position advances monotonically for ≥10 s at ≈1×

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 play",
  "scenario": {
    "id": "play",
    "title": "Play \u2014 delay to start; holds over ten seconds; the sound/picture offset across a cut",
    "kind": "measure",
    "measures": [
      "delay to start: pressing Play \u2192 the picture advances to the next frame",
      "holds over ten seconds: position advances monotonically for \u226510 s at \u22481\u00d7"
    ],
    "standInFor": [
      "the sound/picture offset across a cut: the seeded control carries no audio clip, and this venue has no audio sink, so the offset is proved as a stand-in (see the manifest entry)"
    ],
    "handler": "src/tools/video-editor/components/PreviewPanel/PreviewTransport.tsx (Play button) \u2192 RemotionPreview player"
  },
  "kind": "measure",
  "measures": [
    "delay to start: pressing Play \u2192 the picture advances to the next frame",
    "holds over ten seconds: position advances monotonically for \u226510 s at \u22481\u00d7"
  ],
  "standInFor": [
    "the sound/picture offset across a cut: the seeded control carries no audio clip, and this venue has no audio sink, so the offset is proved as a stand-in (see the manifest entry)"
  ],
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "startTime": 0.5,
    "fps": 30
  },
  "holdMs": 10000,
  "pollMs": 20,
  "sampleMs": 250,
  "runs": 5,
  "records": [
    {
      "run": 0,
      "startTime": 0.5,
      "startFrame": 15,
      "firstAdvanceFrame": 16,
      "delayToStartMs": 672.3999999761581,
      "reachedEnd": false,
      "durationSeconds": null,
      "advancedSeconds": 1.1,
      "wallSeconds": 1.113,
      "rate": 0.988,
      "monotonic": true,
      "backwardCount": 0,
      "samples": 37
    },
    {
      "run": 1,
      "startTime": 0.5,
      "startFrame": 15,
      "firstAdvanceFrame": 16,
      "delayToStartMs": 630.1000000238419,
      "reachedEnd": false,
      "durationSeconds": null,
      "advancedSeconds": 1.067,
      "wallSeconds": 1.051,
      "rate": 1.015,
      "monotonic": true,
      "backwardCount": 0,
      "samples": 37
    },
    {
      "run": 2,
      "startTime": 0.5,
      "startFrame": 15,
      "firstAdvanceFrame": 16,
      "delayToStartMs": 573.8000000715256,
      "reachedEnd": false,
      "durationSeconds": null,
      "advancedSeconds": 9.867,
      "wallSeconds": 9.891,
      "rate": 0.998,
      "monotonic": true,
      "backwardCount": 0,
      "samples": 37
    },
    {
      "run": 3,
      "startTime": 0.5,
      "startFrame": 15,
      "firstAdvanceFrame": 16,
      "delayToStartMs": 770.3999999761581,
      "reachedEnd": false,
      "durationSeconds": null,
      "advancedSeconds": 9.733,
      "wallSeconds": 9.702,
      "rate": 1.003,
      "monotonic": true,
      "backwardCount": 0,
      "samples": 38
    },
    {
      "run": 4,
      "startTime": 0.5,
      "startFrame": 15,
      "firstAdvanceFrame": 16,
      "delayToStartMs": 722,
      "reachedEnd": false,
      "durationSeconds": null,
      "advancedSeconds": 2.767,
      "wallSeconds": 2.816,
      "rate": 0.983,
      "monotonic": true,
      "backwardCount": 0,
      "samples": 38
    }
  ],
  "summary": {
    "medianDelayToStartMs": 672.4,
    "delaySpreadMs": 196.6,
    "medianRate": 1,
    "rateSpread": 0
  },
  "controls": {
    "noPress": {
      "parked": 0.5,
      "controlMs": 3000,
      "samples": [
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5,
        0.5
      ],
      "advancedSeconds": 0
    }
  },
  "limitations": [
    "delay to start is an upper bound at the poll cadence (20 ms): the first advance is seen at most one poll late",
    "the hold samples the shared clock every 250 ms; \"\u22481\u00d7\" is a band (advanced seconds \u00f7 wall seconds in 0.85\u20131.15), not an equality",
    "the control is the seeded demo timeline (10.5 s); the seeded control carries no audio clip, so the sound/picture offset is a named stand-in, not a measurement",
    "this venue has no audio sink, so no audible-sync figure is produced for any scenario",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- delay to start is an upper bound at the poll cadence (20 ms): the first advance is seen at most one poll late
- the hold samples the shared clock every 250 ms; "≈1×" is a band (advanced seconds ÷ wall seconds in 0.85–1.15), not an equality
- the control is the seeded demo timeline (10.5 s); the seeded control carries no audio clip, so the sound/picture offset is a named stand-in, not a measurement
- this venue has no audio sink, so no audible-sync figure is produced for any scenario
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/play/`](raw/play/)

## tf2-drag

**TF-2 drag (redraws and durations)** — card TF-2.

- astrid-app commit: `0e89f06ce`
- scenario file: `tf2-drag.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.58 1.43 0.62 1/206 2019612`
- start (UTC): 2026-12-30T16:32:35Z  ·  exit: 0
- **elapsed (wall):** 1:52.22  ·  **processor time (user+sys):** 25.86 s (user 21.60 + sys 4.26)  ·  CPU%: 23%
- kind: `measure`  ·  runs: 5
- measures: redraws: React commits during a clip drag (the shared redraw counter); duration: the gesture’s wall time and the time to settle after release

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 drag",
  "scenario": {
    "id": "drag",
    "title": "Drag \u2014 redraws and their durations",
    "kind": "measure",
    "measures": [
      "redraws: React commits during a clip drag (the shared redraw counter)",
      "duration: the gesture\u2019s wall time and the time to settle after release"
    ],
    "handler": "scripts/save-loop/edits.mjs gesture (clip drag), rendered by src/tools/video-editor/components/TimelineEditor/ClipAction.tsx"
  },
  "kind": "measure",
  "measures": [
    "redraws: React commits during a clip drag (the shared redraw counter)",
    "duration: the gesture\u2019s wall time and the time to settle after release"
  ],
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "clip": "clip-hero",
    "dragPx": 120
  },
  "runs": 5,
  "records": [
    {
      "from": {
        "x": 221,
        "y": 701.84375
      },
      "to": {
        "x": 341,
        "y": 701.84375
      },
      "pressTries": [
        {
          "x": 221,
          "y": 701.84375,
          "onClip": true
        }
      ],
      "gestureMs": 1508,
      "settleMs": 2338,
      "movedPx": 120.5,
      "requestedPx": 120,
      "commits": 58,
      "commitsPerSec": 33.24,
      "rendersTotal": 9617,
      "renderMsTotal": 780.3,
      "rendersPerCommit": {
        "p50": 141,
        "p90": 332,
        "max": 622
      },
      "secs": 1.7,
      "run": 0,
      "restored": {
        "restored": true,
        "closes": [
          {
            "dx": -120.5,
            "movedBy": -120.5
          }
        ],
        "residualPx": 0
      }
    },
    {
      "from": {
        "x": 221,
        "y": 809.84375
      },
      "to": {
        "x": 341,
        "y": 809.84375
      },
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "gestureMs": 1376,
      "settleMs": 1913,
      "movedPx": 120.5,
      "requestedPx": 120,
      "commits": 31,
      "commitsPerSec": 20.38,
      "rendersTotal": 8664,
      "renderMsTotal": 595.8,
      "rendersPerCommit": {
        "p50": 166,
        "p90": 581,
        "max": 670
      },
      "secs": 1.5,
      "run": 1,
      "restored": {
        "restored": true,
        "closes": [
          {
            "dx": -120.5,
            "movedBy": -120.5
          }
        ],
        "residualPx": 0
      }
    },
    {
      "from": {
        "x": 221,
        "y": 809.84375
      },
      "to": {
        "x": 341,
        "y": 809.84375
      },
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "gestureMs": 1493,
      "settleMs": 2196,
      "movedPx": 120.5,
      "requestedPx": 120,
      "commits": 35,
      "commitsPerSec": 20.61,
      "rendersTotal": 10589,
      "renderMsTotal": 703.2,
      "rendersPerCommit": {
        "p50": 183,
        "p90": 622,
        "max": 726
      },
      "secs": 1.7,
      "run": 2,
      "restored": {
        "restored": true,
        "closes": [
          {
            "dx": -120.5,
            "movedBy": -120.5
          }
        ],
        "residualPx": 0
      }
    },
    {
      "from": {
        "x": 221,
        "y": 809.84375
      },
      "to": {
        "x": 341,
        "y": 809.84375
      },
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "gestureMs": 1106,
      "settleMs": 1705,
      "movedPx": 120.5,
      "requestedPx": 120,
      "commits": 30,
      "commitsPerSec": 23.48,
      "rendersTotal": 8353,
      "renderMsTotal": 497,
      "rendersPerCommit": {
        "p50": 166,
        "p90": 622,
        "max": 670
      },
      "secs": 1.3,
      "run": 3,
      "restored": {
        "restored": true,
        "closes": [
          {
            "dx": -120.5,
            "movedBy": -120.5
          }
        ],
        "residualPx": 0
      }
    },
    {
      "from": {
        "x": 221,
        "y": 809.84375
      },
      "to": {
        "x": 341,
        "y": 809.84375
      },
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "gestureMs": 2041,
      "settleMs": 2587,
      "movedPx": 120.5,
      "requestedPx": 120,
      "commits": 40,
      "commitsPerSec": 18.29,
      "rendersTotal": 12707,
      "renderMsTotal": 926.2,
      "rendersPerCommit": {
        "p50": 398,
        "p90": 626,
        "max": 739
      },
      "secs": 2.2,
      "run": 4,
      "restored": {
        "restored": true,
        "closes": [
          {
            "dx": -120.5,
            "movedBy": -120.5
          }
        ],
        "residualPx": 0
      }
    }
  ],
  "summary": {
    "medianCommits": 35,
    "commitsSpread": 28,
    "medianGestureMs": 1493,
    "gestureSpreadMs": 935,
    "medianSettleMs": 2196,
    "settleSpreadMs": 882
  },
  "controls": {
    "moved": {
      "movedPx": 120.5,
      "requestedPx": 120
    },
    "counterOff": {
      "commits": 0
    }
  },
  "limitations": [
    "the gesture is `dragFrom` (press, one interpolated move per animation frame, release) from a point `pressPointOnClip` verified is on the clip; the commit count depends on how many pointer moves that gesture makes",
    "the redraw count is React commits over the counter's window (start \u2192 stop), a React-DevTools-hook count, not frames painted",
    "settle is \"the dragged box stopped changing for 200 ms\", an observable proxy for the editor going quiet, not an app contract",
    "the control is the seeded demo timeline; the drag carries the hero clip 120 px along its row and is put back between runs by measurement, because this venue's Runtime refuses every commit and the App's own undo is therefore a no-op here",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- the gesture is `dragFrom` (press, one interpolated move per animation frame, release) from a point `pressPointOnClip` verified is on the clip; the commit count depends on how many pointer moves that gesture makes
- the redraw count is React commits over the counter's window (start → stop), a React-DevTools-hook count, not frames painted
- settle is "the dragged box stopped changing for 200 ms", an observable proxy for the editor going quiet, not an app contract
- the control is the seeded demo timeline; the drag carries the hero clip 120 px along its row and is put back between runs by measurement, because this venue's Runtime refuses every commit and the App's own undo is therefore a no-op here
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/tf2-drag/`](raw/tf2-drag/)

## zoom-scroll

**TF-2 zoom and scroll (redraws)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-zoom-scroll.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.58 1.43 0.62 6/205 2019652`
- start (UTC): 2026-12-30T16:32:36Z  ·  exit: 0
- **elapsed (wall):** 1:10.33  ·  **processor time (user+sys):** 21.89 s (user 18.13 + sys 3.76)  ·  CPU%: 31%
- kind: `measure`  ·  runs: 5
- measures: redraws: React commits across a zoom in/out and a timeline scroll; duration: the gesture’s wall time and the time to settle after it

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 zoom-scroll",
  "scenario": {
    "id": "zoom-scroll",
    "title": "Zoom / scroll \u2014 redraws",
    "kind": "measure",
    "measures": [
      "redraws: React commits across a zoom in/out and a timeline scroll",
      "duration: the gesture\u2019s wall time and the time to settle after it"
    ],
    "handler": "src/tools/video-editor/components/TimelineEditorShellToolbar.tsx (Zoom in/out timeline) + the timeline scroll container"
  },
  "kind": "measure",
  "measures": [
    "redraws: React commits across a zoom in/out and a timeline scroll",
    "duration: the gesture\u2019s wall time and the time to settle after it"
  ],
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "scrollPx": 320
  },
  "runs": 5,
  "zoomRecords": [
    {
      "run": 0,
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 12,
      "rendersTotal": 1534,
      "renderMsTotal": 135.8
    },
    {
      "run": 1,
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 10,
      "rendersTotal": 1522,
      "renderMsTotal": 141.6
    },
    {
      "run": 2,
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 20,
      "rendersTotal": 4702,
      "renderMsTotal": 314.9
    },
    {
      "run": 3,
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 11,
      "rendersTotal": 1522,
      "renderMsTotal": 119.5
    },
    {
      "run": 4,
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 11,
      "rendersTotal": 1523,
      "renderMsTotal": 145.1
    }
  ],
  "scrollRecords": [
    {
      "run": 0,
      "scrollLeftBefore": 0,
      "scrollLeftAfter": 320,
      "target": 320,
      "commits": 3,
      "rendersTotal": 117,
      "renderMsTotal": 5
    },
    {
      "run": 1,
      "scrollLeftBefore": 0,
      "scrollLeftAfter": 320,
      "target": 320,
      "commits": 3,
      "rendersTotal": 117,
      "renderMsTotal": 11.5
    },
    {
      "run": 2,
      "scrollLeftBefore": 0,
      "scrollLeftAfter": 320,
      "target": 320,
      "commits": 3,
      "rendersTotal": 117,
      "renderMsTotal": 5.2
    },
    {
      "run": 3,
      "scrollLeftBefore": 0,
      "scrollLeftAfter": 320,
      "target": 320,
      "commits": 3,
      "rendersTotal": 117,
      "renderMsTotal": 11.3
    },
    {
      "run": 4,
      "scrollLeftBefore": 0,
      "scrollLeftAfter": 320,
      "target": 320,
      "commits": 2,
      "rendersTotal": 117,
      "renderMsTotal": 5.6
    }
  ],
  "summary": {
    "medianZoomCommits": 11,
    "zoomCommitsSpread": 10,
    "medianScrollCommits": 3,
    "scrollCommitsSpread": 1
  },
  "controls": {
    "scale": {
      "before": 32,
      "mid": 44.8,
      "after": 32,
      "commits": 10,
      "rendersTotal": 1522,
      "renderMsTotal": 129.4
    },
    "counterOff": {
      "commits": 0
    }
  },
  "limitations": [
    "the redraw count is React commits over the counter's window (start \u2192 stop), a React-DevTools-hook count, not frames painted",
    "the zoom's effect is read from the ruler's rendered label geometry (pixels-per-second); the scroll's from the container's own scrollLeft, both the app's own DOM",
    "the scroll fires the container's real `scroll` handler via a dispatched event, matching the pointer-'scroll behaviour the canvas's onScroll owns",
    "the control is the seeded demo timeline; the timeline is zoomed in first (unmeasured) so a measured scroll has room",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- the redraw count is React commits over the counter's window (start → stop), a React-DevTools-hook count, not frames painted
- the zoom's effect is read from the ruler's rendered label geometry (pixels-per-second); the scroll's from the container's own scrollLeft, both the app's own DOM
- the scroll fires the container's real `scroll` handler via a dispatched event, matching the pointer-'scroll behaviour the canvas's onScroll owns
- the control is the seeded demo timeline; the timeline is zoomed in first (unmeasured) so a measured scroll has room
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/zoom-scroll/`](raw/zoom-scroll/)

## add-file

**TF-2 add a file (appear / thumbnail / waveform)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-add-file.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `4.54 3.40 1.97 1/194 2021266`
- start (UTC): 2026-12-30T16:41:57Z  ·  exit: 0
- **elapsed (wall):** 5:57.44  ·  **processor time (user+sys):** 50.25 s (user 42.26 + sys 7.99)  ·  CPU%: 14%
- kind: `conditional`  ·  runs: 5
- measures: until it appears: a real file drop → a new clip on the timeline; until its thumbnail shows: the dropped image’s <img data-loaded> inside its clip; until its waveform shows: the dropped audio’s [data-testid="timeline-audio-waveform"]

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 add-file",
  "scenario": {
    "id": "add-file",
    "title": "Add file \u2014 until it appears; until its thumbnail and waveform show",
    "kind": "conditional",
    "measures": [
      "until it appears: a real file drop \u2192 a new clip on the timeline",
      "until its thumbnail shows: the dropped image\u2019s <img data-loaded> inside its clip",
      "until its waveform shows: the dropped audio\u2019s [data-testid=\"timeline-audio-waveform\"]"
    ],
    "standInFor": [
      "the venue cannot measure a landed drop: the fake Runtime serves no media route, so its fallback answers `GET /v1/projects/demo-project-id/media-selection` with HTTP 404 `not_found` (`src/test/fakeRuntimeRouter.ts`: \"It serves no timeline document\"; its last line is `No fake route for ${url.pathname}`), the dropped file's bytes never arrive, and the App shows its own `uploading-*` placeholder with no thumbnail and no waveform \u2014 the run records that refusal, never a number"
    ],
    "handler": "scripts/save-loop/drops.mjs gesture (dispatchFileDrop) \u2192 the fake Runtime media-import route"
  },
  "kind": "conditional",
  "ranAs": "stand-in",
  "measures": [
    "until it appears: a real file drop \u2192 a new clip on the timeline",
    "until its thumbnail shows: the dropped image\u2019s <img data-loaded> inside its clip",
    "until its waveform shows: the dropped audio\u2019s [data-testid=\"timeline-audio-waveform\"]"
  ],
  "standInFor": [
    "the venue cannot measure a landed drop: the fake Runtime serves no media route, so its fallback answers `GET /v1/projects/demo-project-id/media-selection` with HTTP 404 `not_found` (`src/test/fakeRuntimeRouter.ts`: \"It serves no timeline document\"; its last line is `No fake route for ${url.pathname}`), the dropped file's bytes never arrive, and the App shows its own `uploading-*` placeholder with no thumbnail and no waveform \u2014 the run records that refusal, never a number"
  ],
  "venueProbe": {
    "mediaSelection": {
      "method": "GET",
      "path": "/v1/projects/demo-project-id/media-selection?asset=tf2-probe&generation_id=tf2-probe&variant_id=tf2-probe",
      "status": 404,
      "detail": "No fake route for /v1/projects/demo-project-id/media-selection"
    }
  },
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "image": "tf2-drop.jpg",
    "audio": "tf2-drop.wav"
  },
  "runs": 5,
  "records": [
    {
      "beforeIds": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video"
      ],
      "addedIds": [
        "uploading-1798648967523-tjb9",
        "uploading-1798648967513-omto"
      ],
      "untilAppearsMs": 374.3000000715256,
      "thumbnailClipIds": [],
      "untilThumbnailMs": 30420.5,
      "waveformClipIds": [],
      "untilWaveformMs": 60465.200000047684,
      "run": 0,
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Ab413d74459ce0f8ea10606be2a322e3c3c2bb100a54e61551783d4db2a83310b&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Afa17b6d0dc1e6ca7aed9833b0ceded944644f12b22964f081d7a982427f8ac29&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ],
      "removed": false
    },
    {
      "beforeIds": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798648967513-omto"
      ],
      "addedIds": [
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te"
      ],
      "untilAppearsMs": 293.2999999523163,
      "thumbnailClipIds": [],
      "untilThumbnailMs": 30315.600000023842,
      "waveformClipIds": [],
      "untilWaveformMs": 60344.10000002384,
      "run": 1,
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Ab413d74459ce0f8ea10606be2a322e3c3c2bb100a54e61551783d4db2a83310b&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Afa17b6d0dc1e6ca7aed9833b0ceded944644f12b22964f081d7a982427f8ac29&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ],
      "removed": false
    },
    {
      "beforeIds": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798648967513-omto",
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te"
      ],
      "addedIds": [
        "uploading-1798649089901-qw0d",
        "uploading-1798649089899-cb3b"
      ],
      "untilAppearsMs": 280.39999997615814,
      "thumbnailClipIds": [],
      "untilThumbnailMs": 30287.899999976158,
      "waveformClipIds": [],
      "untilWaveformMs": 60317.5,
      "run": 2,
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Ab413d74459ce0f8ea10606be2a322e3c3c2bb100a54e61551783d4db2a83310b&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Afa17b6d0dc1e6ca7aed9833b0ceded944644f12b22964f081d7a982427f8ac29&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ],
      "removed": false
    },
    {
      "beforeIds": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798648967513-omto",
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te",
        "uploading-1798649089901-qw0d",
        "uploading-1798649089899-cb3b"
      ],
      "addedIds": [
        "uploading-1798649151029-wngu",
        "uploading-1798649151027-gim8"
      ],
      "untilAppearsMs": 196.5,
      "thumbnailClipIds": [],
      "untilThumbnailMs": 30214,
      "waveformClipIds": [],
      "untilWaveformMs": 60251,
      "run": 3,
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Ab413d74459ce0f8ea10606be2a322e3c3c2bb100a54e61551783d4db2a83310b&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Afa17b6d0dc1e6ca7aed9833b0ceded944644f12b22964f081d7a982427f8ac29&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ],
      "removed": false
    },
    {
      "beforeIds": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798649151029-wngu",
        "uploading-1798648967513-omto",
        "uploading-1798649151027-gim8",
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te",
        "uploading-1798649089901-qw0d",
        "uploading-1798649089899-cb3b"
      ],
      "addedIds": [
        "uploading-1798649212204-5wov",
        "uploading-1798649212201-7ics"
      ],
      "untilAppearsMs": 138.40000009536743,
      "thumbnailClipIds": [],
      "untilThumbnailMs": 30144.5,
      "waveformClipIds": [],
      "untilWaveformMs": 60195.10000002384,
      "run": 4,
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Ab413d74459ce0f8ea10606be2a322e3c3c2bb100a54e61551783d4db2a83310b&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "GET",
          "path": "/api/runtime/v1/projects/demo-project-id/media-selection?asset=sha256%3Afa17b6d0dc1e6ca7aed9833b0ceded944644f12b22964f081d7a982427f8ac29&generation_id=generation-import-r3&variant_id=variant-import-r3",
          "status": 404
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ],
      "removed": false
    }
  ],
  "summary": {
    "medianAppearsMs": 280.4,
    "appearsSpreadMs": 235.9,
    "medianThumbnailMs": null,
    "thumbnailSpreadMs": null,
    "medianWaveformMs": null,
    "waveformSpreadMs": null,
    "note": "stand-in: the thumbnail/waveform figures are the poll ceiling (ARRIVE_TIMEOUT_MS), not arrival times; even \"until it appears\" times the App's own optimistic uploading-* placeholder",
    "pollCeilingMs": 30000
  },
  "controls": {
    "noDrop": {
      "before": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798649151029-wngu",
        "uploading-1798649212204-5wov",
        "uploading-1798648967513-omto",
        "uploading-1798649151027-gim8",
        "uploading-1798649212201-7ics",
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te",
        "uploading-1798649089901-qw0d",
        "uploading-1798649089899-cb3b"
      ],
      "after": [
        "clip-hero",
        "clip-title",
        "clip-detail",
        "clip-video",
        "uploading-1798648967523-tjb9",
        "uploading-1798649151029-wngu",
        "uploading-1798649212204-5wov",
        "uploading-1798648967513-omto",
        "uploading-1798649151027-gim8",
        "uploading-1798649212201-7ics",
        "uploading-1798649028734-17vu",
        "uploading-1798649028739-13te",
        "uploading-1798649089901-qw0d",
        "uploading-1798649089899-cb3b"
      ]
    }
  },
  "limitations": [
    "each arrival is measured from the drop, on the page clock, and is an upper bound at the poll cadence (50 ms)",
    "the drop carries one JPEG (public/example-image1.jpg) and one WAV (public/audio-reactive-colour-tone.wav); the App decodes both, so a codec the bundled Chromium lacks would show as a timeout, not a number",
    "the control is the seeded demo timeline; a fresh empty row is added (the toolbar's + Video) so the drop lands clear of the seeded clips, and the drop is undone between runs",
    "the thumbnail figure is the dropped image's own load event (`img[data-loaded]`); the waveform figure is the audio's rendered overlay \u2014 neither is a paint time",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- each arrival is measured from the drop, on the page clock, and is an upper bound at the poll cadence (50 ms)
- the drop carries one JPEG (public/example-image1.jpg) and one WAV (public/audio-reactive-colour-tone.wav); the App decodes both, so a codec the bundled Chromium lacks would show as a timeout, not a number
- the control is the seeded demo timeline; a fresh empty row is added (the toolbar's + Video) so the drop lands clear of the seeded clips, and the drop is undone between runs
- the thumbnail figure is the dropped image's own load event (`img[data-loaded]`); the waveform figure is the audio's rendered overlay — neither is a paint time
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/add-file/`](raw/add-file/)

## undo-redo

**TF-2 undo and redo** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-undo-redo.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.77 2.32 1.15 1/192 2020896`
- start (UTC): 2026-12-30T16:35:56Z  ·  exit: 0
- **elapsed (wall):** 2:01.22  ·  **processor time (user+sys):** 28.49 s (user 23.60 + sys 4.89)  ·  CPU%: 23%
- kind: `conditional`  ·  runs: 5
- measures: undo: an edit, then Ctrl+Z, until the edit is reverted on the timeline; redo: then Ctrl+Shift+Z, until the edit is applied again

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 undo-redo",
  "scenario": {
    "id": "undo-redo",
    "title": "Undo / redo \u2014 until it takes effect",
    "kind": "conditional",
    "measures": [
      "undo: an edit, then Ctrl+Z, until the edit is reverted on the timeline",
      "redo: then Ctrl+Shift+Z, until the edit is applied again"
    ],
    "standInFor": [
      "the venue cannot measure a reversion: the fake Runtime's fixture serves no timeline write, so `POST /v1/projects/demo-project-id/timelines/demo-timeline/commit` is answered HTTP 500 `fake_internal` \"unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit\" \u2014 `src/test/fakeWorkspaceRuntime.ts` throws `unexpected ${method} ${path}` for it (\"legacy timeline writes are retired; submit EditCommands through commitTimeline\") and `tests/e2e/fake-runtime/server.ts` maps a fixture throw to a 500; the App's durable history never settles, its Undo control stays `disabled` (`TimelineEditorShellToolbar.tsx`: `disabled={!chrome.canUndo}`) and Ctrl+Z is a no-op \u2014 the run records that refusal, never a fast reversion"
    ],
    "handler": "src/tools/video-editor/components/TimelineEditorShellToolbar.tsx (Undo/Redo) \u2014 the history layer"
  },
  "kind": "conditional",
  "ranAs": "stand-in",
  "measures": [
    "undo: an edit, then Ctrl+Z, until the edit is reverted on the timeline",
    "redo: then Ctrl+Shift+Z, until the edit is applied again"
  ],
  "standInFor": [
    "the venue cannot measure a reversion: the fake Runtime's fixture serves no timeline write, so `POST /v1/projects/demo-project-id/timelines/demo-timeline/commit` is answered HTTP 500 `fake_internal` \"unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit\" \u2014 `src/test/fakeWorkspaceRuntime.ts` throws `unexpected ${method} ${path}` for it (\"legacy timeline writes are retired; submit EditCommands through commitTimeline\") and `tests/e2e/fake-runtime/server.ts` maps a fixture throw to a 500; the App's durable history never settles, its Undo control stays `disabled` (`TimelineEditorShellToolbar.tsx`: `disabled={!chrome.canUndo}`) and Ctrl+Z is a no-op \u2014 the run records that refusal, never a fast reversion"
  ],
  "venueProbe": {
    "commit": {
      "method": "POST",
      "path": "/v1/projects/demo-project-id/timelines/demo-timeline/commit",
      "status": 500,
      "detail": "unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit"
    }
  },
  "controlsAtStart": {
    "undo": {
      "label": "Undo",
      "title": "Undo",
      "disabled": true
    },
    "redo": {
      "label": "Redo",
      "title": "Redo",
      "disabled": true
    }
  },
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "clip": "clip-hero",
    "dragPx": 140
  },
  "runs": 5,
  "records": [
    {
      "run": 0,
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 701.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8313.700000047684,
      "undoReached": false,
      "untilRedoMs": 89.39999997615814,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      },
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ]
    },
    {
      "run": 1,
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8039.5,
      "undoReached": false,
      "untilRedoMs": 16.799999952316284,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      },
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ]
    },
    {
      "run": 2,
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 862.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8021.399999976158,
      "undoReached": false,
      "untilRedoMs": 23.5,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      },
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ]
    },
    {
      "run": 3,
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 862.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8100.5,
      "undoReached": false,
      "untilRedoMs": 33.60000002384186,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      },
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ]
    },
    {
      "run": 4,
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 809.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8039,
      "undoReached": false,
      "untilRedoMs": 18.199999928474426,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      },
      "kind": "stand-in",
      "venueRefusals": [
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        },
        {
          "method": "POST",
          "path": "/api/runtime/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500
        }
      ]
    }
  ],
  "summary": {
    "medianUndoMs": 8039.5,
    "undoSpreadMs": 292.3,
    "medianRedoMs": 23.5,
    "redoSpreadMs": 72.6,
    "note": "stand-in: the undo figures are the SHOW_TIMEOUT_MS ceiling, not a reversion time \u2014 the App's history never settles while the venue refuses the write; the drag itself is a real measure (movedBy)",
    "showCeilingMs": 8000
  },
  "controls": {
    "direction": {
      "parkedLeft": 157,
      "movedLeft": 296.7,
      "movedBy": 139.7,
      "pressTries": [
        {
          "x": 221,
          "y": 862.84375,
          "onClip": true
        }
      ],
      "dragAttempts": [
        139.7
      ],
      "untilUndoMs": 8067.299999952316,
      "undoReached": false,
      "untilRedoMs": 18.100000023841858,
      "redoReached": true,
      "reset": {
        "restored": true,
        "closes": [
          {
            "dx": -139.7,
            "movedBy": -139.7
          }
        ],
        "residualPx": 0
      }
    }
  },
  "limitations": [
    "undo/redo are measured from the key press on the focused shell root to the dragged clip's own box reaching its target, an upper bound at the poll cadence (50 ms)",
    "the editable observable is one clip's own box (its left edge); a build that reverted the model without repainting the box would read as not reached",
    "undo and redo go through the editor's own bindings (Ctrl+Z / Ctrl+Shift+Z in useKeyboardShortcuts.ts), not the toolbar buttons",
    "the control is the seeded demo timeline; the edit is a clip drag of 140 px along its row, undone between runs",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- undo/redo are measured from the key press on the focused shell root to the dragged clip's own box reaching its target, an upper bound at the poll cadence (50 ms)
- the editable observable is one clip's own box (its left edge); a build that reverted the model without repainting the box would read as not reached
- undo and redo go through the editor's own bindings (Ctrl+Z / Ctrl+Shift+Z in useKeyboardShortcuts.ts), not the toolbar buttons
- the control is the seeded demo timeline; the edit is a clip drag of 140 px along its row, undone between runs
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/undo-redo/`](raw/undo-redo/)

## export

**TF-2 export (first frame / fps, conditional)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-export.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `0.31 1.44 1.56 1/192 2021612`
- start (UTC): 2026-12-30T16:47:54Z  ·  exit: 0
- **elapsed (wall):** 0:51.87  ·  **processor time (user+sys):** 18.57 s (user 15.31 + sys 3.26)  ·  CPU%: 35%
- kind: `conditional`  ·  runs: 5
- measures: until the first frame: pressing Render → the renderer reports its first rendered frame; frames per second: rendered frames ÷ render seconds, from useClientRender.ts’s progress updates

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 export",
  "scenario": {
    "id": "export",
    "title": "Export \u2014 until the first frame; frames per second for the renderer/codec/machine tested",
    "kind": "conditional",
    "measures": [
      "until the first frame: pressing Render \u2192 the renderer reports its first rendered frame",
      "frames per second: rendered frames \u00f7 render seconds, from useClientRender.ts\u2019s progress updates"
    ],
    "standInFor": [
      "when the bundled Chromium exposes no H.264 WebCodecs encoder, the App\u2019s own renderer refuses the format; the run is recorded as a stand-in and the refusal message is quoted, not a silent pass"
    ],
    "handler": "src/tools/video-editor/hooks/useClientRender.ts (renderMediaOnWeb progress) \u2192 TimelineRenderControls.tsx"
  },
  "kind": "conditional",
  "ranAs": "stand-in",
  "measures": [
    "until the first frame: pressing Render \u2192 the renderer reports its first rendered frame",
    "frames per second: rendered frames \u00f7 render seconds, from useClientRender.ts\u2019s progress updates"
  ],
  "standInFor": [
    "when the bundled Chromium exposes no H.264 WebCodecs encoder, the App\u2019s own renderer refuses the format; the run is recorded as a stand-in and the refusal message is quoted, not a silent pass"
  ],
  "venueProbe": {
    "commit": {
      "method": "POST",
      "path": "/v1/projects/demo-project-id/timelines/demo-timeline/commit",
      "status": 500,
      "detail": "unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit"
    }
  },
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline"
  },
  "runs": 5,
  "records": [
    {
      "run": 0,
      "status": "stand-in",
      "kind": "stand-in",
      "reason": "the venue refuses the App's own timeline write: POST /v1/projects/demo-project-id/timelines/demo-timeline/commit \u2192 HTTP 500",
      "control": {
        "found": true,
        "label": "Render",
        "disabled": false,
        "attributes": [],
        "blocker": null
      },
      "refusal": "POST /v1/projects/demo-project-id/timelines/demo-timeline/commit \u2192 HTTP 500: unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit",
      "venueProbe": {
        "commit": {
          "method": "POST",
          "path": "/v1/projects/demo-project-id/timelines/demo-timeline/commit",
          "status": 500,
          "detail": "unexpected POST /v1/projects/demo-project-id/timelines/demo-timeline/commit"
        }
      }
    }
  ],
  "summary": {
    "measured": 0,
    "standIn": 1,
    "indeterminate": 0,
    "medianFps": null,
    "fpsSpread": null
  },
  "limitations": [
    "export is conditional: the App renders only when the bundled Chromium exposes an H.264 WebCodecs encoder; a venue without one records the App's own refusal as a named stand-in, not a number",
    "progress is read from the Render control's own label (whole percent), so \"until the first frame\" is an upper bound at that granularity, and a very short render may report no intermediate percent at all",
    "frames per second is the timeline's own frame count \u00f7 the render's wall seconds, for the renderer, codec and this machine only \u2014 it is not a cross-machine figure",
    "the control is the seeded demo timeline; the renderer is @remotion/web-renderer in the bundled Chromium",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- export is conditional: the App renders only when the bundled Chromium exposes an H.264 WebCodecs encoder; a venue without one records the App's own refusal as a named stand-in, not a number
- progress is read from the Render control's own label (whole percent), so "until the first frame" is an upper bound at that granularity, and a very short render may report no intermediate percent at all
- frames per second is the timeline's own frame count ÷ the render's wall seconds, for the renderer, codec and this machine only — it is not a cross-machine figure
- the control is the seeded demo timeline; the renderer is @remotion/web-renderer in the bundled Chromium
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/export/`](raw/export/)

## memory

**TF-2 memory (ten minutes of editing)** — card TF-2.

- astrid-app commit: `0e89f06cee2006db8aaeaaf63c5efa66012af94e`
- scenario file: `tf2-memory.test.mjs`
- build/launch: dev server (`npm run dev -- --mode test`) + fake Runtime; control project `demo-project-id` / timeline `demo-timeline`
- heavy project: **not exercised** (venue serves dev server + control only)
- machine: `i-0696339a7844f2720`, nproc=2, load at start `2.11 2.34 1.82 2/189 2085222`
- start (UTC): 2026-12-30T18:29:03Z  ·  exit: 0
- **elapsed (wall):** 11:09.04  ·  **processor time (user+sys):** 102.05 s (user 82.62 + sys 19.43)  ·  CPU%: 15%
- kind: `measure`  ·  runs: 
- measures: heap growth across a sustained edit loop of the configured length (default ten minutes); growth pattern: the slope of the JS heap after warm-up, sampled with forced GC

**Manifest (the five raw figures and the controls):**

```json
{
  "card": "TF-2 memory",
  "scenario": {
    "id": "memory",
    "title": "Ten minutes of editing \u2014 whether memory keeps growing",
    "kind": "measure",
    "measures": [
      "heap growth across a sustained edit loop of the configured length (default ten minutes)",
      "growth pattern: the slope of the JS heap after warm-up, sampled with forced GC"
    ],
    "handler": "repeated timeline-space React commits over the edit loop, sampled with CDP Performance.getMetrics"
  },
  "kind": "measure",
  "measures": [
    "heap growth across a sustained edit loop of the configured length (default ten minutes)",
    "growth pattern: the slope of the JS heap after warm-up, sampled with forced GC"
  ],
  "venue": "GitHub-hosted ubuntu-24.04 (focused-proof.yml)",
  "control": {
    "project": "demo-project-id",
    "timeline": "demo-timeline",
    "clip": "clip-hero",
    "dragPx": 40
  },
  "editMs": 600000,
  "sampleMs": 30000,
  "warmupSamples": 2,
  "maxMbPerMin": 8,
  "samples": [
    {
      "ms": 0,
      "heapMb": 73,
      "edits": 0
    },
    {
      "ms": 30169,
      "heapMb": 80.06,
      "edits": 7
    },
    {
      "ms": 61570,
      "heapMb": 83.63,
      "edits": 16
    },
    {
      "ms": 94128,
      "heapMb": 86.94,
      "edits": 25
    },
    {
      "ms": 125893,
      "heapMb": 86.01,
      "edits": 35
    },
    {
      "ms": 158223,
      "heapMb": 90.52,
      "edits": 45
    },
    {
      "ms": 193073,
      "heapMb": 90.67,
      "edits": 54
    },
    {
      "ms": 227634,
      "heapMb": 89.32,
      "edits": 60
    },
    {
      "ms": 261540,
      "heapMb": 90.35,
      "edits": 67
    },
    {
      "ms": 294144,
      "heapMb": 92.02,
      "edits": 75
    },
    {
      "ms": 327380,
      "heapMb": 96.6,
      "edits": 83
    },
    {
      "ms": 361653,
      "heapMb": 92.25,
      "edits": 91
    },
    {
      "ms": 394281,
      "heapMb": 98.94,
      "edits": 98
    },
    {
      "ms": 426452,
      "heapMb": 92.97,
      "edits": 105
    },
    {
      "ms": 459834,
      "heapMb": 93.2,
      "edits": 112
    },
    {
      "ms": 494010,
      "heapMb": 93.71,
      "edits": 119
    },
    {
      "ms": 529146,
      "heapMb": 98.49,
      "edits": 126
    },
    {
      "ms": 560398,
      "heapMb": 94.33,
      "edits": 132
    },
    {
      "ms": 594325,
      "heapMb": 94.42,
      "edits": 139
    },
    {
      "ms": 600286,
      "heapMb": 94.22,
      "edits": 140
    }
  ],
  "summary": {
    "samples": 20,
    "edits": 140,
    "heapSlopeMbPerMin": 1.085,
    "growthMb": 10.59,
    "minHeapMb": 73,
    "medianHeapMb": 92.1,
    "maxHeapMb": 98.94
  },
  "limitations": [
    "memory is the card's single sustained run, not five short ones; the \"stable result\" is the slope across the run's own samples, and this manifest says so",
    "the figure is JSHeapUsedSize after a forced GC (HeapProfiler.collectGarbage), so it is retained heap, not garbage awaiting collection",
    "the edit loop is a net-zero clip drag carried out and back; it keeps the editor committing and the history growing without changing the control",
    "the bound asserted (8 MB/min after 2 warm-up samples) is a stated measuring choice, not an app contract",
    "the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control"
  ]
}
```

**What this does not cover (from the manifest):**
- memory is the card's single sustained run, not five short ones; the "stable result" is the slope across the run's own samples, and this manifest says so
- the figure is JSHeapUsedSize after a forced GC (HeapProfiler.collectGarbage), so it is retained heap, not garbage awaiting collection
- the edit loop is a net-zero clip drag carried out and back; it keeps the editor committing and the history growing without changing the control
- the bound asserted (8 MB/min after 2 warm-up samples) is a stated measuring choice, not an app contract
- the compiled editor and the heavy project are not exercised by this venue (TF-0/TF-3); this is the development server on the control

Raw output: [`raw/memory/`](raw/memory/)

## TF-5 — measured again after the fixes (results)

Card `TF-5` of [Plan 86](../plans/86-the-timeline-feels-fast/plan.md), release 19, lane `timeline-integration`. Records and raw output only: no product code is changed here. Method, host and limits are TF-3's above; what differs is said in each row.

**Three fixtures, one gate (owner, 31 Dec 2026).** (1) the **8-clip, 943 KB legacy inline-world scene with 7 revisions** from [the incident record](../releases/19/evidence/2026-12-31-live-scene-save-failure.md), and its **ref-only equivalent**; (2) the **ordinary 300- and 616-clip workload at history depths 3, 30 and 300** (Plan 77 / SC-63). One file, `scripts/perf/tf5-fixtures.test.mjs`, drives every one of them under concurrent polls of the App's own read routes and real file-drop imports.

- **App tree under test.** `banodoco/astrid-app:task/86/TF-5-fixtures` @ `bed34630d1c06da13f9f05b525c2326c16d744ea`, cut from `release/19/plan-86@3706eca0d9ae8000afcf9d2908ec98230c2e87e4`; merged `--no-ff` onto that branch as `cf0ca6aa9a4574084ee9c68c3d5a49e1c8d4a173`, whose tree is byte-identical (`434a136d28cc08495c88a04393a27ae044c464f3`).
- **Hosted gate.** `Focused proof` [`53084005302`](https://github.com/banodoco/astrid-app/actions/runs/53084005302) on `bed34630d` — `SUCCESS`.
- **Host.** AWS EC2 `i-0696339a7844f2720`, `nproc` = 2, Ubuntu 24.04, Node v22.24.0, one gate at a time. The figures are this host with whatever else is running on it, so they compare between this gate's own runs and with TF-3's, and are not a claim about an idle machine.
- **Runs.** The two scene fixtures were driven **five runs each** (the card's own method). The six heavy fixtures were driven **once each**, as ruling [`R19-TI-86-TF5-HONEST-CLOSE-AND-R-PROCEED`](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8272817291) directs, so the same venue is not re-run chasing a better number.

### Scene fixtures — five runs each

Gate: `TF5_RUNS=5 TF5_SEEDS=tf5-scene-inline,tf5-scene-ref node --test scripts/perf/tf5-fixtures.test.mjs` — **3 tests / 3 pass / 0 fail, exit 0, 364,041 ms**. [Raw](raw/tf5/scene-5run.out).

| fixture | usable (median) | quiet (median) | seek (median) | history walk | rig | edit on the wire |
| --- | --- | --- | --- | --- | --- | --- |
| `tf5-scene-inline` | **13,324 ms** | **2,797 ms** | **87 ms** (5/5 reached) | 7 commits / 7 revisions of 7, complete | 172 polls (0 failed, median 13 ms), 43 real imports (0 failed) | 1 of 5 runs (4,483 B, under the 1 MiB ceiling); the rest `not-saved` / save bar `refused` |
| `tf5-scene-ref` | **13,133 ms** | **2,587 ms** | **83 ms** (5/5) | 7 / 7 of 7, complete | 200 polls (0 failed), 50 imports (0 failed) | 0 of 5 (`not-saved`) |

### Heavy fixtures — 300 and 616 clips at depths 3, 30 and 300, one run each

Gate: `TF5_RUNS=1 TF5_SEEDS=tf5-300-d3,tf5-300-d30,tf5-300-d300,tf5-616-d3,tf5-616-d30,tf5-616-d300 node --test scripts/perf/tf5-fixtures.test.mjs` — **3 tests / 3 pass / 0 fail, exit 0, 328,769 ms**. Manifest: [`raw/tf5/heavy-1run.json`](raw/tf5/heavy-1run.json).

| fixture | clips | depth | usable | quiet | seek | history walk (read back) |
| --- | --- | --- | --- | --- | --- | --- |
| `tf5-300-d3` | 300 | 3 | **53,348 ms** | 8,197 ms | 441 ms | 1+1 pages, 6 / 6 items, complete |
| `tf5-300-d30` | 300 | 30 | 15,081 ms | 5,043 ms | 1,852 ms | 30 / 30, complete |
| `tf5-300-d300` | 300 | 300 | 14,718 ms | 9,278 ms | 450 ms | 3+3 pages, 300 / 300, complete |
| `tf5-616-d3` | 616 | 3 | 14,429 ms | 13,688 ms | 572 ms | 1+1 pages, 6 / 6, complete |
| `tf5-616-d30` | 616 | 30 | 14,591 ms | 13,455 ms | 724 ms | 30 / 30, complete |
| `tf5-616-d300` | 616 | 300 | 14,311 ms | 13,751 ms | 599 ms | 3+3 pages, 300 / 300, complete |

Read plainly, and not dressed up:

- **Every fixture reads back exactly its declared history depth** (6/6, 30/30, 300/300, 60/60, 600/600; `walkComplete true` at all six). The fixture-integrity half of the card is green at every depth.
- **`tf5-300-d3` is the cold outlier of the gate:** 53.3 s to usable against 14.3–15.1 s for the other five, taken by the fixture the process booted on. It is reported as measured, not discarded or re-run.
- **The rig's imports were refused on all six heavy fixtures** (0 imports, 5–11 failed). A drop is a real file drop, but the fake Runtime serves no media route (probe `GET …/media-selection` → `404`), so an import's own acceptance is the venue's answer and never a faked success.
- **Five of six heavy runs left their edit uncommitted** (`not-saved`, save bar `recovered`); the one that did commit (`tf5-300-d3`) put **2,294,451 B** on the wire, **over the Runtime's 1 MiB `TIMELINE_BODY_BYTES` ceiling**. This is the write-refusing venue [Plan 86 `TF-4.8`](../plans/86-the-timeline-feels-fast/tasks.md) already found, not a new behaviour.

### WAL backlog and oldest-reader age

Measured on the Runtime's **own store module**, in a disposable realm, via `scripts/perf/tf5-runtime-store-probe.py` against pinned `astrid-runtime@7bc42ec217d418ed53341909b9172c4e6f201110` (sqlite 3.45.1, `journal_mode=wal`, `wal_autocheckpoint=1000` pages) — the App's fake Runtime carries neither measure:

| measure | figure |
| --- | --- |
| WAL idle → with a reader pinned | 1,577,992 B → **31,180,192 B** |
| backlog while held | **29,602,200 B / 7,185 frames** |
| checkpoint with the reader | `{"busy":0,"log_frames":7568,"checkpointed_frames":383}` (both passes) |
| checkpoint after release | `{"busy":0,"log_frames":7568,"checkpointed_frames":7568}` |
| oldest reader | **1,503.3 ms** |

### The shortfall against D1, plainly

D1 is the owner's per-scenario time ([`inputs.md#owner-decisions`](../plans/86-the-timeline-feels-fast/inputs.md#owner-decisions)), accepted 31 Dec 2026 on `#6786` `6744cec4`. TF-3's figures are the comparison the card names.

| figure | D1 | TF-3 | TF-5 (scene) | TF-5 (heavy) | met? |
| --- | --- | --- | --- | --- | --- |
| open → usable | ≤ 3,000 ms | 13,240 ms | 13,133–13,324 ms | 14,311–53,348 ms | **No — nowhere** |
| open → quiet | ≤ 1,000 ms | 2,060 ms | 2,587–2,797 ms | 5,043–13,751 ms | **No — nowhere** |
| seek, already-seen | ≤ 300 ms | 1,050 ms (repeated) | 83–87 ms | 441–1,852 ms | **Yes on the scene fixtures only**; no on every heavy fixture. This figure is the App's own `data-current-time` — **not** the frame-pixel probe D1 defines (TF-1's instrument; TF-3 read 0.98 s first / 1.05 s repeated), whose floor on this host `TF-4.4` recorded at ~631 ms per capture |
| preview click (`R1.1`) | ≤ 300 ms seen / ≤ 1,000 ms not-yet-loaded | 1,760 ms first / 1,530 ms repeated | **575 ms first / 556 ms repeated** (`R1.1` re-run, [below](#preview-click-and-zoomscroll--the-two-costs-tf-5s-gate-did-not-carry-r11)) | not measured here | **Not met on "seen"** — per-kind medians 547–592 ms, all above 300 ms; **met on "not-yet-loaded"** — median repeated 554 ms ≤ 1,000 ms, though the single cold run read 1,005 ms |
| zoom and scroll (`R1.1`) | **different unit** — redraw counts, no D1 time | 11 redraws (zoom) / 3 (scroll) | **10 redraws (zoom) / 2 (scroll)** (`R1.1` re-run, [below](#preview-click-and-zoomscroll--the-two-costs-tf-5s-gate-did-not-carry-r11)) | not measured here | n/a — redraw counts, not a wall time |

**Stated plainly and not rounded in our favour:** the open path did **not** move on these fixtures (usable ≈ 13–15 s against D1's 3 s; quiet ≈ 2.6–13.8 s against D1's 1 s), and the seek target is met **only** on the two scene fixtures (`TF-3`'s 1.05 s → 83–87 ms), **and only on the App's own `data-current-time` instrument**, not on D1's frame-pixel probe (TF-1's; this host's floor ~631 ms per capture, `TF-4.4`), nor on the heavy workload. No D1 open or quiet target is claimed met on any fixture, and the one heavy run that reached D1's seek figure is not generalised from.

### Preview click and zoom/scroll — the two costs TF-5's gate did not carry (`R1.1`)

`TF-4.3` and `TF-4.7` each deferred their D1 before/after to `TF-5`, and `TF-5`'s gate carried only open / quiet / seek / history-walk / edit / rig — so Completion bullet 3 was unmet for those two costs until this re-run. Reviewer finding [`R1.1`](../plans/86-the-timeline-feels-fast/tasks.md) restored the comparison.

**Tree and venue.** astrid-app `release/19/plan-86` @ `cf0ca6aa9a4574084ee9c68c3d5a49e1c8d4a173` (the reviewed head; tree `434a136d28cc08495c88a04393a27ae044c464f3`), the development server plus the fake Runtime on AWS `i-0696339a7844f2720`, five runs each, Node v22.24.0 — TF-3's venue. (The manifests' own `venue` field is a static label in the scenario file naming the GitHub-hosted workflow; the runs behind these figures were the local venue above.)

- `node --test scripts/perf/tf22-preview-click.test.mjs` — **4 tests / 4 pass / 0 fail, exit 0, 223,774 ms**. Raw: [`raw/r11/r11-tf22-preview-click.json`](raw/r11/r11-tf22-preview-click.json), [`raw/r11/r11-preview-click.out`](raw/r11/r11-preview-click.out).
- `node --test scripts/perf/tf2-zoom-scroll.test.mjs` — **5 tests / 5 pass / 0 fail, exit 0, 59,055 ms**. Raw: [`raw/r11/r11-tf2-zoom-scroll.json`](raw/r11/r11-tf2-zoom-scroll.json), [`raw/r11/r11-zoom-scroll.out`](raw/r11/r11-zoom-scroll.out).

| cost | before (TF-3) | after (this re-run) | D1 | met? |
| --- | --- | --- | --- | --- |
| preview click | 1,760 ms first / 1,530 ms repeated | **575 ms first / 556 ms repeated** | ≤ 300 ms seen / ≤ 1,000 ms not-yet-loaded | **"seen" not met** (per-kind medians 547–592 ms); **"not-yet-loaded" met** at the median (554 ms repeated); the single cold run read 1,005 ms |
| zoom | 11 redraws | **10 redraws** (median; spread 10) | different unit | n/a |
| scroll | 3 redraws | **2 redraws** (median; spread 0) | different unit | n/a |

**Per-kind preview-click medians (first / repeated), ms:** not-yet-loaded 561.9 / 553.7; inside-a-clip 588.7 / 580.8; on-a-cut 591.8 / 546.9; inside-a-shot 577 / 558; on-a-transition 560.7 / 566.9. The aim signal is the scrubber's own value with one drag attempt on every record and no retried captures.

**Falsifiability controls, as run.** Preview click: a 400 ms injected delay reads slower (955.1 ms against 677.7 ms, +277.4 ms) and two unchanged runs read the same (559.8 against 559.6 ms — 0.2 ms, inside the poll's noise) on the same frame. Zoom/scroll: the ruler's own pixels-per-second moved 32 → 44.8 → 32 on all five runs and the container's `scrollLeft` moved 0 → 320 on all five, while the same gestures with counting never started read **0** commits.

### What this does not cover

- the fixtures run on the App's **development server plus the fake Runtime**, the venue TF-3 measured on; the compiled editor and the installed stack are **TF-0/R20** and Plan 77's save-loop, and are not exercised here
- the WAL backlog and oldest-reader-age measures are taken on the Runtime's own store module in a disposable realm; the App's fake Runtime carries neither measure
- a drop is a real file drop, but the fake Runtime serves no media route (probe: 404), so an import's own acceptance is the venue's answer, never a faked success
- the edit figure is the **bytes the App puts on its commit route**, not a save latency; the seek figure is the App's own `data-current-time`, not the frame-pixel proof TF-1 owns
- the history walk is taken against the App's development server and the fake Runtime, so its figures are that venue's; the Runtime's own `list_timeline_commits` cost is what Plan 77's save-loop venues measure and is not measured here
- the **six** heavy fixtures were driven **once each**, not the card's five, per the Lead's honest-close ruling ([`raw/tf5/heavy-1run.json`](raw/tf5/heavy-1run.json) carries all six fixture rows); only the two scene fixtures carry a five-run median

Raw output: [`raw/tf5/`](raw/tf5/), and [`raw/r11/`](raw/r11/) for the `R1.1` preview-click and zoom/scroll re-runs.
