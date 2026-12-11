# Lane brief — Portable generation

**Lane:** portable-generation
**Releases:** 18
**State:** prepared — dispatcher selected, awaiting approval. No early build.
**Go:** Pending owner approval, Lead assignment and explicit lane start
**Orchestrator:** route S, designated Codex session `01a266c5-867b-7000-b3de-8089d51846ab`, signing `portable-generation-orchestrator` after launch. Awaiting approval.
**Reviewer:** fresh independent Astra session per [review](../../../agent/roles/manager/review.md). Astra checked planning separately.
**Board:** `board: lane portable-generation` remains unopened

## Outcome

A creator previews one short video, sees the selected implementation, engine, destination and cost boundary, then gets one verified clip in the project or a useful refusal. A pack author adds the tool through public declarations. Demonstrate Modal running established ComfyUI work and native Wan2GP running on established machines. Combine those unchanged contributions through the same job. A pairing patch fails the demonstration even if the video looks right.

A creator can also keep an edit local, generate locally and rent a machine to render, or do the reverse. Per step, show supported local, rented, serverless worker and hosted model choices. A managed endpoint receives only its declared inputs. It cannot be selected as an arbitrary GPU, renderer or engine. Refuse unavailable combinations before any transfer or spend.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [32 · Machine contract](../../../plans/32-generation-placement-targets/plan.md) | 18 | After scope, go, D1/D2 and reconciliation of T8 and the Plan 132 baseline. F3 supplies the reviewed, landed SDK and host contract | astrid-agent: `release/18/plan-32`; astrid-dev: `release/18/plan-32` |
| [12 · Second engine](../../../plans/12-multiple-inference-routes/plan.md) | 18 | E1 after F3 lands, the first GPU record is read and the earlier completion gate is met or explicitly varied. W4 hands off the native entry | astrid-agent: `release/18/plan-12`; astrid-dev: `release/18/plan-12` |
| [133 · Modal](../../../plans/133-modal-execution/plan.md) | 18 | After go and its D1/D2. M1 and M2 are isolated. M3 needs landed F3. M5 proves H3 offline | astrid-agent: `release/18/plan-133`; astrid-dev: `release/18/plan-133` |
| [17 · Author a tool](../../../plans/17-vibecomfy-extensibility/plan.md) | 18 | After W4 lands and the owner lifts the pause for these rows. PG17-4 freezes the example | astrid-agent: `release/18/plan-17`; astrid-dev: `release/18/plan-17` |
| [47 · Installed packs](../../../plans/47-pack-stress-tests/plan.md) | 18 | After go and confirmed install route. IP2 waits for landed F3 and W4. IP4 also needs landed M5 and PG17-4 | astrid-agent: `release/18/plan-47`; astrid-dev: `release/18/plan-47` |
| [25 · Local and cloud steps](../../../plans/25-cloud-assist-v1/plan.md) | 18 | Audit after go. C25-03 after F3. Render staging after the 128 check, host integration after E1 lands with W4. Managed selection after PG17-4. MIX proves both directions | astrid-agent: `release/18/plan-25`; astrid-dev: `release/18/plan-25` |
| [34 · Evidence](../../../plans/34-real-gpu-proof/plan.md) | 18 | After go for offline Q1 and Q2. Q3 waits for separately authorized installed receipts after IP4 and MIX | astrid-dev: `release/18/plan-34` |

No lane branches cut. Wait for Release 18 to open. The Lead verifies each authorised integration base, ancestry and pins before cutting plan branches. Dev records PRs use `main` for proof and landing. Branch entries are planned routing metadata. Every R18-0 is Dev records work with read-only access to the named product revisions. An existing branch name alone establishes no base. Every plan needs its own recorded decisions, review allowance and R18-0 scope reconciliation before implementation. After activation, Plan 12 may inspect prerequisites before F3 lands. A plan number here denotes only its listed slice.

**Strategy.** Keep generation, the public author journey and local return together until one installed candidate proves all three. The dependency chain runs from F3 through W4 and PG17-4 to both IP4 and MIX, then qualification and Q3. M5 also gates IP4. Every project can have work in flight as soon as its own prerequisites allow. There is no fixed number of concurrent projects, managers or lanes.

**Parallel work.** After authority and each applicable R18-0, pursue 32’s contract, 133’s M1 and M2, 47’s installer baseline and 34’s offline evidence design independently. Inspect 12’s prerequisites and audit 25 early. Keep 17 paused. After F3 lands, release E1, M3 and C25-03 individually when their remaining conditions clear. After W4, 17 needs the narrow lift, IP2 needs both public references and RT2 needs RT1 and the reconciled host. After PG17-4, API1 can proceed even if render staging waits on 128. Do not delay unrelated tasks for a slow producer.

**First dispatch after activation.** Check actual holds and [repository capacity](../../../agent/roles/orchestrator/lane-orchestrator.md#rules) across both worker pools. The initial records tasks all write Dev. Prefer 32, 133, 47 and 34, backfilling with 12 and 25 as capacity opens or if earlier tasks are held. Respect shared writers even when the tool admits more. Release each successor as its own evidence clears. After RS1, check capacity for three Astra cards in 32. After F3, check again for 12/E1, 133/M3 and 25/C25-03. No batch barrier.

**Landing rule.** A producer’s final task can finish before its plan lands. The orchestrator keeps the affected consumer waiting until the Lead merges the producer, the consumer branch includes that revision and its focused replay passes. Recheck changed pins. If Modal lands first, IP4 still verifies both Modal and Wan on the joined revision. A change to a shared function has one writer at a time. Disjoint edits can progress concurrently with a recorded merge order.

## Queue

[32](../../../plans/32-generation-placement-targets/tasks.md) · [12](../../../plans/12-multiple-inference-routes/tasks.md) · [133](../../../plans/133-modal-execution/tasks.md) · [17](../../../plans/17-vibecomfy-extensibility/tasks.md) · [47](../../../plans/47-pack-stress-tests/tasks.md) · [25](../../../plans/25-cloud-assist-v1/tasks.md) · [34](../../../plans/34-real-gpu-proof/tasks.md)

## How it runs

**Option:** dispatcher

One [deployer](../../../agent/roles/deployer.md) reports to this orchestrator and dispatches across all seven plans from one queue. The orchestrator sets priorities, resolves dependencies and owns task integration. No per-plan managers. Follow the [worker bindings](../../../agent/shared/run-contract.md#dispatcher-worker-bindings).

- **Start.** After scope approval and release opening, the Lead verifies the designated session, records the single dispatcher, boards, cadence, worker limits and verified bindings on main. Record the owner's separate launch go before changing state. Follow [start-session](../../../agent/shared/workstreams/start-session.md). On pickup verify all seven plans, branch heads, holds, review budgets, reservations and outstanding replies against the boards. Post STATUS naming the next admissible tasks, decisions due and the evidence that clears each wait. Reconcile R18-0 as planning records with the Lead before any product edit. Identify the actual records path and authority separately from the product branch.
- **Dispatch.** Follow the [dispatcher tick](../../../agent/roles/deployer/ember.md#dispatch-with-explicit-worker-bindings). Consider all plans each tick. Deliver replies and admissible resumptions first. Reserve each admitted READY card and give its worker the exact task, base, allowed scope and focused proof. Check both worker pools separately. A blocked project keeps its state without stopping unrelated work. Escalate ambiguous dependencies, overlapping writers and proof failures to the orchestrator.
- **Proof.** Workers run focused CPU checks on pinned checkouts in the Agent worker environment or Dev checkout. The orchestrator verifies the merged result and owns full plan proof. A skipped or unexecuted required case blocks its claim. The Lead and Qualifier own installed and paid work under the [qualification bar](../qualification.md).
- **Reviews.** Proposed maximum one RS1 after the machine contract and one final R for each plan. The orchestrator names each repository range including Dev records, requests an independent reviewer and records the [review](../../../agent/roles/manager/review.md). The deployer relays the request and result. Reconcile past rounds before allocating any. The [planning critique](../evidence/portable-generation/sense-check.md) consumes none.
- **Check-ins.** Follow [lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence). Report changed bases, overdue decisions, proofs awaiting acceptance and ready work left undispatched with its reason.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md). The deployer uses mechanical task acceptance only. The orchestrator handles exceptions and opens plan PRs. The Lead lands 32, then 12 and 133 in either order. Land 17 after 12, 47 after 17 and 133, and 25 after 17 and the render handoff. Either 25 or 47 can land first. Recheck the other on the merged tree. Land 34 after the installed trials. Record each landing and replay the affected proofs on the joined candidate.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator | 30 min once active | Lead assigns a time five minutes before the deployer | Done or paused |
| Deployer | 30 min once active | Lead assigns a separate release slot | Done or paused |
| Zoom-out | off | Reassess on a contract or scope change | — |

## Roles

- **Orchestrator:** follows [orchestrate a deployer lane](../../../agent/roles/orchestrator/orchestrate-deployer-lane.md). Resolve blocks, protect the contract, split oversized cards, merge tasks into their plan branch within delegated authority and escalate release-level decisions to the Lead.
- **Deployer:** unassigned. Plans: 32, 12, 133, 17, 47, 25, 34. Dispatch all eligible build and records cards. Refer manual conditions, exceptions, conflicting scopes and cross-repository proofs to the orchestrator. Before activation add the single dispatcher session, writer and start limits, deployer board and seven plan board references per [setup](../../../agent/shared/workstreams/switch-to-deployer.md#procedure). No manager takeover for these unstarted queues. Wait for a Lead ACTIVATE addressed to that session.
- **Ember:** on
- **Astra:** X, S
- **Reviewer:** each S review needs a fresh read-only Astra session, requested by the orchestrator with its precise range. Keep it separate from its authors.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run) chain.
- **Owner:** controls scope, exceptions, go, spend and publication.

## Standing rulings

- **Owner direction (11 Dec 2026).** The Codex session preparing this brief will orchestrate one lane and supervise one dispatcher after approval. Every N task uses Muse Ember, including records work. Every X and S task uses Astra. No fallback or early implementation. These settings route future work only. Keep the lane prepared until approval. No standby sessions, claims, product branches, launches or paid work.
- **Base decision.** Use the approved Release 18 integration point descended from Release 17. Never stack this lane on the raw 132 or 128 branches. Before 32, verify the CT-6 behavior on that base or agree a narrow reconciliation with the Lead. Before rented rendering, verify 128 and its matched Runtime. Hold the affected consumer alone. See the [rehearsal](../evidence/portable-generation/process.md#branch-and-dispatch-rehearsal).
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

- Confirm this grouping, the selected slices, R18-0 reconciliation and proposed review limits. Decide [32 D1/D2](../../../plans/32-generation-placement-targets/inputs.md#owner-decisions), [12 D1–D3](../../../plans/12-multiple-inference-routes/inputs.md#owner-decisions) and the [17 narrow lift](../../../plans/17-vibecomfy-extensibility/inputs.md#owner-decisions). Defaults preserve earlier gates.
- Confirm explicit predeployed Modal selection, one-job limits, [managed targets, transfer limits and rented render](../../../plans/25-cloud-assist-v1/inputs.md#owner-decisions), installed pack policy and mandatory controls in the other plans. Give a separate lane go. Require separate written cost, data, time, region and cleanup limits before any upload, deployment or charge. Only the owner can change scope, approve spend or authorize publication.

## Launch

Held. The route decision confers no authority to run. At pickup check the [launch checklist](../evidence/portable-generation/process.md#activation-checklist). The Lead prepares the actual role-specific launch messages under [start-session](../../../agent/shared/workstreams/start-session.md#procedure) with installation, brief, creator and the current Remember block. Only the owner sends the orchestrator launch.

```text
HOLD. No launch message issued. Use releases/18/briefs/portable-generation.md on banodoco/astrid-dev main only after the actual Lead, scope, assignments and owner go are recorded.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board once opened.
