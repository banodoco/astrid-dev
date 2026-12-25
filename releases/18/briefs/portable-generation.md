# Lane brief — Portable generation

**Lane:** portable-generation
**Releases:** 18, continuing in 19
**State:** running — [scoped RESUME](../../18.md#rulings). Active supervision and single-controller setup. Initial offline scope below.
**Go:** [Owner direction, 12 Dec 2026](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805) covered offline engineering, starting with 34/R18-0 after [dispatcher approval](https://github.com/banodoco/astrid-dev/pull/4065). That first pass is complete. [Owner launch and lane go](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7724674864), 15 Dec 2026, “you should be launching dispatcher, making sure that it’s moving” under the [scoped decision](#recovery). No GPU, live upload, deployment or publication outside separate explicit authority; paid DeepSeek Flash and GLM use is approved for all lanes ([releases/18.md](../../18.md#rulings), "Paid use approved for all lanes").
**Orchestrator:** EC2 host `i-0eb425a4bb5107795`, signing `portable-generation-orchestrator` (supervising from this host since 20 Dec 2026; retired former GPT-6.1 [Terra on Codex Cloud](codex://threads/6b20cc3c-cf68-83eb-9443-ed7b057c5063) thread `6b20cc3c-cf68-83eb-9443-ed7b057c5063`, assigned 15 Dec 2026). The owner confirmed the previous supervisor fell off. The new appointment supersedes its supervisory authority. [Handover and limits](../evidence/portable-custody.md). The new holder supervises the single replacement dispatcher. Preserve the old controller and ledger without reactivation. Review, recovery and rollback duties stay with their existing owners under Roles.
**Reviewer:** fresh independent native Astra Extra High session per [review](../../../agent/roles/manager/review.md). Astra checked planning separately.
**Board:** [#4080, `board: lane portable-generation`](https://github.com/banodoco/astrid-dev/issues/4080) · [deployer #4081](https://github.com/banodoco/astrid-dev/issues/4081)

## Lane North Star

- **North star:** One short video per request, with its implementation, engine, destination and cost boundary settled before any spend — a verified clip in the project or a useful refusal.
- **Proof it moved:** One joined demonstration: Modal runs established ComfyUI work and native Wan2GP runs on established machines, combining through the same job; a managed endpoint receives only its declared inputs, and unavailable combinations are refused before any transfer or spend.
- **Not this lane:** A pairing patch that passes while the video merely looks right, and any path that spends before the combination is confirmed or refused.

## Outcome

A creator previews one short video, sees the selected implementation, engine, destination and cost boundary, then gets one verified clip in the project or a useful refusal. A pack author adds the tool through public declarations. Demonstrate Modal running established ComfyUI work and native Wan2GP running on established machines. Combine those unchanged contributions through the same job. A pairing patch fails the demonstration even if the video looks right.

A creator can also keep an edit local, generate locally and rent a machine to render, or do the reverse. Per step, show supported local, rented, serverless worker and hosted model choices. A managed endpoint receives only its declared inputs. It cannot be selected as an arbitrary GPU, renderer or engine. Refuse unavailable combinations before any transfer or spend.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [32 · Machine contract](../../../plans/32-generation-placement-targets/plan.md) | 18 | Reconcile T8 and 132 at R18-0. Check CT-6 before changing the host. F3 supplies the reviewed, landed SDK and host contract | astrid-agent: `release/18/plan-32`; astrid-dev: `release/18/plan-32` |
| [133 · Modal](../../../plans/133-modal-execution/plan.md) | 18 | Use a pinned operator deployment and one job at a time in offline tests. M1 and M2 are isolated. M3 needs landed F3. M5 proves H3 offline | astrid-agent: `release/18/plan-133`; astrid-dev: `release/18/plan-133` |
| [47 · Installed packs](../../../plans/47-pack-stress-tests/plan.md) | 19 | Carried to Release 19 (`R313.2` / Option A + B2, owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-47` at `7fc50b7e78`); no Stage-2 PR against `release/18/main`. | astrid-agent: `release/19/plan-47` |
| [25 · Local and cloud steps](../../../plans/25-cloud-assist-v1/plan.md) | 19 | Carried to Release 19 (`R313.2` / Option A + B2, owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-25` at `b4bffd25b6`); no Stage-2 PR against `release/18/main`. | astrid-agent: `release/19/plan-25` |
| [34 · Evidence](../../../plans/34-real-gpu-proof/plan.md) | 18 | First supervised R18-0, then offline Q1 and Q2. Q3 waits for separately authorized installed receipts after IP4 and MIX | astrid-dev: `release/18/plan-34` |
| [145 · Three.js Worlds as a removable pack](../../../plans/145-threejs-worlds-pack/plan.md) | 19 | Carried to Release 19 (`R313.2` / Option A + B2, owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-145` at astrid-agent `8f52097c07`, astrid-app `857acedc05`); no Stage-2 PR against `release/18/main`. | astrid-agent: `release/19/plan-145`; astrid-app: `release/19/plan-145` |
| [124 Release 17 qualification](../../../plans/124-release-17-qualification/plan.md) | 18 | Carried from Release 17 (Lead, 15 Dec 2026). Only QG-8 moves; local evidence needs hosted proof and review and qualification stays in Release 17. | astrid-dev: `release/18/plan-124` (not yet cut) |

Use astrid-dev main for records through PRs. Do not base a worker on the old Dev release ref. Agent `release/18/main` and all six Agent plan branches were cut from `release/17/main` at [fc7f5221](https://github.com/banodoco/astrid-agent/commit/fc7f52217183ef595262af63df6bab43e8863234) on 12 December. Verify actual tips and replay prerequisites before product work. Do not advance Runtime or change the shared release pins from this lane.

**Strategy.** Prove generation, the public author journey and local return on one installed candidate. The [13 December lane move](../../18.md#rulings) transferred Plans 12 and 17 to [timeline-format](timeline-format.md#roles). Consume their evidence across lanes. The dependency chain runs from F3 through W4 and PG17-4 to both IP4 and MIX, then qualification and Q3. M5 also gates IP4. Every project can have work in flight as soon as its own prerequisites allow. Apply the combined limits in Roles.

**Parallel work.** After reviewed F3 lands, check M3 and C25-03 independently and hand F3 to timeline-format for E1. After W4 lands, IP2 needs both public references. Timeline-format can start 17 independently of the rest of 133. Join IP3, PG17-4 and M5 at IP4. RT1 waits on 128 RS1.3a and CR-9, and RT2 needs RT1 and the reconciled host. After PG17-4, API1 can proceed even if render staging waits on 128. Keep Q3 held for the separately authorized installed trials.

**Landing rule.** A producer’s final task can finish before its plan lands. The orchestrator keeps the affected consumer waiting until the Lead merges the producer, the consumer branch includes that revision and its focused replay passes. Recheck changed pins. If Modal lands first, IP4 still verifies both Modal and Wan on the joined revision. A change to a shared function has one writer at a time. Disjoint edits can progress concurrently with a recorded merge order.

## Queue

[32](../../../plans/32-generation-placement-targets/tasks.md) · [133](../../../plans/133-modal-execution/tasks.md) · [47](../../../plans/47-pack-stress-tests/tasks.md) · [25](../../../plans/25-cloud-assist-v1/tasks.md) · [34](../../../plans/34-real-gpu-proof/tasks.md) · [145](../../../plans/145-threejs-worlds-pack/tasks.md) · [124](../../../plans/124-release-17-qualification/tasks.md)

## Recovery

**Owner launch, 15 Dec.** This lane owns progress every hour. Check actual admissions, claims, proof and acceptance. Trace the first stall, repair it and verify the effect. Escalate shared or authority gaps immediately to the Lead on #4341 with evidence and the next check. Keep other work moving.

**First admission.** Verify the scoped notices, one hourly operational check-in and immediate STATUS. Use the [new dedicated checkout](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7724766694) and one shared state path for this replacement. Before any claim, verify no competing writer, holder, earlier attempt or pending effect for unstarted 133/M5 on #4089, the destination and both controller records. The [old grants](https://github.com/banodoco/astrid-dev/issues/4081#issuecomment-7724755576) cannot authorize this brief. Preserve the old ledger and all unresolved work in place. If exclusion cannot be established, hold admission and escalate to the Lead. No duplicate controller. Confirm the approved tiny fixture and digest, route N Ember Standard with Contributor off and verified free capacity. Require a fresh permit for **133/M5 only**, with no retry, proof integration or other grant. Match the brief hash, activation, authorized files and current destination. Run real preflight and confirm the intended candidate, then one supervised pass with limit one. Reconcile the receipt, claim, exact holder and progress branch before enabling any repeats. Verify the first automatic receipt separately. No other admission without a further Lead ruling.

**Supervision.** The [appointed orchestrator](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7724374695) owns recovery, planning and escalation for 25, 32, 34, 47, 133, 145 and 124. Plans 25, 32, 34, 47 and 133 already name this role. [Handover](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7723631638) · [custody checks](../evidence/portable-custody.md). Preserve all holders and the existing ledger. Keep conflicting actions held until prior jobs and writers are verifiably stopped or excluded. The transfer reminder grants no operational authority.

The [release ruling](../../18.md#rulings) controls [resume](../../../agent/shared/workstreams/resume-a-release.md). The owner has personally launched this scope. Verify Lead RESUME on #4341 and #4080 before activation. Preserve the following conditions for wider recovery. Preserve Release 17 priority, freezes and carve-outs.

1. Reconcile the [pause inventory](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7678130826), #4081 and plan boards with [dispatcher state](../../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts), schedules, branches, proofs and spend. With the Lead and timeline-format check both hosts, permits and holders for 12 and 17. Hold both until any old writer has stopped, outstanding receipts agree and only timeline-format covers them. Refresh the scoped permit against the current brief.
2. Recover M8 at `task/133/M8` (`3b1d5c328`) and `claude/32-landing-fix` (`af7978465`). Check the C25-03 holder on #4092 before any retry. Merge current bases into parked branches, never rebase. Re-prove and reconcile cancelled checks. Do not repeat 34/R18-0.
3. First corrective work is the [M7a](../../../plans/133-modal-execution/tasks.md). Include the missing project metadata and pack resources, a bounded `check_job` and a CPU-only check. Hold MS3 and final acceptance for that proof. M8 also gates MS2 and 133 review. Preserve the parked MS3 evidence on `modal-smoke/r18` at `537e2bf1`.
4. Before landing, the Lead must reconcile [the original CI base](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7672548377) with [the F3.1 dependency](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7672854570). Prefer [#792](https://github.com/banodoco/astrid-agent/pull/792) on plan-32 if still necessary and independently reviewed by Agent Green, then refresh [#801](https://github.com/banodoco/astrid-agent/pull/801). Check the [Windows run](https://github.com/banodoco/astrid-agent/actions/runs/49141735667) before attributing failures to [55 LS-17](../../../plans/55-local-speed/tasks.md). Keep that intermittent case with its existing plan.
5. Verify one controller, restore authorized check-ins and post STATUS before preflight. Reconcile parked work before ready cards. Paid or live work requires confirmed authority and limits in the Lead's RESUME and a resumed lane STATUS.

## How it runs

**Option:** hosted with one [programmatic dispatcher](../../../docs/task-dispatch.md) for all five queues. No managers or chat fallback.

- **Start.** Check main, scheduler, provider terms, shared state and holders before admission. Confirm an active plan and current permit. Verify one supervised reservation, isolated checkout, exact pushed head, hosted proof, outstanding claims, acceptance and cleanup before expanding. Check [repository capacity](../../../agent/roles/orchestrator/lane-orchestrator.md#rules) across routes.
- **Board posting (R207).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any Otto board command. One shared store; never reset or replace a live one. Verified on this controller host: `otto.effects._board_binding()` returns that path and poster.
- **Dispatch.** Use Otto eligibility and [explicit route bindings](../../../docs/task-dispatch.md#bind-x-and-s-per-route) under the 13 December transfer. Verify free Muse Ember Standard with Contributor off for N until the free window no longer fits a new start, then DeepSeek V4.1 Flash via Modal (`scripts/glm_runner.py --route deepseek-flash`, owner, 16 Dec 2026; [release ruling](../../18.md#rulings)) for new N starts, GLM-5.4 via Modal for X and a fresh supervised Claude Opus subagent for S. Verify the actual model, base and returned worker ID. Relay the native worker’s final message verbatim after it stops. Preserve uncertain work and hold unsupported routes. No other automatic substitution; the DeepSeek switch above is the only authorised one.
- **Proof.** Workers run focused CPU checks on pinned checkouts in the Agent worker environment or Dev checkout. The orchestrator verifies the merged result and owns full plan proof. A skipped or unexecuted required case blocks its claim. The Lead and Qualifier own installed and paid work under the [qualification bar](../qualification.md).
- **Reviews.** One final R per plan, after Q3 for 34. Plan 32 also has one RS1 before the contract fan-out. Count prior consumption and stop at each allowed maximum. Reserve capacity for due independent reviews before author starts. Use [review](../../../agent/roles/manager/review.md) on exact ranges. No author permit for reviewers.
- **Check-ins.** Follow [lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence). Report changed bases, overdue decisions, proofs awaiting acceptance and ready work left undispatched with its reason.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md). The deployer uses mechanical task acceptance only. The orchestrator handles exceptions and opens plan PRs. The Lead lands 32, then 12 and 133 in either order. Land 17 after 12, 47 after 17 and 133, and 25 after 17 and the render handoff. Either 25 or 47 can land first. Recheck the other on the merged tree. Land 34 after the installed trials. Record each landing and replay the affected proofs on the joined candidate.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator | 60 min | Reconcile holders, proof, blockers and permits. Check throughput, delays and the next action. Handle urgent and native handoffs immediately. | Lane paused or done |
| Dispatcher | 15 min | Independent Ember passes only after supervised proof. Share state and locks. | Hold, expired permit or done |

## Roles

- **Orchestrator:** follows [Orchestrate a dispatcher lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue) and the [hourly reporting rules](../evidence/role-handoffs.md#dispatch-and-reporting). Resolve blocks, protect the contract, split oversized cards, merge tasks into their plan branch within delegated authority and escalate release-level decisions to the Lead.
- **Dispatcher:** `portable-generation-deployer-manager`. Plans: 32, 133, 47, 25, 34, 145 and 124. No cap on open writers and no cap on new starts per tick across all routes (owner, 16 Dec 2026). First pass limit one. Route exceptions and multi-repository proofs to the orchestrator. Use [#4081](https://github.com/banodoco/astrid-dev/issues/4081). Host: Terra cloud thread `6b20cc3c-cf68-83eb-9443-ed7b057c5063` under the same dispatcher role. The previous Claude host `session_011EzfW4AUtrdqbP2TP5WuCn` retains historical state only, from the [source dispatcher stop](https://github.com/banodoco/astrid-dev/issues/4081#issuecomment-7663297908) at 01:02:53 UTC on 13 Dec 2026. Its ledger holds the two holders imported from the [dispatcher HANDOVER](https://github.com/banodoco/astrid-dev/issues/4081#issuecomment-7662900818) by hash, and GLM attempts post a ledger line on #4081 (no lane ceiling: the owner set an unlimited GLM budget for this lane in the orchestrator's session on 13 Dec 2026, and approved the smoke, which passed at USD 0.026; USD 10 is still reserved per attempt and every attempt is reconciled on #4081). Independent Astra reviews and the F3.1-e1 recovery stay with Codex `01a266c5-867b-7000-b3de-8089d51846ab`, which is rollback owner on the Lead's or owner's word.
- **Ember:** on
- **Programmatic dispatch:** on
- **Native workers:** Supervised S handoffs only under the transferred author bindings. Never use an unattended native timer.
- **Reviewer:** fresh independent read-only `gpt-6.3-astra` Extra High for each authorised review.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run) chain.
- **Owner:** controls scope, exceptions, go, spend and publication.

- **Plan board, Plan 34:** https://github.com/banodoco/astrid-dev/issues/4086
- **Plan board, Plan 32:** https://github.com/banodoco/astrid-dev/issues/4087
- **Plan board, Plan 133:** https://github.com/banodoco/astrid-dev/issues/4089
- **Plan board, Plan 47:** https://github.com/banodoco/astrid-dev/issues/4091
- **Plan board, Plan 25:** https://github.com/banodoco/astrid-dev/issues/4092
- **Plan board, Plan 124:** https://github.com/banodoco/astrid-dev/issues/5123
- **Plan board, Plan 145:** https://github.com/banodoco/astrid-dev/issues/5118

## Standing rulings

- **A review row closes on its rows at its declared round limit (`R19-PG-REVIEW-CLOSE-ON-ROWS`):** When a review row reaches its declared round limit (`rounds used: N of N`) with `HOLD`, never request an extra review round. Once every kept blocking finding is merged with focused proof, close the review row on its rows per [review](../../../agent/roles/manager/review.md#steps) step 6 — a kept non-blocking row either lands on the plan branch before the landing PR or moves to a follow-up issue/sweep — then forward-merge current `release/<N>/main` and open the landing PR directly (release-19-lead, 25 Dec 2026, [#4080/8054780160](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8054780160)).
- **Bounded direct-execution workaround for `47/IP4`, `25/API1` and `25/RT2` (`R19-PG-DIRECT-EXEC-WORKAROUND`):** Until `astrid-dev#5917` (managed-board logical writer), `RM#1/8032130554` (`133/M5` reader split) and `RM#1/8043862221` (`omp` `seccomp_unotify` `ENOSYS`) land, `portable-generation-orchestrator` on `i-0eb425a4bb5107795` is authorized to: (1) accept already-landed `25/RT2` (`#5963` merged); and (2) if `RM#1/8043862221` remains open at `2026-12-24T21:30Z`, run one 5s write/bash probe inside a top-level OMP `task` subagent (outside `glm_runner.py`): if clean, release `-e1` holders on `#4091`/`#4092` and execute `$0` CPU cards `47/IP4` and `25/API1` via bounded in-tick OMP subagents in isolated worktrees with focused proof on each pushed head; if `ENOSYS` persists, keep both held and post the 1-line probe output on `#5140` for `22:04Z` Lead reassignment to a healthy parked R19 host. Never race cron, never edit `133/M5`, and revert to ordinary `task_dispatch.py` cron once all three fixes land (release-19-lead, 24 Dec 2026, [#4080/8046522788](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8046522788)).

- **Option A + B2 carry to Release 19 (`R313.2`, folding closed `#5724`, owner, 23 Dec 2026, [#4341/7978572360](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7978572360), [#4341/7996024035](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7996024035)):** Plans 25, 47 and 145 carry to Release 19 on `release/19/plan-{25,47,145}` under `release-19-lead` (`#5140`); Release 18 keeps Plans 32, 133, 34 and 124 only, and no Stage-2 PR from carried plans targets `release/18/main`.
- **`R19-PG-PLAN47-LANDING` — Plan 47 cleared for landing PR into `release/19/main`:** With Plan 47 `R` review `ACCEPT` merged (`#5987`), forward-merge `release/19/main` into `release/19/plan-47`, open `release/19/plan-47 -> release/19/main` on `banodoco/astrid-agent`, and run full hosted `ci.yml` for Lead `env/baseline-diff.py` merge (release-19-lead, 25 Dec 2026, [#4080/8051099518](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8051099518)).
- **`R19-PG-PLAN25-EXECSIZE-AND-MYPY` — No `execution-size` waiver on `#1065`; pre-PR gate & board hygiene:** Run `scripts/reshape/compare_execution_size.py --base origin/release/19/main --head HEAD` and `make mypy` locally before opening any Stage-2 PR; extracting pure helpers into a sibling module (e.g., `managed_service.py`) with unchanged behaviour and tests is within orchestrator authority and requires no waiver. For `astrid-agent#1065`, move the added `generic_host.py` helpers into `managed_service.py` (`violations=0`), fix the `rented_render.py` mypy `attr-defined` regression, and land Plan 25 next onto `release/19/main` on clean `env/baseline-diff.py` without an extra review round. Non-Leads never post `type: RULING` (use `type: ACCEPT` / `type: STATUS` and check the board head to prevent duplicates) (release-19-lead, 25 Dec 2026, [#5140/8055103452](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8055103452), [#4080/8055104263](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8055104263)).

The original seven-plan scope below predates the [lane move and pause](../../18.md#rulings). The original transfer checklist is historical. Keep 12 and 17 out of this lane’s permits.

- **Claude Code transfer (owner, 12 Dec 2026).** The Release 18 Lead coordinates a fresh Claude Code Cloud session for all seven plans. Follow the [standby and comparison record](../evidence/portable-generation/cloud-transfer.md). The current roles keep their duties until separately transferred. After verified execution transfer, route new N authors through Muse CLI Ember Standard with Contributor off, X through GLM-5.4 via Modal and S through fresh Claude Opus subagents under the same dispatcher. Hold unsupported routes. Preserve original holders, independent Astra review and all qualification requirements. [Source HANDOVER](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7662183448).
- **Owner direction (12 Dec 2026).** All seven offline slices are open. Reviewed, landed F3 and documented review of the prior evidence can unblock engineering before full T8. Keep the bounded API 1 adapter and every final qualification obligation. The narrow Plan 17 lift covers only this exercise.
- **Base decision.** Use the approved Release 18 integration point descended from Release 17. Never stack this lane on the raw 132 or 128 branches. Before 32, verify the CT-6 behavior on that base or agree a narrow reconciliation with the Lead. Before rented rendering, verify 128 and its matched Runtime. Hold the affected consumer alone. See the [rehearsal](../evidence/portable-generation/process.md#branch-and-dispatch-rehearsal).
- **Offline prerequisite reconciliation (12 December).** [Owner authorization recorded on the board](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7643424181) covers the accepted CT-6 and CT-3 changes only, with the size-neutral publication extraction in [Agent PR 780](https://github.com/banodoco/astrid-agent/pull/780). The orchestrator owns this reconciliation. Keep 32/R18-1 held until the joined CPU tests pass and the change is present on the consumer branch. Replay custody again on the reviewed F3 base before E1. Other shared pins and qualification gates remain unchanged.
- **Release authority:** [Release 18](../../18.md#rulings) remains provisional. Its Lead decides cross-lane pins and merges within approved scope.

## Context

- **Original grouping.** One shared job, one installed fixture and one comparison require a single integration owner. See the [planning experiment and alternatives](../evidence/portable-generation/process.md) and [F-008](../../../vision/gaps/F-008-portable-generation.md).
- **Interfaces.** One admitted v3 pack identity per contribution. Use existing workflow, engine and machine points. Bind explicit tool implementations rather than translating graphs. A provider transports an approved job. It never picks an engine. The engine owns its native execution. It never chooses a provider. Pass pinned recipe, resources and input identity. Keep consent, durable recovery and publication under the host. A per-call machine never gets a fictional lease.
- **Handoffs.** At each join the producer gives the release landing, artifact digest, public invocation, passing and refusing case and remaining limits. The consumer checks ancestry and replays the case before accepting. A missing contract returns to 32, recipe or worker dispatch to 12, Modal transport to 133, tool metadata to 17, managed services or rented render to 25, installation proof to 47 and evidence validation to 34. Assign production installer gaps to the existing owner through the Lead. Never hide them in a fixture.
- **Guides.** F3 publishes the v3 machine example. W4 adds the engine recipe and resource example to the same guide before IP2. Plan 133 writes the pack skill. Plan 12 documents the native entry. Plan 17 freezes the public workflow guide before independent authoring. Plan 47 records the fresh installation transcript. Plan 25 documents compatible operation and destination pairs. Plan 34 consumes the [GPU workstream](../../../agent/shared/workstreams/gpu-validate.md).

## Cut line and coordination

- **Never slips:** Existing defaults, placement, consent, custody, recovery and release qualification. No portability claim without independent controls, composition and installed author evidence. Require separate managed and hybrid receipts for those claims.
- **Slips first:** Additional models, provider breadth, paid performance work and broader author UI stay outside this slice. If the agreed comparison cannot finish, return the whole claim to the owner. Preserve any independently proven baseline fixes.
- **Other lanes:** Reconcile Release 17 Plan 132 CT-6 first, with no transfer of timing budget. Reserve host symbols with 13 and 83 before 32 and 12. Lead serializes the affected merges with 55, 81, 82 and 92. Resolve 128 render scope with the Lead. Plan 25 consumes existing renderer authority and leaves CR-10 and its editor dependency untouched. The Agent order on shared SDK symbols is 32 → 12 → 17 → 25. Plan 25 alone extends render dispatch after host reconciliation. Pin H3 with 107, avoid changes to its multi-pass semantics. Green retains Plan 50’s recorded boundaries. Reuse its fixtures when available. Preserve 90 WS-16, 15 and 54 restrictions on worker, install and trust. No dependency is discharged by a changed plan heading.
- **CI:** Lead staggers release runs with Green and Host. Keep quiet-machine measurements separate. No GPU on a task worker.

## Owner only

- The [32 ordering and compatibility decisions](../../../plans/32-generation-placement-targets/inputs.md#owner-decisions), [12 engineering scope](../../../plans/12-multiple-inference-routes/inputs.md#owner-decisions) and [17 author exercise](../../../plans/17-vibecomfy-extensibility/inputs.md#owner-decisions) apply only to the named slices in their current lanes. Broader commitments remain open.
- Use explicit predeployed Modal selection, one-job limits, [managed targets, transfer limits and rented render](../../../plans/25-cloud-assist-v1/inputs.md#owner-decisions), installed pack policy and mandatory controls in the other plans. Require separate written cost, data, time, region and cleanup limits before any upload, deployment or charge. Only the owner can change scope, approve spend or authorize publication.

## Launch

The owner has launched the registered Terra orchestrator. Follow [recovery](#recovery) and the [scoped RESUME](../../18.md#rulings). Use the existing chat. Keep worker, review and recovery bindings. Verify the Lead notices on #4341 and #4080. Repair a missing prerequisite immediately or escalate it while moving independent work forward.

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Start or verify the dispatcher now using [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Preserve a retained controller and verify its next receipt. For a new controller reconcile the first supervised pass before enabling repeats. Report a specific hold and next action for any blocked work. Continue eligible work now.

Role and brief pointer for the active holder.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/portable-generation.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Set up or verify the dispatcher immediately. Never race a retained controller.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board by cursor.
