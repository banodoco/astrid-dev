# 125 — Element runtime adapters

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-125 c5e44db0d988ef6a23fc4da320c45c30742ccc05. Element adapters stage 1 shipped in Release 17 at d4904ca609d2b57e4457b172f65a74ea771d478b. Pick up shared work from Release 18 main after 128.

**Project:** Element runtime adapters

**Goal:** Elements can be drawn by renderers that do not run in the browser (Python first, then Blender and others contributed by packs), each through the FFmpeg path's cached element windows with transparency, and the editor previews them with automatically rendered proxies.

**Status:** active

**Owner:** portable-generation-orchestrator

**Estimate:** About 8–12 engineering days across four stages (stage 1 about 1–2 days, in Release 17; stage 2 about 3–4 days, stage 3 about 1–2 days and stage 4 about 2–3 days, in Release 18 by the Lead's placement).

**Waiting on:** Release 19 · [portable-generation](../../releases/18/briefs/portable-generation.md). Waiting on `astrid-runtime#224` landing (Plan 128 is done; `EA-2f` already landed in `astrid-agent#1152` + `astrid-app#599`); preserve the Safari and HEVC-alpha gate for `EA-3b`.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [LS-004 — A creative ecosystem across modalities isn't yet established](../../vision/gaps/LS-004-cross-modal-foundations.md) (primary). This plan claims no gap closure; element renderers outside the browser, such as 3D, are a cross-modal foundation for the gap.

## Outcome and scope

A creator can place an element whose drawing is done by a server-side renderer (Python in stage 1, Blender and other pack adapters in stage 4), and the final render uses the same cached element windows as browser-drawn elements, with transparency. Stage 2 gives the editor a lower-quality preview proxy of the same adapter and frames, rendered automatically after an edit. Stage 3 fixes the transparency path and proves it in Chrome and Safari. Stage 4 lets packs contribute adapters, with AI generation kept on the single generation path.

Included: the element `runtime.adapter` dispatch in the FFmpeg element pass; the Python adapter contract; preview proxy tasks and editor playback; the base-track alpha fix; alpha fixtures; pack registration of `element-adapter`.

Deferred: whole-timeline renderers (the host hard-codes two renderer ids, so adapters plug into the element pass instead); a third-party 3D pack and stronger isolation of untrusted pack code (F-004, Plan 47, Plan 15); three.js itself (a later adapter, see the Plan 11 relationship in [inputs](inputs.md#owner-decisions)); automatic re-render of AI generation results.

## Existing work and decision

Reuse what exists rather than rebuilding it:

- The `runtime: {adapter: ...}` field in element.yaml (astrid-agent `astrid/core/element/schema.py:557-577`); the only adapter today is `remotion` (astrid-agent `astrid/core/element/catalog.py:270-290`), and nothing dispatches on it in the render path yet.
- Element windows: the FFmpeg element pass renders each window once as ProRes 4444 with alpha, cached by a sha256 of the sub-timeline, asset digests, element source, theme and renderer (astrid-agent `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py`, with `render_window` already accepted by `resolve_element_clips`; `run.py:323` does not pass one yet).
- Free-string clip types: `is_element_clip` treats an unknown type as an element (astrid-agent `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py`), so no timeline schema change is needed.
- Render tasks through `/v1/tasks`, which dedup identical specs, report progress and support cancel (astrid-runtime `store.py`, `service.py`).
- Editor placeholders and `materialRefs` statuses for pending material (astrid-app `compositions/VisualClip.tsx`).
- Design sketch: `docs/design/ephemeral-derived-artifact-lifecycle-plan.md` in astrid-agent (not built; recipe, source digest, regeneration, rehydration). Timeline media entries already carry `origin: refreshable-from-generation` (astrid-agent `banodoco_schema.py`), but nothing refreshes them yet.

Prior plans this builds on:

- [Plan 11](../11-threejs-pack/plan.md) (three.js pack) already defines a clip-type contract (render, ready, dispose). Its step 0, whether an installed pack can run a renderer, is what this plan answers with element adapters.
- [Plan 69](../69-project-elements/plan.md) (done): project elements load in every editor and render the same in preview and final render.
- [Plan 78](../78-live-custom-element-editing/plan.md) (active): live custom-element editing; trusted local pack code.
- [Plan 87](../87-render-works/plan.md) (active): the renderer works end to end; decision RN-5b, one pack projection and one revision identity.
- [Plan 32](../32-generation-placement-targets/plan.md): one generation path, placement decided once.
- [Plan 25](../25-cloud-assist-v1/plan.md): consent and cost controls for remote work.
- [Plan 06](../06-packs/plan.md) (done): pack discovery, trust and transaction foundations.

Smallest sound approach: one adapter dispatch inside the existing element pass, with the same cache and compositor. Preview and final render use one adapter at two qualities, so no second renderer is introduced. The design note weighed whole-timeline renderers and rejected them for the reasons above. The source design is summarized in [inputs](inputs.md#planning-evidence).

## Sequence and readiness

Shortest path: stage 1 (adapter for final renders) → stage 2 (proxies) and stage 3 (transparency, can run in parallel with stage 1 after the alpha fix) → stage 4 (pack adapters, after stage 1's contract is proven). Stage 2 depends on stage 1's adapter declaration and cache key.

Constraints the plan must keep (from the design record):

- Install and trust: a pack runs only after an explicit install, and opening a project never runs pack code (Plan 06). Local pack code is trusted creator code with no sandbox (Plan 78). Isolating untrusted code is deferred to F-004, Plan 47 and Plan 15.
- Renderer selection by declared capability, not by a hard-coded name (Plan 11 scope review).
- Preview equals export: preview and export use one compiled artifact with one revision identity (Plans 69 and 87, RN-5b). Proxies are the same adapter and the same frames at a different quality; the owner's ruling is in [inputs](inputs.md#owner-decisions).
- Content digests are verified by the Runtime, and caches are keyed by bytes plus versions (Plans 79, 80, 82, 110). The Python element cache is keyed more narrowly; see its limits in [inputs.md](inputs.md#source-identities) (review RS1.2, 9 Dec 2026).
- Generation: one generation path and one placement decision; expensive or remote work needs consent and spend limits (Plans 25 and 32).
- No cloud lock-in: no capability is cloud-only, and work never moves to the cloud without the creator choosing it.

Unknowns to check first (from the design note, not yet resolved): the timeline-commit hook point that triggers proxies (`runtime_protocol/timeline_commit_*`); whether `materialStatuses` can be fed from a runtime poll without changing the provider; how mixed windows interact with the gap rules (`support.py:565-591`, `_text_below_element_reasons`); Safari HEVC-alpha playback; whether `docs/contracts/render-backend-v1.md` (astrid-agent) conflicts with the adapter contract.

Review and sense check: the plan touches a cross-repository contract (astrid-agent, astrid-runtime, astrid-app and astrid-marketing) and user-visible playback, so a [sense check](../../agent/shared/workstreams/sense-check.md) is required on the written plan before it is `ready`. Review rounds are not yet agreed; see [inputs](inputs.md#planning-evidence).

## Interfaces and handoff

Consumes: element.yaml `runtime` and `sourceClosureSha256` (astrid-agent); the element-window cache key; the Runtime `/v1/tasks` route; the `render-backend-v1` contract (astrid-agent `docs/contracts/render-backend-v1.md`); pack registry `rendering:` entries (`registry.py`, pack schema v3).

Produces: the Python element adapter contract v1 (`runtime: {adapter: python, entry, function, mode: sequence}`), with the adapter id, contract version and element digest as its identity in the cache key; the proxy descriptor and quality setting for the editor; `type: element-adapter` pack entries in stage 4. The adapter contract draft is in [inputs](inputs.md#source-identities).

What creators get in Release 17: Python elements render in the final render only. The element catalog reports their preview as `blocked` until stage 2's proxies (Release 18), a temporary gap in "preview equals export" that the owner acknowledges by approving the Included line. They run on Astrid's own Python with the pack on its path; pack Python requirements are not installed for them, so an element can import only what Astrid's Python already has (the Minkhole elements use Pillow, numpy and OpenCV, which it has).

Stage 1 branch: astrid-agent `release/17/element-runtime-adapters`, merged into `release/17/plan-125` (cut from `release/17/main` at `3280b4d6`), which lands by [astrid-agent#745](https://github.com/banodoco/astrid-agent/pull/745). Stages 2 to 4 go to Release 18 by the Lead's placement.

## Completion

Stage 1: the Minkhole opening wrapped as a Python element in astrid-marketing's `resources/video` pack renders through Astrid and is compared with v40. Historical record (RS1.18): no comparison threshold and no exact command were fixed in the stage 1 card at dispatch, so the earlier wording that said they were is corrected here and not treated as evidence. [Astrid-agent#745](https://github.com/banodoco/astrid-agent/pull/745) instead reported measurements taken at `d008045f720acab92d956c6ff2a0ffa8c606c9d0` on the whole 122 s film: frame count matched v40, audio was sample-identical, the Python scenes measured 39–46 dB PSNR against v40's lossy encodes, and a cached re-render's video stream was identical. Those measurements are the historical proof; they are not a pre-fixed pass bar, and the sense check's suggested example criteria (finding 4, 6 Dec 2026) were not recorded as accepted before them. A wrong frame count, a wrong frame size or a non-zero adapter exit must fail the render and name the clip and element. At stage 1 (`d008045f`), a timeline with only Python elements renders without Remotion on the FFmpeg backend; through the host the render still waits on Remotion validation (review RS1.1, 9 Dec 2026). Later joined-head behaviour under Plan 128 is separately authorized and is not stage 1 evidence; see [inputs](inputs.md#source-identities). On the joined stage 1 and Plan 128 head this promise is narrower: it holds for bundled clip renderers whose source digest is admitted, and a project-local pack such as this one is not rendered through the host (Lead DECISION [7581140493](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7581140493), 10 Dec 2026). The comparison with v40 was made at `d008045f` and is historical; no comparison on the current head is claimed.

Stage 2: editing an element clip produces a preview proxy automatically, shows a "rendering" badge while it renders, keeps the last good proxy on screen, and cancels a superseded proxy.

Stage 3: a transparent clip on the base track shows transparency over black in the final render; alpha fixtures pass through the compositor and editor playback in Chrome and Safari.

Stage 4: a pack-contributed element adapter (Blender first) registers through `type: element-adapter`, and an AI generation result is re-run only by an explicit action.

The limits of each proof are stated per stage in [tasks](tasks.md). This plan authorizes no execution and no release placement by itself.
