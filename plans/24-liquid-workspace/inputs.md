# Inputs — Portable, resizable creative components

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner approved this plan's scope as written and opened Release 19 early; Plan 24 is unblocked (App UI over the real `PreviewPanel`, no Release 20 engine, no contract freeze) ([owner go, PR #5144](https://github.com/banodoco/astrid-dev/pull/5144); [Molten witness](../../docs/proposals/molten-03-witness.md)).

**Prior art:** The App already owns the real editor views and the singleton preview surface this plan replaces, pinned at `astrid-app` `857acedc05305576a2d998579e697004e46068ee`: the [preview surface](https://github.com/banodoco/astrid-app/blob/857acedc05305576a2d998579e697004e46068ee/src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.tsx), [editor shell](https://github.com/banodoco/astrid-app/blob/857acedc05305576a2d998579e697004e46068ee/src/tools/video-editor/components/TimelineEditorShellCore.tsx), [timeline view store](https://github.com/banodoco/astrid-app/blob/857acedc05305576a2d998579e697004e46068ee/src/tools/video-editor/lib/timeline-view-store.ts) and [TimelineCanvas](https://github.com/banodoco/astrid-app/blob/857acedc05305576a2d998579e697004e46068ee/src/tools/video-editor/components/TimelineEditor/TimelineCanvas.tsx) (see [Product foundations](#product-foundations-captured-2026-11-06-revalidate-at-execution-start)). Reuse the real `TimelineEditor`, `PreviewPanel` and `PropertiesPanel`; do not reimplement editing primitives owned by Plan 18.

**Approach:** Replace the shell's singleton portal player with a persistent mounted portal/slot registry decoupled from React layout topology, plus the versioned component definition/instance and the adaptive size protocol; `hidden` (live instance kept) and `removed` (instance destroyed) are the only lifecycle states. Layouts stay App-local (Move C), sharing only target IDs and permission conventions with Plan 100.

**Challenge:** Not needed — App-local panel and layout operations over the real `PreviewPanel` ship no engine, no second state owner and no migration; the Release 19 Astra sense check and the artist-in-the-chair audit already set that boundary ([R19 rulings](../../releases/19.md#rulings)).

**Proof and limits:** Real-editor proof, not mock UIs: two or more live `<video>` players keep decoders and gestures across moves and Full Screen, `Esc` restores the prior layout, and side-by-side audio is auto-solo with `Space`/`F`/`←/→` on the focused player. Limits: arbitrary cross-domain docking, a universal host, the broader agent workspace API and native VR/3D layouts are out of scope and slip first.

**Review rounds:** Owner agreed 20 Dec 2026: RS1 at most 1 round on the versioned component/slot contract and panel lifecycle, then R at most 2 rounds on the integrated result. Total at most 3. Planning sense checks are separate.

**R19 witness tuple (re-pinned 26 Dec 2026):** `astrid-app` `release/19/main` @ `1b0933371d` · `astrid-agent` `release/19/main` @ `d459c13c` · `astrid-runtime` `release/19/main` @ `fb305cc0`; the lane's freeze witness (R1.28) runs on this tuple — see the [molten witness run-sheet](../../releases/19/evidence/molten-witness-run-sheet.md) (release-19-lead DECISION `R19-MW-WITNESS-PREP`, 26 Dec 2026).

**Run start:** Lane [molten-workspace](../../releases/19/briefs/molten-workspace.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); Plan 24 is unblocked (App UI over `PreviewPanel`) and LW-1 → LW-2 start immediately. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:fa5f46e580496f01ec9e0028a8413ed5e30eaf6bab64660013bf425c4ab17c67
## Owner decisions

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)).

- **D1 Two-state panel lifecycle and Full Screen as hide-siblings.** Decided 19 December 2026: a panel is `hidden` (live instance kept) or `removed` (instance destroyed); Full Screen hides every sibling and restores only the siblings it hid. Source: [Release 19 rulings](../../releases/19.md#rulings); plan.md § Owner amendments 1–2.
- **D2 App-local layouts (Move C).** Decided 19 December 2026: layouts are synchronous App-local operations over persistent mounted `<video>` slots, sharing only target IDs and permission conventions with Plan 100 and carrying zero Release 20 dependency. Source: [Release 19 rulings](../../releases/19.md#rulings).
- **D3 One-step restore of a conversational rearrangement.** Decided 19 December 2026: `Esc` / `restore prior layout` snaps back to the layout in force before the agent's last arrangement; stackless and App-local. Source: plan.md § Owner amendments 8.

## Product foundations (captured 2026-11-06; revalidate at execution start)

- [Liquid Software principle](../../vision/pillars/liquid-software.md), [portable components gap](../../vision/gaps/LS-001-portable-components.md), [component reference](components.md), [pinned source map](inputs.md).
- [Astrid App custom two-pane editor](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/tools/video-editor/examples/CustomTwoPaneVideoEditorExample.tsx) and [current editor shell](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/tools/video-editor/components/TimelineEditorShellCore.tsx): real existing views and layout coupling.
- [Editor SDK manifest](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/sdk/manifest.ts), [TimelineViewStore](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/sdk/video/timeline/viewState.ts), [RuntimeDataProvider](https://github.com/banodoco/astrid-app/blob/57d39bd68973dc081ade464e66bef207434436f4/src/integrations/runtime/dataProvider.ts).
- [Agent Music pack](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/astrid/packs/music/docs/SKILL.md), [Timeline pack](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/astrid/packs/timeline/docs/SKILL.md), [pack authoring](https://github.com/banodoco/astrid-agent/blob/9f42441231836ab461853951710f6a99860c55f9/docs/packs/creating-packs.md).
- [Astrid Runtime](https://github.com/banodoco/astrid-runtime/tree/9fc53b771134940aaac901e4cfc5d03c1db1a20a): one durable authority; do not invent competing state owner.

## Preconditions / unknowns

Exact active branch/SHAs and retained code to preserve, target integration branch, compatible Plan 04/06/18 outputs, source-specific gesture/size assertions, 2D layout library decision, and chosen second-domain component. Typed component connections and agent workspace operations are separately scoped in Plans 45 and 46. No claim that arbitrary docking, agent workspace commands or native spatial desktop currently exist.
