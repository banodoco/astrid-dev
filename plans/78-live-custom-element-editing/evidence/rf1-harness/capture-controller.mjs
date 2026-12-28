// RF.1 A.1/A.2/A.4 — page-controller capture route (`/capture?phase=before|after`).
//
// Reconstructed from report-small.md §"Visual retakes":
//   * the controller exposes GET /capture?phase=before|after on RF1_PORT;
//   * it samples a FIXED list — before: [1.5, 3.5, 5.5, 7.5]; after: [1.5 … 10.5];
//   * it has NO time parameter and NO seek route.
//
// A.4 needs an 11.0 s after-still on the SAME page (a new page breaks the
// one-page rule and the marker chain). This module declares the extension:
//   1. add 11.0 to the after list, and
//   2. add GET /seek?t=<seconds> so one frame is sampled without a new page.
// The exact HTTP handler shape is machine-local and must be reconciled with the
// run9 controller at freeze: PIN AT FREEZE (report-small.md §"Visual retakes").

export const BEFORE_SAMPLES = [1.5, 3.5, 5.5, 7.5];
export const AFTER_SAMPLES = [1.5, 3.5, 5.5, 7.5, 9.5, 10.5];   // run9 fixed list
export const AFTER_SAMPLES_RF1 = [...AFTER_SAMPLES, 11.0];      // A.4: NEW TITLE 1 at 11.0 s
export const SETTLE_SECONDS = 3.5;                              // report §"Visual retakes"

// Routes the freeze-day controller must serve on RF1_PORT:
//   GET /capture?phase=before   -> write before-<t>.png for t in BEFORE_SAMPLES
//   GET /capture?phase=after    -> write after-<t>.png  for t in AFTER_SAMPLES_RF1
//   GET /seek?t=<seconds>       -> seek the open page to t and ack (no new page)
//   GET /marker                 -> return the page marker (one-page / marker-chain check)
//
// A.4 expected observable: NEW TITLE 1 is fully visible at 11.0 s on the same
// open page (run8 after-11.png showed this). The 10.5 s still being black is
// the 0.6 s text-card entrance (18 frames at 30 fps), not a defect.
