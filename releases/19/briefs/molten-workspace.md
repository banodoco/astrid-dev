# Lane brief — Molten workspace and agent tools

**Lane:** molten-workspace
**Releases:** 19
**State:** prepared — gated on the frozen document-identity, mutation, undo and capability-discovery contract; no launch
**Go:** Pending for product work. The owner has approved scope agreement only. Nothing starts until the [timeline-integration](timeline-integration.md) lane freezes document identity, mutation semantics, undo/redo ownership and capability discovery (Astra finding 1), and the owner records the go. No claims, writes, migration or spend are authorized.
**Orchestrator:** Not appointed. The owner names the host and signs it `molten-workspace-orchestrator` before any launch. Owning planning only until then.
**Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md). Use `plan_judgment` for planning sense checks and `completion_reviewer` for final R.
**Board:** Not opened. The owner opens `board: lane molten-workspace` when the lane is authorized.

## Outcome

A creator can reshape the editor around their work and let an agent invent a tool that survives: the live player, timeline and inspector move, dock, resize and are replaced by an independently authored assembly without losing the project, the edit history or playback; an agent authors or adapts a creative tool through the same public seam, previews it on real work, saves it as a versioned pack and reopens or rolls it back. This is the bounded, full-stack witness in the [Molten proposal](../../../docs/proposals/molten-03-witness.md), aimed at Molten F2/M2 (contractual foundation and meaningful reshaping), not F3/M3. Excellent defaults stay.

**Acceptance journey.** On one pinned installed tuple, run the [Molten demo and acceptance](../../../docs/proposals/molten-03-witness.md) narrative on a bounded real project: establish the default edit, maximize and rearrange the video editor, swap one real slot and an alternate editor assembly, have the agent create a control that solves an actual problem, save and restore its pack, and reopen the work still editable. Record which combinations are refused before spend and how a broken extension is safely restored.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [24 Portable components](../../../plans/24-liquid-workspace/plan.md) | 19 | After the timeline-integration lane freezes the document-identity, mutation and undo contract, and the owner records the go. Plan 45 connects data and Plan 46 exposes safe agent operations; neither transfers here. | `banodoco/astrid-app: release/19/plan-24`; `banodoco/astrid-dev: release/19/plan-24` |
| [41 Agent-managed tools](../../../plans/41-agent-managed-tools/plan.md) | 19 | After the frozen contract and Plan 24's component/slot definition. Respect Plan 78's trusted local authoring scope; do not present it as a sandbox. Plan 100 owns the resource/operation boundary and Plan 47 demanding pack qualification. | `banodoco/astrid-agent: release/19/plan-41`; `banodoco/astrid-app: release/19/plan-41`; `banodoco/astrid-dev: release/19/plan-41` |
| [78 Live custom-element editing](../../../plans/78-live-custom-element-editing/plan.md) | 19 | RF.1 and D2 only: reconcile the release-freeze live-edit proof and the shipped tuple rows against the pinned candidate. The rest of Plan 78 landed in Release 15. | `banodoco/astrid-agent: release/19/plan-78`; `banodoco/astrid-app: release/19/plan-78`; `banodoco/astrid-dev: release/19/plan-78` |

The astrid-dev rows are provisional records destinations only. Planning PRs target main. Record actual repository paths and base SHAs in each plan before dispatch. Plan 24 defines the versioned component/slot contract; Plan 41 consumes it for agent-authored tools; Plan 78 supplies the trusted local authoring and digest-pinned render reference. Reuse the App's real `TimelineEditor`, `PreviewPanel` and `PropertiesPanel`; do not reimplement editing primitives owned by [Plan 18](../../../plans/18-timeline-editing/plan.md).

**Gate.** The lane does not start below the contract freeze. The freeze is the reviewed [Plan 102 TE-1](../../../plans/102-one-timeline-engine/plan.md) boundary and the [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) staging result; until then, keep every card waiting and escalate the date to the Lead.

## Queue

- [24 portable component, layout and sizing tasks](../../../plans/24-liquid-workspace/tasks.md)
- [41 agent author, test, update and rollback tasks](../../../plans/41-agent-managed-tools/tasks.md)
- [78 RF.1 and D2 reconciliation rows](../../../plans/78-live-custom-element-editing/tasks.md)

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Before dispatch confirm the owner's go, the contract-freeze evidence, review budget, plan readiness, run limits, actual base and branch availability. Open the board and post the checks including artifact hashes, product pins, the freeze reference and the recovery owner.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start Plan 24's definition row alone; overlap Plan 41 with Plan 24 only on disjoint surfaces, and stagger changes to the same SDK, manifest, slot or lockfile through the Plan 24 candidate first. Keep one writer per shared function.
- **Proof.** The orchestrator verifies each focused case on the merged task tree using the real editor, not mock UIs. Prove the integrated candidate in the approved installed environment, and hand the exact pins to the release qualifier for the platform, layout, tool-authoring and recovery checks.
- **Reviews.** Plan 24's RS1 protects the versioned component/slot contract; Plan 41's RS1 protects the author/test/update boundary and the trust scope; Plan 78's R covers the RF.1/D2 reconciliation. Reopen affected evidence on any changed pin. Planning checks do not replace these reviews.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). After delegation the orchestrator merges task branches into each plan branch, then opens the plan PR. The Lead lands in readiness order before any combined witness claims the lane. No unreviewed staging branch lands to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, contract-freeze status, next join and any recovery risk | Lane closes or pauses |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 24, 41 and 78; signs as `molten-workspace-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Deployer:** `molten-workspace-deployer-manager`. Plans: 24, 41 and 78. At most 3 open writers and 3 new starts per tick. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and multi-repository proofs to the orchestrator. Use `board: lane molten-workspace deployer` once opened. No plan managers.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only.

## Standing rulings

- **Gate (owner to record).** The lane waits on the frozen document-identity, mutation, undo/redo and capability-discovery contract (Astra finding 1). Different files across Plans 24/41/78 are not independent contracts; do not start downstream integration before the freeze.
- **Trust scope (Plan 78).** Local project-pack code is the creator's own and stays trusted build source. This lane adds no sandbox, provenance tier or silence; it removes ceremony rather than checks. Isolation and new grants stay with Plan 15 and the reviewed bridge.
- **Witness, not a lane product.** The joined [Molten demo](../../../docs/proposals/molten-03-witness.md) is a qualification witness on a pinned tuple, not a second product implementation. No aggregate F/M percentage is claimed.

## Owner amendments (19 Dec 2026)

The founder's three amendments fix the human/writer and panel/tool semantics this lane witnesses; each plan carries its own copy at `## Owner amendments (19 Dec 2026)`. Where they differ they supersede the looser wording in the plan pages. This is recorded, not launched: the lane stays `prepared` and the gate below is unchanged.

1. **Plan 24 — two-state panels and Full Screen.** A panel is `hidden` (live instance and state preserved) or `removed` (instance destroyed); Full Screen hides every sibling panel and, on exit, restores only the siblings it hid. Multiple side-by-side live video players plus conversational layout operations (*"show me that full screen"*, *"put takes A and B side by side"*) are the primary witness, absorbing the minimal conversational layout control from Plan 46. A persistent mounted portal/slot registry, decoupled from React layout topology, keeps `<video>` decoders and gestures alive across moves and Full Screen.
2. **Plan 41 — unwelded host, one-step loop.** A compatible tool hot-swaps with zero App bundle coupling, App re-render or App restart; the normal loop is `edit → verify → atomic swap` with automatic rollback on crash, inside existing grants. Heavy ceremony triggers only when a tool requests a brand-new capability or permission. Each activation carries a generation-scoped `AbortSignal`/token that disposes stale listeners and timers and rejects late callbacks. The R19 witness is one trusted-local Plan 78 witness; hosted delivery (Plans 101/47) and the Plan 15 execution-elevation paths defer to Release 20.
3. **Plan 76 — human precedence (the consumed co-editing seam).** When a human is editing, or finishes first, and an overlapping agent edit arrives, the human always wins and Runtime answers the agent `superseded_by_human`; an agent race never shows the human a conflict bar. The frozen `106 → 100` contract seam, the no-split-write-path rule and the atomic R20 `130 + 102` cutover are recorded in [Release 19's Rulings](../../19.md#rulings).

**Cross-plan ruling.** Layout, Timeline and Tool each own a separate undo stack, so `Cmd+Z` on an agent timeline edit never exits Full Screen or resurrects a broken tool; the canonical statement is in [Release 19's Rulings](../../19.md#rulings).

## Context

- [Molten 0.3 witness](../../../docs/proposals/molten-03-witness.md) is the acceptance target. The [strategy 0.3 aim](../../../strategy.md) remains broader than this single witness.
- [Plan 24](../../../plans/24-liquid-workspace/plan.md) reuses the App's real editor views; [Plan 41](../../../plans/41-agent-managed-tools/plan.md) builds on Plan 06 packs, Plan 17 extension points, Plan 78 and Plan 100 contracts; [Plan 78](../../../plans/78-live-custom-element-editing/plan.md) holds the RF.1/D2 reconciliation rows.
- Coordinate Plans 45 and 46 for cross-modal connections and agent workspace operations; they are later milestones (0.7), not this witness.
- Gemini 4 Neon's two material multipliers are owned by the [timeline-integration](timeline-integration.md) lane and consumed here as gates: the scrub/play/drag benchmarks ([Plan 86](../../../plans/86-the-timeline-feels-fast/plan.md)) sequence right after Plan 130's AOT-5c, and real human+agent collaboration ([Plan 76](../../../plans/76-editing-together/plan.md)) hands its co-editing seam into this witness. Its Molten failure-containment blind spot is recorded for the owner; containment UX is proposed, not owned here, and the [readiness record](../evidence/r19-plan-readiness-and-106-disposition.md) tracks it as an unowned follow-up.

## Cut line and coordination

- **Never slips:** a successful reshape on a real project, one independently contributed slot replacement, an agent-authored tool used on real work and reopened or rolled back, preserved project identity and edit history, and honest refusals before spend.
- **Slips first:** arbitrary cross-domain docking, a universal host, general agent workspace API, and broader migration cohorts. Keep the witness scoped to video and a small set of explicit resource bindings.
- **Other lanes:** agree file ownership with the timeline-integration lane before touching the frozen contract, and with the generation-speed lane before touching engine or provider seams. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally; stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start, release bases, the contract freeze, support and review budgets, new grants or trust elevation, any live write or default change, migration cohorts, spend, rollback risk, retirement and publication. A successful comparison on copies grants no live rollout authority.

## Launch

No orchestrator is appointed and no run is authorized. This section is the recovery pointer only; confirm the current scope and freeze evidence before resuming.

```text
Follow the astrid-dev-orchestrator skill from the banodoco/astrid-dev checkout. Your brief is releases/19/briefs/molten-workspace.md on banodoco/astrid-dev main. Verify the owner ruling, the timeline-integration contract-freeze evidence and the current activation record before starting, then sign as molten-workspace-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 19` and the lane board once opened. Progress lives in the linked task tables.
