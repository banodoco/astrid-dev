# H2 prior art: packs contribute renderers, each renders its part, FFmpeg assembles, the app previews each

Source: /home/user/r17/astrid-dev-plan at origin/main 8369f0c8c (read-only). Cites are repo-relative `path#heading`; where a heading does not exist the nearest one is given. "Quote" = verbatim.

## 1. strategy.md (direction)

- strategy.md#focus-now: "investigate the independent creative foundation ... aim to establish the common native core before broad cross-modal expansion." Direction only; no release assignment.
- strategy.md#version-03: Aim "Extensible foundations - People and agents can add useful tools, components, commands and capabilities through coherent extension contracts without changing core." Proven by "independent frontend/backend extensions that can be installed, updated, used and safely removed." Targeted list (generated) names plans 17, 24, 41, 47, 57, 100-106 but NOT 11 or 125.
- strategy.md#version-05: "Second modality: image ... with a powerful, extensible editing foundation."
- strategy.md#version-10: "everything ... work together dependably, quickly and extensibly"; proven by "independently created and reused foundations".
- strategy.md#decisions (2026-11-25 later milestones): "The early 0.3 milestone proves extensible contracts, not the complete later tool-building or sharing experience."

## 2. vision gaps

- **F-004 Pack lifecycle** (vision/gaps/F-004-pack-lifecycle.md#desired-state). Aspiration: pillars/liquid-software.md#packs-are-live-portable-and-extensible (primary) ("Render a pack's changes in the running app at once"; "One extension contract connects the interface and Python backend"). Gap (#gap): demanding packs not tested; "a single rendering element is not sufficient evidence for closure." Closure approach (#closure-approach): start with "a real, local rendering contribution used in an existing project"; the rest is "unplanned" (#route-to-closure). Limit: "Do not claim arbitrary dynamically generated third-party code can run safely without independent isolation evidence." Route step 1 = Plan 78 (partial).
- **LS-004 Cross-modal foundations** (vision/gaps/LS-004-cross-modal-foundations.md#desired-state). Aspiration: pillars/liquid-software.md#a-small-dependable-foundation (primary), principles/open-by-design.md#built-to-be-found-and-reused. Closure (#closure-evidence): video plus at least two non-video modality foundations; at least one contributed outside the core team; another contributor builds on it "without a bespoke core fork." Has no route table; its sources list plans 06, 17, 18, 11, 24, 43. Plan 125 says 3D element renderers are "a cross-modal foundation for the gap" (plans/125-element-runtime-adapters/plan.md#outcome-and-scope).
- **LS-003 Full-stack contributions** (vision/gaps/LS-003-full-stack-contributions.md#gap). Notes "Astrid Agent pack manifests can declare actions, UI, renderers and skills" (#current-state). Gap: "general component-owned extension points and unified live composition are unproven." Closure: a typed result used in a real timeline view, and "A second distinct extension domain validates generality."
- **LS-006 E3** (vision/gaps/LS-006-independent-creative-foundation.md#closure-evidence): preview must match commit authority: "a preview cannot bypass commit authority"; equal timeline semantics and "rendering inputs" across clients.
- **LS-005** (vision/gaps/LS-005-agent-managed-tools.md#current-state): packs exist; no proof an agent-made tool is tested on real work. Not a rendering gap.
- Pillar (vision/pillars/liquid-software.md#packs-are-live-portable-and-extensible), "We should": render a pack's change at once, including the web app; one pack runs unchanged on any install.

## 3. plans/125-element-runtime-adapters (the closest prior art)

**Plan** (plans/125-element-runtime-adapters/plan.md#outcome-and-scope): stage 1 Python adapter for final renders; stage 2 preview proxies; stage 3 transparency; stage 4 pack adapters (Blender first). Status active; owner session_011EzfW2jPWJ1svQWtYPVEnJ; waiting on RS1. Smallest approach (#existing-work-and-decision): "one adapter dispatch inside the existing element pass, with the same cache and compositor"; whole-timeline renderers rejected because "the host hard-codes two renderer ids" (inputs.md#planning-evidence).

**Task table** (plans/125-element-runtime-adapters/tasks.md, table under "# Tasks"; columns Task/outcome, Route, Depends on, Scope, Focused proof, Progress):
| Id | Scope (short) | Depends | Status |
|---|---|---|---|
| EA-1 | Python adapter, final render, ProRes 4444, cache key adds module digest; catalog `blocked` for preview | none | [x] merged d4904ca6 |
| EA-2 | preview proxies (`quality: preview`), runtime cache, cancel superseded, `VisualClip` | EA-1, RS1 | Release 18, not started |
| EA-3 | base track over black, alpha fixtures, Chrome/Safari | none | Release 18; base-over-black landed in EA-1 (#745) |
| EA-4 | pack `rendering:` `type: element-adapter`, Blender first; AI re-run on explicit action | EA-1, RS1 | Release 18, not started |
| RS1 | review stop on integrated stage 1 (astrid-agent#745), max 1 round | EA-1 | 0 of 1 used |
| R | final review, max 1 round | all others | 0 of 1 used |
Critical path: EA-1 -> RS1 -> (R18) EA-2/3/4 -> R. Stage 1 card outline (tasks.md#stage-1-card-outline): group windows by (track, adapter); dispatch in `run.py` to a subprocess, RGBA piped to ffmpeg.

**Adapter contract** (plans/125-element-runtime-adapters/inputs.md#source-identities): `runtime: {adapter: python, entry, function, mode: sequence}`; `render(params, *, width, height, fps, frames, assets, media)` yields exactly `frames` RGBA frames; non-zero exit or wrong frame count/size fails the render. #745 also adds `mode: frame` and `ASTRID_PYTHON_ADAPTER_TIMEOUT` (default 600 s), per sense-check finding 8.

**Decisions** (plans/125-element-runtime-adapters/inputs.md#owner-decisions):
- D1 owner: whole project in R17 (superseded by D4).
- D2 "Preview equals export": proxies count; same adapter, same frames, different quality, one artifact identity (Plans 69, 87, RN-5b).
- D3 name "element runtime adapters"; `python` added beside `remotion`; relation to Plan 11 is a "recommendation, not a decision."
- D4 (6 Dec 2026) stage 1 only in R17; stages 2-4 to R18.

**Sense check** (plans/125-element-runtime-adapters/evidence/sense-check.md; verdict HOLD, then ACCEPT after re-check):
- Finding 6 (`### 6.`): a Python-only timeline still waits on Remotion validation (`astrid/core/execution/host_render_support.py:124-145`, `generic_host.py:9771`); `astrid/core/rendering/routing.py:47-60` can send a mixed timeline to whole-timeline Remotion. Fix: `_has_element_clips` counts only Remotion-adapter clips; `choose_renderer` never picks whole-timeline Remotion when a Python element is present. Carried into RS1.
- Finding 10 (`### 10.`): Plan 11 step 0 is "now settled by evidence" for element-level renderers; "Two Release 18 plans may each try to answer how a pack contributes a renderer." Fix: note in both plans; decide together whether three.js becomes an element adapter, the EA-4 route, or keeps Plan 11's host. Outcome row 10 leaves this to Lead and owner.

## 4. plans/11-threejs-pack

- **Plan** (plans/11-threejs-pack/plan.md#goal-and-scope): trusted-only, default-included clip-type pack; "export through a public Remotion capture host"; keeps `rendering.threejs` alias; website planet out. Status queued, owner Unassigned, target 0.3. Release placement: releases/17.md#moved-in-and-out moves it to Release 18; releases/18.md#included-plans lists it "from Release 17." The plan text still says R17 (mismatch).
- **Steps** (plans/11-threejs-pack/plan.md#sequence): 0 freeze Lantern Valley stills (t00/t30/t54) and text-plane goldens; "Run an installed renderer through the real command path before step 5 can be enabled." 1 clip contribution, capture-host API, capability routing. 2 replace App hard-coded routing; generalise Agent timing; move compositions and npm packages into the pack. 3 parity proof. 4 separate in-repo pack, alias kept. 5 (conditional on step 0) move to poms_packs with install/update/rollback.
- **Step 0 question** (plan 11 scope review, `evidence/2026-12-02-scope-review.md#2-renderer-and-pack-in-astrid-today`): the contract says installed packs are "inspectable but not executable"; "Not confirmed: whether an installed pack can contribute a renderer command today." Renderer commands run "with the user's full permissions, with no operating-system sandbox."
- **Target seam** (scope review `#3-the-target-seam`): three things: (a) a clip type (schema, sandboxed-iframe preview, `render(sourceTime, size)` then ready, then dispose), support declared once in the manifest; (b) export "through a public 'capture host' API from the Remotion renderer" supplying frame clock, ready wait, render lock, audio muxing, timeouts; (c) "An editor extension, loaded as an installed bundle rather than vendored." App's `extensionLoader.ts` already loads installed bundles with integrity checks (`#2-renderer-and-pack-in-astrid-today`).
- **Remotion capture host**: today `rendering.threejs` borrows the Remotion renderer's internal `_execute_remotion` and render lock (`#1-where-threejs-lives-today`). Target: a public host API, so the pack stops importing another renderer's internals.
- Scope review's "renderer vs clip type" question (`#6-recommendation-for-release-17`): decided as clip type, which "opens the way to mixed timelines later."
- Other renderers listed (`#2-...`): ffmpeg, Remotion, App WebCodecs, WebGL shader preview, Plan 110.
- Contract: `docs/contracts/render-backend-v1.md` (astrid-agent) is "frozen and live"; renderer ids must start with the owning pack's id.

## 5. Other plans (what a renderer-pack plan touches)

- **69 project-elements** (done, R15; plans/69-project-elements/plan.md#outcome-and-scope): project effects/components load in every editor and "render the same in preview and in the final render." Admission compiles via `astrid/core/element/project_packs.py` (inputs.md#owner-decisions); "render stages the same compiled module the preview uses."
- **78 live-custom-element-editing** (active; plans/78-live-custom-element-editing/plan.md#existing-work-and-decision): agent writes a pack element and applies it in one commit; "trusted local pack code"; no sandbox. Touches element registry and admission (tasks.md). Route step 1 for F-004.
- **18 timeline-editing** (queued; plans/18-timeline-editing/plan.md#release-17-phase-a-cut-down): "A pack ships a named timeline command"; A0 adds a `timeline.operation` registry contribution. Moved to Release 18 (releases/18.md#included-plans). Touches the pack registry shape a renderer contribution would reuse.
- **47 pack-stress-tests** (queued): frontend-only, backend-only, mixed packs under real install/upgrade/rollback. Witness for F-004.
- **15 openshell-safe-execution** (queued): sealed box for Astrid; the isolation route if pack renderers need it.
- **13 execution-host-refactor** (active; plans/13-execution-host-refactor/plan.md#goal-and-scope): map and pin `generic_host.py`, stop growth. Map at `map.md#files-with-literal-references-but-no-direct-host-import`.
- **83 execution-host-in-modules** (queued): split host into modules; `generic_host` keeps exporting names. Both 13 and 83 in R18 (releases/18.md#included-plans).
- **87 render-works** (active): one product render must match the editor; decision RN-5b "One pack projection, one revision identity" (plans/87-render-works/tasks.md, row RN-5b); real-render CI is the regression gate for Plan 11.

## 6. Templates (templates/project/)

- **plan.md**: `# <Project name>`; bold fields in order: Project, Goal, Status (queued/active/blocked/paused/done/cancelled), Owner, Estimate, Waiting on, Start, Vision gaps, Contributes to closure. Sections: `## Outcome and scope`, `## Existing work and decision`, `## Sequence and readiness`, `## Interfaces and handoff`, `## Completion`.
- **inputs.md**: `# Inputs - <project name>`; `## Planning evidence` with bold labels Scope decision, Prior art, Approach, Challenge, Proof and limits, Review rounds, Run start; then `## Owner decisions`, `## Source identities`, `## References`. (125 also adds a Readiness line, which the template does not list.)
- **tasks.md**: `# Tasks - <project name>`; links line; manager paragraph; **Task ids**, **Critical path**, **Test inventory**, **Keep the table whole** notes; table header `Task / outcome | Route | Depends on | Scope | Focused proof | Progress`; optional RS1 row; R row (remove if 0 rounds).

## 7. Catalog and priority

- plans/index.md#all-plans (columns Plan, Project, Goal, Status, Owner, Estimate, Waiting on): Plan 11 row queued, Unassigned, "About 3-5 weeks." Plan 125 row active, owner session_011EzfW2..., estimate 8-12 days.
- plans/priority.md#order: Plan 11 is 21st of 63 open items; Plan 125 is 63rd, the last listed.

## 8. Branches that may touch rendering or host paths

Branch tables carry names only, not file paths; no git run. Path evidence is from plan text.
- releases/17.md#branches (R17): astrid-agent `release/17/plan-125` (cut 3280b4d6, open); astrid-agent `release/17/element-clips-ffmpeg` (fix #3004; plan 125 says its dispatch sits in "the element pass from fix #3004/#741"); astrid-agent `release/17/element-media-bindings` (fix #3062); `release/17/plan-87` (dev, agent, runtime, app); `release/17/plan-126` (agent, runtime, app; plans/126-timeline-statuses/inputs.md#planning-evidence touches `astrid/core/element/metadata.py` and `_exclude_source_tracks`); `release/17/plan-93` (agent, app; the pack-delivery route); `release/17/pack-install-reasons` (fix #3005). Plan 66 (`release/17/plan-66`) is h3 composable core; path not verified.
- releases/17.md#rulings: "Shared execution host: `generic_host.py`, `_child_bridge.py` and `custody_broker.py` remain shared by Plan 38 and Plan 66 custody work."
- releases/18.md#branches: plan-75, 76, 86, 37 only; no rows for 11, 13, 18, 83 or 125 stages 2-4 (not cut).
- Path mentions in plan text: `generic_host.py` in plans/87-render-works/tasks.md, plans/13-execution-host-refactor/map.md, plans/32-generation-placement-targets/tasks.md; `task_adapter.py` in plans/91-agent-main-green/evidence/release-15-514499de/lanes-clusters.md (`RenderExportRefused at .../task_adapter.py:466`); `astrid/core/rendering/` in plans/126 and plans/39 evidence.

## Gaps to note for the plan

- Plan 11 step 0 and plan 125 EA-4 both answer "how a pack contributes a renderer" and are both R18 (sense-check finding 10).
- Plan 125 stage 1 `runtime.adapter` is an unsandboxed subprocess run with the worker's environment (sense-check Correctness bullet).
- F-004 and LS-004 closure do not come from one element renderer.
