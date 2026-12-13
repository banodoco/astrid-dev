# Lane brief — Portable generation

**Lane:** portable-generation
**Releases:** 18
**State:** running — all seven projects open for offline engineering, with one supervised first task.
**Go:** [Owner direction, 12 Dec 2026](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805) in the designated Codex session. Start 34/R18-0 alone after the brief and [dispatcher](https://github.com/banodoco/astrid-dev/pull/4065) land, claim and preflight pass. Expand after acceptance. No GPU, paid use, live upload, deployment or publication.
**Orchestrator:** route S, Claude Code Opus cloud session `session_011EzfW4AUtrdqbP2TP5WuCn`, signing `portable-generation-orchestrator`, from 13 Dec 2026 00:04:50 UTC. It took over orchestration (planning, priority calls, dependency clearing, proof supervision, board replies and escalations) from Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([HANDOVER](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7662183448), [source stop](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7662501620), [first STATUS](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7662659198)); hourly check-in at :56 UTC. The dispatcher, its ledger, holders, proof acceptance and plan-branch merges followed at 01:02:53 UTC (Deployer in Roles). Independent Astra reviews stay with the Codex session. Rollback owner: the Codex session, on the Lead's or owner's word.
**Reviewer:** fresh independent native Astra Extra High session per [review](../../../agent/roles/manager/review.md). Astra checked planning separately.
**Board:** [#4080, `board: lane portable-generation`](https://github.com/banodoco/astrid-dev/issues/4080) · [deployer #4081](https://github.com/banodoco/astrid-dev/issues/4081)

## Outcome

A creator previews one short video, sees the selected implementation, engine, destination and cost boundary, then gets one verified clip in the project or a useful refusal. A pack author adds the tool through public declarations. Demonstrate Modal running established ComfyUI work and native Wan2GP running on established machines. Combine those unchanged contributions through the same job. A pairing patch fails the demonstration even if the video looks right.

A creator can also keep an edit local, generate locally and rent a machine to render, or do the reverse. Per step, show supported local, rented, serverless worker and hosted model choices. A managed endpoint receives only its declared inputs. It cannot be selected as an arbitrary GPU, renderer or engine. Refuse unavailable combinations before any transfer or spend.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [32 · Machine contract](../../../plans/32-generation-placement-targets/plan.md) | 18 | Reconcile T8 and 132 at R18-0. Check CT-6 before changing the host. F3 supplies the reviewed, landed SDK and host contract | astrid-agent: `release/18/plan-32`; astrid-dev: `release/18/plan-32` |
| [12 · Second engine](../../../plans/12-multiple-inference-routes/plan.md) | 18 | E1 after reviewed F3 lands, prior evidence is checked, CT-3 custody is resolved and the consumer replays the contract. W4 hands off the native entry | astrid-agent: `release/18/plan-12`; astrid-dev: `release/18/plan-12` |
| [133 · Modal](../../../plans/133-modal-execution/plan.md) | 18 | Use a pinned operator deployment and one job at a time in offline tests. M1 and M2 are isolated. M3 needs landed F3. M5 proves H3 offline | astrid-agent: `release/18/plan-133`; astrid-dev: `release/18/plan-133` |
| [17 · Author a tool](../../../plans/17-vibecomfy-extensibility/plan.md) | 18 | The owner lifted the pause for this slice. Start after F3, E1 and W4 land and replay. PG17-4 freezes the example | astrid-agent: `release/18/plan-17`; astrid-dev: `release/18/plan-17` |
| [47 · Installed packs](../../../plans/47-pack-stress-tests/plan.md) | 18 | Audit early. Verify the approved install route before IP1. IP2 waits for landed F3 and W4. IP4 also needs landed M5 and PG17-4 | astrid-agent: `release/18/plan-47`; astrid-dev: `release/18/plan-47` |
| [25 · Local and cloud steps](../../../plans/25-cloud-assist-v1/plan.md) | 18 | Audit early. C25-03 after F3. Render staging after the 128 check, host integration after E1 lands with W4. Managed selection after PG17-4. MIX proves both directions | astrid-agent: `release/18/plan-25`; astrid-dev: `release/18/plan-25` |
| [34 · Evidence](../../../plans/34-real-gpu-proof/plan.md) | 18 | First supervised R18-0, then offline Q1 and Q2. Q3 waits for separately authorized installed receipts after IP4 and MIX | astrid-dev: `release/18/plan-34` |

Use astrid-dev main for records through PRs. Do not base a worker on the old Dev release ref. Agent `release/18/main` and all six Agent plan branches were cut from `release/17/main` at [fc7f5221](https://github.com/banodoco/astrid-agent/commit/fc7f52217183ef595262af63df6bab43e8863234) on 12 December. Verify actual tips and replay prerequisites before product work. Do not advance Runtime or change the shared release pins from this lane.

**Strategy.** Keep generation, the public author journey and local return together until one installed candidate proves all three. The dependency chain runs from F3 through W4 and PG17-4 to both IP4 and MIX, then qualification and Q3. M5 also gates IP4. Every project can have work in flight as soon as its own prerequisites allow. There is no fixed number of concurrent projects, managers or lanes.

**Parallel work.** After each applicable R18-0, pursue 32’s contract, 133’s M1 and M2, 47’s installer baseline and 34’s offline evidence design independently. Inspect 12’s prerequisites and audit 25 early. Hold 17 for its producer landings. After F3 lands, release E1, M3 and C25-03 individually when their remaining conditions clear. After W4, 17 needs the replayed public contract, IP2 needs both public references and RT2 needs RT1 and the reconciled host. After PG17-4, API1 can proceed even if render staging waits on 128. Do not delay unrelated tasks for a slow producer.

**First dispatch.** Only 34/R18-0. Confirm one reservation, correct checkout, exact pushed head, hosted proof, outstanding claims, acceptance and cleanup before adding work. Then admit Q1 and the independent R18-0 records of 133, 47, 25, 32 and 12 as slots and their own gates allow. Give downstream work a slot as soon as its dependencies and permitted paths clear. Q2 follows Q1. Keep Q3 held. Check [repository capacity](../../../agent/roles/orchestrator/lane-orchestrator.md#rules) across both providers. After RS1, check three Astra cards in 32. After F3, check 12/E1, 133/M3 and 25/C25-03 independently.

**Landing rule.** A producer’s final task can finish before its plan lands. The orchestrator keeps the affected consumer waiting until the Lead merges the producer, the consumer branch includes that revision and its focused replay passes. Recheck changed pins. If Modal lands first, IP4 still verifies both Modal and Wan on the joined revision. A change to a shared function has one writer at a time. Disjoint edits can progress concurrently with a recorded merge order.

## Queue

[32](../../../plans/32-generation-placement-targets/tasks.md) · [12](../../../plans/12-multiple-inference-routes/tasks.md) · [133](../../../plans/133-modal-execution/tasks.md) · [17](../../../plans/17-vibecomfy-extensibility/tasks.md) · [47](../../../plans/47-pack-stress-tests/tasks.md) · [25](../../../plans/25-cloud-assist-v1/tasks.md) · [34](../../../plans/34-real-gpu-proof/tasks.md)

## How it runs

**Option:** hosted with one programmatic dispatcher.

One [deployer](../../../agent/roles/deployer.md) handles all seven queues under the same parent. Follow the [native workstream](https://github.com/banodoco/astrid-dev/blob/d2c372aa921f19d5f4414b33388ac9a72d3ff42b/agent/roles/deployer/native-astra.md) and [checklist](../evidence/portable-generation/process.md#activation-checklist). No managers or chat fallback.

- **Start.** Owner launch recorded here and on the lane board. Check main, scheduler, provider terms, shared state and holders before admission. Confirm an active plan and current permit. Never launch a second controller for the same pass.
- **Dispatch.** Use Otto eligibility, reservation, dedicated workspaces, branch push, proof and cleanup. Ordinary passes use Muse Ember Standard for N. The parent takes each X and S through the supervised native handoff, checks model and base and immediately relays the worker’s actual final message after it stops. Preserve uncertain work.
- **Proof.** Workers run focused CPU checks on pinned checkouts in the Agent worker environment or Dev checkout. The orchestrator verifies the merged result and owns full plan proof. A skipped or unexecuted required case blocks its claim. The Lead and Qualifier own installed and paid work under the [qualification bar](../qualification.md).
- **Reviews.** One final R per plan, after Q3 for 34. Plan 32 also has one RS1 before the contract fan-out. Count prior consumption and stop at each allowed maximum. Reserve capacity for due independent reviews before author starts. Use [review](../../../agent/roles/manager/review.md) on exact ranges. No author permit for reviewers.
- **Check-ins.** Follow [lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence). Report changed bases, overdue decisions, proofs awaiting acceptance and ready work left undispatched with its reason.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md). The deployer uses mechanical task acceptance only. The orchestrator handles exceptions and opens plan PRs. The Lead lands 32, then 12 and 133 in either order. Land 17 after 12, 47 after 17 and 133, and 25 after 17 and the render handoff. Either 25 or 47 can land first. Recheck the other on the merged tree. Land 34 after the installed trials. Record each landing and replay the affected proofs on the joined candidate.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator | 15 min | Reconcile holders, proof, blockers, permits and due native Astra handoffs | Lane paused or done |
| Deployer | 15 min | Independent Ember passes only after supervised proof. Share state and locks. | Hold, expired permit or done |
| Zoom-out | 1 hour | Separate throughput check. Identify avoidable waits, bottlenecks, root cause and next action. | Lane paused or done |

## Roles

- **Orchestrator:** follows [orchestrate a deployer lane](../../../agent/roles/orchestrator/orchestrate-deployer-lane.md). Resolve blocks, protect the contract, split oversized cards, merge tasks into their plan branch within delegated authority and escalate release-level decisions to the Lead.
- **Deployer:** `portable-generation-deployer-manager`. Plans: 32, 12, 133, 17, 47, 25, 34. At most 4 open writers and 4 new starts per tick across both providers. First pass limit one. Route exceptions and multi-repository proofs to the orchestrator. Use [#4081](https://github.com/banodoco/astrid-dev/issues/4081). Host: Claude Code Opus cloud session `session_011EzfW4AUtrdqbP2TP5WuCn`, from the [source dispatcher stop](https://github.com/banodoco/astrid-dev/issues/4081#issuecomment-7663297908) at 01:02:53 UTC on 13 Dec 2026. Its ledger holds the two holders imported from the [dispatcher HANDOVER](https://github.com/banodoco/astrid-dev/issues/4081#issuecomment-7662900818) by hash, and GLM attempts post a ledger line on #4081 (no lane ceiling: the owner set an unlimited GLM budget for this lane in the orchestrator's session on 13 Dec 2026, and approved the smoke, which passed at USD 0.026; USD 10 is still reserved per attempt and every attempt is reconciled on #4081). Independent Astra reviews and the F3.1-e1 recovery stay with Codex `01a266c5-867b-7000-b3de-8089d51846ab`, which is rollback owner on the Lead's or owner's word.
- **Ember:** on
- **Programmatic dispatch:** on
- **Native workers:** `gpt-6.3-astra` High for X and Extra High for S. The supervising parent deploys these directly. Never use an unattended Astra timer.
- **Reviewer:** fresh independent read-only `gpt-6.3-astra` Extra High for each authorised review.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run) chain.
- **Owner:** controls scope, exceptions, go, spend and publication.

- **Plan board, Plan 34:** https://github.com/banodoco/astrid-dev/issues/4086
- **Plan board, Plan 32:** https://github.com/banodoco/astrid-dev/issues/4087
- **Plan board, Plan 12:** https://github.com/banodoco/astrid-dev/issues/4088
- **Plan board, Plan 133:** https://github.com/banodoco/astrid-dev/issues/4089
- **Plan board, Plan 17:** https://github.com/banodoco/astrid-dev/issues/4090
- **Plan board, Plan 47:** https://github.com/banodoco/astrid-dev/issues/4091
- **Plan board, Plan 25:** https://github.com/banodoco/astrid-dev/issues/4092

## Standing rulings

- **Claude Code transfer (owner, 12 Dec 2026).** The Release 18 Lead coordinates a fresh Claude Code Cloud session for all seven plans. Follow the [standby and comparison record](../evidence/portable-generation/cloud-transfer.md). The current roles keep their duties until separately transferred. After verified execution transfer, route new N authors through Muse CLI Ember Standard with Contributor off, X through GLM-5.4 via Modal and S through fresh Claude Opus subagents under the same dispatcher. Hold unsupported routes. Preserve original holders, independent Astra review and all qualification requirements. [Source HANDOVER](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7662183448).
- **Owner direction (12 Dec 2026).** All seven offline slices are open. Reviewed, landed F3 and documented review of the prior evidence can unblock engineering before full T8. Keep the bounded API 1 adapter and every final qualification obligation. The narrow Plan 17 lift covers only this exercise.
- **Base decision.** Use the approved Release 18 integration point descended from Release 17. Never stack this lane on the raw 132 or 128 branches. Before 32, verify the CT-6 behavior on that base or agree a narrow reconciliation with the Lead. Before rented rendering, verify 128 and its matched Runtime. Hold the affected consumer alone. See the [rehearsal](../evidence/portable-generation/process.md#branch-and-dispatch-rehearsal).
- **Offline prerequisite reconciliation (12 December).** [Owner authorization recorded on the board](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7643424181) covers the accepted CT-6 and CT-3 changes only, with the size-neutral publication extraction in [Agent PR 780](https://github.com/banodoco/astrid-agent/pull/780). The orchestrator owns this reconciliation. Keep 32/R18-1 held until the joined CPU tests pass and the change is present on the consumer branch. Replay custody again on the reviewed F3 base before E1. Other shared pins and qualification gates remain unchanged.
- **Release authority:** [Release 18](../../18.md#rulings) remains provisional. Its Lead decides cross-lane pins and merges within approved scope.

## Context

- **Why one lane.** One shared job, one installed fixture and one comparison require a single integration owner. See the [planning experiment and alternatives](../evidence/portable-generation/process.md) and [F-008](../../../vision/gaps/F-008-portable-generation.md).
- **Interfaces.** One admitted v3 pack identity per contribution. Use existing workflow, engine and machine points. Bind explicit tool implementations rather than translating graphs. A provider transports an approved job. It never picks an engine. The engine owns its native execution. It never chooses a provider. Pass pinned recipe, resources and input identity. Keep consent, durable recovery and publication under the host. A per-call machine never gets a fictional lease.
- **Handoffs.** At each join the producer gives the release landing, artifact digest, public invocation, passing and refusing case and remaining limits. The consumer checks ancestry and replays the case before accepting. A missing contract returns to 32, recipe or worker dispatch to 12, Modal transport to 133, tool metadata to 17, managed services or rented render to 25, installation proof to 47 and evidence validation to 34. Assign production installer gaps to the existing owner through the Lead. Never hide them in a fixture.
- **Guides.** F3 publishes the v3 machine example. W4 adds the engine recipe and resource example to the same guide before IP2. Plan 133 writes the pack skill. Plan 12 documents the native entry. Plan 17 freezes the public workflow guide before independent authoring. Plan 47 records the fresh installation transcript. Plan 25 documents compatible operation and destination pairs. Plan 34 consumes the [GPU workstream](../../../agent/shared/workstreams/gpu-validate.md).

## Cut line and coordination

- **Never slips:** Existing defaults, placement, consent, custody, recovery and release qualification. No portability claim without independent controls, composition and installed author evidence. Require separate managed and hybrid receipts for those claims.
- **Slips first:** Additional models, provider breadth, paid performance work and broader author UI stay outside this slice. If the agreed comparison cannot finish, return the whole claim to the owner. Preserve any independently proven baseline fixes.
- **Other lanes:** Reconcile Release 17 Plan 132 CT-6 first, with no transfer of timing budget. Reserve host symbols with 13 and 83 before 32 and 12. Lead serializes the affected merges with 55, 81, 82 and 92. Resolve 128 render scope with the Lead. Plan 25 consumes existing renderer authority and leaves CR-10 and its editor dependency untouched. The Agent order on shared SDK symbols is 32 → 12 → 17 → 25. Plan 25 alone extends render dispatch after host reconciliation. Pin H3 with 107, avoid changes to its multi-pass semantics. Green retains Plan 50’s recorded boundaries. Reuse its fixtures when available. Preserve 90 WS-16, 15 and 54 restrictions on worker, install and trust. No dependency is discharged by a changed plan heading.
- **CI:** Lead staggers release runs with Green and Host. Keep quiet-machine measurements separate. No GPU on a task worker.

## Owner only

- The [32 ordering and compatibility decisions](../../../plans/32-generation-placement-targets/inputs.md#owner-decisions), [12 engineering scope](../../../plans/12-multiple-inference-routes/inputs.md#owner-decisions) and [17 author exercise](../../../plans/17-vibecomfy-extensibility/inputs.md#owner-decisions) apply to this lane only. Broader commitments remain open.
- Use explicit predeployed Modal selection, one-job limits, [managed targets, transfer limits and rented render](../../../plans/25-cloud-assist-v1/inputs.md#owner-decisions), installed pack policy and mandatory controls in the other plans. Require separate written cost, data, time, region and cleanup limits before any upload, deployment or charge. Only the owner can change scope, approve spend or authorize publication.

## Launch

Owner launched the supervising parent in this session on 12 December. This handoff is for recovery only.

```text
Resume portable-generation from the current brief, boards and shared receipts. Verify the existing parent and scheduler before taking over. Start with 34/R18-0 alone after the recorded gates. Do not duplicate an existing pass.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board by cursor.
