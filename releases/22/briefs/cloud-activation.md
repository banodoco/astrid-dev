# Lane brief — Cloud activation

**Lane:** cloud-activation
**Releases:** 22
**State:** prepared — not launched; waits on Release 21 publication and the owner's hosted decisions
**Go:** Pending — no start is authorized. The owner names the orchestrator, makes the four hosted decisions and sends the launch after Release 21 publishes. Until then the lane is read-only preparation: no branch, dispatch, hosted resource, spend or data movement.
**Orchestrator:** not yet named; reserved for a dedicated Release 22 AWS host at launch, signing `cloud-activation-orchestrator` and never sharing `~/astrid/` with Release 21 or Release 20.
**Reviewer:** independent high-judgment route per the [review workstream](../../../agent/roles/manager/review.md): one reviewer per plan `R`, plus a separate review of the tenancy, privacy and spend position before any real creator data is hosted.
**Board:** `board: lane cloud-activation`, opened when the owner launches; no Lead board exists yet.

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the cloud activation lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

The same core runs on a creator's own computer and in a fully hosted workspace:

- **Plan 105 makes one runtime run in two places.** The same core and capability contract run locally or on a headless remote machine, with explicit workspace custody, placement, permissions and verified results; `LC-3` gates on Release 21's `103`.
- **Plan 26 delivers the hosted workspace.** A browser-first hosted Astrid whose project database and media live in the cloud, with managed agents, generation, rendering, accounts, isolation, recovery and export back to local custody — built directly on `105`'s Rust runtime and on Release 18 `Plan 25`'s verified contracts, so the hosted backend is **built once, on Rust**, and never first on Python.

No real creator data reaches the hosted path until the owner accepts the tenancy, privacy and spend positions. Spend controls and a route back to local custody exist from the first hosted journey, and every hosted claim states its measured limit.

**Acceptance journey.** Complete one real project journey hosted in the browser — create, generate, edit, render, close, reopen — then export it to local custody with identity, history and editability preserved, with the same core producing the same results locally.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [105 One local and cloud runtime](../../../plans/105-one-local-cloud-runtime/plan.md) | 22 | `LC-1` needs Plan 100's contract; `LC-3` needs Release 21's `103` headless Rust core. Interface-level work may be prepared read-only once this release opens. | `banodoco/astrid-runtime: release/22/plan-105`; `banodoco/astrid-agent: release/22/plan-105`; `banodoco/astrid-dev: release/22/plan-105` |
| [26 Fully hosted Astrid V2](../../../plans/26-fully-hosted-v2/plan.md) | 22 | `C26-01` needs accepted Release 18 `Plan 25` deliverables; the rest follows `105`'s placement and custody contract. | `banodoco/astrid-app: release/22/plan-26`; `banodoco/astrid-agent: release/22/plan-26`; `banodoco/astrid-runtime: release/22/plan-26`; `banodoco/astrid-dev: release/22/plan-26` |

Plan 105 owns the runtime placement, custody, permission and verification seam; Plan 26 owns the hosted persistence, tenancy, accounts, rendering and export seam. Release 18 `Plan 25`'s contracts are consumed as published and never re-derived. Sequence `105` before `26`: the hosted workspace is an application of one runtime, not a second implementation of it.

## Queue

- [105 runtime placement, custody, permission and verification rows](../../../plans/105-one-local-cloud-runtime/tasks.md)
- [26 hosted database, media, tenancy, accounts, recovery and export rows](../../../plans/26-fully-hosted-v2/tasks.md)

## How it runs

**Option:** hosted with one [dispatcher](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). The lane is `prepared`: nothing starts until the owner names the orchestrator, records `**Opened:**` on [Release 22](../../22.md), closes the four hosted decisions (identity/auth, database and object storage, tenancy and privacy, spend), confirms Release 21 published `103`'s frozen interfaces, and sends the launch. Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability, and open the board with artifact hashes, product pins, the spend ceiling and the recovery owner.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start `105 LC-1` first, alone; then overlap at most three disjoint tasks across `105` and `26`. Never two writers on the placement/custody seam or the hosted persistence seam, and never a hosted run before its spend ceiling is recorded.
- **Proof.** The orchestrator verifies each focused case on the merged task tree, proves the same core runs locally and remotely, and proves the hosted candidate on the installed environment. Permission, tenancy, spend and export claims need measured evidence with a stated limit; a demo is not proof. Give the release qualifier the exact pins and claims for custody, isolation, cost, recovery and export.
- **Reviews.** A separate review covers the tenancy, privacy and spend position before any real creator data is hosted; `105 R` closes the two-placement runtime and `26 R` the hosted workspace. At most one `RS1` round and at most two `R` rounds per plan, independent of the authors. Reopen affected evidence on any changed pin or provider.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator merges task branches into their plan branch; the Lead lands `105`, then `26`, into `release/22/main`, with no unreviewed staging branch landing to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, spend against the ceiling, next join and any recovery risk | Lane closes or pauses |
| Programmatic dispatch | Off until the owner authorizes a worker schedule | none | — |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 105 and 26, signs as `cloud-activation-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Plan boards:** opened at launch, one per plan; the lane board is `board: lane cloud-activation`.
- **Dispatcher:** unassigned. Plans: 105 and 26. Before activation replace with the [dispatcher](../../../agent/roles/dispatcher.md) session in backticks, its plans, proof exceptions and approved limits as read by `task ready`.
- **Ember:** on, at most 3 workers; routing declaration only, held until the lane runs.
- **Programmatic dispatch:** off.
- **Reviewer:** one independent reviewer per [review](../../../agent/roles/manager/review.md); plan sense checks use `plan_judgment`, final `R` rows use `completion_reviewer`.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** retains the decisions under Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **Build the hosted backend once, on Rust (Codex GPT-6.3 Astra accepted the two-plan scope; Claude Opus 5.5, 20 Dec 2026).** Plan 26 is built on Plan 105's Rust runtime and Release 18 `Plan 25`'s verified contracts. Standing up a Python hosted stack for this release to replace later is refused.
- **`LC-3` gates on `103` (Plan 105's own records).** Hosted placement and custody are proved on Release 21's native runtime, not on a parallel implementation.
- **R20 → R21 → R22 handoff guardrail (Astra #2 sequencing, 20 Dec 2026).** Each release hands the next a frozen interface rather than an implementation to copy: Release 20 the kernel and commit contract, Release 21 the conformance ABI plus the tenant-scoped storage, object-store, auth and event-replay interfaces, Release 22 the hosted journeys. A change to a handed-over interface reopens its consumer instead of being worked around.
- **R18 → R19 and R19 → R20 guardrails (Astra #2 sequencing, 20 Dec 2026).** Release 19 runs in parallel with Release 18 and never lands Release 20 scope into an R18 or R19 branch; Release 20 cuts `130 + 102` over atomically after Release 19 publishes and uses its frozen `TE-1` fixtures as the cross-engine oracle. This lane inherits the result and reopens neither.
- **No second agent runtime.** `104`'s provider independence stays off this release's critical path; hosted agents consume `103`'s interfaces and `105`'s placement.
- **Owner gates before real data.** Identity and auth, database and object storage, tenancy and privacy, and cloud spend are owner decisions. No real creator data reaches the hosted path before all four are accepted, and every hosted claim carries its measured limit and cost.
- **No launch or publication authority.** The lane is `prepared` with `Go: Pending`: this brief authorizes no branch, dispatch, hosted resource, spend, deployment or publication.

## Context

- **Decisions and their reasons:** the three-release split, the double-build warning and the six independent inputs are recorded in [the sense-checks recorded for Release 20](../../20/evidence/rust-and-cloud-release-sense-check.md).
- [Release 21](../../21.md) freezes the runtime interfaces this lane builds on; [Release 20](../../20.md) froze the timeline kernel and commit contract.
- [Release 18](../../18.md) `Plan 25` supplies the verified cloud-assist contracts `C26-01` consumes; its [portable-generation](../../18/briefs/portable-generation.md) lane holds them today.
- **Skills:** [astrid-dev-start](../../../agent/shared/workstreams/start-session.md) for the session, [orchestrate a dispatcher lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) for the queue, and the plan workstream for card shape.

## Cut line and coordination

- **Never slips:** one runtime in two placements with identical results; a hosted journey that survives a failed remote job; explicit custody, permissions and cost; an export that restores local custody with identity and history intact.
- **Slips first:** convenience packaging, extra hosted providers and non-essential rendering options. The runtime, the custody contract and the export path never slip.
- **Other lanes:** Release 21's [native-rust-runtime](../../21/briefs/native-rust-runtime.md) hands over the frozen interfaces; Release 18's [portable-generation](../../18/briefs/portable-generation.md) holds `Plan 25`'s contracts until published. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally, stagger integrated checks with other lanes and record the exact revision under test. Hosted runs need a recorded spend ceiling.

## Owner only

- Start and launch, hosted identity and auth, database and object-storage choices, the tenancy and privacy position, cloud spend ceilings, release bases, support and review budgets, new grants or trust elevation, any real creator data movement, rollout and publication.

## Launch

The owner's launch is required before anything in this lane starts: name the orchestrator, record `**Opened:**` on [Release 22](../../22.md), close the four hosted decisions, confirm the entry gates, then send the message. This section is the recovery pointer only.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/22/briefs/cloud-activation.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Use the recorded mode.
```

## Status

Read `python3 scripts/astrid_dev.py release status 22` and the lane board once opened. Progress lives in the linked task tables.
