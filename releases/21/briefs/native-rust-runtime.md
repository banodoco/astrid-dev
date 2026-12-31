# Lane brief — One native headless runtime

**Lane:** native-rust-runtime
**Releases:** 21
**State:** prepared — not launched; waits on Release 20 publication and the owner's go
**Go:** Pending — no start is authorized. The owner names the orchestrator and sends the launch after Release 20 publishes and this brief's entry gates are met. Until then the lane is read-only preparation: no branch, dispatch, migration, spend or product write.
**Orchestrator:** `native-rust-runtime-orchestrator`, route S. The owner has not named a session. Reserve a dedicated R21 host at launch and isolate its checkout and state from other releases.
**Reviewer:** Independent GPT-6.3 Astra high for each approved RS1 and R under the [review workstream](../../../agent/roles/manager/review.md). Review 103’s interfaces before NR-2.
**Board:** [board: lane native-rust-runtime](https://github.com/banodoco/astrid-dev/issues/6898) · [Lead board](https://github.com/banodoco/astrid-dev/issues/6896) · [Rehearsal](../evidence/scoping/preparation.md#lane-rehearsal)

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the native runtime lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

Astrid's workspace runs headlessly on one native Rust runtime, proved on Release 20's kernel:

- **Plan 103 replaces the Python runtime.** The workspace opens, edits, saves and recovers through the native runtime behind Plan 100's conformance ABI, with one authoritative writer, no compatibility shim and no second mutation path. Before it freezes, it defines **tenant-scoped transactional storage, object-store, auth and realtime event-replay interfaces**, so Release 22's hosted work is built directly on it.
- **Plan 104 makes agent work provider-independent.** An admitted job survives a provider or agent process failure; another authorized agent recovers and continues it with matching receipts, proved by an ACP restart witness. `AG-4` gates on `103` and gates no cloud claim.
- **Plan 18 Phase A** adds a client-side pack operation, dry run, exact frame selection and one reversible commit across CLI, Python and MCP. Gesture conversion and an alternate view remain outside this lane.

The Python runtime is retired only through the recorded retirement path, after the owner accepts the data-migration cutover, and a failed native start preserves the existing workspace.

**Acceptance journey.** On a supported machine with Python and Node absent from the runtime path, open a real project, edit it, save, close, reopen and recover from an interrupted write, with the same contracts and receipts as today; then kill the agent provider mid-job and finish the work with another authorized agent.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [103 A native authoritative workspace runtime](../../../plans/103-native-workspace-runtime/plan.md) | 21 | `NR-1` needs Plan 100's contract (frozen in Release 20). The tenant-scoped storage, object-store, auth and realtime event-replay interfaces are defined and reviewed before NR-2. `NR-5` needs Release 20's `102`, and `NR-7` needs `101`. | `banodoco/astrid-runtime: release/21/plan-103`; `banodoco/astrid-agent: release/21/plan-103`; `banodoco/astrid-app: release/21/plan-103`, `banodoco/astrid-dev: release/21/plan-103` |
| [104 Provider-independent agent infrastructure](../../../plans/104-provider-independent-agents/plan.md) | 21 | `AG-1` needs Plan 100's contract; `AG-4` needs `AG-3` and Plan `103`. Kept off Release 22's critical path: the hosted work consumes `103`'s interfaces, not this plan. | `banodoco/astrid-agent: release/21/plan-104`; `banodoco/astrid-runtime: release/21/plan-104`; `banodoco/astrid-app: release/21/plan-104`; `banodoco/astrid-dev: release/21/plan-104` |
| [18 Extensible timeline editing](../../../plans/18-timeline-editing/plan.md) | 21 | **Phase A only**, against the qualified Release 20 Rust+WASM engine. It needs Release 20 published; Phases B (25–40 engineering days) and C stay off the critical path and are not dispatched here. | `banodoco/astrid-agent: release/21/plan-18`; `banodoco/astrid-dev: release/21/plan-18` |

Plan 103 owns the native store, task authority, watchdog, Rust writer and Python retirement. Plan 104 owns provider adapters and App session readback. Its Runtime session changes consume the landed 103 contract. Plan 18 owns Agent pack commands only. Reuse 54 SP-0a receipt fixtures in 103 and 105.

Plan 103 owns the [pin sequence](../../21.md#branches) through the App. The Lead verifies the installer against an aligned candidate and orders all later lock updates. Keep release publication under the Lead and owner.

## Queue

- [103 native runtime, interfaces and retirement rows](../../../plans/103-native-workspace-runtime/tasks.md)
- [104 provider-independent session, handoff and restart rows](../../../plans/104-provider-independent-agents/tasks.md)
- [18 pack commands and frame selection, Phase A only](../../../plans/18-timeline-editing/tasks.md)

## How it runs

**Option:** hosted with one supervised [managed dispatcher](../../../docs/task-dispatch.md#managed-projects), subject to approval. The S orchestrator owns writer identity, migration, pins and the order of integrations. No per-plan managers. Read the [handoff](../handoff.md) before activation.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). The lane is `prepared`: nothing starts until the owner names the orchestrator, records `**Opened:**` on [Release 21](../../21.md), confirms Release 20 has published with `102 R` and the `101` native controller, and sends the launch. Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability, and update the existing board with artifact hashes, product pins, pending external dependencies and the recovery owner.
- **Dispatch.** Follow the [dispatcher procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) after the owner launches. With the R21-0 rewrites and prerequisites verified, prove one supervised admission first. NR-1, AG-1 and A0 can run together within approved capacity. FR-1 can substitute or follow when a slot opens. FR-1 is SDK and rendering only. After the pack review serialize the CLI edits in FR-2 and A1–A3. NR-1 and its independent interface review precede NR-2. AG-3 can test adapters in isolation. AG-4 waits for 103.
- **Proof.** The orchestrator verifies each focused case on the merged task tree, runs the runtime with Python and Node absent from the path, and proves the integrated candidate on the installed environment. The retirement proof is that the Python path is gone rather than bypassed. Give the release qualifier the exact pins and claims for headless operation, migration, recovery and provider failure.
- **Reviews.** One RS1 per plan. Review the four 103 interfaces with the R22 consumer before NR-2. Allow at most two final rounds for each of 103 and 104 and one for 18. Respect lower approved limits. Refresh affected proof when pins change.
- **Merges.** Use the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator integrates tasks. The Lead lands 103 before the dependent 104 integration. Phase A can land independently after its own proofs. Forward-merge the combined candidate and replay all three journeys before qualification.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min after launch, parent only | Current candidate pins, next join and any recovery risk | Lane closes or pauses |
| Hourly report | 60 min after launch, on the parent wake | STATUS and unresolved decisions to the Lead | Lane closes or pauses |
| Programmatic dispatch | Off, schedule pending approval | Dedicated R21 host and state held by the appointed dispatcher | Stop on pause, revocation or expiry |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 103, 104 and 18 (Phase A), signs as `native-rust-runtime-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Plan boards:** opened at launch, one per plan; the lane board is `board: lane native-rust-runtime`.
- **Dispatcher:** unassigned. Plans: 103, 104 and 18. Before activation replace with the [dispatcher](../../../agent/roles/dispatcher.md) session in backticks, its plans, proof exceptions and approved limits as read by `task ready`.
- **Managed profile:** modal-v1
- **Programmatic dispatch:** off
- **Reviewer:** one independent GPT-6.3 Astra high reader per approved review. Record the route and the evidence. Keep authors separate.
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
- **Other lanes:** Release 20's [rust-timeline-cutover](../../20/briefs/rust-timeline-cutover.md) hands over the kernel and commit contract; Release 22's [cloud-activation](../../22/briefs/cloud-activation.md) consumes this lane's interfaces. Recheck the [R19](../../19.md) contributions and R20 retirement ledger at opening. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally, stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start and launch, release bases, the Python runtime retirement and data-migration cutover, support and review budgets, new grants or trust elevation, any live write or default change, hosted-foundation decisions, spend, rollback risk and publication.

## Launch

Read-only orientation only. Use [the role instructions](../handoff.md#orchestrator) and [the session workstream](../../../agent/shared/workstreams/start-session.md#choose-the-first-message). The owner sends the operational launch after opening and a recorded go.

```text
Name this chat r21-native-rust-runtime-orchestrator. Read astrid-dev-orchestrator at “Taking this role” with releases/21/briefs/native-rust-runtime.md on banodoco/astrid-dev main. Inspect #6898, #6896 and the exact head of scope PR #6903. Distinguish the proposal from current authority on main. Reply here only with the applicable authority, entry evidence, first eligible work and holds. Stay read-only. Do not start a timer, dispatcher or worker.
```

## Status

Read `python3 scripts/astrid_dev.py release status 21 --cards` and the linked boards. Progress lives in the linked task tables.
