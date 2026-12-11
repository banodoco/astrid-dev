# Lane brief — Portable generation

**Lane:** portable-generation
**Releases:** 18
**State:** prepared — scope proposal only
**Go:** Pending owner approval, Lead assignment and explicit lane start
**Orchestrator:** route S proposed for shared pins and landing order, session unassigned
**Reviewer:** independent high-judgment reviewer per [review](../../../agent/roles/manager/review.md). Astra checked planning separately.
**Board:** `board: lane portable-generation` remains unopened

## Outcome

A creator previews one short video, sees the selected implementation, engine, destination and cost boundary, then gets one verified clip in the project or a useful refusal. A pack author adds the tool through public declarations. Demonstrate Modal running established ComfyUI work and native Wan2GP running on established machines. Combine those unchanged contributions through the same job. A pairing patch fails the demonstration even if the video looks right.

A creator can also keep an edit local, generate locally and rent a machine to render, or do the reverse. Per step, show supported local, rented, serverless worker and hosted model choices. A managed endpoint receives only its declared inputs. It cannot be selected as an arbitrary GPU, renderer or engine. Refuse unavailable combinations before any transfer or spend.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [32 · Machine contract](../../../plans/32-generation-placement-targets/plan.md) | 18 | After scope, go, D1/D2 and reconciliation of T8 and the Plan 132 baseline. F3 supplies the reviewed, landed SDK and host contract | astrid-agent `release/18/plan-32` |
| [12 · Second engine](../../../plans/12-multiple-inference-routes/plan.md) | 18 | E1 after F3 lands, the first GPU record is read and the earlier completion gate is met or explicitly varied. W4 hands off the native entry | astrid-agent `release/18/plan-12` |
| [133 · Modal](../../../plans/133-modal-execution/plan.md) | 18 | After go and its D1/D2. M1 and M2 are isolated. M3 needs landed F3. M5 proves H3 offline | astrid-agent `release/18/plan-133` |
| [17 · Author a tool](../../../plans/17-vibecomfy-extensibility/plan.md) | 18 | After W4 lands and the owner lifts the pause for these rows. PG17-4 freezes the example | astrid-agent `release/18/plan-17` |
| [47 · Installed packs](../../../plans/47-pack-stress-tests/plan.md) | 18 | After go and confirmed install route. IP2 waits for landed F3 and W4. IP4 also needs landed M5 and PG17-4 | astrid-agent `release/18/plan-47` |
| [25 · Local and cloud steps](../../../plans/25-cloud-assist-v1/plan.md) | 18 | Audit after go. C25-03 after F3. Render staging after the 128 check, host integration after E1 lands with W4. Managed selection after PG17-4. MIX proves both directions | astrid-agent `release/18/plan-25` |
| [34 · Evidence](../../../plans/34-real-gpu-proof/plan.md) | 18 | After go for offline Q1 and Q2. Q3 waits for separately authorized installed receipts after IP4 and MIX | astrid-dev `release/18/plan-34` |

No branches cut. Each base is that repository's future `release/18/main`. The Lead records its SHA at cut. Every plan needs its own recorded decisions, review allowance and R18-0 scope reconciliation before implementation. R18-0 for Plan 12 may inspect prerequisites early. A plan number here denotes only its listed slice.

**Critical path.** F3 → E1 through W4 → PG17-4 → the later of IP4 and MIX → candidate qualification → Q3. M5 also gates IP4. Start the offline matrix, provider transport and installer fixtures early. If an earlier gate remains, report the actual wait and preserve the original order.

## Queue

[32](../../../plans/32-generation-placement-targets/tasks.md) · [12](../../../plans/12-multiple-inference-routes/tasks.md) · [133](../../../plans/133-modal-execution/tasks.md) · [17](../../../plans/17-vibecomfy-extensibility/tasks.md) · [47](../../../plans/47-pack-stress-tests/tasks.md) · [25](../../../plans/25-cloud-assist-v1/tasks.md) · [34](../../../plans/34-real-gpu-proof/tasks.md)

## How it runs

**Option:** chatgpt proposed. One manager per active plan under the [run contract](../../../agent/shared/run-contract.md).

- **Start.** After go follow [start-session](../../../agent/shared/workstreams/start-session.md). Open the lane board first. Post STATUS with scope decisions, review limits, release heads, custody of host symbols and venue availability. Mark any missing dependency as waiting on the affected row.
- **Dispatch.** Follow [manager chats](../../../agent/roles/manager/chatgpt-chats.md). The first shared contract runs alone on its symbols through RS1. Permit independent fixtures, records and pack work immediately within available slots, up to two concurrent managers per machine and one writer per symbol. No arbitrary waves. Recheck every dependency and test selector before admission.
- **Proof.** Managers run focused CPU checks on merged trees with pinned checkouts in the Agent worker environment or Dev checkout. Zero required cases executed or skipped required cases fail. The orchestrator owns full plan proof. The Lead and Qualifier own installed and paid work. Use the [qualification bar](../qualification.md).
- **Reviews.** Proposed maximum one RS1 after the machine contract and one final R for each plan. Each manager uses [review](../../../agent/roles/manager/review.md). Reconcile past rounds before allocating any. The [planning critique](../evidence/portable-generation/sense-check.md) consumes none.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md). Report the next unblocked join, changed base, owner of a wait and evidence owed.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md). Managers merge tasks. The orchestrator accepts each finished plan and opens its PR for the Lead to merge. Land 32 first, then 12 and 133 in either order. Land 17 after 12, 47 after both 17 and 133, and 25 after 17 and the render handoff. Either 25 or 47 can land first. Recheck the other on the merged tree. Land 34 after the installed trials. Record each actual landing SHA. Forward-merge before touching a shared consumer and rerun affected proof, including both independent controls on the joined candidate.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Handoff and proof changes | Done or paused |
| Zoom-out | off | Reassess on a contract or scope change | — |

## Roles

- **Orchestrator:** signs `portable-generation-orchestrator`, owns dependency and integration checks. Escalate cross-lane conflicts to the Lead.
- **Manager or chat sessions:** unassigned. At start link each `board: lane portable-generation plan PP` here and record its actual manager. Keep changes and proof on that plan’s branch.
- **Reviewer:** one fresh independent session per authorized review.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run) chain.
- **Owner:** controls scope, exceptions, go, spend and publication.

## Standing rulings

- **Preparation only:** Populate and independently critique the Release 18 lane. No launch, waiver of an older hold or use of a paid account follows (owner request in Codex, 11 Dec 2026).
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

Held. Only the owner sends this after decisions and release opening.

```text
Follow the astrid-dev-orchestrator skill with releases/18/briefs/portable-generation.md on banodoco/astrid-dev main. Verify the recorded owner go and limits, sign portable-generation-orchestrator and use the start-session workstream. Stop if authority or the named Lead is missing.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board once opened.
