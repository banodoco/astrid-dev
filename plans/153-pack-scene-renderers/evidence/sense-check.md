# Plan 153 — Pack Scene Renderers: independent sense check

**Verdict: HOLD**

The goal is sound. The elegant solution is to finish the existing pack-renderer seam, not to introduce another renderer framework. The draft identifies real deficiencies, but it misidentifies several of their owners, proposes an unimplementable manifest contract, and schedules overlapping changes as independent work.

**Recommendation: Option B — early Release 20, with a much smaller correctness repair eligible for Release 19 under the existing renderer owners. Do not schedule the proposed Phase 0 as a Release 19 deliverable.**

## Executive summary for Peter

- **Keep the plan.** Plan 128 has supplied the right foundation. The missing pieces are an open browser-renderer binding, consistent source time for process renderers, verified device evidence and a genuinely independent second-engine example.
- **Put it in early R20.** R19 already has four owners working across this surface. Phase 0 is not an independent CPU-only slice: it changes their contracts, cache semantics and cancellation behavior.
- **Fix the clock sooner if needed.** Give the existing Plan 125/128 owners a small regression fixture and repair for trimmed, speed-adjusted process clips. Do not make that repair depend on GPU support, Blender or chunking.
- **Simplify the design.** One typed clip-renderer descriptor, one clock rule, one admitted runner per claim and one evidence path. Keep live worlds live. Reuse Remotion's existing per-invocation GL selection rather than changing the default for every render.
- **Do not approve the current cards.** The listed manifest cannot load the proposed packs, several required consumers are outside scope, and the proposed proofs could pass without demonstrating the promised behavior. Fix those boundaries, then give the revised proposal one fresh check.

## Review basis

| Item | Exact artifact |
|---|---|
| Proposal | [astrid-dev `b26ac2fd028677f64448af43af9917925cc8a29a`](https://github.com/banodoco/astrid-dev/commit/b26ac2fd028677f64448af43af9917925cc8a29a), `plan/pack-scene-renderers` |
| Planning baseline | [astrid-dev `c623caf007255db9e7a603ce1cb5f2a402aa1a98`](https://github.com/banodoco/astrid-dev/commit/c623caf007255db9e7a603ce1cb5f2a402aa1a98), the proposal's parent |
| Agent baseline | [release/19/main `68c6b30cdff3ef265b5c56e9b6b4f4b9f8422b3c`](https://github.com/banodoco/astrid-agent/tree/68c6b30cdff3ef265b5c56e9b6b4f4b9f8422b3c) |
| Plan 145 | [release/19/plan-145 `8f52097c`](https://github.com/banodoco/astrid-agent/tree/8f52097c07303b7bfbfa9e747b579e58ce03de36); [actual TH-3 candidate `38df4ada`](https://github.com/banodoco/astrid-agent/commit/38df4adac352c8e5cbf327362780af8ec9dd8355) |
| Other Agent producers | 128 `c6c9e1a85`; 125 `cc71e23c1`; 38 `1dd5466f4`; 130 `3848bbb8e`; 102 `7bda3c150` |
| App and Runtime | Draft's R18 pins `b4bd88b4` and `889a4159`; inspected R19 heads [App `31de5447`](https://github.com/banodoco/astrid-app/tree/31de5447c8d98b5436448a5aa65b57da01372f6e) and [Runtime `e59ee620`](https://github.com/banodoco/astrid-runtime/tree/e59ee620e6d305e99afa2109f0949c322db69eb4) |
| Dependency | Remotion CLI and renderer `4.0.509`, inspected against Agent `remotion/package-lock.json:1544,1726`, including the locked package contents |
| Review scope | Independent `plan_judgment` (`S`), Deep architecture and sequencing check. Tier 2 blast radius: shared interface, execution evidence and cross-repository consumers. |

This was a read-only review of the proposal, source, fixtures, release records and dependency implementations. No build, product test, live UI session, hardware test or paid operation was performed. The user-experience assessment below follows the actual App implementation and tests; it is not a claim of live UI qualification.

Unless otherwise indicated, `plan.md`, `inputs.md` and `tasks.md` refer to Plan 153. Product paths refer to the Agent baseline above. `renderers/` abbreviates `astrid/packs/rendering/rendering/renderers/`.

## Architecture judgment

The independent alternative is smaller than the proposal:

| Keep | Change or remove |
|---|---|
| Plan 128's `ClipRendererClaim`, runner binding, prepared-window lifecycle and FFmpeg assembly | Do not create a second renderer registry or change the whole-film manifest to describe clip renderers. |
| Plan 145's removable world owner and Plan 142's trusted selection | Move browser execution behind the selected pack's contribution, not host imports or an engine-name convention. |
| Plan 125's quality-aware frozen copy and fenced settlement | Give process jobs the existing authored source-time semantics. Do not convert an interactive world into a proxy merely to make a test symmetrical. |
| Existing source digests, window cache and provenance sidecar | Add a verified execution fingerprint and per-shot evidence. Keep revision authority distinct from reusable pixel identity. |
| Plan 38's custody primitives and Move D's execution authority | Do not introduce a second cancellation mechanism, receipt schema, spending decision or target-selection service. |
| One real Blender pack | Use that exact pack as the witness. Remove the proposed duplicate fixture implementation. |

The browser binding and second-engine demonstration earn their cost: the fourth-runner test in `test_clip_runner.py:143-223` proves that a host developer can register another family, not that an independent pack can supply a browser renderer without changing Astrid.

Chunked resumption and opaque encoding are different decisions. They improve resource use, but neither establishes that a second engine can plug in. Keep them separately estimable and separately dispatchable. If Peter wants the shortest independently useful project, retain their acceptance criteria in a subsequent authorized scope rather than making them prerequisites for proving the renderer extension.

The direction fits `vision/pillars/liquid-software.md:59-65`, `vision/principles/open-by-design.md:25-29` and the visible-cost and recovery principles at `vision/principles/eliminate-needless-technical-wrangling.md:19-29`. It contributes to F-004 and LS-004. It does not by itself establish the installation/upgrade matrix of F-004, a reusable cross-modal editor, or the inference-machine portability promised by F-008.

## Release placement and sequencing

### Decision

| Option | Judgment | Reason |
|---|---|---|
| **A — all R19** | Reject | Concurrently changes the renderer contract, removable world ownership, clip copies and execution evidence underneath active R19 work and qualification. There is no approved capacity or joined hardware proof for it. |
| **B — all early R20** | **Recommend** | Lets R19 settle the producer contracts first. The renderer work can run beside independent cutover preparation and must stabilize before the affected comparative renders. |
| **C — proposed Phase 0 in R19** | Reject as written | PS-0 through PS-7 are not disjoint from TH-3, EA-2f or R19-CC1. They also depend on a manifest and capability protocol the draft does not introduce until PS-8. |
| **Narrow R19 repair** | Eligible, not automatically authorized | A demonstrated process-renderer timing defect can be repaired under the existing owner, against the accepted quality-aware copy contract. No browser migration, new device protocol, chunk cache or Blender dependency. |

Release 19's no-split-write-path ruling does **not** prohibit renderer fixes. That is not the reason to postpone this plan. The reason is the actual shared product surface and the need for stable comparison inputs.

Release 20's Gate 0 is **R19 published**, not merely frozen (`releases/20.md:60-64`). Neither release currently includes Plan 153. The proposed placement requires an owner decision, release record and lane assignment; this report grants none.

### Actual producer and writer order

| Surface | First owner and required handoff | Plan 153 consumer |
|---|---|---|
| `ffmpeg/elements.py` | 128 CR-10 landed; 125 EA-2f owns quality identity; 145 TH-3 reserves world lookup, digest and assembly removal | Clock, grouping, cache and generic resolution changes after the relevant landings |
| `ffmpeg/python_adapter.py`, `_python_adapter_child.py` | Preserve 128's admitted process contract. Check the actual EA-2f integration delta, not its inherited R18 history. | Process clock, preflight protocol, spool and cancellation |
| `actions/render/task_adapter.py` | 125 EA-2f first; 138 R19-CC1 after 128 and EA-2f, including the registered Remotion copy path | Generic scene-copy changes and receipt consumption after those edits |
| `actions/timeline_visualize/composed_frame.py` | 145 TH-3 already changes source fingerprinting here at `38df4ada` | Device-aware still identity after that handoff |
| `clip_runner.py`, `core/rendering/routing.py`, `ffmpeg/{command,run,support}.py` | 145 TH-3 explicitly reserves these after 128 | Remove residual engine-specific decisions once, against the extracted candidate |
| `remotion/src/LiveSceneClip.tsx`, `ThreeTimelineComposition.tsx`, selected-world surface | 145 owns extraction, authorization and clean omission | Browser binding and clock parity; do not rebuild extraction |
| `remotion.config.ts`, Remotion launch and frame-worker paths | Preserve ordinary capture behavior and existing host-session custody | Per-invocation renderer policy and actual device verification |
| Process-group and custody implementation | 38 owns changes and landing; existing primitives may be reused at the current pin | Consumer-only integration; replay after the custody pin changes |
| Render-adapter comparison and semantic cutover | 130 owns representation/read-render adapters; 102 owns semantic provider and deletion | Supply a frozen renderer tuple and replay evidence, not a second timeline authority |

Evidence: `plans/145-threejs-worlds-pack/tasks.md:15-21`, `inputs.md:5-11`; `plans/125-element-runtime-adapters/tasks.md:21-25`; `plans/138-portable-producers-in-the-stage/tasks.md:45`; `releases/19.md:49-59,134-143`; `releases/20/briefs/rust-timeline-cutover.md:37`.

### Recommended critical path

**R19:**

- Consume Plan 128's actual landing, [Agent #1105 at `26405061`](https://github.com/banodoco/astrid-agent/pull/1105), including the reviewed fixes. Do not wait again for its already-landed runner implementation.
- Let 145 TH-3 and 125 EA-2f proceed under their existing owners, serializing their shared edits. TH-3 must prove clean omission, not just move files. EA-2f must establish actual quality and source-frame identity.
- After EA-2f, 138 R19-CC1 completes its registered Remotion copy and hands the real-identity recipe to 130. Preserve 145 TH-4 staging and TH-2a/2b preview/delivery evidence.
- Plan 38 proceeds independently. Its final Agent landing is not a prerequisite for authoring a fixture or specifying a clock. It is an input to the final custody claim.
- If the timing regression is demonstrated, join the bounded repair to the responsible producer's accepted base and replay its consumers. Otherwise leave the defect as explicit evidence for R20.

**Early R20, after publication and authorization:**

- Pin the actual integrated Agent/App/Runtime tuple. Reuse the producers' fixtures. Establish the typed clip descriptor, service boundaries, clock oracle and device evidence contract first.
- Complete and review that contract once. With the interface frozen, the process implementation, browser integration and Blender pack can proceed on separate reserved surfaces. The resource-management work may proceed independently of browser migration where its own prerequisites are satisfied.
- Freeze the renderer candidate **before `102 TE-5a/TE-5b`** uses installed render readback, cold/warm preview and cache measurements. Supply the same renderer/version/device profile to `130 AOT-6a/6b` after `102 R`.
- Do not gate `102 TE-2`, its independent semantic work, or Plan 100's completion on Blender or GPU qualification. If the renderer candidate misses the comparison window, retain the previous renderer tuple for the cutover and explicitly requalify the new one separately. Never silently change renderers between the comparison sides.

This follows `plans/102-one-timeline-engine/tasks.md:12-21`, `plans/130-adopt-open-timeline-format/tasks.md:37-41` and `releases/20.md:60-66,167-177`. In particular, AOT-6b requires historical replay and permits an original renderer to be retained explicitly. An R20 renderer improvement must not become an unexplained historical pixel difference.

## Findings

### 1. [blocking] The proposed manifest is not the pack-renderer contract

**Evidence:** `inputs.md:12,19,79`; `tasks.md:18-21,24`. Agent `astrid/core/pack/validate.py:88-138`, `astrid/core/rendering/registry.py:480-518`, `astrid/core/rendering/contracts.py:2182-2213`, `astrid/core/pack/schemas/v3/pack.json:600-629`.

`RendererManifest` describes whole-film renderer commands. A pack's `clip_renderer` goes through `ClipRendererSpec` and `read_clip_renderer`, which reject fields outside `id`, `entry`, `timeout_seconds`, require a `.py` entry and check its declared implementation resource. `_register_pack` then binds `"pack"` unconditionally.

Changing `RendererManifest` and the pack declaration does not admit a browser entry, `seekable` or `opaque`. The proposed Blender descriptor fails before binding. The general renderer schema is also closed (`schemas/v1/renderer-manifest.json:117`).

**Smallest fix:** Put the typed declarations in the existing **clip descriptor**, once. Keep `pack.yaml` as the contribution/resource authority. Default an omitted entrance to the existing process behavior; make `seekable` and `opaque` opt-in. Specify the admitted browser resource, resolution and capture contract. Include validator, registry, resource admission, authoring documentation and negative tests in the same contract card. Do not change unrelated whole-film manifests.

**Clearance:** A legacy pack still resolves; both new entrances render through normal discovery; unknown entries, undeclared resources, foreign owners and untrusted roots refuse before code executes.

### 2. [blocking] TH-3 is neither disjoint nor a completed extraction

**Evidence:** `inputs.md:55,61,71`; `plan.md:13,49,63`; `tasks.md:7,21-23,38`. Plan 145 `tasks.md:15`, `inputs.md:5-11`. [TH-3 delta against the proposed base](https://github.com/banodoco/astrid-agent/compare/68c6b30cdff3ef265b5c56e9b6b4f4b9f8422b3c...38df4adac352c8e5cbf327362780af8ec9dd8355).

The task candidate already changes `composed_frame.py`, `rendering/pack.yaml`, `LiveSceneClip.tsx` and world documentation. TH-3 additionally reserves `clip_runner.py`, `elements.py`, `routing.py` and the other assembly files. Its current commit explicitly records that the static world-surface import still prevents a clean build without the pack.

The old 145 plan branch is 856 commits behind and five ahead of the proposed Agent base. Its fixture-only delta is not a safe integration base. Plan 145's own replay record identifies four fixture conflicts.

**Smallest fix:** Delete the suggested stack on `release/19/plan-145`. Consume the accepted extraction on the release branch. Reserve in-progress writers, including the source-fingerprint and omitted-pack build paths. Put `worlds-authoring.md` under its resulting `astrid/packs/threejs_worlds/docs/references/` owner.

**Clearance:** Record the actual TH-3 landing, receiving revision, selected-owner receipt, clean omitted-pack build and ordinary 2D export, then replay mixed export after restoration.

### 3. [blocking] The source-time problem is real, but the diagnosis and repair boundary are wrong

**Evidence:** `plan.md:24,73`; `inputs.md:15,81`; `tasks.md:13-14,32`. Agent `ffmpeg/elements.py:128-149`, `ffmpeg/python_adapter.py:448-457`, `ffmpeg/_python_adapter_child.py:137-158`, `task_adapter.py:672-700,831-844`, `core/rendering/service.py:1236-1276`, `remotion/src/ThreeTimelineComposition.tsx:448-457`.

`window_timeline` preserves `from`, `to` and `speed`; it changes `at`. Three.js already consumes those fields. `test_ffmpeg_worlds.py:175-200` explicitly verifies `(at, from, to, speed) = (0, 60, 64, 2)`. The process job loses the mapping when the adapter constructs its request. The child constructs the public job, but PS-1 does not permit editing it.

The proposed change also risks changing all old packs that animate using `frame_count` or the legacy frame/sequence interface. The shipped hello renderer does exactly that.

**Smallest fix:** Use the existing source-time rule, not a new absolute timeline clock. For an active authored frame, the rule is:

`sourceTime = from + max(0, compositionTime - at) × speed`

Use the shared frame boundaries in `astrid/core/timeline/duration.py:145-171`. Preserve the source offset exactly once across isolated copies, ranged renders and chunks. Send serializable timing data to the child and expose `job.time(i)` there. Specify compatibility for existing modes and bump affected cache/contract identities. Do not apply FFmpeg trim/speed again to an already sampled job.

**Clearance:** At 10 fps, `at=2`, `from=3`, `speed=2`, a one-second visible shot must request `3.0, 3.2, …, 4.8`; a chunk starting at visible frame three must start at `3.6`. Compare decoded output against that independent oracle, including fractional offsets, slow playback, a range starting inside the shot and legacy packs. Agreement between two wrong implementations is not proof.

### 4. [blocking] A live Three.js world is not presently a managed clip copy

**Evidence:** `plan.md:21,73`; `tasks.md:25`; Plan 145 `architecture.md:13-27`. Agent `astrid/sdk/invocation.py:1445-1465`, `core/execution/host_pack_admission.py:155-160`, `task_adapter.py:892-917`, `tests/packs/rendering/test_ffmpeg_worlds.py:23-26`. App `TimelineRenderer.tsx:1284,1550-1557`, `TimelineRenderer.rendered.test.tsx:66-78`.

A world uses `app.liveScene`; the copy path requires `elementRef.packId`, resolves an element definition and rejects non-pack runners. The App explicitly keeps live elements live without requesting a rendered copy. The proposed joined proof cannot run as described.

“Same pixels” also conflicts with Plan 125's accepted lower-resolution preview (`inputs.md:37`, `tasks.md:21`).

**Smallest fix:** Compare a live world's editor `sourceTime` and sampled output against delivery; compare a rendered process scene's lower-quality managed copy against delivery at the same source times. Preserve stale state, retry and quality separation. If universal manual world copies are required, explicitly obtain that scope decision and include SDK, host, Runtime and App consumers.

**Clearance:** A real live world stays interactive and submits no unnecessary copy job. A rendered scene produces one correctly fenced copy, a failed replacement retains the previous copy, and a cold delivery render does not upscale it.

### 5. [blocking] Deleting the engine name requires more than the proposed lookup edit

**Evidence:** `plan.md:23,67,78`; `tasks.md:21`. Agent `core/rendering/routing.py:118-149`, `ffmpeg/elements.py:396-426`, `ffmpeg/support.py:1588-1615`, `ffmpeg/command.py:118-135`, `ffmpeg/run.py:62-75`, `core/execution/host_render_support.py:129-134`, `core/rendering/contracts.py:26-30`, `core/rendering/service.py:382-386`.

The engine-specific decisions include digest validation, support refusal, choice of composition background, window algebra and capture-runtime selection. `ffmpeg/run.py` imports the Three.js window implementation even for ordinary assembly. A generic runner alone will not remove those dependencies.

Conversely, the legacy selector is intentionally public. Its audio default is behavior, not a comment to delete. The App's `liveSceneOperationPort.ts:27-34` authorizes one particular extension.

**Smallest fix:** Make claims carry the required generic properties and source-verification behavior. Move shared window algebra to its existing host owner. Preserve the compatibility alias and the existing authorization boundary explicitly. Delete engine-specific routing and capture imports, not every literal occurrence of a public identifier.

**Clearance:** A browser fixture unrelated to Three.js draws through the generic path with no host edits. Duplicate ownership refuses. Removing the world pack preserves ordinary 2D export, rejects a missing world visibly, and does not transfer its authorization to the new pack. Replay theme-background, audio and legacy-selector tests.

### 6. [blocking] Device evidence has no authoritative request-to-result chain

**Evidence:** `plan.md:26,75`; `inputs.md:19,83`; `tasks.md:16-17`. Agent `ffmpeg/python_adapter.py:65-72,324-375,464-466,545-548`, `_python_adapter_child.py:123-134`, `task_adapter.py:573-599`, `astrid/sdk/execution_receipt.py:157-179,211-232`. Runtime `runtime_protocol/store.py:2534-2547`.

`runtime_problem()` checks interpreter availability. `check()` currently returns a nonblank version string. The check and the render are separate processes. The Runtime clip selector accepts project, revision, clip and optional quality, not arbitrary caller device evidence. The Move D receipt validator rejects unknown fields.

**Unsafe interleaving:** Check process reports a GPU; it exits. The render process cannot allocate that GPU and selects CPU. A preflight-derived GPU key is used to publish CPU frames. A later GPU request hits that entry and receives a false receipt.

**Smallest fix:** Separate requested policy, checked capability and actual execution evidence. Preserve the legacy check result. Require the drawing process or browser context to verify the effective device before drawing and bind that evidence to publication. A mismatch or unavailable mandatory witness must refuse or discard the attempt, never relabel it.

Use the existing per-window provenance in `ffmpeg/elements.py:595-602`, `ffmpeg/run.py:574-575` and the harvested sidecar in `actions/render/run.py:285-325`. Bind it through the existing output-digest contract where applicable. Do not invent a parallel Move D receipt or silently add fields to its closed schema. Reserve any necessary shared-contract change with Plans 54/55.

**Clearance:** Test check/render disagreement, a device change between chunks, an unchanged-device hit, a changed-device miss, and a cache hit whose receipt identifies the original drawing device rather than implying fresh execution.

### 7. [blocking] The GPU refusal default is not enforceable at the proposed boundary

**Evidence:** `inputs.md:83`; `tasks.md:17,22`; `plan.md:32,57`. Agent `core/rendering/routing.py:60-72`, `renderers/clip_runner.py:3-6,89-95`, `core/rendering/contracts.py:758-775`, `astrid/sdk/execution_request.py:267-276`.

Routing asks for static support without execution. It does not possess a trustworthy paid-device commitment. The draft neither identifies the approved request carrying that commitment nor gives a caller a defined software opt-in. Adding a live device probe to structural routing would also change Plan 128's no-launch guarantee.

**Unsafe interleaving:** Window one renders successfully; window two discovers that its mandatory GPU is unavailable. The film has already consumed work before the promised up-front refusal. A warm CPU cache can bypass the same policy if checked first.

**Smallest fix:** Keep static routing pure. Perform dynamic admission against the trusted request before drawing or accepting inappropriate cache entries; verify again at execution. For a required GPU, reject software and unknown results with the requested device, observed device and recovery. Permit explicit local software work without allowing a local opt-in to authorize paid fallback. Keep remote dispatch and human spending approval outside this plan.

**Clearance:** A mixed film with a failing second renderer draws zero frames under the strict policy. A warm software cache cannot satisfy a GPU-only request. The same setup works with an explicit authorized local software choice.

### 8. [blocking] The GL ladder is implementable, but PS-9 targets the wrong launch boundary

**Evidence:** `inputs.md:18,27`; `tasks.md:22`. Agent `remotion/remotion.config.ts:21`, `renderers/threejs/run.py:72-77`, `renderers/remotion/run.py:1417-1437,1510-1525`, `remotion/src/astrid-frame-worker.mjs:187-191,346-360`, `core/execution/remotion_host_session.py:243-248,325-333`.

The software configuration and its history are correct: `d9fff4f8e`, 22 August 2026. The uncertainty over per-invocation selection is already resolvable. The locked renderer's `dist/options/gl.js:6-13,70-85` supports the named values and gives CLI flags precedence over configuration. `dist/open-browser.js:36-67,92` accepts `chromiumOptions.gl`. The locked CLI's `dist/render.js:98,140` uses that option.

The delivery CLI and retained still browser are different paths. The current frame worker supplies only `headless: true`; its host validates a closed request. `native-scene.mjs:8-17` prepares a Node bundle, not a browser launch.

**Smallest fix:** Use a per-invocation GL choice on the actual delivery command and retained-browser launch. Include `renderers/remotion/run.py` and the host-session boundary where needed. Preserve ordinary 2D behavior. Treat platform/backend names as candidates, not evidence that hardware was used. Key retained sessions by the effective policy and verified environment; do not reuse an incompatible live browser.

**Clearance:** Prove option propagation and changed-session invalidation on CPU, preserve ordinary capture, and require a real-world render with observed GL vendor/renderer, nonblank reference frames and hardware evidence before claiming GPU support. `angle` by itself is not that evidence.

### 9. [blocking] One window per shot changes existing overlap semantics

**Evidence:** `plan.md:25,74`; `tasks.md:15`. Agent `ffmpeg/elements.py:85-110,581-594`, `ffmpeg/support.py:618-657`, `ffmpeg/python_adapter.py:575-583`; `test_python_element_adapter.py:439`, `test_ffmpeg_elements.py:85,139,447`.

Same-renderer overlaps are deliberately composited together. Splitting every authored clip makes overlapping resolved media clips on the same track, a combination the assembler rejects or cannot reproduce. The claim that a changed shot never redraws any neighbor also ignores shared source revisions.

**Smallest fix:** Split touching **non-overlapping** scene intervals, retain same-renderer overlap groups unless a separate composition proof justifies changing them, and preserve the cross-renderer refusal. Define which resolved claims are scenes without another engine-name test. State the cache guarantee for unchanged independent pixel inputs, not shared-package mutations.

**Clearance:** Exercise three touching shots, a genuine overlap, cross-track alpha, unchanged Remotion grouping, changed shared-source digest and moved-window identity. Assert real cache hits and renderer invocation counts, not merely three different hashes.

### 10. [blocking] Chunk resumption lacks the commit rule and resource bound

**Evidence:** `plan.md:27,76`; `tasks.md:18-20`. Agent `ffmpeg/python_adapter.py:511-600`, `ffmpeg/elements.py:554-569`, `clip_runner.py:74-79,165-178`.

The existing renderer writes whole raw clip spools before encoding. The existing cache publishes one `.mov` using `os.replace`. Neither supplies a defined chunk contract. The draft does not specify what `seekable` guarantees, who chooses the bound, what counts against it, or how completed chunks survive interrupted publication.

**Unsafe interleaving:** Attempt A completes chunk one, starts chunk two and is cancelled. Attempt B starts the same shot with a new device or source. It sees a partially written chunk, or A completes late and replaces B's result. The film can contain mixed devices, an incorrect time origin or stale bytes.

**Smallest fix:** Define half-open chunk intervals, absolute shot-relative frame offsets, source/version/quality/device identity, a concrete byte bound and atomic validated publication. Keep private partials out of lookup. Verify size, frame count and content evidence before reuse. Fence stale writers and require one device fingerprint for the shot. Preserve whole-shot behavior for non-seekable renderers.

Define the opacity contract separately: validate transparency before discarding alpha, not after encoding into an RGB-only format. A false declaration on the last frame must still fail.

**Clearance:** Crash before and after chunk publication; corrupt a finished chunk; race two attempts; change device or quality; measure maximum raw spool bytes; compare resumed frames with an uninterrupted render. Prove a late transparent pixel is detected.

### 11. [blocking] Cancellation cannot claim an orphan-free tree from child disappearance alone

**Evidence:** `inputs.md:20,57,107`; `tasks.md:20`. Plan 38 `plan.md:41`, `tasks.md:110-118`. Agent `python_adapter.py:278-321`, `core/execution/process_group.py:668-673,781-789,801-843,851-857`; `tests/packs/rendering/test_ffmpeg_elements.py:599-645`.

The current adapter already launches under owned custody and has a timeout/cancellation witness. The draft omits that specific test. More importantly, the retained observed set is not proof of complete descendant history. Plan 38's Agent branch is not landed at the pinned base; the comparison shows 46 unique commits.

[Issue #1514](https://github.com/banodoco/astrid-dev/issues/1514) covers lease loss, poisoned sessions and occupancy recovery as well as cancellation. It is not evidence that Plan 38 has solved every recovery case.

**Unsafe interleaving:** The worker acknowledges cancellation and dies before the process owner observes the descendant exit. The caller still has a cancellation receipt but no legal clean-stop witness. Restart must not treat that receipt as release of custody.

**Smallest fix:** Reuse the retained launch owner, terminate and verify through the existing custody interface. Preserve uncertainty when the required witness dies. Do not substitute PID disappearance, a timed-out wait or a cancellation acknowledgment. Retain committed chunks independently of a failed or uncertain active attempt.

**Clearance:** Exercise direct and inherited process groups, cancellation during render and encoder backpressure, late child creation, lost witness and retry. A missing witness must fence the affected execution rather than report clean completion. Replay against the accepted Plan 38 pin without reopening its direct-launch hold.

### 12. [blocking] The Blender witness and installed proof cannot be established by the assigned tests

**Evidence:** `plan.md:57,71-83`; `tasks.md:9,13,24-25`. Agent `tests/fixtures/renderer_packs/test_renderer_example.py:18-69`, `test_installed_pack_element_contracts.py:51-78`; Plan 145 `tasks.md:13-21`; Plan 142 `tasks.md:15-16`.

The proposed Blender pack lacks a named element definition connecting `runtime.adapter` to its contribution. The existing renderer example tests the hello pack. Its closing test explicitly requires an App checkout, npm dependencies and Runtime, not just the Agent pytest wrapper. The installed-element tests cover resolution of contract resources, not installed Blender admission.

PS-11 proposes two copies of the pack. Its no-core-change comparison is also ambiguous: comparing the whole project to its original base will include PS-8's intended core edits.

**Smallest fix:** Use one pack and generate or stage the test copy from that source. Include the element declaration, deterministic scene inputs, supported executable/version behavior and a missing-Blender refusal. Compare the pack-only commit against the frozen post-contract host. Reuse 145's installed selection and removal harness. Assign a real Blender CPU venue; CPU-only does not mean Blender is installed.

**Clearance:** Demonstrate the unchanged host discovers and draws the added pack, and a real installation can remove and restore it. Record the exact host-before/host-after diff, runtime version and frame evidence. If installation or Blender is unavailable, the second-engine claim remains open rather than passing on a synthetic fixture.

### 13. [blocking] The dependency graph contradicts the writer reservations

**Evidence:** `tasks.md:7,13-27,38`; `inputs.md:61,71,77-81`; `plan.md:49-59`.

PS-1 retains contract files until RS1, but RS1 requires PS-2 and PS-3, which edit those same files. PS-2 and PS-3 are presented as parallel writers of `elements.py`. PS-4 through PS-7 repeatedly share `python_adapter.py` and `clip_runner.py`; PS-6 and PS-8 both change the descriptor surface. PS-11 depends on RS1 while requiring the entrance PS-8 has not introduced.

The prose calls RS1 a Phase 0 review, but its dependency set excludes PS-4 through PS-7. The graph does not encode the external waits it describes.

**Smallest fix:** Move the declaration and execution-evidence decisions before their consumers. Release writer reservations at each accepted handoff, not at a later review that requires those same writers. Give PS-11 the frozen process contract as its actual producer. Separate fixture preparation from producer pinning and record who clears each external wait.

**Clearance:** Withhold TH-3, EA-2f, the custody landing and hardware access in turn. Independent fixtures and specification work should remain eligible; only their consuming integration and qualifying claims should wait. No two runnable cards may claim the same writer.

### 14. [blocking] Qualification and the promised completion criteria disagree

**Evidence:** `inputs.md:27,29,96-99`; `plan.md:71-83`; `tasks.md:22,24-27`. `releases/20.md:51-52,167-177`; `releases/20/qualification.md:3`.

The plan promises real GPU rendering, a real second engine and an installed candidate, but its final proof is CPU-only and transfers the decisive claims to a qualification plan that has not accepted them. It has no recorded owner, venue or gate for those additions.

The draft's App pin does not contain `clipCopyClient.ts`, `clipCopyClient.test.ts` or `TimelineRenderer.rendered.test.tsx`. Those files do exist at the inspected R19 App pin. PS-0 only queries Agent branches.

**Smallest fix:** Pin all three receiving repositories and the relevant dependency/build identities. Make the release Lead explicitly accept the installed, GPU and Blender qualification work, or include it in the plan with an authorized venue. Distinguish contract acceptance from hardware qualification without weakening the headline outcome.

**Clearance:** Each open claim has a named accountable holder, exact candidate, venue, failure behavior and decision gate. An unavailable machine cannot turn a required result into a passed card.

### 15. [non-blocking] The branch comparison overstates Plan 125's residual work

**Evidence:** `inputs.md:50-59,94`. The broad three-dot delta at `cc71e23c1` includes earlier renderer work already present on R19. The actual EA-2f implementation commits `5e0bc574e` and `edbab3708` identify the quality change in `task_adapter.py`, `elements.py`, `pack.yaml`, SDK and tests.

**Impact:** Treating the inherited branch history as the writer list blocks unrelated preparation and conceals the SDK handoff that does matter.

**Smallest fix:** Use `plans/125-element-runtime-adapters/tasks.md:21-25` and the residual implementation commits to reserve writers. Wait on EA-2f where its quality contract is consumed, not the entire Plan 125 review or Safari witness. Preserve EA-2g/h and EA-3b checks for the claims that actually consume them.

### 16. [non-blocking] Narrow the cost, documentation and ownership claims

**Evidence:** `plan.md:11,17,29,32`; `inputs.md:18,21,99`; `tasks.md:23`. Agent `docs/reference/threejs-renderer.md:27,69`, `worlds-authoring.md:269,602`.

The `swangle` discrepancy is real. The software-WebGL authoring guidance, however, currently describes the configured software path; its independent SwiftShader host check need not disappear. The proposed search for forbidden strings is not a documentation correctness test. Plan 15 concerns OpenShell and Plan 47's completed scope concerns generation-pack stress tests; neither alone owns a future downloaded scene-renderer admission contract.

The 3–4-day Phase 0 estimate has no evidence covering the protocol, crash recovery, concurrent publication and qualification work now exposed.

**Smallest fix:** Document the effective backend policy and recovery at the relocated owner, retain intentionally software-only checks, cite the trust boundary accurately, and re-estimate after the scope and dependencies are corrected. Use `release/<N>/plan-153` for a release-assigned product branch, not the proposed `plan/<NNN>-...` convention.

## Owner decisions

| Decision | Recommended ruling |
|---|---|
| **D1 — placement** | **B.** Early R20 after R19 publication. Permit an independently justified R19 timing repair through the existing owners, not the proposed eight-card phase. |
| **D2 — declaration** | Keep the explicit `draws: process \| browser` vocabulary if desired, but define it once on the typed clip-renderer descriptor. No duplicate whole-film or `pack.yaml` switch. |
| **D3 — time** | Adopt the existing source-time semantics, including authored trim, rate and window offset exactly once. Preserve live-preview behavior. Specify the compatibility rule for legacy process renderers before implementation. |
| **D4 — fallback** | A required GPU must refuse unknown or software execution. An explicitly permitted local software choice may proceed with visible evidence. No implicit paid fallback and no new spending authority. |
| **Additional scope decision** | Choose whether measured resource-management improvements are required in the first renderer delivery. My recommendation is to prove the open seam first and keep chunking/opacity independently deliverable. |

No lack of response should select a release placement or authorize a run.

## Review-budget judgment

The draft proposes three rounds: RS1 at most two, R at most one. Three is within the general allowance for cross-repository work, but the second early round has no independently identified purpose. R19's recorded planning boundary also says at most one RS1 and two R rounds (`releases/19.md:210`).

**Recommend two rounds total:**

| Stop | Maximum | Reviewed artifact | Why it earns the round |
|---|---:|---|---|
| RS1 | 1 | Integrated clip descriptor, timing oracle, device/receipt authority, legacy compatibility and publication contract | A mistake here would force both engines, cache handling and consumers to be rebuilt. |
| R | 1 | Joined candidate, negative cases, recovery evidence and exact outstanding qualification claims | Detect cross-path failures that individual renderer tests cannot expose before acceptance. |

Independent fixture preparation need not wait for RS1. Implementations depending on the reviewed contract do. No extra review per difficult card. The owner's agreement remains pending; `tasks.md:27` must not say it is agreed before that occurs.

## Card check

The Agent baseline contains the fifteen named Python test files and the worker wrapper. Existence is not sufficient coverage. The draft's two App tests require the newer App pin, and some named Python selectors invoke additional repositories and real tools.

Four of thirteen build cards currently use X or S, just under one third. The aggregate proportion is not the issue. PS-1 is over-routed once the timing decision is fixed; PS-8 and PS-7 are under-specified for their assigned routes. PS-10 is technical documentation rather than taste work.

| Card | Assessment |
|---|---|
| PS-0 | **FIX — N.** Preserve D1 wait for execution. Separate reusable fixture preparation from integration pins; reuse TH-1 controls. Pin Agent, App and Runtime, and test that the new fixture is actually loaded. |
| PS-1 | **FIX — RESOLVE, S → X.** Resolve D3 with the source-time oracle. Include the child job constructor, range projection, old job modes, quality-aware copy and host tests. Clock composition is the remaining X interaction. |
| PS-2 | **FIX — N.** Specify touching versus overlapping intervals and the scene-claim decision. Preserve existing overlap and Remotion behavior. Reserve `elements.py` after the preceding writer. |
| PS-3 | **FIX — X.** Define the trusted preflight-to-execution evidence handoff, legacy result compatibility, receipt location, publication verification and required test consumers before dispatch. |
| PS-4 | **FIX — N after policy contract.** Record D4 and the trusted request producer. Test preflight before any film frame, software-cache rejection and authorized recovery. Do not launch probes in structural routing. |
| PS-5 | **FIX — X.** Specify chunk boundaries, durable commit identity, byte accounting, concurrency and restart rules. Depend on the accepted seekable descriptor and fingerprint, not just cache grouping. |
| PS-6 | **FIX — N after contract.** Move declarations into the clip descriptor. Limit encoding changes to eligible outputs. Verify alpha before dropping it; include late-frame transparency and transparent-overlap controls. |
| PS-7 | **FIX — X for the custody/publication race.** Include `test_ffmpeg_elements.py::test_cr2_owned_renderer_child_stops`, the actual cancellation seam, uncertain-stop behavior and replay against the accepted 38 pin. Remove PS-4 as a blanket wait unless it supplies a specific consumed interface. |
| PS-8 | **FIX — split contract decision from implementation.** Freeze typed descriptor, browser resource ownership and alias behavior before RS1. Then N/X wiring against the accepted TH-3 host, including all residual routing, digest, support, composition and omission paths. |
| PS-9 | **FIX — X.** Include the actual CLI and retained-session launchers and worker tests. Preserve ordinary 2D behavior. Separate CPU decision proof from mandatory hardware evidence. |
| PS-10 | **FIX — N.** Use the relocated world documentation and explain verified selection, limits and recovery. Read back against actual behavior, not absence of backend names. |
| PS-11 | **FIX — N once the descriptor is frozen.** One real pack with a declared element, qualified adapter and scene. Depend on the usable process entrance. Pin the pre-addition host and provide a real Blender venue. |
| PS-12 | **FIX — N for a prescribed replay.** Correct live-versus-copy expectations. Name installed inventory, omission/restoration, quality, clock, device and restart selectors, candidate tuple and qualification holder. |
| RS1 | **FIX — S independent review, maximum 1.** Review the frozen contract before dependent builds; correct its dependencies and remove the contradictory reservations. |
| R | **FIX — S independent review, maximum 1.** Review the actual joined candidate after required proof. Record the budget as pending until agreed. |

## Evidence required to clear the hold

The blocking findings are **1–14**. The revised planning pack should supply:

- A typed, admitted clip-renderer contract with browser and process bindings, preserved legacy behavior, and no competing execution authority.
- A source-time oracle and explicit live-preview versus managed-copy contract, including overlapping windows and existing quality controls.
- A request-to-device-to-publication evidence chain, with refusal, crash, cancellation and stale-writer cases resolved.
- A corrected dependency table based on the real TH-3, EA-2f, R19-CC1 and custody handoffs, with no overlapping writer reservations or unsupported waits.
- A frozen-host second-engine proof, an executable installed-candidate matrix, named qualification owners and an agreed review budget.
- The owner's placement and scope decisions recorded separately from execution authority.

The planner should check and disposition each finding against source, amend the affected cards and obtain a fresh independent check of the corrected boundaries. The next decision is approval of that revised scope, not implementation or release authorization.