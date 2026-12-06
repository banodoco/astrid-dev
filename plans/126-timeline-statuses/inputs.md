# Inputs — Timeline statuses

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — The owner chose one extendable status, settable on a shot or on an individual clip, that replaces today's track `role` (`output`/`source`). Each status has a colour and a hover label in the editor, and the Retake workflow is integrated so a shot's material lives in the timeline marked by status (owner, 6 Dec 2026, in the Retake session `session_011EzfW4BJ221kXBNRB4xQcG`). The owner also ruled that everything is captured in this one project, and confirmed to the Lead its placement in Release 17, the freeze moving if needed (owner, 6 Dec 2026, Lead session `session_011EzfVzwqZJRctZ5jAQnQc9`; [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)).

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
- **Retake today.** No code places Retake material on the timeline. Shots can hold several lanes (`astrid/sdk/timeline/commit_session.py:761-767`), but stills must use the shot's own track (`:762-763`).

**Approach:** Widen the existing role contract rather than add a parallel field system:

- one status registry module next to the clip role vocabulary;
- one effective-status resolver;
- one render predicate applied at the single composer choke point and in the audio mix;
- App changes confined to the types, the projection, the track label and the clip chip.

Rejected alternatives:

- **Reusing clip `role`.** It answers what a thing is on screen, and the scene and coverage checks rely on it.
- **Clip-level `hidden`/`disabled`.** No render path reads them.
- **Keeping two fixed values and adding labels.** That does not stop shots from overriding the role, and does not let a project define what renders.

**Challenge:** Not needed — no separate challenge before RS1, which reviews the contract tasks first and protects all three repositories. The risky parts it covers are:

- the shot projection's deliberate `source` to `output` rewrite, which has a pinned shared fixture (TS-7);
- the preview/export parity promise when the editor plays non-rendering material (TS-14);
- the shot rule that stills use the shot's own track, whose reason is not yet known (TS-18).

One review stop after the contract tasks (RS1) protects all three repositories from building on a wrong schema.

**Proof and limits:** See [plan.md completion](plan.md#completion). The supported context is the installed Release 17 candidate on Linux, macOS and Windows editor preview. Custom statuses are not readable by older builds.

**Review rounds:** RS1 is one round after TS-1, TS-6 and TS-7, because a wrong contract there would redo every later task. A final R of at most 1 round follows TS-19. Both confirmed by the Release 17 Lead (6 Dec 2026).

**Run start:** **Go:** Owner, 6 Dec 2026, asked for this project in the Retake session `session_011EzfW4BJ221kXBNRB4xQcG` and confirmed its Release 17 placement to the Lead directly; [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697) places it in Release 17 with the freeze moving if it is not done by Thu 10 Dec. **Covers:** TS-1 to TS-19, RS1 and R. **Plan SHA:** `c5c364c28ad6deda951b6fe8f7bd368fe6d16776`. **Accountable:** Claude session `retake-session` (`session_011EzfW4BJ221kXBNRB4xQcG`), manager and run owner; it coordinates on the Retake board #2680 and posts plan transitions on the plan board `plan claim` records, following the whole-project manager workstream; the manager route and permission mode are the ones the Lead's ruling and the owner's launch record. **Workers:** Claude workers by card route (N, X and S, as the run contract defines them), each in a session attached to the one repository the card changes; at most two new task chats per check-in. **Release and landing:** `release/17/plan-126` in astrid-runtime (cut from `release/17/main` `def73d7c`), astrid-agent (`93674807`) and astrid-app (`8187f39d`); cards merge into those branches, and plan PRs into `release/17/main` are gated by the Lead by id. **May do alone:** work on the three `release/17/plan-126` branches and open and merge task PRs into them; dispatch workers on each card's route; merge its own `tasks.md` progress PRs to `main` once checks pass; run RS1 and R as declared. **Needs the owner:** anything outside this plan's scope, publishing, and any spend. **Advisor:** None. **Check-ins:** Every 30 min while cards are in flight, with the critical path TS-1 → TS-6 → TS-7 first and #738 kept to its by-id result first; until R closes or the Lead replaces the run.

**Rulings (Lead, 6 Dec 2026, [comment](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)):**

- **No backward compatibility (owner rule).** `role` is replaced by `status`, not aliased. Old shapes (`role: source`, `role: output`) are refused, not read.
- RS1 and R are at most 1 round each; both confirmed.

**Readiness:** 2026-12-06 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:406f58f365577657f83539d5920e2602884bef7bdf7f45221661cacabce1a1b4
- **Board:** https://github.com/banodoco/astrid-dev/issues/3162

## Owner decisions

- Ruling (owner, 6 Dec 2026): include in the current release, Release 17; everything is captured in this one project.
- Ruling (owner, 6 Dec 2026): statuses are extendable, settable on a shot or an individual clip, each with a colour and a hover label; today's `source`/`output` role becomes a case of it; the editor shows all material.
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
