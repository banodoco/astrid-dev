# Lane brief — Molten workspace and agent tools

**Lane:** molten-workspace
**Releases:** 19
**State:** running — opened 20 Dec 2026 (owner go); Plans 24 and 41 complete on `release/19/main`, lane parked read-only pending R19 freeze (`R19-MW-COMPLETE-PENDING-FREEZE`); `78/RF.1`, `D2` and the qualification-routed `24/R1.28` witness (declined as a plan row; owned by R19 Qualification) execute at freeze
**Go:** Owner go recorded 20 Dec 2026 (early-start parallel with Release 18) on a dedicated Release 19 AWS host. Plan 24 is **unblocked**: the panel model, Full Screen, side-by-side players and conversational layout operations are App UI over the real `PreviewPanel` and wait on no Release 20 engine and no contract freeze. Each product start still waits on the owner's per-lane launch; nothing beyond the Day-1 safe launch set is claimed, written, migrated or spent.
**Orchestrator:** `molten-workspace-orchestrator` on the dedicated Release 19 AWS Lead host (owner appointment, 20 Dec 2026).
**Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md). Use `plan_judgment` for planning sense checks and `completion_reviewer` for final R.
**Board:** [#5141, `board: lane molten-workspace`](https://github.com/banodoco/astrid-dev/issues/5141) · [Release 19 Lead board #5140](https://github.com/banodoco/astrid-dev/issues/5140)

## Lane North Star

- **North star:** A creator reshapes the editor around their work — player, timeline and inspector move, dock, resize and are replaced by an independently authored assembly without losing the project, the edit history or playback — over one versioned slot and lifecycle contract.
- **Proof it moved:** The [Molten demo and acceptance](../../../docs/proposals/molten-03-witness.md) narrative on one pinned installed tuple and a bounded real project, with the agent's authored tool saved as a versioned pack and reopened or rolled back.
- **Not this lane:** F3/M3, or a second slot and lifecycle representation: one versioned packing, restore and refusal contract, with the excellent defaults kept.

## Outcome

A creator can reshape the editor around their work and let an agent invent a tool that survives: the live player, timeline and inspector move, dock, resize and are replaced by an independently authored assembly without losing the project, the edit history or playback; an agent authors or adapts a creative tool through the same public seam, previews it on real work, saves it as a versioned pack and reopens or rolls it back. This is the bounded, full-stack witness in the [Molten proposal](../../../docs/proposals/molten-03-witness.md), aimed at Molten F2/M2 (contractual foundation and meaningful reshaping), not F3/M3. Excellent defaults stay.

**Acceptance journey.** On one pinned installed tuple, run the [Molten demo and acceptance](../../../docs/proposals/molten-03-witness.md) narrative on a bounded real project: establish the default edit, maximize and rearrange the video editor, swap one real slot and an alternate editor assembly, have the agent create a control that solves an actual problem, save and restore its pack, and reopen the work still editable. Record which combinations are refused before spend and how a broken extension is safely restored.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [24 Portable components](../../../plans/24-liquid-workspace/plan.md) | 19 | Immediately once the owner records the go: App UI over the real `PreviewPanel`, with no engine and no contract dependency. Plan 45 connects data and Plan 46 exposes safe agent operations; neither transfers here. | `banodoco/astrid-app: release/19/plan-24`; `banodoco/astrid-dev: release/19/plan-24` |
| [41 Agent-managed tools](../../../plans/41-agent-managed-tools/plan.md) | 19 | After Plan 24's component/slot definition; it unifies the two App pipelines that already exist (digest-verified compiled ESM and source compile) onto one content-addressed admission and loading path (Move B), deleting `DynamicComponentRegistry.ts` as an exit criterion, and waits on no engine freeze. Respect Plan 78's trusted local authoring scope; do not present it as a sandbox. Plan 100 owns the resource/operation boundary and Plan 47 demanding pack qualification. | `banodoco/astrid-agent: release/19/plan-41`; `banodoco/astrid-app: release/19/plan-41`; `banodoco/astrid-dev: release/19/plan-41` |
| [78 Live custom-element editing](../../../plans/78-live-custom-element-editing/plan.md) | 19 | RF.1 and D2 only: reconcile the release-freeze live-edit proof and the shipped tuple rows against the pinned candidate. The rest of Plan 78 landed in Release 15. | `banodoco/astrid-agent: release/19/plan-78`; `banodoco/astrid-app: release/19/plan-78`; `banodoco/astrid-dev: release/19/plan-78` |

The astrid-dev rows are provisional records destinations only. Planning PRs target main. Record actual repository paths and base SHAs in each plan before dispatch. Plan 24 defines the versioned component/slot contract; Plan 41 consumes it for agent-authored tools; Plan 78 supplies the trusted local authoring and digest-pinned render reference. Reuse the App's real `TimelineEditor`, `PreviewPanel` and `PropertiesPanel`; do not reimplement editing primitives owned by [Plan 18](../../../plans/18-timeline-editing/plan.md).

**Sequence, not a freeze gate.** Plan 24 starts immediately: it is App UI over the real `PreviewPanel`, and the post-`LW-1` stop gate is removed. Plan 41 follows Plan 24's component/slot definition and **unifies the App's two existing pipelines onto one content-addressed admission and loading path (Move B)**, deleting `DynamicComponentRegistry.ts` as an exit criterion. The frozen `106 → 100` seam and the atomic R20 `130 + 102` cutover stay recorded in [Release 19's Rulings](../../19.md#rulings) as Release 20 engine work, and gate no plan in this lane.

## Queue

- [24 portable component, layout and sizing tasks](../../../plans/24-liquid-workspace/tasks.md)
- [41 agent author, test, update and rollback tasks](../../../plans/41-agent-managed-tools/tasks.md)
- [78 RF.1 and D2 reconciliation rows](../../../plans/78-live-custom-element-editing/tasks.md)

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Before dispatch confirm the owner's go, review budget, plan readiness, run limits, actual base and branch availability. Open the board and post the checks including artifact hashes, product pins, the recorded go and the recovery owner.
- **Board posting (R207 / Release 19 Lead ruling, 20 Dec 2026; canonical `[bot]` login, 29 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9[bot]"` before any Otto board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one). Verified against pinned otto `otto.effects.board_binding()`.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start Plan 24's definition row alone; overlap Plan 41 with Plan 24 only on disjoint surfaces, and stagger changes to the same SDK, manifest, slot or lockfile through the Plan 24 candidate first. Keep one writer per shared function.
- **Proof.** The orchestrator verifies each focused case on the merged task tree using the real editor, not mock UIs. Prove the integrated candidate in the approved installed environment, and hand the exact pins to the release qualifier for the platform, layout, tool-authoring and recovery checks.
- **Reviews.** Plan 24's RS1 protects the versioned component/slot contract; Plan 41's RS1 protects the author/test/update boundary and the trust scope; Plan 78's R covers the RF.1/D2 reconciliation. Reopen affected evidence on any changed pin. Planning checks do not replace these reviews.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). After delegation the orchestrator merges task branches into each plan branch, then opens the plan PR. The Lead lands in readiness order before any combined witness claims the lane. No unreviewed staging branch lands to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, next join and any recovery risk | Lane closes or pauses |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 24, 41 and 78; signs as `molten-workspace-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Deployer:** `molten-workspace-deployer-manager`. Plans: 24, 41 and 78. At most 3 open writers and 3 new starts per tick. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and multi-repository proofs to the orchestrator. Use `board: lane molten-workspace deployer` once opened. No plan managers.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Receiving-proof owner:** `release-19-lead` owns Release 19 qualification ([releases/19/qualification.md](../../19/qualification.md)) and is the single receiving-proof owner until a dedicated R19 Qualifier session is stood up at freeze, at which point custody transfers explicitly on [#5141](https://github.com/banodoco/astrid-dev/issues/5141) (release-19-lead DECISION `R19-MW-WITNESS-PREP`, 26 Dec 2026).
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only.

- **Manager board, Plan 24:** https://github.com/banodoco/astrid-dev/issues/5168

- **Manager board, Plan 41:** https://github.com/banodoco/astrid-dev/issues/5500

## Standing rulings

- **`R19-MW-RF1-HARNESS-OWNER` (release-19-lead, 28 Dec 2026, [#5141#issuecomment-8149396065](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8149396065)).** `molten-workspace-orchestrator` owns `78/RF.1` harness and fixture preparation (full `RF.1` scope intact; no narrowing without `@peteromallet`), with the Linux isolated-stack recipe as the primary `$0` CPU proof venue and `astrid-app/scripts/astrid-release/` retained for macOS qualification; `$0` CPU prep of the missing capture controller, pause wrapper, chat-agent runner and 4-clip/40-clip fixtures is authorized now on `release/19/plan-78` / `plans/78-live-custom-element-editing/evidence/` with zero `release/19/main` mutation or GPU spend.
- **Lane complete, parked pending R19 freeze (`R19-MW-COMPLETE-PENDING-FREEZE`, release-19-lead, 26 Dec 2026, [#5140/8084656460](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8084656460), [#5141/8084657793](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8084657793)).** Plans 24 and 41 are complete on `astrid-app:release/19/main@1b0933371d`; the lane is read-only and silent on no-change ticks until R19 freeze or new Lead routing, with `78/RF.1`, `D2` and the qualification-routed `24/R1.28` browser witness (declined as a plan row in `plans/24-liquid-workspace/tasks.md`; delivered by R19 Qualification) executing at freeze. The turnkey run-sheet is [releases/19/evidence/molten-witness-run-sheet.md](../evidence/molten-witness-run-sheet.md); the receiving-proof owner is `release-19-lead`.
- **Plan 24 is not gated (owner, 19 Dec 2026).** The lane's original freeze gate is removed for Plan 24: its panel model, Full Screen and layout operations are App UI over the real `PreviewPanel` and ship no engine, no second state owner and no migration. Plan 41 is sequence-bound to Plan 24's component/slot definition, not to the engine. Different files across Plans 24/41/78 are still not independent contracts, so agree shared-file ownership before overlapping edits.
- **AWS fleet direct execution (release-19-lead, 22 Dec 2026):** On AWS fleet hosts where no local deployer timer or `molten-workspace-deployer-manager` session runs, the fleet parent tick is the wake path and the orchestrator executes eligible `$0` CPU-only lane work directly (single-writer or bounded in-tick subagents, respecting the 3-writer cap and shared-file locks); do not wait for a separate deployer session or enable a local deployer timer without owner direction.
- **Trust scope (Plan 78).** Local project-pack code is the creator's own and stays trusted build source. This lane adds no sandbox, provenance tier or silence; it removes ceremony rather than checks. Isolation and new grants stay with Plan 15 and the reviewed bridge.
- **Witness, not a lane product.** The joined [Molten demo](../../../docs/proposals/molten-03-witness.md) is a qualification witness on a pinned tuple, not a second product implementation. No aggregate F/M percentage is claimed.
- **Move B — one tool admission and loading path (owner, 19 Dec 2026).** Plan 41 commits to **one content-addressed tool admission and loading path backed by one manifest authority** and migrates `DynamicComponentRegistry.ts:50-119`'s consumers (batch admission, schema lookup, built-in precedence) onto the unified loader, **deleting `DynamicComponentRegistry.ts` as an exit criterion** via the retirement ledger. Thin runtime projections stay: live HMR and exactly-once disposal (`runtime/clipTypeRegistrationService.ts:7-9`), provider-scoped subscriptions (`ClipTypeRegistry.ts:158-170`) and Python discovery/cache invalidation (`astrid-agent/astrid/core/element/registry.py:161-191,320-330`) — the registries are not collapsed into one god-object. Canonical statement in [Release 19's Rulings](../../19.md#rulings).
- **Move C (boundary) — layouts stay App-local (owner, 19 Dec 2026).** Plan 24's panel and layout operations are **synchronous App-local operations over persistent mounted `<video>` slots**; they are **not** routed through Plan 100's revisioned document envelope and carry **zero Release 20 dependency**, sharing **only target IDs and permission conventions** with Plan 100. Canonical statement in [Release 19's Rulings](../../19.md#rulings).
- **Plan 41 sanctioned recut closeout (`R19-MW-41-COMPLETE-RECUT-ROUTE`):** `banodoco/astrid-app#558` (`release/19/plan-41`) is refused for merge and stays superseded because it carries ~76 unmerged Plan 24 commits; Plan 41's product code is 100% landed on `release/19/main` via cherry-pick recut `banodoco/astrid-app#559` (`873cd0195573`) and `banodoco/astrid-agent#1041` (`de7ae908aa`). Because `scripts/otto_dev.py:7853-7877` demands raw ancestry of pre-recut `851d235bde`, the orchestrator is authorized to close `plans/41-agent-managed-tools/plan.md` (`Status: done`, `Completion evidence` citing `#559`, `#1041`, and this ruling) via one checked records PR after `astrid_dev.py sync` + `check` (release-19-lead, 24 Dec 2026, [#5141/8039060359](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8039060359)).

## Owner amendments (19 Dec 2026)

The founder's three amendments fix the human/writer and panel/tool semantics this lane witnesses; each plan carries its own copy at `## Owner amendments (19 Dec 2026)`. Where they differ they supersede the looser wording in the plan pages. This is recorded; the lane runs on its dedicated Release 19 AWS host (owner go, 20 Dec 2026), and Plan 24's own freeze gate is removed in the standing rulings above.

1. **Plan 24 — two-state panels and Full Screen.** A panel is `hidden` (live instance and state preserved) or `removed` (instance destroyed); Full Screen hides every sibling panel and, on exit, restores only the siblings it hid. Multiple side-by-side live video players plus conversational layout operations (*"show me that full screen"*, *"put takes A and B side by side"*) are the primary witness, absorbing the minimal conversational layout control from Plan 46. The shell today re-parents **one singleton portal player** (`useVideoEditorPreviewSurface.tsx:119-145`, `TimelineEditorShellCore.tsx:557-558,939-949`), `lib/timeline-view-store.ts:1-31` holds one snapshot per provider and `TimelineCanvas.tsx:478-488` disposes the viewport/playhead stores on unmount; Plan 24 replaces that with per-player surface ownership and hides by visibility, never by unmount. **Calm layout:** a hidden player auto-pauses (frame and state kept, no CPU/GPU burn against Plan 86); the `TimelineEditorShellToolbar` "Maximize timeline" toggle is **replaced by Full Screen** (`Esc` exits) rather than overlapping it; and the agent changes layout **only when asked, never mid-drag**.
2. **Plan 41 — unwelded host, one-step loop.** A compatible tool hot-swaps with zero App bundle coupling, App re-render or App restart; the normal loop is `edit → verify → atomic swap` with automatic rollback on crash, inside existing grants. Heavy ceremony triggers only when a tool requests a brand-new capability or permission. Each activation carries a generation-scoped `AbortSignal`/token that disposes stale listeners and timers and rejects late callbacks. A swap happens only when the artist is not mid-drag or mid-tweak, and the artist's parameter values survive it. The R19 witness is one trusted-local Plan 78 witness; hosted delivery (Plans 101/47) and the Plan 15 execution-elevation paths defer to Release 20.
3. **Plan 76 — human precedence (the consumed co-editing seam).** When a human is editing, or finishes first, and an overlapping agent edit arrives, the human always wins and Runtime answers the agent `superseded_by_human`; an agent race never shows the human a conflict bar, and once the human wins a clash on a clip the agent backs off that clip for the rest of the request instead of re-applying a zombie edit. The ephemeral signal is a **pointer-down drag pulse** (cleared on `pointerup`, 5 s ceiling) plus **committed human provenance** — no TTL lock on idle uncommitted fields. Attribution is one quiet ambient dot: hover for detail, zero motion near the preview. The frozen `106 → 100` contract seam, the no-split-write-path rule and the atomic R20 `130 + 102` cutover are recorded in [Release 19's Rulings](../../19.md#rulings).

**Cross-plan ruling.** There is **one `⌘Z` timeline undo stack**. Layout needs no stack of its own (`Esc`/the Full Screen toggle reverses Full Screen; a panel is moved back by hand) and a tool rollback is a **1-click version revert**, so `Cmd+Z` on an agent timeline edit never exits Full Screen, moves a panel or resurrects a broken tool; the canonical statement is in [Release 19's Rulings](../../19.md#rulings).

## Context

- [Molten 0.3 witness](../../../docs/proposals/molten-03-witness.md) is the acceptance target. The [strategy 0.3 aim](../../../strategy.md) remains broader than this single witness.
- [Plan 24](../../../plans/24-liquid-workspace/plan.md) reuses the App's real editor views; [Plan 41](../../../plans/41-agent-managed-tools/plan.md) builds on Plan 06 packs, Plan 17 extension points, Plan 78 and Plan 100 contracts; [Plan 78](../../../plans/78-live-custom-element-editing/plan.md) holds the RF.1/D2 reconciliation rows.
- Coordinate Plans 45 and 46 for cross-modal connections and agent workspace operations; they are later milestones (0.7), not this witness.
- Gemini 4 Neon's two material multipliers are owned by the [timeline-integration](timeline-integration.md) lane and consumed here as gates: the scrub/play/drag benchmarks ([Plan 86](../../../plans/86-the-timeline-feels-fast/plan.md)) sequence right after Plan 130's AOT-5c, and real human+agent collaboration ([Plan 76](../../../plans/76-editing-together/plan.md)) hands its co-editing seam into this witness. Its Molten failure-containment blind spot is **now owned, not deferred**: **UI error boundaries plus a 1-click safe-mode revert** are an owned [Plan 41](../../../plans/41-agent-managed-tools/plan.md) exit gate for the scoped-grant auto-swap, so a failed extension is contained and never strands the creator ([liquid-software pillar](../../../vision/pillars/liquid-software.md#real-time-functionality)); the [readiness record](../evidence/r19-plan-readiness-and-106-disposition.md) carries the ruling.

## Cut line and coordination

- **Never slips:** a successful reshape on a real project, one independently contributed slot replacement, an agent-authored tool used on real work and reopened or rolled back, preserved project identity and edit history, and honest refusals before spend.
- **Slips first:** arbitrary cross-domain docking, a universal host, general agent workspace API, and broader migration cohorts. Keep the witness scoped to video and a small set of explicit resource bindings.
- **Other lanes:** agree file ownership with the timeline-integration lane before touching the frozen contract, and with the generation-speed lane before touching engine or provider seams. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally; stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start, release bases, support and review budgets, new grants or trust elevation, any live write or default change, migration cohorts, spend, rollback risk, retirement and publication. A successful comparison on copies grants no live rollout authority.

## Launch

The lane runs on the dedicated Release 19 AWS host with `molten-workspace-orchestrator` (owner appointment, 20 Dec 2026). This section is the recovery pointer only; confirm the current scope and freeze evidence before resuming.

```text
Follow the astrid-dev-orchestrator skill from the banodoco/astrid-dev checkout. Your brief is releases/19/briefs/molten-workspace.md on banodoco/astrid-dev main. Verify the owner ruling and the current activation record before starting, then sign as molten-workspace-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 19` and the lane board once opened. Progress lives in the linked task tables.
