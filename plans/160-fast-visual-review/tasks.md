# Tasks — Fast visual review

[Plan](plan.md) · [Inputs](inputs.md)

**Critical path:** VR-1 opens two routes. VR-2 → VR-3 runs alongside VR-4. Both feed VR-5 → R. Before dispatch, confirm D1, record separate run authority and replace the reference versions in [inputs](inputs.md#code-and-ownership) with the selected integration SHAs. The manager confirms both branches used the same identities before VR-5.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| VR-1 Reproducible baseline | N | Intake | Agent. Add a public deterministic scene, benchmark recipe and request-correlated diagnostic timings. Carry the diagnostic admission fix only if still needed. | A miss, a partial hit and an exact repeat identify their frames and nested spans. Run A. | [ ] |
| VR-2 Review request and cache identity | N | VR-1 | Agent CLI, SDK and rendering pack. Add the new flag, parser, help, SDK and pack schema, plan, receipt, labels and refusal. Keep the capability off until VR-3 can prove it. Provide the capability contract and tests to VR-3. | Run B. Test both cache orders with the same PNG size and different policies. Planning acquires no lease. | [ ] |
| VR-3 Reduced scene capture | N | VR-2 and confirmed scene pack interface | Pack surface, composition and frame worker. Preserve authored layout and use a separate drawing size. Require buffer confirmation. Compose the review once from clean samples. | Run C. Check actual GL dimensions, matching camera and clock, unsupported scenes, mismatched sizes, stale frames and GIF reuse. | [ ] |
| VR-4 Reduce measured preparation | X | VR-1 and accepted 38/87 host base | Agent host and root preparation. Validation crosses the launch and publication boundary. Reuse proven inputs only within a verified lifetime. Leave ownership of the underlying leases with 38/87. | Run D. Test both deferred entry points, races, cleanup, full hits, cancellation and stale generations. Record a no-change result if the base passes. | [ ] |
| VR-5 Joined evidence | N | VR-3, VR-4 | Agent. Use the same pinned fixture, render identity and host to run the comparison. Publish the exact commands, trial results, native hashes and annotated examples. | Run A–D and the comparison below. Disclose missing evidence, failures and uncontrolled costs. | [ ] |
| R Independent review | S | VR-5 | Read-only. The shared cache could silently substitute a draft image for a native result. | Follow the [review workstream](../../agent/roles/manager/review.md) on cache separation, host lifetime, sample fidelity and measured claims. Track findings to closure. | rounds used: 0 of 1 proposed |

## Focused proof

Run from the selected Agent checkout with the repository test environment active. Extend these existing suites with the cases above. Record any path changes when Plan 145 moves the pack.

```sh
# A
python -m pytest -q tests/packs/rendering/test_remotion_frame_bench.py tests/packs/rendering/test_composed_frame_capture.py
# B
python -m pytest -q tests/core/rendering/test_timeline_visualize_cli_grammar.py tests/sdk/test_visualize_cache.py tests/packs/rendering/test_timeline_visualize_motion.py
# C
python -m pytest -q tests/packs/rendering/test_live_scene_composition.py tests/packs/rendering/test_remotion_capture_scene_props.py tests/packs/rendering/test_threejs_backend.py
node --test remotion/src/astrid-frame-worker.test.mjs
# D
python -m pytest -q tests/core/rendering/test_remotion_runtime.py tests/core/execution/test_remotion_host_session.py tests/core/rendering/test_remotion_host_regressions.py
```

In B, test CLI help, parser, SDK serialization, pack schema and receipt in both modes. Check that the ordinary path still selects its original provider. Ensure a plan acquires no lease, an unsupported request fails explicitly and a rejected or superseded capture publishes nothing.

## Comparison

1. **Freeze the workload.** Before tuning, publish a deterministic 1920 × 1080, 30 fps live scene with a moving camera, depth cues, transparent edges over an opaque background, moving objects and fixed source-time markers. No private assets. Pin the four-CPU Linux environment, graphics backend and observed device, browser, dependencies, fixture digest, renderer inputs and versions. Save native hashes at this baseline. VR-1 must deliver a fixture loader and benchmark runner, with an exact invocation and lockfile, before the next task. Run this control at the fixture's single cut on a clean checkout.

   ```sh
   astrid timelines visualize T --project P --preset motion --range 34.7..36.7 --every-frames 7 --frame-budget 9 --size 640x360 --preview
   astrid timelines visualize T --project P --at 38.64 --size 640x360
   ```
2. **Measure a real review.** On the same master, run the [motion example](plan.md#outcome-and-scope) with and without the proposed `--review`. Require frames 1041, 1048, 1055, 1062, 1069, 1076, 1083, 1090 and 1097. Repeat for one still at frame 1159. Record actual buffer and output sizes, revision, request ID, wall time, queue, acquisition, preparation, lock wait, staging, worker, bundle, drawing, resize and layout. Use JSON Lines with one row per trial. Include variant, run order, fixture and build digests, device, cache state, source times, frame IDs, image digests, wall and stage durations in ms, hit counts and parent span IDs. Never sum parent and child timings.
3. **Isolate reuse.** Alternate order for at least five pairs per condition. Cold starts use a fresh host and browser. For warm misses retain both. Give each trial an empty frame cache, then repeat unmodified for all hits. Also test a partially populated cache. Check the worker only captures missing frames and never re-captures for the GIF. Compare against native on the same candidate and against the pre-change baseline to expose regressions.
4. **Proposed budgets.** For cold and warm misses separately, target median nine-frame acquisition at most half the matched native median and worker draw time at most one third. For the fresh review still target combined host and root preparation of at most 35 s cold and 15 s warm. An all-hit request acquires zero renderer leases and does no staging, bundling or drawing. Publish end-to-end wall medians and raw trials even when a component meets its target.
5. **Test fidelity.** Compare every frame with a downsampled native reference. Check per-frame source and presentation times, projection and view matrices, visible landmarks, occlusion and fine edges. Proposed fixture limits per sample are mean absolute RGB error at most 3 on an 8-bit scale versus a native image resized with the reference filter, landmark displacement at most one output pixel and maximum matrix element difference of 0.00001. Require identical frame IDs. No missing marker, changed occlusion or cue shift can pass on an average alone. Cover portrait, fractional fps, trim, speed and smaller canvases. Inspect the sheet and GIF for correctly timed review metadata. Verify clean base frames and immutable master revision. Reject false buffer confirmation and test a scene without support.
6. **Test ownership.** Exercise review then native and native then review, including the same requested output size. Change the project, scene, renderer, pack, theme, registry and assets independently. Reject stale entries. Replace an input during validation and before publication. Test cancellation, concurrent misses, worker loss and a new generation. Preserve the final binding check, release the lease and clean up private staging on every exit. A timestamp or past success alone never authorizes reuse.
