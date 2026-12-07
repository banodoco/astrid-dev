# Pack renderers assembled by FFmpeg: findings so far (7 Dec 2026)

Code: astrid-agent release/17/main 84602b4d. O = observed in code, I = inferred. Collected from four read-only research passes; claims not re-verified line by line.

## Two working models today
1. Whole-film renderer (default). `routing.py:46-59 choose_renderer` returns only `rendering.ffmpeg` or `rendering.remotion`. `RenderService` wraps the result in the `astrid.direct` single-segment plan (`service.py:92`, `:1799-1880`). `rendering.threejs` is a whole-film renderer that captures `ThreeTimelineComposition` through Remotion (`threejs/run.py:77, 564-570`).
2. FFmpeg element pass (5 Dec, agent#741, astrid-dev#3004; Plan 125 stage 1 on 6 Dec, agent#745). Routing returns FFmpeg when every refusal is an element clip. Each element window renders once, through `REMOTION_ADAPTER` or `PYTHON_ADAPTER`, to ProRes 4444 with alpha, and is cached by sha256 of the sub-timeline, asset digests, element source digests, theme and renderer digest (`ffmpeg/elements.py:58-161`). FFmpeg overlays the windows.

## Removed or unused
- Segment planners `legacy_hybrid`, `layer_stack` and `threejs_hybrid` were deleted on purpose in 026ffe18 (31 Aug). Owner decision of 21 Oct (`docs/development/testing-plan.md:380`): "Per-segment mixing would be a new planner ... not planned". The planner and finalizer machinery remains (`service.py:1358-1512`, `finalizers/ffmpeg/run.py:626-680`, `finalizers/compositor`). Only a HyperFrames test fixture planner uses it, in an integration-marked test.

## What limits which engines run (O)
- `contracts.py:26-27` has two canonical ids.
- `routing.py:46-59`.
- `generic_host.py:1859-1868 _renderer_selection`.
- `host_render_support.py:127-131 _remotion_selected`.
- `task_adapter.py:43-44, 448-452`: the render-export adapter ignores the task's selector and always calls `choose_renderer`.
- `service.py:1954` (ffmpeg special case); `run.py:453, 656` default to remotion.
- Element adapters are a core allowlist: `remotion` and `python` (`elements.py:513-516, 331-334`; `core/element/schema.py:578-587`). Packs cannot add one.
- liveScene is excluded from the element pass (`ffmpeg/support.py:146-149`; the comment says it "needs another composition"). It has no element-registry entry.
- Pack-addable today (O): whole-film renderer, planner and finalizer manifests (registry.py:462-675; pack registry.py:270-296), when `execution_eligible`. Env-discovered packs are inspectable, not executable. The host launch verifies the source closure (`generic_host.py:390-515, 6093-6150`).

## Audio (O)
- FFmpeg path: audio-track clips play back to back with `anullsrc` gaps ("sequential_audio", `support.py:1383`; `ffmpeg/command.py:~384-440`). There is no overlap mix and no `amix` anywhere. Element windows carry no audio (forced `volume: 0`, `elements.py:~560`). A visual clip with embedded audio is refused (`support.py:1320`; relaxed for silent tracks on `release/17/ffmpeg-accepts-astrid-output`).
- Remotion path mixes audio tracks inside the composition and always muxes AAC.
- `complete_audio` (`service.py:1656`) works per result. `delivery_audio.py` is a loudness master over the muxed file.

## Output contract mismatch
Remotion-family output is AAC always with time base 1/90000; FFmpeg has audio only with audio clips and 1/15360 (astrid-dev#3271, #3278). Element windows are internal ProRes 4444, so they are not affected.

## Plans (astrid-dev main)
- Plan 125 (active; stage 1 merged in R17; EA-2 preview proxies, EA-3 alpha fixtures and browser playback, EA-4 pack-contributed adapters with Blender first, all in Release 18). It deferred whole-timeline renderers ("the host hard-codes two renderer ids"). inputs D3 *recommends* three.js as a later adapter, "not a decision".
- Plan 11 (queued, unassigned, Release 18): three.js as a clip-type pack exported through a Remotion capture host. Step 0, "can an installed pack run a renderer", is open. Step 2 removes App hard-coding (`renderRouter.ts:677-712`) and `service.py:160`.
- Plan 87 (R17): renderer works end to end; real-render CI gate.
- Plan 69 (done): project elements render the same in preview and final. Plan 78 (active): live custom elements.
- Plans 13 and 83 (execution host) are in R18 and overlap host edits.
- #2294 (idea, unplaced): producers write content-keyed `mezz-v1` clips, a `rendering.auto` planner, stream-copy concat, segment cache. WP1/WP2 done, WP3/WP4 in progress per its comment.
- Undecided (125 sense-check finding 10; Lead outcome 10): whether three.js is an element adapter (EA-4), a Plan 11 host, or a producer.

## Spike (running)
Branch `spike/threejs-element-window`, local only: does a liveScene go through the element pass with `composition_id=ThreeTimelineComposition`? It measures size, time and cache reuse.
