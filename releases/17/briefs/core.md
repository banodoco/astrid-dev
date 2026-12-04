# Lane brief — core

**Lane:** core
**Releases:** 17
**State:** running
**Go:** Owner, 2 Dec 2026; setup changed 3 Dec, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): “a different orchestrator” in Codex that can create sessions; the Lead remains Lead. Start from current `release/16/main` and merge it forward.
**Orchestrator:** Codex-app thread on the owner's computer, route X (Terra), signing `core-orchestrator`. At the owner's explicit request it creates each manager session itself with `create_thread` ([Codex app](../../../agent/shared/workstreams/codex-app.md#create-a-thread)): “set it up so that I can just send a message to the orchestrator, who will in turn create each of these sessions with the appropriate thing” (owner, 3 Dec 2026). It escalates to the Lead (session `session_011EzfVzwqZJRctZ5jAQnQc9`, signing `release-17-lead`) on [#2696, `board: release 17 lead`](https://github.com/banodoco/astrid-dev/issues/2696), and posts ready plan PRs there.
**Reviewer:** independent reviewer at each declared review row, within its limit.
**Board:** [#2686, `board: lane core`](https://github.com/banodoco/astrid-dev/issues/2686), opened by the Lead and taken over by the orchestrator. [#2428](https://github.com/banodoco/astrid-dev/issues/2428) is superseded history.

This is the lane's master document. It wins over the orchestrator skill where they differ; the [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches and merges follow the [pipeline](../../../agent/shared/pipeline.md).

## Outcome

Safe install, update, recovery and saving preserve lived-in state and refuse harm. Generation, preview, render/export, task restart and recovery work on advertised supported setups; eligible Undo/Redo responds correctly and quickly. Preserve existing media and concurrent-writer correctness.

## Plans and order

Launch managers one at a time in the order below, using the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message). Launch 38 and 94 last; they dispatch nothing until the Lead records Release 16's handoff of their carried rows. Until then Release 16 owns them: no second active lane-plan row or overlapping writer. Record exact continuations and transfer each manager/inputs pointer once at handoff. Each manager works every unit whose gates and reservations are met; card missing units before dispatch, never weaken a check. Review limits below are as recorded in each inputs file; preserve rounds used and candidate.

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) `r17-p09-manager` | 17 | R17-0, 09-B disk/pack check, 09-C writing and proof preparation | 09-A journey-file handoff from Qualifier at freeze (3 Dec 08:00Z); 09-C after 38-03; final native proof after 38-02/03; retained UR-15d/i on 38 Agent change; `banodoco/astrid-dev: release/17/plan-09`; `banodoco/astrid-agent: release/17/plan-09` |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) `r17-p122-manager` | 17 | SW-0a/b/c intake, causes and rebuildable checks | then SW-1 formal sweep, SW-2 routing and R; `release/17/plan-122` |
| [121](../../../plans/121-timeline-commit-contract/plan.md) `r17-p121-manager` | 17 | R17-0 pins R16 base containing Agent `ee2d63f6`; DS-4 and Runtime CC-4 in parallel | RS1 before CC-3 and CC-13/14, then parity corpus; `banodoco/astrid-dev: release/17/plan-121`; `banodoco/astrid-agent: release/17/plan-121`; `banodoco/astrid-runtime: release/17/plan-121` |
| [63](../../../plans/63-dependable-saving/plan.md) `r17-p63-manager` | 17 | R17-0 and DS-1–DS-3 implementation, respecting reservations | DS-3 parity needs 121 DS-4 reply fixture; DS-5 after 79 LM-R; DS-6 after DS-5; DS-4 moved to 121; `banodoco/astrid-dev: release/17/plan-63`; `banodoco/astrid-app: release/17/plan-63` |
| [94](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) `r17-p94-manager` | 17 | Handed over 4 Dec 2026 when Release 16 published; 94-C/D/I/J/P by no-spend, fixture and code-path proof (no live GPU) | 94-J apply end needs the Plan 90 producer (Release 18); `release/17/plan-94` |
| [38](../../../plans/38-one-process-identity/plan.md) `r17-p38-manager` | 17 | Carried rows 38-02/03/08U/10/10W/12/13/14 from the triage round D heads; 38-02/03 native and 38-08U first, each on its own gates | D1 is yes: 38-12 starts after 38-02/03 land, then 38-13/14; read-only design may start now; these rows do not gate freeze or Plan 124 and ship if qualified by freeze. RunPod production SAFE stays withheld (no paid or live checks in 17); `banodoco/astrid-dev: release/17/plan-38`; `banodoco/astrid-agent: release/17/plan-38`; `banodoco/astrid-runtime: release/17/plan-38` |

**Joined at Release 16 handoff.** Plan 38 joined on 3 Dec 2026 and Plan 94 on 4 Dec 2026, when Release 16 published.


Each early `release/17/plan-<PP>` branch is cut in the affected product repositories (banodoco/astrid-agent, astrid-runtime, astrid-app) from the current `release/16/main` head when its manager first needs it; record the base SHA on its board. Managers merge `release/16/main` forward when it moves. At Release 16 Final the Lead cuts `release/17/main` from the released head; rebase or merge plan branches onto it and rerun focused proof.

## Queue

Execution units are in [09](../../../plans/09-install-and-update-confidence/tasks.md), [122](../../../plans/122-release-17-friction-sweep/tasks.md), [121](../../../plans/121-timeline-commit-contract/tasks.md), [63](../../../plans/63-dependable-saving/tasks.md), [38](../../../plans/38-one-process-identity/tasks.md) and [94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md). The first table gives first work and waits; the second gives review limits.

## Review limits

Review budgets, as recorded in each plan’s inputs:

| Plan and manager | Review rows and limits |
| --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) `r17-p09-manager` | R ≤1 + 1 spare |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) `r17-p122-manager` | R ≤1 + 1 spare; no intermediate stop |
| [121](../../../plans/121-timeline-commit-contract/plan.md) `r17-p121-manager` | RS1 ≤1 after DS-4 and CC-4; R ≤1; + 1 spare total |
| [63](../../../plans/63-dependable-saving/plan.md) `r17-p63-manager` | R0 ≤1 + 1 spare; DS-R shares it; retain R0's broader scope unless owner cuts it |
| 38 `r17-p38-manager` | RS1 ≤2, R ≤3, R2 ≤2; + 1 spare total, including R2 |
| 94 `r17-p94-manager` | RS1 and R are one review, 94-K ≤1 + 1 spare |

## How it runs

**Option:** chatgpt. The orchestrator takes over the existing manager boards, posts `LAUNCH r17-p<PP>-manager` with review limits, creates each Codex-app manager session from its [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message), and records actual sessions and bindings. Managers use [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md) for authors, reviewers and diagnosis. Use Pro first and Extra High when Pro is unavailable. Managers and orchestrators run on Codex. Keep function ownership disjoint. [Release 17 route ruling](../../17.md#rulings)

Managers prove and merge tasks to plan branches; the orchestrator proves and accepts plans and opens plan PRs; the Lead merges them into `release/17/main`. Follow the push, hosted CI and ChatGPT availability rulings below. Use the [shared Chrome lease](../../../agent/shared/workstreams/codex-app.md#share-chrome), release promptly; if busy wait five minutes and retry.

Plan 122 follows the [sweep workstream](../../../agent/roles/manager/sweep.md): its manager owns items.md and SW-1, up to four rolling worker slots within lane capacity, red first, escalating failed attempts with evidence and routing larger causes to [triage](../../../agent/shared/workstreams/triage.md). The worker runs the existing sweep-check on a matching supported checkout; manager reviews verdict and diff. For chats without that checkout arrange the exact check on a permitted host; Runtime-only and other unsupported runners need SW-0c's explicit native proof disposition. Never claim an unexecuted verdict. Plan 124 issues enter through triage, not bypassing an existing owner.

- **Start.** Take over the open boards, create managers as in Launch, and post STATUS.
- **Dispatch.** Follow each plan’s gates and reservations.
- **Proof.** Follow the pipeline and the runner priority below.
- **Reviews.** Use declared rows and limits plus the spare round.
- **Merges.** Managers merge tasks; the orchestrator accepts plans; the Lead merges plan PRs.
- **Check-ins.** Post STATUS on the cadence below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator STATUS | hourly | Release 16 capacity and machine bookings | lane closes |
| Manager STATUS | every 30 min, at its minutes below | Release 16 capacity and machine bookings | lane closes |
| Zoom-out | off | none | — |

The orchestrator posts its hourly STATUS on the lane board (#2686) and puts anything for the Lead on the Lead board (#2696), addressed to `release-17-lead`. The Lead checks in hourly for the first two hours after launch, then every 3 hours (owner, 3 Dec 2026), reads both boards and answers there; the orchestrator does not wait on the Lead for anything it may decide. Defaults: [check-in](../../../agent/shared/workstreams/check-in.md).

**Manager schedule** (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)): managers are staggered so they never dispatch at the same time. Each sets its 30-minute automation at its two minutes past the hour and, once the orchestrator has posted GO on its board, dispatches its first task only at its automation's next tick, so no two managers dispatch at once. High-judgment plans run their Codex-app manager thread on Terra; the others on Luna.

| Manager | Minutes past the hour | Manager thread model | Board |
| --- | --- | --- | --- |
| `r17-p09-manager` | :03 and :33 | Luna | [#2687](https://github.com/banodoco/astrid-dev/issues/2687) |
| `r17-p122-manager` | :08 and :38 | Terra (high judgment) | [#2690](https://github.com/banodoco/astrid-dev/issues/2690) |
| `r17-p121-manager` | :13 and :43 | Terra (high judgment) | [#2691](https://github.com/banodoco/astrid-dev/issues/2691) |
| `r17-p63-manager` | :18 and :48 | Luna | [#2692](https://github.com/banodoco/astrid-dev/issues/2692) |
| `r17-p38-manager` | :23 and :53 | Terra (high judgment) | [#2693](https://github.com/banodoco/astrid-dev/issues/2693) |
| `r17-p94-manager` | :28 and :58 | Luna | [#2694](https://github.com/banodoco/astrid-dev/issues/2694) |

## Roles

The Codex orchestrator unblocks six managers, who dispatch, merge and review on their boards. The Lead is its escalation point for high-stakes decisions only, records the 38/94 handoff on the lane board and merges plan PRs. Reviewers are independent. The independent [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) reports to the Lead, not this lane, and proves the integrated candidate. The owner retains the decisions below.

- **Manager:** Plan 09 `r17-p09-manager` (board [#2687](https://github.com/banodoco/astrid-dev/issues/2687)).
- **Manager:** Plan 122 `r17-p122-manager` (board [#2690](https://github.com/banodoco/astrid-dev/issues/2690)).
- **Manager:** Plan 121 `r17-p121-manager` (board [#2691](https://github.com/banodoco/astrid-dev/issues/2691)).
- **Manager:** Plan 63 `r17-p63-manager` (board [#2692](https://github.com/banodoco/astrid-dev/issues/2692)).
- **Manager:** Plan 38 `r17-p38-manager` (board [#2693](https://github.com/banodoco/astrid-dev/issues/2693)).
- **Manager:** Plan 94 `r17-p94-manager` (board [#2694](https://github.com/banodoco/astrid-dev/issues/2694)).

For workflow CLI commands, pass your manager name from Roles as `--session`. Use the Codex thread ID for chat routing.

For a task reservation, put the exact `--holder` value in the worker's `from_session` field, including in its `READY-PROOF` envelope. If the ChatGPT conversation has a separate ID, record it in the launch receipt.

For an astrid-dev task, use the plan's named `release/17/plan-<PP>` branch in astrid-dev to preserve the worker head and exact merge proof for task close. Create it from astrid-dev `main` when needed. Astrid-dev PRs target `main`.

## Standing rulings

- **Keep going:** Managers decide and proceed within their plan outcome and the run contract. Escalate high-stakes calls: scope or completion changes beyond a bounded fix, a seventh project, dropping or weakening a supported route or check, credentials, or publication. The orchestrator makes every decision it can (owner: it “should be equipped to make as many decisions as possible”), including approving bounded fixes within one of the six plans that add no capability, weaken no check and take about a day or less, extra review rounds within the pre-approved spare, splitting, restarting or re-routing tasks, and sequencing. Only the high-stakes calls above go to the Lead. The orchestrator unblocks managers; the Lead unblocks the orchestrator. Answer on the manager board by its next check-in. If stuck or repeating a failure for two check-ins, split the task, restart in a fresh thread, or decide; tell the owner afterwards. Owner: “figure out how to get it unblocked.”
- **No live GPU, no spend:** Budget $0; no live GPU tasks, real-GPU runs or paid venues in Release 17. Prove GPU and paid dependencies with no-spend negatives, CPU, fixtures, recorded evidence and code paths. Mark live-only proof not live-tested (unqualified-live); it does not block completion. Run every plan to completion on this basis. Owner: “we shouldn't spend anything”.
- **ChatGPT Pro availability:** A usage limit, refusal or withheld response moves the same work to ChatGPT Extra High immediately. Record the selected mode and reason in the dispatch or STATUS under the [run contract](../../../agent/shared/run-contract.md#routing-and-bindings). Keep the card, reviewer independence and review counts. Use Pro for new chats once available again. [Owner decision recorded by the Lead, 4 Dec 2026](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7424486846)
- **Reviews:** Owner confirmed each declared limit and pre-approved one extra round per plan, including 94-K and 38 R2; the Lead may approve further rounds if needed. Owner: “I'm happy to add another review”. [Source for these rulings](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9), 3 Dec 2026.

- **Six-project cut:** Only 38, 09, 94, 122, 121 and 63 have implementation managers. No 10/30/29/31/90, 04, 80, 18 or OpenShell manager in 17. Preserve safe existing update/rollback/Pinokio and paid paths, two-writer verdict and media correctness; qualify direct routes and seek owner disposition of unqualified legacy/Pinokio breadth before advertised support changes. 09 uses the R16 publisher and downgrade witness; Lead/Qualifier owns publication proof. Verify #621/#825 and historical reports in 09/38/122, credit fixes, no broad 10/30. 94 uses landed 90 core; missing producer is a Lead/owner decision. Route reproduced #1412 to 63/122, without launching 80. Prior deferred scope descriptions are historical.
- **Shipping cut:** Retest the [audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, reuse landed fixes and resolve supported-path blockers. 09 owns #2647/#2582 manifest compatibility (coordinate 93 delivery and 31 guards); 38 reviews #1514/#2324 custody/restart overlap, bounding any larger cause before implementation. 94 proves recovery and hardware code paths with 90's exact setup interface under the no-live-GPU ruling. No relaxed checks or false ready state.
- **Recovery:** Audit #1246/#1402 SDK writes, #732/#1347 rejection and ACK-reload, #2284 track persistence and #1793/#1521 large signed-realm reopen go to 63/121, with 38 for startup/custody. Reproduce on exact installed candidate, credit landed work, retain assertions and integrity checks; never clear unknown custody or widen timeouts as a correctness substitute. Larger causes need bounded scope review.
- **Capacity and handoff:** Release 16 has first claim on shared machines and CI for publication, binding and served readbacks. 38/94 carried rows wait for Lead handoff. 09 native proof follows 38-02/03; 94 needs actual 90/93 producer. Preserve custody reservations, one writer per function, and do not dispatch deferred work. Plan 30's extra old-systemd qualification is deferred; existing supported updates remain safe or have owner-approved limits.
- **Pushes and hosted CI:** The owner's go lifts the Release 17 hold as of 4 Dec 2026, 10:38:41 UTC. Managers may push task and plan branches and run free hosted CI in the public repositories. If Release 16 needs runners, Release 17 jobs wait or are cancelled. Keep one writer per function, record reservations and exact candidate receipts, and follow normal review and close. Merge to main through a PR whose checks pass. Budget stays $0 and live GPU is excluded. [Lead ruling with owner go](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409002271)
- **Saving:** Prioritize shared outcome contract and save recovery. Plan 63 owns Plan 04's independent verdict; credit later closure, do not rerun without cause. Preserve 18/80 evidence and dependencies, no new writers for them. Retain existing import, commit, undo and save correctness, without new command surface.

## Cut line and coordination

Never slip: no harm on supported install, update or save journeys. Coordinate 09-B installer functions `core.py`/`outcome.py` with Agent #697 (38-08U), one writer per function; credit 29 A to `core.py:update_required`; reuse existing update/rollback journey, not deferred 31 automation. Coordinate 94 transfer/approval seam with actual 90 producer. Do not launch 10 or change the Pinokio launcher pin; prove existing behavior or explicitly limit advertised routes with owner.

121 owns `sync.py` failure handling and `_commit_patch.py` inverse images. Obtain 91 AG-A8, AG-B7 and AG-B10 failing selectors and prove the joined result with test owners; AG-B9 checks 11's rendering manifest and H3 imports before editing. Coordinate 79 LM-R with 63 DS-1/DS-5; reserve only overlapping functions. Assign one writer per overlapping App function between US-1/US-2 and DS-1/DS-5. Extend App `localSaveSession.test.ts` lost-ack/restart test for named-command identity. Run existing green RN-4/5 refusal selectors on joined Runtime after 121 US-3; full green programme is not a prerequisite.

## Machine booking

Coordinate bookings with Plan 124, reuse Release 16 receipts where inputs are unchanged, then qualify the frozen candidate. Owner authorizes applicable non-GPU machines separately; GPU and paid venues are not used in Release 17.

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

## Launch

On start, create all six manager sessions one at a time in schedule order, with the listed model and 30-minute automation. Instruct each to post its first STATUS, then wait on its board and dispatch nothing until GO. Post GO for 09, 122, 121 and 63 after each posts STATUS, staggered. Post GO for 38 and 94 only after their STATUS and the Lead's Release 16 handoff on the lane board. The owner does not paste manager messages.

Standard three-part orchestrator launch line:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/core.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and the lane board; do not keep a second copy here.
