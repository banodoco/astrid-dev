# Lane brief — core

**Lane:** core
**Releases:** 17
**State:** running
**Go:** Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): “you should act as the orchestator too - except you should check in every 3 hours after the first 2 hours and use codex for all grunt work”; “you probably should merge them into a single brief before running it” and “because you're acting as like the lead and orchestrator, so you want to make sure that things are clear.” The owner started early: “And then I give you the start before it finishes, but we obviously need to rebase versus, yeah, we're going to need to rebase at some point. But we should be basing off the current release 16-main.”
**Orchestrator:** the Release 17 Lead itself, Claude Code cloud session `session_011EzfVzwqZJRctZ5jAQnQc9`, signing `core-orchestrator` for lane work.
**Reviewer:** independent reviewer at each declared review row, within its limit.
**Board:** `board: lane core`, to be opened by the orchestrator at start. [#2428, `board: lane hardening`](https://github.com/banodoco/astrid-dev/issues/2428) is superseded history; do not reuse its title.

This is the lane's master document. It wins over the orchestrator skill where they differ; the [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches and merges follow the [pipeline](../../../agent/shared/pipeline.md).

## Outcome

Safe install, update, recovery and saving preserve lived-in state and refuse harm. Generation, preview, render/export, task restart and recovery work on advertised supported setups; eligible Undo/Redo responds correctly and quickly. Preserve existing media and concurrent-writer correctness.

## Plans and order

Launch managers one at a time in the order below, using the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message). Launch 38 and 94 last; they dispatch nothing until the Lead records Release 16's handoff of their carried rows. Until then Release 16 owns them: no second active lane-plan row or overlapping writer. Record exact continuations and transfer each manager/inputs pointer once at handoff. Each manager works every unit whose gates and reservations are met; card missing units before dispatch, never weaken a check. Review limits below are as recorded in each inputs file; preserve rounds used and candidate.

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) `r17-p09-manager` | 17 | R17-0, 09-B disk/pack check, 09-C writing and proof preparation | 09-A journey-file handoff from Qualifier at freeze (3 Dec 08:00Z); 09-C after 38-03; final native proof after 38-02/03; retained UR-15d/i on 38 Agent change; `release/17/plan-09` |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) `r17-p122-manager` | 17 | SW-0a/b/c intake, causes and rebuildable checks | then SW-1 formal sweep, SW-2 routing and R; `release/17/plan-122` |
| [121](../../../plans/121-timeline-commit-contract/plan.md) `r17-p121-manager` | 17 | R17-0 pins R16 base containing Agent `ee2d63f6`; DS-4 and Runtime CC-4 in parallel | RS1 before CC-3 and CC-13/14, then parity corpus; `release/17/plan-121` |
| [63](../../../plans/63-dependable-saving/plan.md) `r17-p63-manager` | 17 | R17-0 and DS-1–DS-3 implementation, respecting reservations | DS-3 parity needs 121 DS-4 reply fixture; DS-5 after 79 LM-R; DS-6 after DS-5; DS-4 moved to 121; `release/17/plan-63` |

**Joins at Release 16 handoff.** Plans 38 and 94 stay in Release 16's [dependable lane](../../16/briefs/dependable.md) until the Lead records the handoff of their carried rows; then the Lead adds them to the table above and moves each **Run start:** pointer here.

- Plan 38, `r17-p38-manager`: carried rows 38-02/03/08U/10/10W/12/13/14, each on its own gates; after handoff prioritize 38-02/03 native and 38-08U if applicable; `release/17/plan-38`.
- Plan 94, `r17-p94-manager`: carried rows 94-C/D/I/J/P; after handoff, independent venue and compute preparation; 94-J needs the actual 90 producer and setup inputs; `release/17/plan-94`.

Each early `release/17/plan-<PP>` branch is cut in the affected product repositories (banodoco/astrid-agent, astrid-runtime, astrid-app) from the current `release/16/main` head when its manager first needs it; record the base SHA on its board. Managers merge `release/16/main` forward when it moves. At Release 16 Final the Lead cuts `release/17/main` from the released head; rebase or merge plan branches onto it and rerun focused proof.

## Queue

Execution units are in [09](../../../plans/09-install-and-update-confidence/tasks.md), [122](../../../plans/122-release-17-friction-sweep/tasks.md), [121](../../../plans/121-timeline-commit-contract/tasks.md), [63](../../../plans/63-dependable-saving/tasks.md), [38](../../../plans/38-one-process-identity/tasks.md) and [94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md). The first table gives first work and waits; the second gives review limits.

## Review limits

Review budgets, as recorded in each plan’s inputs:

| Plan and manager | Review rows and limits |
| --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) `r17-p09-manager` | R ≤1; total 1, Lead default pending owner |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) `r17-p122-manager` | R ≤1, total 1, recommendation pending owner; no intermediate stop |
| [121](../../../plans/121-timeline-commit-contract/plan.md) `r17-p121-manager` | RS1 ≤1 after DS-4 and CC-4; R ≤1; total 2 |
| [63](../../../plans/63-dependable-saving/plan.md) `r17-p63-manager` | R0 ≤1 total; DS-R shares it, retain R0's broader scope unless owner cuts it; pending owner |
| 38 `r17-p38-manager` | RS1 ≤2, R ≤3, R2 ≤2; recommended, owner confirms |
| 94 `r17-p94-manager` | RS1 and R are one review, 94-K ≤1 |

## How it runs

**Option:** chatgpt. Open `board: lane core plan <PP>` for each manager and post `LAUNCH r17-p<PP>-manager` with its review rows and limits; the owner pastes each launch into a new Codex-app thread. Record actual sessions and bindings. Each manager runs [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), dispatching each task to a fresh chat in its route mode and continuing an active unit in that chat. Keep function ownership disjoint. ChatGPT is the default for task authoring, reviews and diagnosis; Codex fallback is permitted when ChatGPT refuses or withholds a response, or for a critical-path fix loop needing tests; name the exception in the post.

The Lead delegates all reading, mechanical edits and drafting to Codex workers (Luna), judgment to Terra and review to Astra. Managers prove tasks on the merged tree and merge them to plan branches; the orchestrator proves plans, accepts them and opens plan PRs; the Lead merges into `release/17/main`. Before Release 16 is announced, focused local proof only: no full test runs, hosted product CI or CI-triggering pushes. Follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for route order. Use the [shared Chrome lease](../../../agent/shared/workstreams/codex-app.md#share-chrome), release promptly; if busy wait five minutes and retry.

Plan 122 follows the [sweep workstream](../../../agent/roles/manager/sweep.md): its manager owns items.md and SW-1, up to four rolling worker slots within lane capacity, red first, escalating failed attempts with evidence and routing larger causes to [triage](../../../agent/shared/workstreams/triage.md). The worker runs the existing sweep-check on a matching supported checkout; manager reviews verdict and diff. For chats without that checkout arrange the exact check on a permitted host; Runtime-only and other unsupported runners need SW-0c's explicit native proof disposition. Never claim an unexecuted verdict. Plan 124 issues enter through triage, not bypassing an existing owner.

- **Start.** Open the lane and manager boards and post STATUS.
- **Dispatch.** Follow each plan’s gates and reservations.
- **Proof.** Follow the pipeline and pre-announcement limit above.
- **Reviews.** Use only declared rows and limits.
- **Merges.** Managers merge tasks; the Lead accepts plans.
- **Check-ins.** Post STATUS on the cadence below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator STATUS | 2 h after launch, then every 3 h | Release 16 capacity and machine bookings | lane closes |
| Manager STATUS | every 30 min, at its minutes below | Release 16 capacity and machine bookings | lane closes |
| Zoom-out | off | none | — |

The owner's cadence above deviates from hourly orchestrator STATUS; managers check in every 30 minutes. Defaults: [check-in](../../../agent/shared/workstreams/check-in.md).

**Manager schedule** (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)): managers are staggered so they never dispatch at the same time. Each sets its 30-minute automation at its two minutes past the hour and dispatches its first task only at its automation's first tick. High-judgment plans run their Codex-app manager thread on Terra; the others on Luna.

| Manager | Minutes past the hour | Manager thread model |
| --- | --- | --- |
| `r17-p09-manager` | :03 and :33 | Luna |
| `r17-p122-manager` | :08 and :38 | Terra (high judgment) |
| `r17-p121-manager` | :13 and :43 | Terra (high judgment) |
| `r17-p63-manager` | :18 and :48 | Luna |
| `r17-p38-manager` | :23 and :53 | Terra (high judgment) |
| `r17-p94-manager` | :28 and :58 | Luna |

## Roles

The Lead is accountable as orchestrator; six managers dispatch, merge and review on their plan boards. Reviewers are independent. The independent [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) reports to the Lead, not this lane, and proves the integrated candidate. The owner retains the decisions below.

## Standing rulings

- **Six-project cut:** Only 38, 09, 94, 122, 121 and 63 have implementation managers. No 10/30/29/31/90, 04, 80, 18 or OpenShell manager in 17. Preserve safe existing update/rollback/Pinokio and paid paths, two-writer verdict and media correctness; qualify direct routes and seek owner disposition of unqualified legacy/Pinokio breadth before advertised support changes. 09 uses the R16 publisher and downgrade witness; Lead/Qualifier owns publication proof. Verify #621/#825 and historical reports in 09/38/122, credit fixes, no broad 10/30. 94 uses landed 90 core; missing producer is a Lead/owner decision. Route reproduced #1412 to 63/122, without launching 80. Prior deferred scope descriptions are historical.
- **Shipping cut:** Retest the [audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, reuse landed fixes and resolve supported-path blockers. 09 owns #2647/#2582 manifest compatibility (coordinate 93 delivery and 31 guards); 38 reviews #1514/#2324 custody/restart overlap, bounding any larger cause before implementation. 94 restores real-hardware and recovery proof with 90's exact setup interface; RunPod safety adds no paid authority. No relaxed checks or false ready state.
- **Recovery:** Audit #1246/#1402 SDK writes, #732/#1347 rejection and ACK-reload, #2284 track persistence and #1793/#1521 large signed-realm reopen go to 63/121, with 38 for startup/custody. Reproduce on exact installed candidate, credit landed work, retain assertions and integrity checks; never clear unknown custody or widen timeouts as a correctness substitute. Larger causes need bounded scope review.
- **Capacity and handoff:** Release 16 has first claim on shared machines and CI; from freeze its Linux LM-6/LM-R, attended GPU row 2e and frozen tuple come first. Hosted product CI waits for its announcement. 38/94 carried rows wait for Lead handoff. 09 native proof follows 38-02/03; 94 needs actual 90/93 producer. Preserve custody reservations, one writer per function, and do not dispatch deferred work. Plan 30's extra old-systemd qualification is deferred; existing supported updates remain safe or have owner-approved limits.
- **Saving:** Prioritize shared outcome contract and save recovery. Plan 63 owns Plan 04's independent verdict; credit later closure, do not rerun without cause. Preserve 18/80 evidence and dependencies, no new writers for them. Retain existing import, commit, undo and save correctness, without new command surface.

## Cut line and coordination

Never slip: no harm on supported install, update or save journeys. Coordinate 09-B installer functions `core.py`/`outcome.py` with Agent #697 (38-08U), one writer per function; credit 29 A to `core.py:update_required`; reuse existing update/rollback journey, not deferred 31 automation. Coordinate 94 transfer/approval seam with actual 90 producer. Do not launch 10 or change the Pinokio launcher pin; prove existing behavior or explicitly limit advertised routes with owner.

121 owns `sync.py` failure handling and `_commit_patch.py` inverse images. Obtain 91 AG-A8, AG-B7 and AG-B10 failing selectors and prove the joined result with test owners; AG-B9 checks 11's rendering manifest and H3 imports before editing. Coordinate 79 LM-R with 63 DS-1/DS-5; reserve only overlapping functions. Assign one writer per overlapping App function between US-1/US-2 and DS-1/DS-5. Extend App `localSaveSession.test.ts` lost-ack/restart test for named-command identity. Run existing green RN-4/5 refusal selectors on joined Runtime after 121 US-3; full green programme is not a prerequisite.

## Machine booking

Coordinate bookings with Plan 124, reuse Release 16 receipts where inputs are unchanged, then qualify the frozen candidate. Owner authorizes machines and GPU use separately.

| Machine | Work to batch | Booking |
| --- | --- | --- |
| Windows | 38/09 native installed lifecycle, 94 Windows Portable and compute | Not booked |
| Mac (Apple Silicon) | 38/09 lifecycle, 63/121 installed save/reopen where supported | Not booked |
| Linux | 38/09 lifecycle, 94 managed setup and recovery, 122 reproduction | Not booked |
| Approved GPU / paid venues | 94-I/J/P as separately authorized; no-spend negatives first | Not booked |

## Owner only

Scope or completion changes, spending, access, real machines, credentials and publication; release-level landing order and pins go to the Lead. Plan 38 D1 for 38-12 and remaining plan owner decisions stay with the owner.

## Context

[Release 17](../../17.md), each plan's inputs and scope review record decisions; use the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [hand-over](../../../agent/shared/workstreams/hand-over.md) and plan guides.

## Launch

The Lead session already acts as orchestrator. Its standard three-part launch line is:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/core.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and the lane board; do not keep a second copy here.
