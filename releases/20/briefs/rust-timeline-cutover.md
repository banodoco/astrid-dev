# Lane brief — The Rust timeline cutover and the native application

**Lane:** rust-timeline-cutover
**Releases:** 20
**State:** prepared — not launched; waits on Release 19 publication and the owner's go
**Go:** Pending — no start is authorized. The owner names the orchestrator and sends the launch after Release 19 publishes and this brief's entry gates are met. Until then the lane is read-only preparation: no branch, dispatch, migration, spend or product write.
**Orchestrator:** not yet named; reserved for a dedicated Release 20 AWS host at launch, signing `rust-timeline-cutover-orchestrator` and never sharing `~/astrid/` with Release 19 or Release 18.
**Reviewer:** independent high-judgment route per the [review workstream](../../../agent/roles/manager/review.md): one reviewer per plan `R`, plus a separate cross-engine cutover review for `102 R` and `130 R` before the deletions land.
**Board:** `board: lane rust-timeline-cutover`, opened when the owner launches; no Lead board exists yet.

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the Rust timeline cutover lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

The timeline engine is replaced under the experience [Release 19](../../19.md) proved read-only, and one native application carries it:

- **Plan 100 completes the contract.** `NF-4..R` land here: private authority imports are decoupled, an independent client and worker complete real tasks with matching receipts, and a second creative resource domain proves the 0.3 extensibility claim. `NF-5`'s corpus pins Plan 103.
- **Plans 130 and 102 cut over atomically.** `AOT-6a..AOT-7` perform the write cutover, compare final output and historical replay, rehearse release and rollback, reconcile qualification evidence and hand the rollout/retirement decision to the owner; `TE-2..TE-6c` define and implement the Rust+WASM provider contract, connect Runtime, Agent and the interactive editor, prove parity on an installed build, and delete the competing App and Python timeline mutation semantics **only after differential equivalence** against Release 19's frozen `TE-1` reader-dependent rejection fixtures holds. One portable Rust semantic core — native in Runtime/CLI, WASM for browser preview — and no bidirectional Python `TimelineConfig ↔ open-format` shim.
- **Plan 101 ships one native application** for install, open, update and repair on the supported matrix, resolving the hosted and local bundles to the same candidate.

Migration runs on copies and disposable fixtures until the owner approves the write cutover. Preservation, honest refusal and recovery are the acceptance bar, not completion of the plan pages.

**Acceptance journey.** Follow [one edit across Astrid](../../../plans/130-adopt-open-timeline-format/authoring.md) on the installed candidate: migrate a copy, edit through the editor, the Python SDK and the CLI, and confirm each reaches the same Rust core, that every refusal matches the frozen `TE-1` corpus, and that an interrupted cutover restores the previous engine and the prior publication.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [101 One native Astrid application](../../../plans/101-native-astrid-application/plan.md) | 20 | `NA-1` can start once this release opens, as a read-only inventory of the install, update and repair path. `NA-2`/`NA-3` wait on Release 18 `fixes` publishing `public/install` and `install-manifest.json`; `NA-4`/`NA-5` follow `101 R`. | `banodoco/astrid-app: release/20/plan-101`; `banodoco/astrid-runtime: release/20/plan-101`; `banodoco/astrid-dev: release/20/plan-101` |

**Rows picked up from Release 19 (recorded on [Release 20](../../20.md)).** A plan belongs to one lane, and Plans 100, 102 and 130 are still tabled by Release 19's running [timeline-integration](../../19/briefs/timeline-integration.md) lane, so this brief governs them in prose until Release 19 publishes:

- [Plan 100](../../../plans/100-language-independent-foundation/plan.md) — rows `(from Release 19: NF-4, NF-5, NF-6, R)`. `NF-4` needs `NF-2`, `NF-3` and the Release 19 `RS1` stop; `NF-5` and `NF-6` follow `NF-4`; `R` closes the plan. `NF-5`'s independent client/worker corpus is the pin Plan 103 consumes.
- [Plan 102](../../../plans/102-one-timeline-engine/plan.md) — rows `(from Release 19: TE-2, RS1, TE-3a, TE-3, TE-4a, TE-4, TE-5a, TE-5b, TE-5, R, TE-6a, TE-6b, TE-6c)`. `TE-2` needs Release 19's `TE-1` fixtures and `130 AOT-3`; the deletions `TE-6a/6b/6c` follow `R` and the recorded exit gates.
- [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) — rows `(from Release 19: AOT-6a, AOT-6b, AOT-6c, AOT-6, R, AOT-7)`. `AOT-6a/6b/6c` need `AOT-4`, `AOT-5` and **`102 R`**; `AOT-6` reconciles the qualification evidence and `AOT-7` hands rollout and retirement to the owner.

Plan 102 owns the provider contract, the core adapter and the App/Python deletions; Plan 130 owns representation, read/render adapters and the migration rehearsal. Sequence each shared path through its 130 candidate before the corresponding 102 change, and land the `130 + 102` cutover as one reviewed change. On Release 19 publication the Lead rewrites this section into one row per plan with its Release 20 branches, and may split `101`'s native-application work into its own brief at that point.

## Queue

- [101 native application inventory, installation and repair rows](../../../plans/101-native-astrid-application/tasks.md)
- [100 contract, conformance and second-domain rows](../../../plans/100-language-independent-foundation/tasks.md)
- [102 Rust+WASM provider, clients, parity and deletion rows](../../../plans/102-one-timeline-engine/tasks.md)
- [130 write cutover, replay, rollback and retirement rows](../../../plans/130-adopt-open-timeline-format/tasks.md)

The [candidate and recovery contract](../../../plans/130-adopt-open-timeline-format/integration.md) defines the evidence passed between queues.

## How it runs

**Option:** hosted with one [dispatcher](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). The lane is `prepared`: nothing starts until the owner names the orchestrator, records `**Opened:**` on [Release 20](../../20.md), confirms Release 19 has published with the `100 NF-1..3`, `130 AOT-1..5` and `102 TE-1` evidence, and sends the launch. Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability, and open the board with artifact hashes, product pins, pending external dependencies and the recovery owner.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start `100 NF-4` and `101 NA-1` first, on separate plans and separate writers. Allow at most three disjoint tasks across the plans, and never two writers on the Rust core crate, the commit path or the installation manifest. Treat `130 AOT-6a/6b/6c` as one gate behind `102 R`.
- **Proof.** The orchestrator verifies each focused case on the merged task tree, on disposable fixtures and authorized copies, and proves the integrated candidate in the approved installed environment. The cutover proof is differential: the same commits admitted and refused as the frozen `TE-1` corpus, then the deletions shown to be deletions rather than bypasses. Give the release qualifier the exact pins and claims for migration, output, performance and recovery.
- **Reviews.** `100 R` closes the contract; `102 RS1` protects the transaction boundary and `102 R` the cutover and deletions; `130 RS1` protects the mapping and rollback design and `130 R` assesses the final combined result. Reviewers are independent of the authors, at most one `RS1` round and at most two `R` rounds per plan. Reopen affected evidence on any changed pin.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator merges task branches into their plan branch; the Lead lands the plans into `release/20/main` in dependency order — `100` first, then the `130 + 102` cutover as one reviewed change, then `101` — with no unreviewed staging branch landing to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, next join and any recovery risk | Lane closes or pauses |
| Programmatic dispatch | Off until the owner authorizes a worker schedule | none | — |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 100, 102, 130 and 101, signs as `rust-timeline-cutover-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Plan boards:** opened at launch, one per plan; the lane board is `board: lane rust-timeline-cutover`.
- **Dispatcher:** unassigned. Plans: 101. Before activation replace with the [dispatcher](../../../agent/roles/dispatcher.md) session in backticks, its plans, proof exceptions and approved limits as read by `task ready`.
- **Ember:** on, at most 3 workers; routing declaration only, held until the lane runs.
- **Programmatic dispatch:** off.
- **Reviewer:** one independent reviewer per [review](../../../agent/roles/manager/review.md); plan sense checks use `plan_judgment`, final `R` rows use `completion_reviewer`.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** retains the decisions under Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **One portable Rust semantic core (owner, 19 Dec 2026, carried from [Release 19's rulings](../../19.md#rulings)).** `130 + 102` cut over atomically onto one Rust semantic core — native in Runtime/CLI, WASM for browser preview — and the competing App and Python mutation paths are deleted only after differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures, through the retirement ledger. No bidirectional Python shim is built, and no compatibility path silently keeps a second writer.
- **A plan belongs to one lane (lane-brief contract, §1).** Plans 100, 102 and 130 are still tabled by Release 19's running lane; this brief records their Release 20 rows in prose and tables Plan 101, the only plan this release owns outright. The Lead rewrites `## Plans and order` into one row per plan in the commit that marks the Release 19 lane done, and the deletion of a competing path is a release exit gate, not a follow-up.
- **Blocking foundation fix — independently terminable tool execution with a watchdog (Astra #1, foundations, 20 Dec 2026).** Tool execution must be terminable on its own, with a watchdog, instead of relying on the session's lifetime. It is re-verified through this release's native delivery (`101`) and Release 22's hosted isolation (`26`), and Plan 100's revisioned-layout language is reconciled with Move C so workspace layouts stay App-local rather than being routed through the document envelope.
- **Plan 101 installation is held behind Release 18 `fixes` (owner, 19 Dec 2026).** `NA-2`/`NA-3` write `public/install`, `install-manifest.json` and `scripts/dev-local-workspace.mjs`, which Release 18's `fixes` lane owns today; they start only after those land and publish. `NA-1` is a read-only inventory and may start once this release opens.
- **Owner data-migration gate.** No real creator project is written until the owner accepts the cutover point; the lane otherwise stays on copies and disposable fixtures, and a failed conversion preserves the original.
- **No launch or publication authority.** The lane is `prepared` with `Go: Pending`: this brief authorizes no branch, dispatch, migration, spend, deployment or publication.

## Context

- **Decisions and their reasons:** the three-release split and the six independent inputs are recorded in [the sense-checks recorded for this release](../../20/evidence/rust-and-cloud-release-sense-check.md).
- [Release 19](../../19.md) is the proof this release builds on: `100 NF-1..3`, `130 AOT-1..5` and the frozen `102 TE-1` rejection fixtures.
- [Release 21](../../21.md) carries Plan 103 (native headless runtime) and Plan 104 (provider independence), plus bounded Plan 18 Phase A, so this release is never trapped behind the runtime rewrite.
- [Release 22](../../22.md) carries Plans 105 and 26 on the interfaces Release 21 freezes; this lane hands it a frozen kernel and commit contract, not an implementation to copy.
- **Skills:** [astrid-dev-start](../../../agent/shared/workstreams/start-session.md) for the session, [orchestrate a dispatcher lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) for the queue, and the plan workstream for card shape.

## Cut line and coordination

- **Never slips:** one engine under the editor, Python SDK and CLI with the same admitted and refused commits; the migration, replay and rollback proof on copies; one native application that installs, opens, updates and repairs; preserved identity, history and honest refusals.
- **Slips first:** `101 NA-4`/`NA-5` and any packaging nicety; the deletion rows `TE-6a/6b/6c` move last inside the release only if the differential evidence is not yet complete — the cutover itself never lands partially.
- **Other lanes:** Release 19's [timeline-integration](../../19/briefs/timeline-integration.md) holds Plans 100, 102 and 130 until it publishes; Release 18's [fixes](../../18/briefs/fixes.md) holds the installation files Plan 101 needs; Release 21 takes the runtime over from here. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally, stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start and launch, release bases, the data-migration cutover point, support and review budgets, new grants or trust elevation, any live write or default change, migration cohorts, spend, rollback risk, retirement of the Python or App mutation paths, and publication. A successful comparison on copies grants no live rollout authority.

## Launch

The owner's launch is required before anything in this lane starts: name the orchestrator, record `**Opened:**` on [Release 20](../../20.md), confirm the entry gates, then send the message. This section is the recovery pointer only.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/20/briefs/rust-timeline-cutover.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Use the recorded mode.
```

## Status

Read `python3 scripts/astrid_dev.py release status 20` and the lane board once opened. Progress lives in the linked task tables.
