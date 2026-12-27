# Inputs — Timeline statuses

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — The owner chose one extendable status, settable on a shot or on an individual clip, that replaces today's track `role` (`output`/`source`). Each status has a colour and a hover label in the editor, and the Retake workflow is integrated so a shot's material lives in the timeline marked by status (owner, 6 Dec 2026, in the Retake session `session_011EzfW4BJ221kXBNRB4xQcG`). The owner also ruled that everything is captured in this one project, and confirmed to the Lead its placement in Release 17, the freeze moving if needed (owner, 6 Dec 2026, Lead session `session_011EzfVzwqZJRctZ5jAQnQc9`; [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)).

**Scope amendment (owner, 7 Dec 2026, Retake session `session_011EzfW4BJ221kXBNRB4xQcG`):** Accepted — add a read-only plan view to this project (TS-20 to TS-25): one shot-plan input list in which each entry names a thing with a one-line note and an optional use tag, recipes that fill from it by tag, and a plan card in the editor that sends people to the agent for changes. Editing plans in the app is out of scope. The owner approved including it here and merging this amendment.

**Prior art:** Read-only source survey on 6 Dec 2026 at astrid-agent `work/r17-film` (that is, `release/17/main` plus `release/17/retake-session`) and astrid-app `release/17/main` `8187f39d838edf2ab2785c23002d33f74c0b9123`:

- **Track role.** It is `output` or `source` in the shared schema (`timeline-config.schema.json:35`). astrid-agent drops `source` in `_exclude_source_tracks` (`banodoco_composer.py:127-150`), which `rendering_backend/__init__.py:73-85`, visualize (`composed_frame.py:1015`), three.js (`run.py:353`) and Remotion (`root_preparation.py:187`) all use. The audio mix (`astrid/core/rendering/storage.py:508`) skips muted tracks but never reads role.
- **Shots override the role.** `shot_composition_projection.py:348` rewrites a shot's `source` track to `output`, deliberately (commit `665ec5674`, pinned by `tests/fixtures/timeline/shot-layering-v1.json` and its digest).
- **Extendable vocabularies.** The element `metadata.role` uses a closed built-in set plus an `x-` extension prefix (`astrid/core/element/metadata.py:23`, `:41`, `:91-96`). Pack element kinds are registered and validated at load (`astrid/core/element/registry.py:437-468`). The clip role vocabulary is closed (`astrid/sdk/timeline/selection.py:26-28`), enforced by `tag` (`astrid/sdk/timeline/model.py:640-660`). Clip `app` keys are namespaced through `astrid_ns.py:15-21`.
- **Shot plans.** A plan's `status` (`planned`/`in_progress`/`take_ready`/`approved`, `astrid/sdk/shot_plan.py:46`) measures progress and is kept separate. Plan `inputs` and `takes` are media ids (`shot_plan.py:47-50`).
- **astrid-app.**
  - Types: `TrackRole = 'output' | 'source'` (`types/index.ts:58`).
  - Validation: `data/timelineOutputProjection.ts:23-42`, plus hard-coded values in `lib/timeline-domain.ts:2567` and `lib/timeline-patch.ts:311`, `:386`, `:1481`, `:1569`.
  - Display: the "Source" chip and amber border (`components/TimelineEditor/TrackLabel.tsx:402-420`) and the role select (`:172-192`).
  - Filtering: preview (`components/PreviewPanel/RemotionPreview.tsx:265-267`) and export (`lib/renderRouter.ts:870`, `:886`) both drop `source` through `projectOutputTimelineConfig`.
- **Plan view survey (7 Dec 2026, read-only, four parallel reads of astrid-dev `main`).**
  - The shot plan comes from Plan 59. Plan 66's research calls it the shot's brief (`plans/66-h3-composable-core/research/direction.md:129`) and proposed `steps` on it (`:160`); Plan 66 itself excludes shot-plan schema changes (`plan.md:91`), so nothing owns that change yet.
  - `generate video --entry h3 --template NAME --from-shot SHOT` (Plan 66 CC-5) fills holes from the plan by dotted path. Only `shot-fixed-audio-redub` reads it (`inputs.voice.media`, `inputs.voice.range`, `line`); a dotted path cannot pick one item out of a list, so no recipe can find a start still among `references`.
  - H3 already names how a request uses each item: `role: timeline`, `guide` (Plan 68), `reference` with `for` (Plan 116 CS-6) and `control` (Plan 116 CS-5), placed with `at` (`-1` is the last frame), `range`, `phase` and `strength`. Plan 70's continuation, bridge and insert work on timeline placements, not shots. The use tags are the plan-level, model-neutral words that TS-22 maps onto these.
  - astrid-app has no plan view on `main` (astrid-dev#3289). Its reported fix branch `release/17/shot-clip-select` is not on GitHub. astrid-dev#3031 asks for the have/make list.
  - Worked example: the 24 Minkhole shot files with plans, prompts and H3 requests in astrid-marketing `projects/into-the-minkhole/shots/` (commit `05977c5`). Each plan validates against today's `shot_plan.py`; the parts it cannot hold (what each reference is for, source ranges, recipes, inputs still to make, another shot's take) are what TS-20 adds.
- **Retake today.** No code places Retake material on the timeline. Shots can hold several lanes (`astrid/sdk/timeline/commit_session.py:761-767`), but stills must use the shot's own track (`:762-763`).

**Approach:** Widen the existing role contract rather than add a parallel field system:

- one status registry module next to the clip role vocabulary;
- one effective-status resolver;
- one render predicate applied at the single composer choke point and in the audio mix;
- App changes confined to the types, the projection, the track label and the clip chip.

The plan view keeps the core model-neutral: an input is a thing plus a sentence; the tag is optional and its vocabulary open; H3's mapping and per-method checklists live in the H3 pack. Statuses (whether a thing renders) and use tags (what a thing is for in a generation) stay separate fields, and the plan view does not depend on TS-1.

Rejected alternatives:

- **Reusing clip `role`.** It answers what a thing is on screen, and the scene and coverage checks rely on it.
- **Clip-level `hidden`/`disabled`.** No render path reads them.
- **Keeping two fixed values and adding labels.** That does not stop shots from overriding the role, and does not let a project define what renders.
- **Naming the plan's tag `role`.** H3 requests already use `role` (timeline, guide, reference, control) and this project replaces the track `role` with `status`; `use` avoids both.
- **Editing plans in the app.** It doubles the writers of one record; the agent stays the only writer, and the card points people to it.

**Challenge:** Not needed — no separate challenge before RS1, which reviews the contract tasks first and protects all three repositories. The risky parts it covers are:

- the shot projection's deliberate `source` to `output` rewrite, which has a pinned shared fixture (TS-7);
- the preview/export parity promise when the editor plays non-rendering material (TS-14);
- the shot rule that stills use the shot's own track, whose reason is not yet known (TS-18);
- the plan view's change to the shot-plan shape (TS-20), which every recipe filled from a shot reads; the final R reviews it, and it is kept off the TS-1 path so the blocked schema task does not hold it.

One review stop after the contract tasks (RS1) protects all three repositories from building on a wrong schema.

**Proof and limits:** See [plan.md completion](plan.md#completion). The supported context is the installed Release 17 candidate on Linux, macOS and Windows editor preview. Custom statuses are not readable by older builds.

**Review rounds:** RS1 is at most 2 rounds after TS-1, TS-6 and TS-7, because a wrong contract there would redo every later task. Round 1 used the H3-forbidden Opus route and is retained only as noncanonical evidence; the Release 17 Lead authorized one replacement on the H3 route under the release's pre-approved spare-round ruling on 10 Dec 2026. A final R of at most 1 round follows TS-19. The original budgets were confirmed by the Release 17 Lead (6 Dec 2026).

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. Follow this brief for check-ins, caps and holds.

**Release 19 intake, 27 Dec 2026.** [4076/8109438929](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8109438929). One author for R18-TAGS and one R1.5 lock holder in this lane. CPU donor and missing-tag checks may proceed. Before writes verify no live conflicting holder, record one claim and cross-link the handoff on #3162 and #4869. Keep EX-1 for moved recipes, SM-7a before SM-7b, the joined 38 and 125/EA-2f gates, all three coordinated landings and the spent RS1 (2/2) and R (1/1) rounds. Retain [R18 evidence #3162](https://github.com/banodoco/astrid-dev/issues/3162) and every existing reservation. The receiving orchestrator must verify the live claim, exact repository heads and cut records before dispatch. No frozen branch changes, new spend or review reset.

**Release 18 sources.** astrid-agent `release/18/plan-126@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64` · astrid-runtime `release/18/plan-126@56fd5cd09a178036c9cd2aac95fefd642a134bbe` · astrid-app `release/18/plan-126@a19f08f03d817af4ff6483c7160af98653c2401b`.

**Previous run (historical).** Accountable at handoff — h3-orchestrator. Lane [h3](../../releases/16/briefs/h3.md): the brief records the owner's go, authority and limits. **Check-ins:** Every 30 min while cards are in flight, with the critical path TS-1 → TS-6 → TS-7 first and #738 kept to its by-id result first; until R closes or the Lead replaces the run.

**Rulings (Lead, 6 Dec 2026, [comment](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)):**

- **No backward compatibility (owner rule).** `role` is replaced by `status`, not aliased. Old shapes (`role: source`, `role: output`) are refused, not read.
- RS1 and R are at most 1 round each; both confirmed.

**Readiness:** 2026-12-07 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:be4bde7450c6025207c1c639aa8d4f9cc24184d29bbd547cf83989ba17a32bca
- **Board:** https://github.com/banodoco/astrid-dev/issues/3162

## Owner decisions

- Ruling (owner, 6 Dec 2026): include in the current release, Release 17; everything is captured in this one project.
- Ruling (owner, 6 Dec 2026): statuses are extendable, settable on a shot or an individual clip, each with a colour and a hover label; today's `source`/`output` role becomes a case of it; the editor shows all material.
- Ruling (owner, 7 Dec 2026): add the read-only plan view (TS-20 to TS-25) to this project; plans are viewed in the app and changed only through the agent.
- **D1–D3 are decided** at the recommended defaults ([Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)).
- **D1** — Rename today's `source` to `reference`. The word "source" also means original footage that is kept, which does render. Options: rename (recommended), or keep `source` as the not-rendering name. Decided: rename, with no reading of `role: "source"` as `reference` (old `role` documents are refused; see the no-backward-compatibility ruling in Run start).
- **D2** — Export length counts only rendering clips. Options: rendering clips only (recommended), or all clips. Decided: rendering only.
- **D3** — What plays in Everything mode where a non-rendering clip overlaps the output. Options: the top clip by track order, with per-lane solo (recommended); or always the output, with other lanes on hover. Decided: top clip with solo.

## Source identities

- astrid-runtime `release/17/main` `def73d7c7042cda2d533c5a0756cdd20d897c5cc`.
- astrid-agent `release/17/main` `93674807`.
- astrid-app `release/17/main` `8187f39d838edf2ab2785c23002d33f74c0b9123`.
- The Retake docs and shot plan come from astrid-agent `release/17/retake-session` (astrid-agent#738); TS-16 to TS-18 build on it once it lands.
- Integration destination: `release/17/plan-126` in each repository, cut from the `release/17/main` revisions above (astrid-runtime `def73d7c`, astrid-agent `93674807`, astrid-app `8187f39d`).

## References

- The Retake session's survey reports and the Minkhole asset plan (owner's project).
- [Release 17 board](https://github.com/banodoco/astrid-dev/issues/2696).
