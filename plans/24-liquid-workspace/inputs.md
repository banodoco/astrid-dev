# Inputs — Portable, resizable creative components

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — owner go recorded 20 Dec 2026 in [PR #5144](https://github.com/banodoco/astrid-dev/pull/5144), [Release 19](../../releases/19.md#rulings) and [molten-workspace brief](../../releases/19/briefs/molten-workspace.md); Founder Amendments and Move C recorded 19 Dec 2026. Day-1 safe launch set authorizes `LW-1 → LW-2` (App UI over `PreviewPanel`, no engine or contract freeze); `LW-3`/`LW-4` wait on Plan 63 carry ownership.

**Prior art:** Existing `astrid-app` real views verified at `release/19/main` ([TimelineEditorShellCore.tsx](https://github.com/banodoco/astrid-app/blob/857acedc05305576a2d998579e697004e46068ee/src/tools/video-editor/components/TimelineEditorShellCore.tsx), `PreviewPanel/useVideoEditorPreviewSurface.tsx`, `lib/timeline-view-store.ts`, `TimelineEditor`, `PropertiesPanel`, `CustomTwoPaneVideoEditorExample.tsx`) listed under Product foundations below.

**Approach:** Replace the singleton portal player with a persistent mounted portal/slot registry decoupled from React layout topology; keep layouts synchronous and App-local (Move C) over `hidden`/`removed` lifecycle and one-step `Esc` restore, with zero Release 20 engine dependency.

**Challenge:** Reviewed — GPT-6.3 [Astra sense check](../../releases/19/evidence/r19-three-lane-sense-check.md) (Finding 1 amended 19 Dec 2026: Plan 24 is unblocked App UI) and [Release 19 readiness record](../../releases/19/evidence/r19-plan-readiness-and-106-disposition.md).

**Proof and limits:** Completion is defined in [plan.md](plan.md#completion) and [LS-001](../../vision/gaps/LS-001-portable-components.md). Real `astrid-app` editor views at `release/19/main` (`857acedc05305576a2d998579e697004e46068ee`); mock UIs alone do not satisfy acceptance.

**Review rounds:** Agreed by owner in [Release 19](../../releases/19.md#waiting-on-the-owner) (20 Dec 2026): RS1 at most 1 round (protects the versioned component/slot contract per [molten-workspace brief](../../releases/19/briefs/molten-workspace.md#how-it-runs)) and R at most 2 rounds.

**Run start:** Lane [molten-workspace](../../releases/19/briefs/molten-workspace.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); Plan 24 is unblocked (App UI over `PreviewPanel`) and LW-1 → LW-2 start immediately. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:56b6d3284f20e5e891756a20efad22c5c8366afca5e5bbd38933a1b73e7bdcdf
## Owner decisions

- **D1 — Decided (19 Dec 2026, Founder Amendments & Move C, `releases/19.md#rulings`):** Two-state panel lifecycle (`hidden` vs `removed`), Full Screen as hide-siblings, persistent mounted portal/slot registry decoupled from React layout topology, synchronous App-local layouts (Move C, zero Release 20 dependency), one-step `Esc` layout restore outside `⌘Z`, and side-by-side players + conversational layout as the primary witness.
- **D2 — Decided (20 Dec 2026, PR #5144, `releases/19.md#rulings`):** Early-start Day-1 safe launch set authorizes `LW-1 → LW-2` immediately on `astrid-app` `release/19/main` (`857acedc`); `LW-3`/`LW-4` remain held pending Plan 63 carry ownership; review budget is RS1 at most 1 round and R at most 2 rounds.

## Product foundations (captured 2026-11-06; revalidate at execution start)

- [Liquid Software principle](../../vision/pillars/liquid-software.md), [portable components gap](../../vision/gaps/LS-001-portable-components.md), [component reference](components.md), [pinned source map](inputs.md).
- [Astrid App custom two-pane editor](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/tools/video-editor/examples/CustomTwoPaneVideoEditorExample.tsx) and [current editor shell](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/tools/video-editor/components/TimelineEditorShellCore.tsx): real existing views and layout coupling.
- [Editor SDK manifest](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/sdk/manifest.ts), [TimelineViewStore](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/sdk/video/timeline/viewState.ts), [RuntimeDataProvider](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/integrations/runtime/dataProvider.ts).
- [Agent Music pack](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/astrid/packs/music/docs/SKILL.md), [Timeline pack](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/astrid/packs/timeline/docs/SKILL.md), [pack authoring](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/docs/packs/creating-packs.md).
- [Astrid Runtime](https://github.com/banodoco/astrid-runtime/tree/9fc53b771134940aaac901e4cfc5d03c1db1a20a): one durable authority; do not invent competing state owner.

## Preconditions / unknowns

Exact active branch/SHAs and retained code to preserve, target integration branch, compatible Plan 04/06/18 outputs, source-specific gesture/size assertions, 2D layout library decision, and chosen second-domain component. Typed component connections and agent workspace operations are separately scoped in Plans 45 and 46. No claim that arbitrary docking, agent workspace commands or native spatial desktop currently exist.
