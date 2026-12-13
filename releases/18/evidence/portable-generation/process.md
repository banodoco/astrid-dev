# Planning trial · Release 18 portable generation

**Question.** Can an incoming orchestrator and dispatcher each tell whether to start, what to produce and which consumer will reject a bad handoff? Use the existing [lane rules](../../../../agent/roles/leader/lane-orchestrators.md) and [card check](../../../../agent/shared/workstreams/sense-check.md#card-check). This trial adds no authority, new queue, review round or mandatory tool.

## Grouping options

| Grouping and order | Run option | Cut line | Coordination | Owner attention |
| --- | --- | --- | --- | --- |
| One lane. Shared contract first, engines and providers in parallel, installed and hybrid journeys before qualification | Dispatcher with explicit worker bindings | Preserve controls, move unproven claims together | One owner for shared Agent symbols and one Dev evidence handoff, stagger with Host and Green | One lane conversation plus explicit approvals |
| Put installation with Green and cloud assistance with Host, retain contract, packs and evidence here | chatgpt, S here and existing lane routes elsewhere pending Lead assignment | Same controls, delay combined claims if either external lane slips | Two extra cross-lane handoffs for IP4 and the hybrid receipt, shared CI and identical candidate pins | Three lane conversations and more coordination for each pin change |

Recommend one lane because the same public selection, host publication and installed comparison need a common decision maker. A separate orchestrator for rendering becomes useful if the renderer acquires its own substantial delivery strategy and an independent acceptance bar. Revisit at the first demonstrated production gap. Keep independent performance measurement outside either grouping.

## Match the execution route to the work

The [Release 17 lanes](../../../17.md#lanes) pair orchestrators with deployers. For these bounded tasks the selected dispatcher can reserve work across every project. The orchestrator owns choices, dependencies and reviews. A per-project manager is a different route when a project needs sustained direction. Choose one execution owner for each queue, with a recorded handover before changing routes.

A [grouping guideline](../../../../agent/roles/leader/lane-orchestrators.md#grouping-and-route-criteria) discusses placing managers on a particular machine. It supplies no limit on the number of strategies, lanes or projects. An earlier two-manager scheduling simulation is withdrawn. Test the actual dispatcher, named worker routes, shared writers, CI and physical machines instead.

## What the walkthrough caught

| Counterexample | Expected action and evidence that clears the wait |
| --- | --- |
| Scope page says included but T8 never merged, or an earlier pause exists | Lead keeps the affected row held until the owner records the exact exception or the original dependency lands. Preserve history outside the active table. |
| A dispatcher sees a producer marked done but its commit is absent locally | Consumer verifies ancestry and artifact identity. Insert a forward-merge card and replay the proof. A board reply alone cannot clear this. |
| A green command silently deselects integration tests | Producer reports collected, run, skipped and failed IDs against the required cases. A missing case stays unproven. |
| Two independent cards pass by using different builds | Qualifier rejects the comparison against the Lead’s frozen manifest. Rerun dependent cases on one candidate. |
| A customer installation secretly uses a bundled resource | Return the failing example to the recipe or admission owner. Check an external origin with a same-named decoy. |
| Live attempts need the checker and the checker plan needs receipts | The Qualifier pins and replays Q2 fixtures before the freeze. Q3 reconciles observations afterward. No product dependency on a later evidence merge. |

## Independence check

A tool that always pairs ComfyUI with RunPod and Wan2GP with Modal could pass two isolated examples. The lane review exposed this after every constituent plan had its own review. For a promise of independent choices, write the smallest counterexample first. Hold the installed tool and common inputs fixed, vary one axis, then the other. Put the positive and refusal cases in the consumer’s proof and the missing-case check in the evidence validator. A single pairing can still be useful as an early smoke test.

## Dry run on the actual task tables

At the 11 December integration of Dev `67365c2d`, `python3 scripts/release_owed.py 18 --lane portable-generation` returned zero signals before the wording change. The tables said “landed” or put a dependency only in prose. The existing reader recognizes `[ ] waiting on … landing` in Progress. With that wording it surfaces ten rows, including the conditional CT-6 reconciliation. These are inspection prompts, not ten missing commits. Scope and budget holds still require checking inputs.

Use the existing phrasing while a landing is owed. Replace it with the actual SHA and the next remaining wait after verification. Recommend an Otto replay fixture covering “landed” and “landing” plus a hold unrelated to merges. The wording sensitivity is a process gap. No parser or queue was added here.

## Trial on the next handoff

The producer posts one line in the existing board record with landed SHA, digest, invocation, positive and refusal evidence and limits. The consumer records its plan head, replay outcome and acknowledgement there. A missing handoff stays visible with its responsible role, due time and clearing evidence. Review it at the next orchestrator check-in and escalate unresolved cross-lane ownership to the Lead. Record the dependency in the ordinary progress cell.

Before go, compare `python3 scripts/astrid_dev.py release status 18 --check` with the plan cards and simulate the waits above. A fresh snapshot proves record freshness only. At the first two landings sample time from producer acceptance to release landing to consumer replay, counts of missing pins, skipped proofs, reopened contracts and duplicate edits. Today these operational counts are unknown. Link examples to the Release 18 Otto adoption evidence if relevant. If the handoff line prevents a real mistake, propose that single example for the existing lane template and replay fixtures. If it duplicates the dispatch record, remove it. Avoid introducing a second tracking system.

## Rehearsal of the selected dispatcher route · 11 Dec 2026

At `c879c2f0` the planner read all 48 task rows with the repository’s Otto reader and modeled 22 additional events for landings, consumer confirmation, freeze and receipts. Cross-project edges were interpreted from the brief. The model assumes decisions and access are resolved unless deliberately held. It makes no prediction of wall time.

- Both control landing orders reach IP4. Withhold the Modal landing or the consumer’s replay and IP4 stays blocked. Independent rendering work can proceed.
- Hold F3 and M1, M2, IP1 and Q2 can still progress. Hold the authoring pause and the two underlying controls can land. Delay RT1 and the managed API work can still progress after its own prerequisites.
- Hold the live receipts and Q3 cannot close. The evidence checker can finish in advance.
- The existing admission function in `scripts/otto_dev.py` passed 54 synthetic combinations of free workers, writer limits, per-tick starts and account availability. With no room it admitted nothing. With room it admitted the waiting reply before new starts. These are fixture values only. The rehearsal brief had no assigned deployer or authorization.

At rehearsal time all seven dry runs refused activation. Each lacked decisions, an agreed review allowance and a running lane. Plan 17 was paused. The rehearsal checks scheduling logic only. Before dispatch complete the existing card checks, confirm the record-only preparation route, verify the actual worker environment and test the live admission report against the authorized boards.

## Branch and dispatch rehearsal

**Product base, 12 Dec 2026.** The owner opened offline development across the lane. The Agent release and six plan refs were created and fetched at `fc7f52217183ef595262af63df6bab43e8863234` from Release 17. Neither feature branch below was included. Recheck tips before admission. Records use Dev main. The old Dev `release/18/main` ref at `4b3e3841` points to November Release 14 work and was left untouched. The following disposable rehearsals test textual compatibility only.

| Trial against Agent `fc7f5221` | Observation | Consumer decision |
| --- | --- | --- |
| [132](https://github.com/banodoco/astrid-agent/compare/fc7f52217183ef595262af63df6bab43e8863234...f7b2a7df340bb84edeaa973c4fc0c027251d85c2) | 25 commits ahead and 70 behind. No common changed files. Clean trial merge. | Reconcile CT-6 before 32 uses it. Check settlement, cancelled or failed collection, reset and reuse on the actual joined revision. |
| [128](https://github.com/banodoco/astrid-agent/compare/fc7f52217183ef595262af63df6bab43e8863234...d7fce4e35ece5bbc618c51fbf279a8f984b1157a) | 28 ahead and 114 behind. 18 overlapping paths. Eight conflicts including both Runtime locks and generated clients, also with 132 merged first. | Wait for renderer authority and matched Runtime before 25's rented rendering. Review the shared host even if Git merges it. Keep independent work available. |

**Dispatch.** The [lane](../../briefs/portable-generation.md#roles) supersedes the earlier account simulation. One dispatcher covers all seven queues. Every normal task, including each R18-0, goes to Muse Ember. X and S go to Astra. Review requests use fresh independent Astra reviewers. The plan number is part of every holder because R18-0 repeats. Test routing using actual rows, independently of readiness. A route assignment alone clears no hold.

**Historical routing trial on 11 December.** All seven readiness dry runs refused activation with no edits or posts. In an isolated fixture, the actual release reader resolved all 40 non-review cards to a single declared repository each. Eight S review rows stayed outside worker admission. Each R18-0 showed a machine-readable hold. The in-memory dispatch rehearsal exercised all 26 N card specifications against the Ember runner, with a mock board, and verified the expected admissions for 13 X and one S build card. No worker ran. The previous custom admission adapter was retired on 12 December in favor of the [shared dispatcher](https://github.com/banodoco/astrid-dev/pull/4065). Those counts describe the plan tables. They do not prove the new worker path.

| Plan | Muse Ember N | Astra X | Astra S build | Independent Astra S reviews |
| --- | ---: | ---: | ---: | ---: |
| 32 | 2 | 4 | 1 | 2 |
| 12 | 4 | 2 | 0 | 1 |
| 133 | 4 | 2 | 0 | 1 |
| 17 | 4 | 1 | 0 | 1 |
| 47 | 4 | 1 | 0 | 1 |
| 25 | 4 | 3 | 0 | 1 |
| 34 | 4 | 0 | 0 | 1 |

**Preflight only.** The planning host listed `gpt-6.3-astra` for Codex workers and had the Muse CLI installed. The [Ember path](../../../../agent/shared/run-contract.md#muse-ember-route-for-n) uses `muse-ember-1.1`. Verify both on the actual dispatch host at activation. Availability and paid access have not been tested.

## Activation checklist

1. **Owner go on 12 December.** [Lane #4080](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805) and [dispatcher #4081](https://github.com/banodoco/astrid-dev/issues/4081) share one parent. The initial Plan 34 exception expanded to all seven offline engineering slices. Apply the review limits and exclusions in the [brief](../../briefs/portable-generation.md). Keep full qualification.
2. **Inspect first.** Require the [shared native dispatcher](https://github.com/banodoco/astrid-dev/pull/4065) and this lane record on main before live work. Use [the native workstream](https://github.com/banodoco/astrid-dev/blob/d2c372aa921f19d5f4414b33388ac9a72d3ff42b/agent/roles/deployer/native-astra.md). Reconcile permits, host, shared state, boards, holders, check-ins and provider terms. Keep one reservation per attempt. Verify the actual model and effort. No automatic fallback.
3. **Prove one task.** Record readiness and claim 34 through Otto. Permit only 34/R18-0 on Dev main. Inspect the base, permitted evidence path, expiry, unresolved claims and proof route. Preflight before one supervised Muse Ember Standard pass. Confirm the records PR, exact-head documentation proof, board, substantive evidence, acceptance and cleanup. Resolve any failure before enabling repeat dispatch.
4. **Scale on evidence.** Enable independent N passes after the canary. The active parent handles each native X High and S Extra High handoff and reserves fresh independent Extra High review capacity. Keep Q3 held for separately authorised real receipts. Preserve every other plan's scope, base, review and pause conditions. At each hour identify a bottleneck, the smallest safe change and the next check. Stop admissions on hold, expiry or closure.
