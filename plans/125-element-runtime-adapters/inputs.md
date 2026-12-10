# Inputs — Element runtime adapters

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Plan 125 stage 1 is in Release 17. The owner asked for the plan directly ([D1](#owner-decisions), [owner's direction in the planning session](https://claude.ai/code/session_011EzfVz1fxxQPePJoDyr17s), 5 Dec 2026), and the Release 17 Lead placed **stage 1 only**, with later stages going to Release 18 ([Lead placement, item 5](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7450117105), 6 Dec 2026). Stages 2 to 4 stay in this plan's scope and target Release 18, unless the owner widens the placement when approving the Included plans line.

**Prior art:** The stage 1 code at astrid-agent `d008045f720acab92d956c6ff2a0ffa8c606c9d0` ([astrid-agent#745](https://github.com/banodoco/astrid-agent/pull/745)) and the source design note (`renderer-adapters-design.md`, six read-only explorations of astrid-agent, astrid-runtime, astrid-app, poms_packs, VibeComfy and the astrid-dev plan record, 5 Dec 2026) found the existing `runtime.adapter` field, the element-window cache, the `render_window` hook in `resolve_element_clips`, the `/v1/tasks` route and the `refreshable-from-generation` origin. Its evidence is summarized in [Plan's existing work](./plan.md#existing-work-and-decision). Line references are as the note gives them; the branch `release/17/element-runtime-adapters` in astrid-agent carries the element pass (`elements.py`) and `command.py`.

**Approach:** Add one adapter dispatch inside the existing FFmpeg element pass, keyed like the element window cache, rather than a whole-timeline renderer. Preview proxies reuse the adapter at lower quality. Alternatives weighed in the note: whole-timeline renderers (rejected: two hard-coded ids in `generic_host.py` and `task_adapter.py`); a separate preview renderer (rejected: breaks preview equals export).

**Challenge:** Reviewed — an independent [sense check](./evidence/sense-check.md) by a fresh session (6 Dec 2026) returned HOLD on two blocking findings, both about the written record: the release placement (fixed here as D4) and the review budget (since agreed by the Lead). The approach and the Release 17 stage 1 shape were judged sound. Every finding has a recorded outcome, and a fresh session re-checks the HOLD's fixes.

**Proof and limits:** Stage 1: the Minkhole opening as a Python element, rendered and compared with v40. Stage 3: alpha fixtures and Chrome and Safari playback. Not yet proven: Safari HEVC-alpha playback; mixed-window gap rules (`support.py:565-591`); the proxy hook point. Pack-contributed adapters (stage 4) and their isolation are not proven by this plan.

**Review rounds:** RS1 at most 2 rounds, on the integrated stage 1 contract (astrid-agent#745) inside `release/17/main` before the Release 17 candidate, starting from sense-check findings 5, 6, 7 and 13; R at most 1 round, after the Release 18 stages. Total budget 3 rounds; 1 used. The first RS1 used a native session rather than the required fresh ChatGPT Pro route, so it is retained as noncanonical evidence; the Release 17 Lead authorized one replacement RS1 under the release's pre-approved spare-round ruling on 10 Dec 2026. Proposed by the [sense check](./evidence/sense-check.md) (finding 2) and agreed by the Release 17 Lead on 6 Dec 2026 ([ruling, item 3](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456614711)).

**Run start:** Lane [dependable](../../releases/16/briefs/dependable.md): the brief records the owner's go, authority and limits. D1 (5 Dec 2026) authorizes stage 1, and the [Lead placement](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7459186579) assigns RS1 only to `r17-p87-manager`.

**Release 18 continuation in the existing lane (owner directive, 9 Dec 2026):** EA-2 and EA-3 run in dependable without entering Release 17's cut, under [Lead decision #2795/7560166323](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7560166323). `dependable-orchestrator` is the formal no-manager Plan 125 replacement for this continuation, after `r17-p87-manager` and `r17-p125-manager` exited; no stopped manager is resumed or duplicate-started. The orchestrator must keep EA-2 and EA-3 as bounded cards with exact paths, dependencies and focused proofs before dispatch. Work remains $0 and CPU-only.

**Readiness:** 2026-12-06 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:c4d25e6df534a5fe4c7578e6706b11be8a9e075f41a8117934744f36aecc08db

## Owner decisions

- **D1 — Release (5 Dec 2026):** The owner directed "Let's put all of this in release 17": the whole project, all stages, in Release 17, and stage 1 starts now. The release part is superseded by [D4](#owner-decisions): stage 1 only in Release 17. Source: [owner's direction in the planning session](https://claude.ai/code/session_011EzfVz1fxxQPePJoDyr17s), 5 Dec 2026. Membership is recorded as described in [Release 17 membership](#release-17-membership). On 6 Dec 2026 the Release 17 Lead placed stage 1 only and sent later stages to Release 18 ([Lead placement, item 5](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7450117105)); the owner can widen that when approving the Included plans line.

- **D4 — Release placement (6 Dec 2026):** The Release 17 Lead placed **stage 1 only** in Release 17; stages 2 to 4 move to Release 18 ([Lead placement, item 5](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7450117105)). This supersedes the release part of D1. The owner confirms it by approving [astrid-dev#3028](https://github.com/banodoco/astrid-dev/pull/3028), or widens it there.

- **D2 — Preview equals export (5 Dec 2026):** Lower-quality preview proxies count as "preview equals export". They use the same adapter and the same frames at a different quality, so the preview and final render share one compiled artifact identity (Plans 69 and 87, RN-5b). Source: [owner's direction in the planning session](https://claude.ai/code/session_011EzfVz1fxxQPePJoDyr17s), 5 Dec 2026.

- **D3 — Name (5 Dec 2026):** The owner left the name open and said it "probably fits into some stuff that we actually already have". Recorded name: **element runtime adapters**, following the existing `runtime.adapter` element field (astrid-agent `astrid/core/element/schema.py:557-577`). It adds `python` as a second adapter value beside `remotion`.
  - **Relationship to Plan 11 (recommendation, not a decision):** this project answers Plan 11's step 0 (whether an installed pack can run a renderer) with element adapters, and three.js becomes a later adapter. The Lead and the owner confirm this relationship; until they do, Plan 11 keeps its step 0 open.

## Release 17 membership

Release membership is one way: a plan's line under the brief's `## Included plans`, in a pull request the owner approves, with `Owner decision needed` in its description ([release workstream](../../agent/shared/workstreams/release.md), [land](../../agent/shared/workstreams/land.md)). The [move workstream](../../agent/shared/workstreams/move-to-release.md) covers moves between releases and does not apply to a new plan.

**Placed, 6 Dec 2026.** After the bring-in REQUEST ([Lead board](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7449916569)), the Release 17 Lead (`release-17-lead`, session `session_011EzfVzwqZJRctZ5jAQnQc9`) placed Plan 125 stage 1 in Release 17 and asked for its Included line in this pull request; the stage 1 pull request into `release/17/main` follows banodoco/astrid-agent#741. The line below is now in `releases/17.md`; the owner approves it by approving this pull request.

The Included plans line now in `releases/17.md`, added by [astrid-dev#3028](https://github.com/banodoco/astrid-dev/pull/3028):

- **Line:** `- Plan 125 linked to ../plans/125-element-runtime-adapters/plan.md, then: — (stage 1 only; owner, 5 Dec 2026; placed by the Lead 6 Dec 2026, later stages to Release 18; stage 1 commits on release/17/element-runtime-adapters ce50e5cc8 land through release/17/plan-125) Element runtime adapters, stage 1: elements drawn by a Python renderer render through the FFmpeg element windows in the final render. Editor preview proxies, transparency work and pack-contributed adapters (stages 2 to 4) are in Release 18.`

- **Who:** the requester's session (`session_011EzfVz1fxxQPePJoDyr17s`) prepared [astrid-dev#3028](https://github.com/banodoco/astrid-dev/pull/3028) with `Owner decision needed: accept Release 17 Included plans for Plan 125 (stage 1 only, decision D4)`, as the Release 17 Lead asked; the owner approves it.
- **Activation:** the Lead assigned RS1 to the dependable lane. The lane orchestrator records the owner and claim for this assignment after the Run start record is on main.

## Source identities

- Plan branch: astrid-agent `release/17/element-runtime-adapters` (stage 1). The local astrid-agent checkout carries this branch with the element pass commits (`d819e8d65`, `edc7235af`, `74057bee3`); no remote check was run for this record.
- Base for stage 1: astrid-agent `release/17/plan-125`, cut from `release/17/main` at `3280b4d652d3842ea8ba9bd2c7548d06dbfa2a46`, with `release/17/element-runtime-adapters` merged in; it lands by [astrid-agent#745](https://github.com/banodoco/astrid-agent/pull/745).
- Host contract: the Python element adapter contract v1 as implemented at astrid-agent `d008045f7` ([astrid-agent#745](https://github.com/banodoco/astrid-agent/pull/745)), first drafted in a scratch note (`adapter-contract.md`, 5 Dec 2026, not in any repository). It also has `mode: frame` and a per-window timeout, which the summary below does not cover. Summary: `runtime: {adapter: python, entry: <pack-relative path>, function: <callable>, mode: sequence}`; `render(params, *, width, height, fps, frames, assets, media)` yields exactly `frames` RGBA frames; the host runs the entry in a subprocess and pipes RGBA to ffmpeg for ProRes 4444 (`yuva444p10le`, `.mov`); a non-zero exit, a wrong frame count or a wrong frame size fails the render. Cache identity and limits (review RS1.2, 9 Dec 2026): the v1 cache key covers the element directory, the pack's `.py` files, the declared `sourceClosureSha256` (read as a string, not recomputed) and the runtime block. It does not cover `.mjs`, `.js` or `.json` files, environment variables, system fonts or Python package versions, and the child process starts with the host's environment. So entries must not read the environment, system fonts or files outside their declared resources.
- Minkhole proof: the opening wrapped as a Python element in astrid-marketing `resources/video` (pack revision to be pinned at dispatch). Current limit (10 Dec 2026): the pack is project-local and is not an admitted source on the joined head, so it is not rendered through the host; project-local host execution is deferred (Lead DECISION [7581140493](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7581140493)).

## References

- Source design note: `renderer-adapters-design.md` (scratch note, 5 Dec 2026, not in any repository; the stage 1 code at `d008045f7` is the authoritative source).
- Host adapter contract: `adapter-contract.md` (scratch note, 5 Dec 2026, not in any repository; superseded by the code at `d008045f7`).
- Plans: [11](../11-threejs-pack/plan.md), [69](../69-project-elements/plan.md), [78](../78-live-custom-element-editing/plan.md), [87](../87-render-works/plan.md) (decision RN-5b), [32](../32-generation-placement-targets/plan.md), [25](../25-cloud-assist-v1/plan.md), [06](../06-packs/plan.md).
- astrid-agent: `docs/design/ephemeral-derived-artifact-lifecycle-plan.md`; `docs/contracts/render-backend-v1.md`.
- Gap: [LS-004](../../vision/gaps/LS-004-cross-modal-foundations.md).
