# Benchmark and release handoff

## Repeatable inputs

Use generated shapes, tones and an original drawing module. No private film, downloads, generation jobs or credentials. Create 14 **actual placements** of one element with separate IDs and local camera controls. They share the same immutable code. Fix seed 42. A single scene with markers cannot establish reuse.

Use 1280 × 720, 24 fps and half-open cuts at frames 0, 180, 252, 336, 402, 438, 516, 612, 702, 888, 954, 1032, 1086, 1182 and 1344. Use a quiet continuous 220 Hz bed and 17 short, distinct tone bursts, six frames each, starting at 12, 126, 192, 258, 303, 342, 408, 444, 522, 624, 708, 768, 834, 912, 1038, 1092 and 1206. At 48 kHz each frame spans 2,000 samples.

## First two days

With authorization, use the [pinned 128 candidate](../inputs.md#source-identities) on local CPU. Run paired sequential comparisons on identical browser, software rasterizer, fonts, viewport and encoder settings. First vary just the grouping using the existing planner and renderer on a synthetic pair of adjacent clips. Then vary only capture using an SVG with text and a canvas with motion and transparent edges, 48 frames each. Include startup and teardown. For every capture trial require 48 actual draws per example and arm. Bypass intermediate reuse equally in both arms. Distinguish warm browser state from film cache hits and fail an incomplete draw count. Compare actual rendered surfaces, never just a thumbnail. Keep scratch prototypes out of release branches.

Record machine and versions, exact commands and input hashes. Take one cold and three repeated samples per arm, report individual times, warm median, startup count, frame requests, peak memory and bytes written. Separate capture, intermediate encoding and final assembly. An unavailable baseline or mismatch gives no speed claim. Stop after two days and record missing evidence.

Prefer existing capture. Consider direct capture only if it preserves the same permissions and output, reduces median total time by at least 20% for both examples and does not increase peak memory by more than 25%. These are proposed experiment thresholds. If either fails, retain existing capture and ship the reusable authoring helper through that path only if proved. If neither route works, hold browser work and evaluate reuse alone.

## Integrated result

Start every edit from the same warm baseline. Compare it to a cold render of that edited revision. Count actual calls to draw and inspect the existing window records. A media re-encode is not a new draw.

| Change | Required result |
| --- | --- |
| No change, then move the first tone by two frames | Zero new picture draws on both exports. Only that cue moves by 4,000 samples. |
| Change shot 6 camera alone | Exactly 78 new draws over [438,516), 13 unaffected placements reused. Check frames 437, 438, 515 and 516 and the full sequence. |
| Change the shared drawing module | All 14 affected uses miss. A changed seed, quality, font, dependency, helper alone, renderer or output profile cannot hit an incompatible entry. |
| Stateful simulation, overlap or unsupported trim | Keep a supported continuous route with reset history or refuse before output. Never split through an effect or silently drop a layer. |
| Replace shot 6 with synthetic media, save, reopen and undo | Neighbors, cue positions and total length stay fixed. Undo restores the original placement and picture. |
| Missing browser, denied input, device loss, bad dimensions, timeout or cancellation | Identify the failing element and recovery. No partial cache entry, orphan process, stale final or automatic install. Retry on a clean host. |

Require 1,344 decoded frames, video `r_frame_rate` and `avg_frame_rate` both 24/1, audio at 48 kHz and 56 seconds per stream. Verify alpha over two contrasting backgrounds. For deterministic runs compare decoded raw frames exactly before lossy encoding. For final delivery compare corresponding frames from identical encodes, require frame-mean absolute difference at most 1 out of 255 per channel, and check moving edge pixels against the reference within 3 levels on lossless composites. Check cue starts by correlation against the cold reference with no sample lag after codec delay compensation. Compare WebGL on a pinned implementation and disclose any unproved driver. Reject silent skipping.

On the same machine compare the integrated export to continuous grouping for cold and camera-edit runs. Report total median time, including final assembly. Keep per-shot behavior opt-in. If a repeat edit takes longer, record the regression and keep the old default. Do not equate frames avoided with wall time saved.

## Release qualification

The Release 18 qualifier takes the exact accepted Agent, App, Runtime, browser and fixture pins. Prove that the delivery candidate admits the examples. The [existing author guide](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/docs/references/add-a-renderer.md#L125-L146) covers source packs and a rebuilt catalog. Do not claim installed support from that setup. Compare CLI and editor exports of one revision, reopen, change the camera, replace and undo. Verify a current clip copy or live view and correct stale status. Check alpha, audio and refusal on the declared supported setups. Report unsupported environments separately. If a required result is missing, omit the unproved change at the cut. Keep the prior export route usable and hand off only verified slices.
