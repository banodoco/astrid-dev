# Sense check re-check — Plan 128

**HOLD**

**Line references** point at astrid-dev commit `775d08dd7`.

**Commits read** · astrid-dev `775d08dd7` (`claude/nifty-lamport-1fbr9h`), astrid-agent `84602b4d` (`release/17/main`), astrid-app `8187f39`, astrid-runtime `def73d7`. I checked the cited code against those revisions and treated the recorded spike measurements as evidence. I ran no renders or tests and edited no files.

The smaller plan still serves the end state. One pack registration, FFmpeg assembly, and one manual clip-render path shared by the editor and agent are enough for the first milestone. The missing piece is an end-to-end contract for a renderer contributed by an ordinary eligible pack. The example needs to prove that its clip can be authored, routed, rendered on its own, and shown in the editor through the same path as the built-ins. The mixer, segment planner, installed-pack execution, and automatic scheduling can stay outside this milestone.

## Original findings

Plan-local references below are relative to `plans/128-pack-renderers-assembled/`.

| # | Status | Re-check |
|---|---|---|
| 1 | resolved | `plan.md:25,55` and `tasks.md:29` retain FFmpeg’s structural checks and widen the existing route. The pinned implementation confirms the default in `astrid-agent/astrid/core/rendering/routing.py:47`. Positive fallback remains a separate issue under #2. |
| 2 | still blocking | `tasks.md:29` promises positive support and an early refusal, while leaving `choose_renderer` otherwise unchanged and claiming that world-only timelines keep their route. The pinned chooser can return Remotion after FFmpeg refuses, and it has no Three.js branch. The established implicit Three.js selection is in App. Specify the complete-timeline support decision for omitted selectors, preserve the existing App and explicit Three.js routes, and prove refusal when no backend can draw the complete film. `astrid-agent/astrid/core/rendering/routing.py:47`, `astrid-app/src/tools/video-editor/lib/renderRouter.ts:684`. |
| 3 | still blocking | CR-3 names the CLI, host, export adapter and App gate. Its dependency-aware preflight is assigned to the export adapter, while the generic host also treats FFmpeg element clips as requiring Remotion. Apply the selected renderer’s dependency decision at both boundaries and prove Python-only works without Remotion while world capture still requires it. The adapter rejects `backend` and `backend_config` at `task_adapter.py:361`; `:335` begins decoding and preflight. `tasks.md:29`, `astrid-agent/astrid/core/execution/host_render_support.py:124`, `astrid-agent/astrid/packs/rendering/actions/render/task_adapter.py:335`. |
| 4 | resolved | The fixture uses sequential narration, the mixer is separate, and overlap remains an explicit limit. `plan.md:44,98`, `inputs.md:86`. |
| 5 | resolved | CR-2 tests a real Runtime write and lookup before RS1. A relation is conditional on having legitimate endpoints. Runtime requires distinct objects already in the project. `tasks.md:27`, `astrid-runtime/runtime_protocol/service.py:6693`. |
| 6 | still blocking | The single-clip render fixes the window-versus-clip mismatch. CR-2 and CR-5 still leave frame placement, source trims, baked transforms and alpha compositing unspecified. An already drawn copy can be trimmed or transformed twice. Put those rules in the CR-2 contract and prove playback with a nonzero trim and a baked transform. `tasks.md:27,30–31`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:113,552`. |
| 7 | resolved | CR-2 makes the agent authoritative for identity from resolved inputs and requires proof of how the App learns the current identity. The window key already has explicit asset, element, theme and renderer inputs. `tasks.md:27`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:142`. |
| 8 | still blocking | Captures have moved out of export, and CR-4 keeps the last good copy on failure. CR-2 still proves only a serial write/read. CR-4 leaves the publication boundary, concurrent completion, and recovery from missing bytes open. Require completed, readable bytes before publication, verify identity before displaying a result as current, and prove a late result and a missing-byte retry. Runtime’s managed task publication already has a fenced completion path to evaluate. `tasks.md:27,30`, `astrid-runtime/runtime_protocol/service.py:10785`. |
| 9 | resolved | Python is the worker-only proof. The reviewed world extension is the live control. `plan.md:102–103`, `astrid-app/vendor/astrid-browser/astrid/packs/rendering/ui/threejs-live-editor/extension.tsx:125`. |
| 10 | resolved | The revised prior-art summary and CR-5 use the per-clip dispatch and preserve disabled and unavailable states. The distinction between a new worker-renderable type and an unknown type is a new contract gap under N2. `inputs.md:20`, `tasks.md:31`. |
| 11 | still blocking | CR-1 adds registration-time eligibility and a cache digest. It does not bind the actual entry and code at launch to the admitted source, including the element pack reached through the built-in Python adapter. Reuse the selected-pack custody checks, name the allowed origins explicitly, and prove refusal for an ineligible nested element and changed or disabled code. The generic registry also regards managed and explicitly supplied extra roots as eligible, so its predicate alone does not define this plan’s narrower policy. `tasks.md:26`, `astrid-agent/astrid/core/rendering/registry.py:643`, `astrid-agent/astrid/core/pack/imports.py:112`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py:263`. |
| 12 | still blocking | The narrow registration, duplicate claims, native precedence and intermediate validation are reflected. CR-1 and CR-3 still need a supported-semantics rule for clips owned by different renderers on the same track. The support check currently allows element-on-element overlap on the assumption that one window renders both, while grouping splits by adapter. Reject cross-owner overlap on the same track before dispatch and prove it, alongside a positive cross-track overlay. `tasks.md:26,29`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:565`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:85`. |
| 13 | resolved | Plan 128 adds no eviction. The handoff retains window pinning, hit validation, concurrent misses, launcher propagation and separate preview retention for EA-2. `plan.md:44–45`, `evidence/2026-12-07-handoff-to-plan-125.md:21`. |
| 14 | non-blocking remainder | The world crop and full-frame comparison are distinguished. CR-3 sets parity criteria before dispatch, and CR-7 records cold and cached costs. Carry alpha, colour and final audio sync into the pinned parity proof alongside cuts and text. `inputs.md:22`, `tasks.md:29,33`. |
| 15 | resolved | The editor button and CLI share a named clip-render action. Never-rendered and failed states are covered, with playback after reopening in the joined proof. `tasks.md:30–33`. |
| 16 | resolved | Automatic scheduling is withdrawn from Plan 128. The handoff retains one task per clip and identity, plus rejection of late results. The Runtime heartbeat field list is accurate. `evidence/2026-12-07-handoff-to-plan-125.md:22`, `astrid-runtime/runtime_protocol/service.py:10704`. |
| 17 | resolved | The handoff retains open-time reconciliation, accepted revision changes, referenced inputs, and project or worker lifecycle cases. `evidence/2026-12-07-handoff-to-plan-125.md:23`. |
| 18 | resolved | Automatic execution is outside Plan 128. The handoff retains enablement, local capability and storage admission, concurrency and work limits for EA-2. `evidence/2026-12-07-handoff-to-plan-125.md:24`. |
| 19 | still blocking | Automatic quality and Safari alpha are handed over, but Plan 128 still promises browser-playable alpha copies with only a headless Chromium proof and no stated browser boundary for the manual path. Qualify manual alpha playback for the browsers claimed in this milestone, or explicitly scope it to the proven browser and define the creator-visible outcome elsewhere. `plan.md:27–34,44–45`, `tasks.md:30`, `evidence/2026-12-07-handoff-to-plan-125.md:25`. |
| 20 | still blocking | The stage 1 merge and separate RS1 are recorded accurately. D1 remains pending and its fallback retains the overlapping EA-4, which Plan 125 still owns in its task table. Before readiness, record the accepted transfer on both plans, reconcile EA-2/EA-3 with CR-2/CR-4, and pin the Plan 11 source and capture entry for the chosen order. `inputs.md:73–85`, `plan.md:74–78`, `plans/125-element-runtime-adapters/tasks.md:12`, `plans/11-threejs-pack/plan.md:23`. |
| 21 | resolved | The manual milestone can close with mixed export and editor playback. Automatic previews have a named follow-on that reuses the copy contract. `plan.md:94–103`, `evidence/2026-12-07-handoff-to-plan-125.md:9`. |
| 22 | resolved | RS1 now covers both contracts before their consumers. CR-3 and CR-5 gate CR-7, and the final review gates closure. The two proposed reviews have explicit one-round maxima tied to the contracts and final result. `tasks.md:9,27–36`. |
| 23 | still blocking | CR-7 names the real harness and covers default export, reopening, invalidation and live preview. Its joined proof still omits App export admission, the manual button retry promised by Completion, and the explicit-selector regression. List those assertions and pin the command, joined source tuple and qualification row before readiness. `tasks.md:33`, `plan.md:98–111`. |
| 24 | resolved | The planning summary now gives the August removal and October owner decision separately, narrows the planner claim to joining, keeps the final-output issues open and limits the audio claim to the timeline mix. `inputs.md:16,24,29–30`, `astrid-agent/docs/development/testing-plan.md:380`. |
| 25 | non-blocking remainder | The scope, budget and run authority are marked pending, with two proposed review rounds. Exact commands and future source pins remain readiness work. `inputs.md:67–69,94–102`, `tasks.md:11–20,33–36`. |

## New findings

### N1. “Any clip” exceeds the standalone render contract

**What is wrong.** `plan.md:27` promises any clip through its owning renderer, but `tasks.md:26,30` excludes native types from pack claims and specifies only a registered window path for CR-4. FFmpeg handles media and text outside that pass. The CLI proof also stops at obtaining a playable copy, without specifying how the agent can inspect it. `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:146,513`.

**Impact.** The Python fixture can pass while common native clips have no standalone route and while the CLI returns an artifact the agent cannot readily inspect.

**Smallest fix.** Route supported native visual clips through the existing native render path on an isolated clip snapshot. Define eligibility and refusal for clips that require surrounding context. Specify the CLI result and prove the agent can inspect frames from it. Include a native visual clip in the proof.

**Blocking: yes.**

### N2. The editor cannot distinguish a worker-renderable new type from an unknown type

**What is wrong.** CR-6 contributes a new clip type, while CR-5 leaves unknown types on their existing placeholder and does not say how the editor learns that an unfamiliar clip has an eligible window renderer. The existing extension dispatch only knows the browser-side registry. Unregistered types fall through to the unsupported placeholder. CR-6 proves a window and a mixed film but never exercises editor discovery or manual rendering. `tasks.md:26,31–33`, `astrid-app/src/tools/video-editor/compositions/TimelineRenderer.tsx:1507,1577`.

**Impact.** Pack contributors could render through the CLI and still need an App code change or a reviewed browser extension to get a render button for a worker-only clip.

**Smallest fix.** Have the clip lookup return renderer eligibility for the resolved clip, including a reason when unavailable. Use that answer at the per-clip dispatch. Extend the existing example proof through the editor using a worker-only pack with no browser renderer.

**Blocking: yes.**

### N3. The clip-render proof bypasses the production request and output contracts

**What is wrong.** CR-2 can pass with a direct write/read of a throwaway copy. CR-4 calls for a clip-scope request and WebM output, but the existing App admission sends an MP4 export request, the export adapter enforces `.mp4`, and the executor manifest documents MP4 and stamped ProRes output. The revised scopes do not name the manifest or require CR-2 to prove the clip request through managed admission and settlement. `tasks.md:27,30–31`, `astrid-app/src/tools/video-editor/lib/renderRouter.ts:973`, `astrid-agent/astrid/packs/rendering/actions/render/task_adapter.py:434`, `astrid-agent/astrid/packs/rendering/pack.yaml:1082,1183`.

**Impact.** The storage proof can pass while the editor cannot admit or retrieve the same operation used by the CLI. Film export and clip capture also need distinct output identities.

**Smallest fix.** Require CR-2 to prove one real managed clip request from admission through completed output and readback, with the clip bound to the frozen timeline and a distinct artifact identity. Name the affected input and output declarations on CR-4. Prove that capture leaves the film output intact.

**Blocking: yes.**

### N4. The registration and copy-contract cards have an unstated write dependency

**What is wrong.** CR-1 and CR-2 run in parallel, but CR-2 writes a section of the contract document “from CR-1,” and uses the single-clip window key that CR-1 changes. `tasks.md:9,26–28`.

**Impact.** The integrated stop could receive a storage proof built against a provisional interpretation of the identity or require two workers to coordinate edits to the same contract.

**Smallest fix.** Let CR-2 prove the Runtime seam against a supplied identity in its own evidence, then integrate the final copy-contract section and identity binding before RS1 clears.

**Blocking: no.**

### N5. A few baseline claims are more definite than the cited evidence

**What is wrong.** `inputs.md:18` describes the default temp cache as universal, though the helper accepts `ASTRID_TIMELINE_FRAME_CACHE`, and the summary omits referenced asset digests from the key. `tasks.md:26` attributes the measured `yuva444p12le` decode specifically to the Python adapter, but the cited spike measured the Three.js world intermediate. Python code requests `yuva444p10le`; the encoder request alone does not establish the decoded format. The CLI selector citation in `inputs.md:15` points to the range branch at line 2398, with selector forwarding at line 2405. `astrid-agent/astrid/packs/rendering/actions/timeline_visualize/composed_frame.py:546`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:142,518`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py:314`, `astrid-agent/astrid/packs/timeline/cli.py:2398`, `evidence/2026-12-07-spike-threejs-element-window.md:25`.

**Impact.** The contract could treat one renderer’s measured output as proof for another, and the cache summary understates invalidation inputs.

**Smallest fix.** Say “default cache root,” include asset digests, attribute the decoded format to the world spike, measure each built-in’s output before fixing the accepted formats, and update the CLI citation.

**Blocking: no.**