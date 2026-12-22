# Lane brief — One native headless runtime

**Lane:** native-rust-runtime
**Releases:** 21
**State:** prepared — not launched; waits on Release 20 publication and the owner's go
**Go:** Pending — no start is authorized. The owner names the orchestrator and sends the launch after Release 20 publishes and this brief's entry gates are met. Until then the lane is read-only preparation: no branch, dispatch, migration, spend or product write.
**Orchestrator:** not yet named; reserved for a dedicated Release 21 AWS host at launch, signing `native-rust-runtime-orchestrator` and never sharing `~/astrid/` with Release 20, Release 19 or Release 18.
**Reviewer:** independent high-judgment route per the [review workstream](../../../agent/roles/manager/review.md): one reviewer per plan `R`, plus a pre-freeze design review of Plan 103's tenant-scoped interfaces before any implementation card starts.
**Board:** `board: lane native-rust-runtime`, opened when the owner launches; no Lead board exists yet.

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the native runtime lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

Astrid's workspace runs headlessly on one native Rust runtime, proved on Release 20's kernel:

- **Plan 103 replaces the Python runtime.** The workspace opens, edits, saves and recovers through the native runtime behind Plan 100's conformance ABI, with one authoritative writer, no compatibility shim and no second mutation path. Before it freezes, it defines **tenant-scoped transactional storage, object-store, auth and realtime event-replay interfaces**, so Release 22's hosted work is built directly on it.
- **Plan 104 makes agent work provider-independent.** An admitted job survives a provider or agent process failure; another authorized agent recovers and continues it with matching receipts, proved by an ACP restart witness. `AG-4` gates on `103` and gates no cloud claim.
- **Plan 18 Phase A lands a bounded command layer** against the qualified Release 20 Rust+WASM engine: every timeline gesture is one named command that people, agents and extensions all send, with refusals that say why. Phases B and C stay out.

The Python runtime is retired only through the recorded retirement path, after the owner accepts the data-migration cutover, and a failed native start preserves the existing workspace.

**Acceptance journey.** On a supported machine with Python and Node absent from the runtime path, open a real project, edit it, save, close, reopen and recover from an interrupted write, with the same contracts and receipts as today; then kill the agent provider mid-job and finish the work with another authorized agent.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [103 A native authoritative workspace runtime](../../../plans/103-native-workspace-runtime/plan.md) | 21 | `NR-1` needs Plan 100's contract (frozen in Release 20). The tenant-scoped storage, object-store, auth and realtime event-replay interfaces are defined and reviewed before any implementation card starts. `NR-5` needs Release 20's `102`, and `NR-7` needs `101`. | `banodoco/astrid-runtime: release/21/plan-103`; `banodoco/astrid-agent: release/21/plan-103`; `banodoco/astrid-dev: release/21/plan-103` |
| [104 Provider-independent agent infrastructure](../../../plans/104-provider-independent-agents/plan.md) | 21 | `AG-1` needs Plan 100's contract; `AG-4` needs `AG-3` and Plan `103`. Kept off Release 22's critical path: the hosted work consumes `103`'s interfaces, not this plan. | `banodoco/astrid-agent: release/21/plan-104`; `banodoco/astrid-runtime: release/21/plan-104`; `banodoco/astrid-dev: release/21/plan-104` |
| [18 Extensible timeline editing](../../../plans/18-timeline-editing/plan.md) | 21 | **Phase A only**, against the qualified Release 20 Rust+WASM engine. It needs Release 20 published; Phases B (25–40 engineering days) and C stay off the critical path and are not dispatched here. | `banodoco/astrid-app: release/21/plan-18`; `banodoco/astrid-agent: release/21/plan-18`; `banodoco/astrid-runtime: release/21/plan-18`; `banodoco/astrid-dev: release/21/plan-18` |

Plan 103 owns the runtime crate and the Python `service.py`/`store.py` retirement; Plan 104 owns the agent session/handoff seam; Plan 18 Phase A owns the command layer, App-first. `54 SP-0a`'s shared execution and receipt contract is reused as a Plan 32 conformance fixture across `103` and `105`. Sequence `103` before `104`: the runtime's interfaces are what the handoff proves against.

## Queue

- [103 native runtime, interfaces and retirement rows](../../../plans/103-native-workspace-runtime/tasks.md)
- [104 provider-independent session, handoff and restart rows](../../../plans/104-provider-independent-agents/tasks.md)
- [18 named-command and gesture rows, Phase A only](../../../plans/18-timeline-editing/tasks.md)

## How it runs

**Option:** hosted with one [dispatcher](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). The lane is `prepared`: nothing starts until the owner names the orchestrator, records `**Opened:**` on [Release 21](../../21.md), confirms Release 20 has published with `102 R` and the `101` native controller, and sends the launch. Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability, and open the board with artifact hashes, product pins, pending external dependencies and the recovery owner.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start the Plan 103 interface definition first, alone; then overlap at most three disjoint tasks across `103`, `104` and Plan 18 Phase A. Never two writers on the runtime crate, the workspace store or the Python retirement path.
- **Proof.** The orchestrator verifies each focused case on the merged task tree, runs the runtime with Python and Node absent from the path, and proves the integrated candidate on the installed environment. The retirement proof is that the Python path is gone rather than bypassed. Give the release qualifier the exact pins and claims for headless operation, migration, recovery and provider failure.
- **Reviews.** A pre-freeze design review covers Plan 103's tenant-scoped interfaces and their fit with Release 22's needs; `103 R` closes the runtime, `104 R` the restart witness, Plan 18 `R` the bounded command layer. At most one `RS1` round and at most two `R` rounds per plan, independent of the authors. Reopen affected evidence on any changed pin.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator merges task branches into their plan branch; the Lead lands `103`, then `104`, then Plan 18 Phase A into `release/21/main`, with no unreviewed staging branch landing to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, next join and any recovery risk | Lane closes or pauses |
| Programmatic dispatch | Off until the owner authorizes a worker schedule | none | — |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 103, 104 and 18 (Phase A), signs as `native-rust-runtime-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Plan boards:** opened at launch, one per plan; the lane board is `board: lane native-rust-runtime`.
- **Dispatcher:** unassigned. Plans: 103, 104 and 18. Before activation replace with the [dispatcher](../../../agent/roles/dispatcher.md) session in backticks, its plans, proof exceptions and approved limits as read by `task ready`.
- **Ember:** on, at most 3 workers; routing declaration only, held until the lane runs.
- **Programmatic dispatch:** off.
- **Reviewer:** one independent reviewer per [review](../../../agent/roles/manager/review.md); plan sense checks use `plan_judgment`, final `R` rows use `completion_reviewer`.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** retains the decisions under Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **The runtime is split out of Release 20 deliberately (Codex GPT-6.3 Astra, 20 Dec 2026).** 80–180 engineering days do not belong behind the timeline core; the kernel and the commit contract were frozen first, and this lane replaces the runtime beneath them.
- **Blocking pre-freeze foundation — tenant-scoped interfaces (Astra #1, foundations, 20 Dec 2026).** Before Plan 103 freezes, define tenant-scoped transactional storage, object-store, auth and realtime event-replay interfaces, and review them against Release 22's hosted journeys. Release 22 builds on these interfaces; it must never need to rewrite them.
- **One writer, retired not shadowed.** The Python `service.py`/`store.py` path is retired through the recorded retirement path once the native runtime passes conformance; no compatibility shim and no second mutation path survives. A failed native start preserves the existing workspace.
- **Provider independence is not on Cloud's path (Astra #2 sequencing, 20 Dec 2026).** `104`'s `AG-4` gates on `103` and gates no Release 22 claim; the hosted work consumes `103`'s contracts.
- **Plan 18 is bounded here.** Phase A only, against the qualified Release 20 engine; Phases B and C stay off the critical path, and this lane freezes no Phase B command surface.
- **Independently terminable tool execution with a watchdog is inherited as a foundation (Astra #1, foundations, 20 Dec 2026).** The runtime must be able to terminate a tool on its own and prove restart survival rather than relying on the session's lifetime.
- **No launch or publication authority.** The lane is `prepared` with `Go: Pending`: this brief authorizes no branch, dispatch, migration, spend, deployment or publication.

## Context

- **Decisions and their reasons:** the three-release split, the double-build warning and the six independent inputs are recorded in [the sense-checks recorded for Release 20](../../20/evidence/rust-and-cloud-release-sense-check.md).
- [Release 20](../../20.md) is the proof this release builds on: the Rust timeline kernel, the commit contract and the native application controller.
- [Plan 100](../../../plans/100-language-independent-foundation/plan.md) supplies the conformance ABI; its `NF-5` corpus pins `103`.
- [Release 22](../../22.md) consumes this lane's frozen interfaces; a change to them after `103` freezes reopens `105` and `26`.
- **Skills:** [astrid-dev-start](../../../agent/shared/workstreams/start-session.md) for the session, [orchestrate a dispatcher lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) for the queue, and the plan workstream for card shape.

## Cut line and coordination

- **Never slips:** one authoritative native runtime with Python and Node absent; preserved identity, history and recovery; the retirement of the Python path rather than a shim beside it; the tenant-scoped interfaces Release 22 depends on.
- **Slips first:** Plan 18 Phase A, then `104`'s coverage beyond the restart witness. The runtime itself and its interfaces never slip.
- **Other lanes:** Release 20's [rust-timeline-cutover](../../20/briefs/rust-timeline-cutover.md) hands over the kernel and commit contract; Release 22's [cloud-activation](../../22/briefs/cloud-activation.md) consumes this lane's interfaces; Release 18's [fixes](../../18/briefs/fixes.md) and [portable-generation](../../18/briefs/portable-generation.md) lanes may still hold shared files when this lane starts. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally, stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start and launch, release bases, the Python runtime retirement and data-migration cutover, support and review budgets, new grants or trust elevation, any live write or default change, hosted-foundation decisions, spend, rollback risk and publication.

## Launch

The owner's launch is required before anything in this lane starts: name the orchestrator, record `**Opened:**` on [Release 21](../../21.md), confirm the entry gates, then send the message. This section is the recovery pointer only.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/21/briefs/native-rust-runtime.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Use the recorded mode.
```

## Status

Read `python3 scripts/astrid_dev.py release status 21` and the lane board once opened. Progress lives in the linked task tables.
