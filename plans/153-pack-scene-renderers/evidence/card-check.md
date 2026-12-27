# Card check — Pack Scene Renderers

One line per open card, per the [sense check](../../../agent/shared/workstreams/sense-check.md#card-check). Answers the card-check section of the independent [sense check](sense-check.md) and its [fresh re-check](sense-check-recheck-1.md); the rows in [tasks.md](../tasks.md) are the corrected cards. Every decision D1 to D5 is enumerated identically in `plan.md`, `inputs.md`, `tasks.md` and this file.

- PS-0a | RUNNABLE — independent fixture preparation and the executable `tests/fixtures/scene_renderers/test_fixture_loader.py`; no external wait.
- PS-0b | RULING D1 placement — recommended default B (early Release 20, after Release 19 is published). Row-gated on the owner's D1, the accepted R19 `TH-3` landing (clean omitted-pack build, ordinary 2D export, restored mixed export), the accepted `125 EA-2f` and `138 R19-CC1`, and R19 publication; nothing downstream compares against `release/19/plan-145`.
- PS-1 | RULING D2 declaration and D3 scene time — recommended defaults D2(a) and D3(a): the typed `clip_renderer` descriptor with `draws`, `seekable` and `opaque` and the browser resource admission checks, the generic `ClipRendererClaim` scene classification, and the existing source-time rule exposed as `job.time(i)` with the corrected `service.py` ranged projection.
- PS-2 | RUNNABLE once PS-1 lands — touching versus overlapping intervals and the generic scene-claim classification are specified in the row.
- PS-3 | RUNNABLE once PS-2 lands — the execution-witness-to-cache-key-to-receipt chain is specified with its writers (`_python_adapter_child.py`, `clip_runner.py`, `elements.py`, `actions/render/run.py`, `composed_frame.py`, the browser witness boundary).
- PS-4 | RULING D4 software refusal — recommended default D4(a): refuse by default at the all-window admission pass before frame 0 against the trusted `device_policy` request, keeping structural routing pure and never reading `local_software_opt_in` as paid-fallback authority.
- PS-5 | RULING D5 resource management — recommended default D5(b): a separate, independently deliverable Phase C; the row fixes the 256 MiB raw spool bound, the seekability guarantee, the atomic commit identity and stale-writer fence, and adds chunk-retention-on-cancel and between-chunks device proof.
- PS-6 | RULING D5 resource management — recommended default D5(b): a separate Phase C; the row scopes only eligible clip descriptors and verifies alpha on every frame before dropping it.
- PS-7 | RUNNABLE once RS1 and the accepted Plan 38 pin land — names `test_cr2_owned_renderer_child_stops` and the uncertain-stop, backpressure, late-child, retry and replay behaviour; keeps no clip_runner.py writer so it stays disjoint from PS-8.
- PS-8 | RUNNABLE once RS1 lands — opens the generic browser entrance, deletes the engine-specific host wiring, and proves discovery with a non-Three.js fixture; it owns no world-pack contribution.
- PS-9 | RUNNABLE once PS-8 lands — owns `astrid/packs/threejs_worlds/pack.yaml`, its browser descriptor and capture resources, disjoint from PS-8, and proves per-invocation `--gl`/`chromiumOptions.gl` on Remotion `4.0.509`.
- PS-10 | RUNNABLE once PS-9 lands — the relocated world-documentation owner is named.
- PS-11 | RUNNABLE once RS1 lands — one Blender 4.2 LTS CPU-headless pack at `astrid/packs/blender_scene_example/` with the dedicated `tests/packs/rendering/test_blender_scene_pack.py` selector and the frozen post-RS1-host diff; zero overlap with the custody and browser tracks.
- PS-12 | RUNNABLE once PS-7, PS-9, PS-10 and PS-11 land — the executable joined replay `tests/packs/rendering/test_scene_renderer_join.py` is pinned to the actual joined candidate SHAs; Phase C joins additively only when D5(a) is ruled.
- RS1 | RUNNABLE once PS-1 to PS-4 land — independent `S` review, maximum 1 round, on the frozen descriptor, clock, scene grouping, device chain and admission policy.
- R | RUNNABLE once PS-12 lands — independent `S` review, maximum 1 round, on the joined candidate; the count is Pending the owner's agreement.

Mechanical checks recorded here: the dependency graph is acyclic; **no two concurrently runnable cards share a writer path** (the reservation order is in [tasks.md](../tasks.md#reservations)); and Phase C is cleanly optional — with D5(b), neither `PS-3`, `PS-7`, `PS-12` nor `R` depends on `PS-5` or `PS-6`.
