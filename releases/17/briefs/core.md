# Lane brief — core

> **Restart · 11 Dec 2026.** The [owner restart recorded by the Lead](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7633519878) applies to the new Codex team only. Retired sessions, stale wakes and old waiters remain stopped. Each deployer waits for ACTIVATE addressed to its new session. Existing holds, proof gates and owner decisions stand.

**Lane:** core
**Releases:** 17, continuing in 18
**State:** running
**Go:** Owner, 2 Dec 2026; setup changed 3 Dec, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): “a different orchestrator” in Codex that can create sessions; the Lead remains Lead. Start from current `release/16/main` and merge it forward.
**Orchestrator:** an owner-hosted Codex manager on GLM-5.4 (route X), signing `core-orchestrator`: the owner kept the sign-off and hosts it (owner, 15 Dec 2026; [Lead RULING](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721009971)). It takes over from the [HANDOVER](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7721034116) and dispatches this lane itself on its host. The previous Claude Code Cloud session `session_011EzfVzdcBVtPEWuWzJvjb8` is stopped (wake `trig_01XUKRdHV8vNgLBhrj4HQGr6` disabled 15 Dec 2026 02:22:39Z). The successor keeps the lane’s minute, subject to the [Release 17 exceptions](../../17.md#lane-slots). After authorized launch, address the first STATUS to `release-17-lead` on the lane board with the HANDOVER and saved schedule. Prove the actual wake separately.
**Reviewer:** independent reviewer at each declared review row, within its limit.
**Board:** [#2686, `board: lane core`](https://github.com/banodoco/astrid-dev/issues/2686), opened by the Lead and taken over by the orchestrator. [#2428](https://github.com/banodoco/astrid-dev/issues/2428) is superseded history.

The [run contract](../../../agent/shared/run-contract.md) governs safety, proof and permissions. This brief takes precedence over the orchestrator skill for lane decisions. Use the [pipeline](../../../agent/shared/pipeline.md) for branches and merges.

## Restart handoff

[Release handoff](../../17/handoff.md) · [Last lane report](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7621406316) · [Last deployer report](https://github.com/banodoco/astrid-dev/issues/3191#issuecomment-7621015348)

**Current coverage, 12 Dec 14:25 UTC.** [The orchestrator reminder is paused](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7653247949). The Lead covers ordinary status and decisions on #2696. This takes precedence over the normal schedule and earlier handoffs. Preserve both reservations. Keep 38-L9 and its experiments stopped. Do not retry or transfer the flagged work. The separate Plan 09 decision below governs 09-B3. Restoring the handoff requires clearance and a successful scheduled check.

**Orchestrator after reactivation.** [Runtime #159](https://github.com/banodoco/astrid-runtime/pull/159) and [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) landed. Core owns 38-L. Preserve the original run. Compare failures by ID and lint and type diagnostics by cause. Follow the [repair limits](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7643123004) and [protocol ruling](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7643690642). Record protected changes and obtain the independent check before the one corrected full run. Hand off only after the Lead verifies the integrated pair. Keep 94-P unclaimed for Release 18.

**Dispatcher after reactivation.** Refresh holders, pending deliveries, admissions and plan rulings at :00/:30. Keep 122, 38-L integration, hand checks and held work out of dispatch. The [verified Plan 38 hold](https://github.com/banodoco/astrid-dev/issues/3191#issuecomment-7653313663) supersedes previous replies. 38-12 needs 38-11, landed 38-02/03 and live admission. N covers only the unchanged base. Broker transition changes require S. Verify delivery before ACK. Refer multi-repository proofs and contradictions to the Lead while coverage is active.

## Outcome

Safe install, update, recovery and saving preserve lived-in state and refuse harm. Generation, preview, render/export, task restart and recovery work on advertised supported setups; eligible Undo/Redo responds correctly and quickly. Preserve existing media and concurrent-writer correctness.

## Plans and order

The start conditions below describe the next actions as of the pause. Confirm them against the [task records](#queue) and boards before use. Preserve existing review counts and candidates.

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Installation, update and rollback. Keep the 09-B3 first-file hold and 09-B4 parked. Earlier dependencies follow. Keep 09-B3 with its original holder on the [first-file hold](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7653678349). Log data counts toward file allocation. Lead owns the [design decision](../../../plans/09-install-and-update-confidence/evidence/2026-12-12-first-file.md). No further tests or implementation until an explicit decision on that stop and fresh admission. Keep 09-B4 behind demonstrated normal setup and enforcement per destination. Protect 38-L and P1-S functions. R1.2 still needs validated short-lived allocation coverage and loss detection, one eligible revision, five measured entries and fresh authorization before the next matrix. Keep R1.3 and R1.4 in order. | `banodoco/astrid-agent: release/18/plan-09` at `5e637a4790b3e90cac8d5337a2fd29471b1c03f2`; `banodoco/astrid-app: release/18/plan-09` at `bfa47a915a08f938d56ed1ea875e1f2559e5a5f8`; `banodoco/astrid-dev: release/18/plan-09` at `7a7c9298bfea08752a4e357d522969ca67c142ee`; `banodoco/astrid-runtime: release/18/plan-09` (not yet cut). [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/17/briefs/core.md). Plan 124 retains attended machine checks. Log data counts toward the first-file hold. |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) | 17 | [Dev #4042](https://github.com/banodoco/astrid-dev/pull/4042) merged records. [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) landed at `5dc3c137`. No new worker. | [Agent run](https://github.com/banodoco/astrid-agent/actions/runs/48779480319) vs [base](https://github.com/banodoco/astrid-agent/actions/runs/48770647972). [Lead verification](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7642703463). `banodoco/astrid-dev: release/17/plan-122`; `banodoco/astrid-agent: release/17/plan-122` |
| [121](../../../plans/121-timeline-commit-contract/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Wait for 38-R18. Keep the final review hold and Q5 comparator. Earlier dependencies follow. After 38-L, refresh the shared Runtime pin for R1.1 and resolve the review hold. R1.5 carried. | `banodoco/astrid-agent: release/18/plan-121` at `5c51d3a76f2e9d50494d00c9f7821acc394789e6`; `banodoco/astrid-runtime: release/18/plan-121` at `71385655b232fb21323b82060b234ce681028e8d`; `banodoco/astrid-dev: release/18/plan-121` (not yet cut). [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/17/briefs/core.md). |
| [63](../../../plans/63-dependable-saving/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Saving and recovery, including the Plan 04 verdict. Preserve both CC-13 results and the four blockers. Earlier dependencies follow. [Cold replay and warm copy costs measured](https://github.com/banodoco/astrid-dev/issues/2692#issuecomment-7646126648). US-PI-D and E closed evidence only. [Retire this reuse approach](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7649091998). Preserve [US-PH](https://github.com/banodoco/astrid-dev/issues/2692#issuecomment-7610780394). Hold product integration, instrumentation runs and acceptance reruns. US-P and final review wait. Preserve ordering and 100 ms p95. | `banodoco/astrid-agent: release/18/plan-63` at `9bfbce193389b8acf81aac885d8f76a2fb924894`; `banodoco/astrid-app: release/18/plan-63` at `8f5bd88506ec2b2a5bde78cfe501afe1874ed469`; `banodoco/astrid-dev: release/18/plan-63` at `7bdb802b737ea9f7a130f6a7e2a622872b408aff`; `banodoco/astrid-runtime: release/18/plan-63` at `def73d7c7042cda2d533c5a0756cdd20d897c5cc`. [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/17/briefs/core.md). Runtime CC-13 tests and fixtures only. No restart. |
| [94](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Keep paid routes disabled. 94-G waits on WS-16. Earlier dependencies follow. [Agent #751](https://github.com/banodoco/astrid-agent/pull/751) merged at `fc7f5221`. Dev records show the plan branch merged. Reconcile retained claims before close. [94-P moved to Release 18](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7642804562) on 12 December. [Reservation released](https://github.com/banodoco/astrid-dev/issues/2694#issuecomment-7642845271). Core retains the handoff under [D7](../../../plans/94-dependable-environment-setup-and-recovery/inputs.md#owner-decisions). | `banodoco/astrid-agent: release/18/plan-94` (not yet cut); `banodoco/astrid-dev: release/18/plan-94` (not yet cut). [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/17/briefs/core.md). CPU evidence only. Paid routes and grant-dependent apply remain disabled. |
| [38](../../../plans/38-one-process-identity/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Agent only. Runtime shipped in 17. Preserve the direct-launch hold, LR2 upgrade note, LR5 review limit and 38-11 at 3/4. Earlier dependencies follow. 38-L6 is closed. [Runtime #159](https://github.com/banodoco/astrid-runtime/pull/159) has the [repair](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7621881701). Keep #160/161 out. Follow the phase-one prerequisites below before 38-L integration on the 122 Agent base. Notify 121 and Dependable on matched landing. | `banodoco/astrid-agent: release/18/plan-38` at `1dd5466f44ef3415a62fbbe00742dedb9e7e8bfb`. [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/17/briefs/core.md). Runtime shipped. Keep phase two separate and RunPod SAFE withheld. |

**Joined at Release 16 handoff.** Plan 38 joined on 3 Dec 2026 and Plan 94 on 4 Dec 2026, when Release 16 published.


Record each product plan branch's base SHA on its board. Early branches started at `release/16/main` and merged its updates forward. Use current `release/17/main` as the integration base. Preserve history and verify the combined head.

## Queue

Execution units are in [09](../../../plans/09-install-and-update-confidence/tasks.md), [122](../../../plans/122-release-17-friction-sweep/tasks.md), [121](../../../plans/121-timeline-commit-contract/tasks.md), [63](../../../plans/63-dependable-saving/tasks.md), [38](../../../plans/38-one-process-identity/tasks.md) and [94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md). See [next work](#plans-and-order) and [review limits](#review-limits).

## Review limits

Review budgets, as recorded in each plan’s inputs:

| Plan | Review rows and limits |
| --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) | R ≤1 + 1 spare |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) | R ≤1 + 1 spare; no intermediate stop |
| [121](../../../plans/121-timeline-commit-contract/plan.md) | RS1 ≤1 after DS-4 and CC-4; R ≤1; + 1 spare total |
| [63](../../../plans/63-dependable-saving/plan.md) | R0 ≤1 + 1 spare; DS-R shares it; retain R0's broader scope unless owner cuts it |
| 38 | RS1 ≤2, R ≤3, R2 ≤2; + 1 spare total, including R2 |
| 94 | RS1 and R are one review, 94-K ≤1 + 1 spare |

## How it runs

**Option:** chatgpt. This legacy option identifies the deployer procedure. Keep its card gates. The [Release 17 worker routes](../../17.md#release-17-worker-routes) override older launch examples and browser delivery instructions for native work.

**Release 17 routing, 15 Dec.** Follow the [owner’s worker and helper routes](../../17.md#release-17-worker-routes). N uses Muse Ember. X uses GLM-5.4 via Modal and S uses Astra high, both with Muse Ember helpers. Preserve holders and review limits. No new spend or automatic fallback.

The deployer accepts only assigned proofs that pass `task accept` under [Roles](#roles). The orchestrator judges everything else: it merges and closes cards, starts reviews, accepts plans and opens plan PRs. The Lead merges into `release/17/main`.

When an author lacks a checkout, the orchestrator uses a free GitHub Actions run on the exact pushed SHA, checks the selectors and imported source, and relays the result. The author submits READY-PROOF after the exact run passes. [Lead proof-venue ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7428790698)

Plan 122’s sweep has ended. Route new Plan 124 findings through [triage](../../../agent/shared/workstreams/triage.md).

- **Start.** The deployer starts each READY card's chat within its limits; the orchestrator keeps every plan's queue full.
- **Dispatch.** Follow card gates and reservations.
- **Proof.** Follow the pipeline.
- **Reviews.** Use declared limits.
- **Merges.** Follow branch ownership.
- **Check-ins.** Follow the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator | every 30 min at :25 and :55 ([lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence); owner, 7 Dec 2026) | Hosted capacity and machine bookings | lane closes |
| Deployer | every 30 min at :00 and :30 ([lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence); owner, 7 Dec 2026) | STATUS on #3191 when something changed, at least hourly | lane closes |
| Zoom-out | off | none | — |

The deployer posts its STATUS on [#3191](https://github.com/banodoco/astrid-dev/issues/3191) and the orchestrator on #2686; escalations, not copies of STATUS, go to `release-17-lead` on #2696. The Lead checks at :37 and answers questions at :07. Proceed within lane authority. [Check-in procedure](../../../agent/shared/workstreams/check-in.md)

## Roles

Reviewers are independent. The [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) reports to the Lead and proves the integrated candidate.

- **Orchestrator:** `core-orchestrator` answers to the owner for this lane. It may cut and merge plan branches, merge tasks into their plan branch by [close a task](../../../agent/shared/workstreams/close-task.md) (`task close --as orchestrator`), start and host reviews, open plan PRs and post on boards. Since the switch to a deployer it also does the plan managers' judgement, as [orchestrate a deployer lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) says.
- **Deployer:** `core-orchestrator` (supervising its lane on the owner-hosted manager after verified activation, with the old Mac `core-deployer-manager` cancelled). Plans: 09, 121, 63, 38, 94, 122. It follows [deployer](../../../agent/roles/dispatcher.md) and the [Release 17 worker routes](../../17.md#release-17-worker-routes), and uses the [chat start message](#start-messages). It deploys every open Release 17 card on these plans. It excludes cards marked check by hand; those go to `core-orchestrator`. It starts every two-repository card as one assignment whose start message names both repositories and plan branches; its READY-PROOFs always go to the orchestrator (Lead, 8 Dec 2026). At most 4 open writers and 4 new starts per tick. It accepts each READY-PROOF that passes `task accept`; the rest go to `core-orchestrator`. Worker chats post on their plan board to `core-orchestrator`. Deployer board: [`board: lane core deployer` (#3191)](https://github.com/banodoco/astrid-dev/issues/3191), for the deployer's STATUS and its own problems, to `core-orchestrator`; the Lead reads it at each check-in.
- **Ember:** on (owner, 8 Dec 2026). N cards run as Muse Ember workers by [Deploy Muse Ember workers](../../../agent/roles/dispatcher/ember.md), with no Ember cap. Until `task ready --free` prints `ADMIT EMBER` lines, start each N card it admits with `ADMIT START` in Ember instead of ChatGPT.
- **Programmatic dispatch:** on
- **Release 17 programmatic dispatch.** The orchestrator supervises the existing [dispatcher](../../../docs/task-dispatch.md). Check the serving state, last pass, holders, spent deliveries and current brief hash before a supervised preflight. A replacement needs its own Lead ACTIVATE and an unexpired card permit. Old permits expire 15 Dec 06:00 UTC. Keep landing cards, comparisons, reviews and T cards with the orchestrator. Send `waiting_native` to the Lead for the verified Astra high handoff. No duplicate take. Escalate a stalled handoff at 15 minutes. Follow the [Release 17 cadence and holds](../../17.md#rulings), with one supervised first pass and `--limit 1` per authorized pass. Keep the approved plan and card exclusions. Give release landings priority. Never start the first pass during a landing comparison.
- **Stopped plan managers:** r17-p09-manager, r17-p122-manager, r17-p121-manager, r17-p63-manager, r17-p38-manager and r17-p94-manager hand over by [switch a lane to a deployer](../../../agent/shared/workstreams/switch-to-dispatcher.md), switch off their own check-ins and stop on the switch day; their threads are kept, paused.

- **Plan board, Plan 09:** https://github.com/banodoco/astrid-dev/issues/2687
- **Plan board, Plan 122:** https://github.com/banodoco/astrid-dev/issues/2690
- **Plan board, Plan 121:** https://github.com/banodoco/astrid-dev/issues/2691
- **Plan board, Plan 63:** https://github.com/banodoco/astrid-dev/issues/2692
- **Plan board, Plan 38:** https://github.com/banodoco/astrid-dev/issues/2693
- **Plan board, Plan 94:** https://github.com/banodoco/astrid-dev/issues/2694

Pass `core-deployer-manager` or `core-orchestrator` as `--session` for workflow CLI commands.

For a task reservation, put the exact `--holder` value in the worker's `from_session` field, including in its `READY-PROOF` envelope. Record the actual native agent ID separately from the holder.

For an astrid-dev task, use the plan's named `release/17/plan-<PP>` branch in astrid-dev to preserve the worker head and exact merge proof for task close. Create it from astrid-dev `main` when needed. Astrid-dev PRs target `main`.

## Standing rulings

- **Plan 38, 12 Dec.** [38-L7 and RS1a closed](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7649411523). Keep the [L9 holder stopped](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7653039496). Preserve the shared Agent generation slot, both locks, 17 mappings, native proof and the last 38-11 review round.
- **Darwin, 12 Dec.** Map each of the [seven regressions](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7646140639) to the authentic supervised or direct launch. Independently review fixture setup before edits. Keep original assertions, refusal on lost ownership, the separate copied-root case and the final comparison by ID. A launch record alone cannot prove group absence. Keep the [original parent’s wait evidence](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7647959332) distinct from caller verification. The [Node parent](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7648164793) is under read-only review.
- **Evidence recovery.** [Retain a second verified copy](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7647406272) of each active candidate bundle, base, patch and proof outside the session directory. Reconcile holder and board records before resuming.

- **Completed plans (Lead, 11 Dec 2026):** Plan 122 is done and has no deployer work, so it is removed only from the Deployer line's active Plans list. It remains in this brief's plan table, review history and six-project cut; the orchestrator retains its open integration branches and landing ownership. Do not run `plan claim 122` or reactivate it. Completion does not assert integration or qualification.
- **Plan 122 reopened for E14-1 and E14-2 only (Lead, 13 Dec 2026; [#2696 7664687069](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7664687069)):** the two test-only Agent rows that fix the E14 acceptance file on `release/17/main` are dispatched on the Deployer line. No other Plan 122 row is reopened. When both close, Plan 122 returns to done and leaves the Deployer line.
- **Records and branches (Lead, 7 Dec 2026, [deep audit](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7480732193)):** each plan's manager opens its own plan's `tasks.md` progress PRs, one per closed or claimed card, before its next dispatch; once a deployer runs the lane, the deployer does. No session deletes branches: close with `--branch-retained`. A row whose Focused proof is hosted needs no machine booking and is dispatched as READY.
- **Keep going:** The orchestrator decides and proceeds within their plan outcome and the run contract. Escalate high-stakes calls: scope or completion changes beyond a bounded fix, a seventh project, dropping or weakening a supported route or check, credentials, or publication. The orchestrator makes every decision it can (owner: it “should be equipped to make as many decisions as possible”), including approving bounded fixes within one of the six plans that add no capability, weaken no check and take about a day or less, extra review rounds within the pre-approved spare, splitting, restarting or re-routing tasks, and sequencing. Only the high-stakes calls above go to the Lead. The orchestrator unblocks managers; the Lead unblocks the orchestrator. Answer on the manager board by its next check-in. If stuck or repeating a failure for two check-ins, split the task, restart in a fresh thread, or decide; tell the owner afterwards. Owner: “figure out how to get it unblocked.”
- **No live GPU, no spend:** Budget $0; no live GPU tasks, real-GPU runs or paid venues in Release 17. Prove GPU and paid dependencies with no-spend negatives, CPU, fixtures, recorded evidence and code paths. Mark live-only proof not live-tested (unqualified-live); it does not block completion. Run every plan to completion on this basis. Owner: “we shouldn't spend anything”.
- **Unavailable worker.** Preserve the holder and exact base. Report the missing capability to the Lead before any reassignment.
- **Reviews:** Owner confirmed each declared limit and pre-approved one extra round per plan, including 94-K and 38 R2; the Lead may approve further rounds if needed. Owner: “I'm happy to add another review”. [Source for these rulings](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9), 3 Dec 2026.

- **Six-project cut:** Only 38, 09, 94, 122, 121 and 63 are core implementation plans. No 10/30/29/31/90, 04, 80, 18 or OpenShell manager in 17. Preserve safe existing update/rollback/Pinokio and paid paths, two-writer verdict and media correctness; qualify direct routes and seek owner disposition of unqualified legacy/Pinokio breadth before advertised support changes. 09 uses the R16 publisher and downgrade witness; Lead/Qualifier owns publication proof. Verify #621/#825 and historical reports in 09/38/122, credit fixes, no broad 10/30. 94 uses landed 90 core; missing producer is a Lead/owner decision. Route reproduced #1412 to 63/122, without launching 80. Prior deferred scope descriptions are historical.
- **Shipping cut:** Retest the [audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, reuse landed fixes and resolve supported-path blockers. 09 owns #2647/#2582 manifest compatibility (coordinate 93 delivery and 31 guards); 38 reviews #1514/#2324 custody/restart overlap, bounding any larger cause before implementation. 94 proves recovery and hardware code paths with 90's exact setup interface under the no-live-GPU ruling. No relaxed checks or false ready state.
- **Recovery:** Audit #1246/#1402 SDK writes, #732/#1347 rejection and ACK-reload, #2284 track persistence and #1793/#1521 large signed-realm reopen go to 63/121, with 38 for startup/custody. Reproduce on exact installed candidate, credit landed work, retain assertions and integrity checks; never clear unknown custody or widen timeouts as a correctness substitute. Larger causes need bounded scope review.
- **Capacity and handoff:** Release 17 has shared capacity after Release 16 Final and the 38/94 handoffs. 09 native proof follows 38-02/03. 94 needs the actual 90/93 producer. Preserve custody reservations, one writer per function, and the deferrals. Plan 30's extra old-systemd qualification is deferred. Existing supported updates stay safe or have owner-approved limits. [Lead capacity ruling](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7437765034)
- **Pushes and hosted CI:** Managers may push task and plan branches and run free hosted CI in public repositories. Record reservations and exact candidate receipts. Use normal review and close. Merge to main through a PR whose checks pass. Budget stays $0 and live GPU is excluded. [Lead ruling with owner go](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409002271)
- **Saving:** Prioritize shared outcome contract and save recovery. Plan 63 owns Plan 04's independent verdict; credit later closure, do not rerun without cause. Preserve 18/80 evidence and dependencies, no new writers for them. Retain existing import, commit, undo and save correctness, without new command surface.

- **Plan 38 experiments, 12 Dec.** [Owner-approved design and isolated tests](../../../plans/38-one-process-identity/evidence/2026-12-12-crash-scope.md) cover the private Runtime pause and separate crash proof. [Experiments stopped](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7653164470). No restart, substitute, production dispatch, pin or rollout.

## Cut line and coordination

Never slip: no harm on supported install, update or save journeys. Coordinate 09-B installer functions `core.py`/`outcome.py` with Agent #697 (38-08U), one writer per function; credit 29 A to `core.py:update_required`; reuse existing update/rollback journey, not deferred 31 automation. Coordinate 94 transfer/approval seam with actual 90 producer. Do not launch 10 or change the Pinokio launcher pin; prove existing behavior or explicitly limit advertised routes with owner.

121 owns `sync.py` failure handling and `_commit_patch.py` inverse images. Obtain 91 AG-A8, AG-B7 and AG-B10 failing selectors and prove the joined result with test owners; AG-B9 checks 11's rendering manifest and H3 imports before editing. Coordinate 79 LM-R with 63 DS-1/DS-5; reserve only overlapping functions. Assign one writer per overlapping App function between US-1/US-2 and DS-1/DS-5. Extend App `localSaveSession.test.ts` lost-ack/restart test for named-command identity. Run existing green RN-4/5 refusal selectors on joined Runtime after 121 US-3; full green programme is not a prerequisite.

## Machine booking

Coordinate bookings with Plan 124, reuse Release 16 receipts where inputs are unchanged, then qualify the frozen candidate. Owner authorizes applicable non-GPU machines separately; GPU and paid venues are not used in Release 17. Book only rows whose proof names a real machine; a row proved on hosted runners (for example 38-10, "Hosted, each OS") needs no booking.

| Machine | Work to batch | Booking |
| --- | --- | --- |
| Windows | 38/09 native installed lifecycle, 94 Windows Portable and compute | Not booked |
| Mac (Apple Silicon) | 38/09 lifecycle, 63/121 installed save/reopen where supported | Not booked |
| Linux | 38/09 lifecycle, 94 managed setup and recovery, 122 reproduction | Not booked |
| GPU / paid venues | Not used in Release 17 | Not used |

## Owner only

High-stakes scope or completion changes, access, applicable real machines, credentials and publication; release-level landing order and pins go to the Lead. Spending is none and live GPU is out. Plan 38 D1 is yes as recorded in [Owner decisions](../../../plans/38-one-process-identity/inputs.md#owner-decisions); bring a substantially larger redesign to the Lead before implementing.

## Context

[Release 17](../../17.md), each plan's inputs and scope review record decisions; use the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [hand-over](../../../agent/shared/workstreams/hand-over.md) and plan guides.

## Start messages

Use the [Release 17 worker routes](../../17.md#release-17-worker-routes) for every new launch. Keep the task content below and replace the old mode and delivery instructions for native work.

**Chat start message,** sent by the deployer as the first message of each fresh chat, in the unit's mode:

```text
You are <chat name>, the assigned author of ONE unit of the core lane. Follow agent/roles/worker/chatgpt-task.md in banodoco/astrid-dev; the lane brief releases/17/briefs/core.md on main is your authority and wins where they differ.
Unit: <unit> in plans/<PP>-<slug>/tasks.md on main. Outcome: <one line>. May touch: <the card's Scope>, and the fixtures its tests pin to. Must not touch: anything else.
Repository: banodoco/<repo>. Base: <the plan branch on the Base line of the plan's tasks.md> at <sha>. Commit on task/<PP>/<unit>, cut from that SHA, and push it. Open no pull request.
Verify the assigned checkout, exact base and repository access. If blocked, report the missing prerequisite. As Astra, use gpt-6-luna subagents for bounded checks and verify their results. Keep the sole holder and publishing authority.
Focused tests: <the card's proof command>. Clone, build and run them here first. If this chat has no network for git, don't post BLOCKED for it: edit through your GitHub connector, push, and let the hosted run on your exact tip be the proof. Leave out any merge, generate or vendor step you can't run, name it in claims left, and the orchestrator runs it (Lead, 8 Dec 2026). Then put them on your last commit as a trailer line, `Proof: <selectors>` (space-separated pytest node ids or Vitest files), so hosted CI records them on your push, and cite that run id. The orchestrator runs them on the merged tree.
Board: <board URL>. Post STATUS once your branch is pushed; end by posting READY-PROOF <repo> task/<PP>/<unit> <sha> <tests run with the CI run id, or "not run" and why> claims left: <none, or what these tests cannot show>, or BLOCKED <the decision needed, your recommendation, and what you carry on with meanwhile>. Decide yourself anything inside May touch that keeps every existing assertion, and list it in READY-PROOF. Keep each post short: what changed, the SHA, the tests. Then stop. Do not merge, tick tasks.md or start another unit.
```

## Launch

> **Historical launch text.** Do not send it during the pause. Confirm the host, session, board and current [lane slots](../../17.md#lane-slots) with the Lead before reuse.

The plan managers have stopped (see Roles). The deployer starts every chat; the orchestrator writes no manager launch messages.

Standard three-part orchestrator launch line:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/core.md on banodoco/astrid-dev main; you are core-orchestrator, a Claude Code cloud session. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead. First adopt the lane from the Codex orchestrator's handover on #2686 (agent/shared/workstreams/hand-over.md), set your check-ins as scheduled tasks, then post one STATUS with your session ID.
```

## Deployer launch

> **Historical launch text.** Do not send it during the pause. Confirm the host, session, board and current [lane slots](../../17.md#lane-slots) with the Lead before reuse.

The owner pastes this into a new Codex-app thread that can use the browser, before the switch; it waits on standby until the Lead's ACTIVATE on #3191.

```text
You are core-deployer-manager, the deployer of the Release 17 core lane, starting on standby. Pull banodoco/astrid-dev main and install the skills into ~/.agents/skills. Save your board identity once: python3 scripts/boards.py whoami --as core-deployer-manager --set name=core-deployer-manager session=core-deployer-manager run=release-17-core-deployer board=3191. Set one scheduled check-in in this thread every 30 minutes at your lane slot, :00 and :30, and nothing more often (Codex app: an automation with rrule FREQ=HOURLY;BYMINUTE=0,30;BYSECOND=0; Antigravity: a scheduled task with cron `0,30 * * * *`). Use releases/17.md worker routes. N uses Muse Ember Standard. X uses GLM-5.4 via Modal and S uses Astra high, both with Muse Ember helpers. Run the scripts with `.venv/bin/python` where `python3` cannot import otto. Then post one first STATUS on your deployer board #3191 with python3 scripts/boards.py post --as core-deployer-manager, to release-17-lead. It names the automation, remaining shared writer capacity, and "standby". STANDBY: at each heartbeat, pull main and read #3191. Until it has an ACTIVATE RULING from release-17-lead, do nothing else and post nothing. ON ACTIVATE: change the automation to every 30 minutes (rrule FREQ=HOURLY;BYMINUTE=0,30;BYSECOND=0), the lane cadence in agent/shared/workstreams/check-in.md. Your role is agent/roles/dispatcher.md and your tick is agent/roles/dispatcher/chatgpt.md. Your brief is releases/17/briefs/core.md (Roles: your Deployer line, the plan boards, core-orchestrator). First adopt every open chat on the plan boards: the managers' HANDOVER posts, plus any held card or start record with no handover (switch-to-deployer, adopt step); start nothing on a card that already has a chat. Then tick. Post tick STATUS and your own problems (TOOL-FAULT, BLOCKED) on #3191 to core-orchestrator; card posts go on the plan boards. You judge nothing: anything needing a decision goes to core-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and the lane board; do not keep a second copy here.
