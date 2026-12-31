# Lane brief — Cloud activation

**Lane:** cloud-activation
**Releases:** 22
**State:** prepared — not launched; waits on Release 21 publication and the owner's hosted decisions
**Go:** Pending — no start is authorized. The owner names the orchestrator, makes the four hosted decisions and sends the launch after Release 21 publishes. Until then the lane is read-only preparation: no branch, dispatch, hosted resource, spend or data movement.
**Orchestrator:** `cloud-activation-orchestrator`, route S. The owner has not named a session. Reserve a dedicated R22 host at launch and isolate its checkout and state from other releases.
**Reviewer:** Independent GPT-6.3 Astra high for each approved RS1 and R under the [review workstream](../../../agent/roles/manager/review.md). Review tenancy, privacy and spending before hosting any real data.
**Board:** [board: lane cloud-activation](https://github.com/banodoco/astrid-dev/issues/6899) · [Lead board](https://github.com/banodoco/astrid-dev/issues/6897) · [Rehearsal](../evidence/scoping/preparation.md#lane-rehearsal)

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the cloud activation lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

The same core runs on a creator's own computer and in a fully hosted workspace:

- **Plan 105 makes one runtime run in two places.** The same core and capability contract run locally or on a headless remote machine, with explicit workspace custody, placement, permissions and verified results; `LC-3` gates on Release 21's `103`.
- **Plan 26 delivers the hosted workspace.** A browser-first hosted Astrid whose project database and media live in the cloud, with managed agents, generation, rendering, accounts, isolation, recovery and export back to local custody — built directly on `105`'s Rust runtime and on Plan 25's R19 execution contracts, so the hosted backend is **built once, on Rust**, and never first on Python.

No real creator data reaches the hosted path until the owner accepts the tenancy, privacy and spend positions. Spend controls and a route back to local custody exist from the first hosted journey, and every hosted claim states its measured limit.

**Acceptance journey.** With no local Runtime, create a hosted project, generate, edit, render and close. Reopen on another device. Verify denial for a different account. Export a complete project to a fresh local destination, disconnect and edit it again. See the [qualification bar](../qualification.md).

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [105 One local and cloud runtime](../../../plans/105-one-local-cloud-runtime/plan.md) | 22 | `LC-1` needs Plan 100's contract; `LC-3` needs Release 21's `103` headless Rust core. Read-only preparation can run now. | `banodoco/astrid-runtime: release/22/plan-105`; `banodoco/astrid-agent: release/22/plan-105`; `banodoco/astrid-app: release/22/plan-105`, `banodoco/astrid-dev: release/22/plan-105` |
| [26 Fully hosted Astrid V2](../../../plans/26-fully-hosted-v2/plan.md) | 22 | `C26-01` needs accepted Plan 25 receipts. C26-02 and its review can proceed alongside LC-2. C26-03 needs the accepted placement contract. C26-04 needs landed 105. | `banodoco/astrid-app: release/22/plan-26`; `banodoco/astrid-agent: release/22/plan-26`; `banodoco/astrid-runtime: release/22/plan-26`; `banodoco/astrid-dev: release/22/plan-26` |

Plan 105 owns the runtime placement, custody, permission and verification seam; Plan 26 owns the hosted persistence, tenancy, accounts, rendering and export seam. Revalidate the Plan 25 evidence on the actual pins. Plan 26 consumes the placement contract from 105 and never adds another scheduler.

Plan 105 owns the [pin sequence](../../22.md#branches) through the App. The Lead verifies the installer against an aligned candidate and orders all later lock updates. Keep release publication under the Lead and owner.

## Queue

- [105 runtime placement, custody, permission and verification rows](../../../plans/105-one-local-cloud-runtime/tasks.md)
- [26 hosted database, media, tenancy, accounts, recovery and export rows](../../../plans/26-fully-hosted-v2/tasks.md)

## How it runs

**Option:** hosted with one supervised [managed dispatcher](../../../docs/task-dispatch.md#managed-projects), subject to approval. The S orchestrator owns custody, deployment pins, isolation and cost enforcement. No per-plan managers. Read the [handoff](../handoff.md) before activation.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). The lane is `prepared`: nothing starts until the owner names the orchestrator, records `**Opened:**` on [Release 22](../../22.md), closes the four hosted decisions (identity/auth, database and object storage, tenancy and privacy, spend), confirms Release 21 published `103`'s frozen interfaces, and sends the launch. Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability, and update the existing board with artifact hashes, product pins, the spend ceiling and the recovery owner.
- **Dispatch.** Follow the [dispatcher procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) after the owner launches. With the R22-0 rewrites and prerequisites verified, prove one supervised admission first. Run LC-1 and C26-01 together within approved capacity, then LC-2 and C26-02 on their respective evidence. Require independent policy review before real data. C26-03 can prepare storage cases during LC-3/4. Production integration consumes the accepted 105 contract. C26-04 joins hosted custody with landed 105 before C26-05. C26-06 can exercise recovery after C26-03 in isolation. Join both paths and replay export on the rendered project before R. Serialize shared manifest and permissions edits.
- **Proof.** The orchestrator verifies each focused case on the merged task tree, proves the same core runs locally and remotely, and proves the hosted candidate on the installed environment. Permission, tenancy, spend and export claims need measured evidence with a stated limit; a demo is not proof. Give the release qualifier the exact pins and claims for custody, isolation, cost, recovery and export.
- **Reviews.** A separate review covers the tenancy, privacy and spend position before any real creator data is hosted; `105 R` closes the two-placement runtime and `26 R` the hosted workspace. At most one `RS1` round and at most two `R` rounds per plan, independent of the authors. Reopen affected evidence on any changed pin or provider.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator merges task branches into their plan branch; the Lead lands `105`, then `26`, into `release/22/main`, with no unreviewed staging branch landing to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min after launch, parent only | Current candidate pins, spend against the ceiling, next join and any recovery risk | Lane closes or pauses |
| Hourly report | 60 min after launch, on the parent wake | STATUS and unresolved decisions to the Lead | Lane closes or pauses |
| Programmatic dispatch | Off, schedule pending approval | Dedicated R22 host and state held by the appointed dispatcher | Stop on pause, revocation or expiry |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 105 and 26, signs as `cloud-activation-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Plan boards:** opened at launch, one per plan; the lane board is `board: lane cloud-activation`.
- **Dispatcher:** unassigned. Plans: 105 and 26. Before activation replace with the [dispatcher](../../../agent/roles/dispatcher.md) session in backticks, its plans, proof exceptions and approved limits as read by `task ready`.
- **Managed profile:** modal-v1
- **Programmatic dispatch:** off
- **Reviewer:** one independent GPT-6.3 Astra high reader per approved review. Record the route and the evidence. Keep authors separate.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** retains the decisions under Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **Build the hosted backend once, on Rust (Codex GPT-6.3 Astra accepted the two-plan scope; Claude Opus 5.5, 20 Dec 2026).** Plan 26 is built on Plan 105's Rust runtime and Plan 25's R19 execution contracts. Standing up a Python hosted stack for this release to replace later is refused.
- **`LC-3` gates on `103` (Plan 105's own records).** Hosted placement and custody are proved on Release 21's native runtime, not on a parallel implementation.
- **R20 → R21 → R22 handoff guardrail (Astra #2 sequencing, 20 Dec 2026).** Each release hands the next a frozen interface rather than an implementation to copy: Release 20 the kernel and commit contract, Release 21 the conformance ABI plus the tenant-scoped storage, object-store, auth and event-replay interfaces, Release 22 the hosted journeys. A change to a handed-over interface reopens its consumer instead of being worked around.
- **R18 → R19 and R19 → R20 guardrails (Astra #2 sequencing, 20 Dec 2026).** Release 19 runs in parallel with Release 18 and never lands Release 20 scope into an R18 or R19 branch; Release 20 cuts `130 + 102` over atomically after Release 19 publishes and uses its frozen `TE-1` fixtures as the cross-engine oracle. This lane inherits the result and reopens neither.
- **No second agent runtime.** `104`'s provider independence stays off this release's critical path; hosted agents consume `103`'s interfaces and `105`'s placement.
- **Owner gates before real data.** Identity and auth, database and object storage, tenancy and privacy, and cloud spend are owner decisions. No real creator data reaches the hosted path before all four are accepted, and every hosted claim carries its measured limit and cost.
- **No launch or publication authority.** The lane is `prepared` with `Go: Pending`: this brief authorizes no branch, dispatch, hosted resource, spend, deployment or publication.

## Context

- **Decisions and their reasons:** the three-release split, the double-build warning and the six independent inputs are recorded in [the sense-checks recorded for Release 20](../../20/evidence/rust-and-cloud-release-sense-check.md).
- [Release 21](../../21.md) freezes the runtime interfaces this lane builds on; [Release 20](../../20.md) supplies the timeline kernel and commit contract.
- [Plan 25](../../../plans/25-cloud-assist-v1/tasks.md) carried into [Release 19](../../19.md). The contract tests cover local custody and controlled delegation. The hosted agent and live cost evidence belong to 26.
- **Skills:** [astrid-dev-start](../../../agent/shared/workstreams/start-session.md) for the session, [orchestrate a dispatcher lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) for the queue, and the plan workstream for card shape.

## Cut line and coordination

- **Never slips:** one runtime in two placements with identical results; a hosted journey that survives a failed remote job; explicit custody, permissions and cost; an export that restores local custody with identity and history intact.
- **Slips first:** convenience packaging, extra hosted providers and non-essential rendering options. The runtime, the custody contract and the export path never slip.
- **Other lanes:** Release 21's [native-rust-runtime](../../21/briefs/native-rust-runtime.md) hands over the frozen interfaces; [Plan 25](../../../plans/25-cloud-assist-v1/plan.md) supplies the delegation evidence. Bring a shared change through its owner first.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally, stagger integrated checks with other lanes and record the exact revision under test. Hosted runs need a recorded spend ceiling.

## Owner only

- Start and launch, hosted identity and auth, database and object-storage choices, the tenancy and privacy position, cloud spend ceilings, release bases, support and review budgets, new grants or trust elevation, any real creator data movement, rollout and publication.

## Launch

Read-only orientation only. Use [the role instructions](../handoff.md#orchestrator) and [the session workstream](../../../agent/shared/workstreams/start-session.md#choose-the-first-message). The owner sends the operational launch after opening and a recorded go.

```text
Name this chat r22-cloud-activation-orchestrator. Read astrid-dev-orchestrator at “Taking this role” with releases/22/briefs/cloud-activation.md on banodoco/astrid-dev main. Inspect #6899, #6897 and the exact head of scope PR #6904. Distinguish the proposal from current authority on main. Reply here only with the applicable authority, entry evidence, first eligible work and holds. Stay read-only. Do not start a timer, dispatcher or worker.
```

## Status

Read `python3 scripts/astrid_dev.py release status 22 --cards` and the linked boards. Progress lives in the linked task tables.
