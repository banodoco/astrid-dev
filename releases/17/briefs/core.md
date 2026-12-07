# Lane brief — core

**Lane:** core
**Releases:** 17
**State:** running
**Go:** Owner, 2 Dec 2026; setup changed 3 Dec, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): “a different orchestrator” in Codex that can create sessions; the Lead remains Lead. Start from current `release/16/main` and merge it forward.
**Orchestrator:** Claude Code cloud session, session `session_011EzfVzdcBVtPEWuWzJvjb8`, signing `core-orchestrator`; it moved from the Codex app on the owner's instruction (6 Dec 2026), replacing Codex session `01a2397d-e5d5-7033-837b-d56364fa266f`, which no longer holds the role. Address it by this session on [#2686](https://github.com/banodoco/astrid-dev/issues/2686). It cannot create Codex threads: for a new or replacement manager it posts the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) on the board, and the owner pastes it into a new Codex thread. It escalates to the Lead (signing `release-17-lead`; the Lead's session is the Release lead line of [releases/17.md](../../17.md)) on [#2696, `board: release 17 lead`](https://github.com/banodoco/astrid-dev/issues/2696), and posts ready plan PRs there.
**Reviewer:** independent reviewer at each declared review row, within its limit.
**Board:** [#2686, `board: lane core`](https://github.com/banodoco/astrid-dev/issues/2686), opened by the Lead and taken over by the orchestrator. [#2428](https://github.com/banodoco/astrid-dev/issues/2428) is superseded history.

The [run contract](../../../agent/shared/run-contract.md) governs safety, proof and permissions. This brief takes precedence over the orchestrator skill for lane decisions. Use the [pipeline](../../../agent/shared/pipeline.md) for branches and merges.

## Outcome

Safe install, update, recovery and saving preserve lived-in state and refuse harm. Generation, preview, render/export, task restart and recovery work on advertised supported setups; eligible Undo/Redo responds correctly and quickly. Preserve existing media and concurrent-writer correctness.

## Plans and order

Launch managers one at a time in the schedule below. Release 16 owned 38 and 94 until the Lead's handoffs. Record exact continuations and preserve the original review counts and candidates. Dispatch every ready card within its gates and reservations. Write missing cards before dispatch.

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [09](../../../plans/09-install-and-update-confidence/plan.md) `r17-p09-manager` | 17 | R17-0, 09-B disk/pack check, 09-C writing and proof preparation | 09-A journey-file handoff from Qualifier at freeze (3 Dec 08:00Z); 09-C after 38-03; final native proof after 38-02/03; retained UR-15d/i on 38 Agent change; `banodoco/astrid-dev: release/17/plan-09`; `banodoco/astrid-agent: release/17/plan-09` |
| [122](../../../plans/122-release-17-friction-sweep/plan.md) `r17-p122-manager` | 17 | SW-0a/b/c intake, causes and rebuildable checks | then SW-1 formal sweep, SW-2 routing and R; `banodoco/astrid-dev: release/17/plan-122`; `banodoco/astrid-agent: release/17/plan-122` |
| [121](../../../plans/121-timeline-commit-contract/plan.md) `r17-p121-manager` | 17 | R17-0 pins R16 base containing Agent `ee2d63f6`; DS-4 and Runtime CC-4 in parallel | RS1 before CC-3 and CC-13/14, then parity corpus; `banodoco/astrid-dev: release/17/plan-121`; `banodoco/astrid-agent: release/17/plan-121`; `banodoco/astrid-runtime: release/17/plan-121` |
| [63](../../../plans/63-dependable-saving/plan.md) `r17-p63-manager` | 17 | R17-0 and DS-1–DS-3 implementation, respecting reservations | DS-3 parity needs 121 DS-4 reply fixture; DS-5 after 79 LM-R; DS-6 after DS-5; DS-4 moved to 121; `banodoco/astrid-dev: release/17/plan-63`; `banodoco/astrid-app: release/17/plan-63`; `banodoco/astrid-agent: release/17/plan-63`; CC-13 tests/fixtures only `banodoco/astrid-runtime: release/17/plan-63` from `def73d7c7042cda2d533c5a0756cdd20d897c5cc` |
| [94](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) `r17-p94-manager` | 17 | Handed over 4 Dec 2026 when Release 16 published; 94-C/D/I/J/P by no-spend, fixture and code-path proof (no live GPU) | Plan 90's read-only preview is available; grant-dependent apply remains fail-closed in Release 17. If a retained 94 row needs apply, report the exact dependency to the Lead; do not duplicate issuer/receiver or WS-3 work. `banodoco/astrid-agent: release/17/plan-94`; `banodoco/astrid-dev: release/17/plan-94` |
| [38](../../../plans/38-one-process-identity/plan.md) `r17-p38-manager` | 17 | Carried rows 38-02/03/08U/10/10W/12/13/14 from the triage round D heads; 38-02/03 native and 38-08U first, each on its own gates | D1 is yes: 38-12 starts after 38-02/03 land, then 38-13/14; read-only design may start now; these rows do not gate freeze or Plan 124 and ship if qualified by freeze. RunPod production SAFE stays withheld (no paid or live checks in 17); `banodoco/astrid-dev: release/17/plan-38`; `banodoco/astrid-agent: release/17/plan-38`; `banodoco/astrid-runtime: release/17/plan-38` |

**Joined at Release 16 handoff.** Plan 38 joined on 3 Dec 2026 and Plan 94 on 4 Dec 2026, when Release 16 published.


Record each product plan branch's base SHA on its board. Early branches started at `release/16/main` and merged its updates forward. The Lead cuts `release/17/main` from the released head. Rebase or merge onto it and rerun focused proof.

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

**Option:** chatgpt. Managers run on Codex; the orchestrator is a Claude Code cloud session (owner, 6 Dec 2026). Authors, reviewers and diagnosis use ChatGPT Pro first, then Extra High when Pro is unavailable. Keep one writer per function. [Release 17 route ruling](../../17.md#rulings)

Managers prove and merge tasks to plan branches. The orchestrator accepts plans and opens plan PRs. The Lead merges into `release/17/main`.

When a ChatGPT author lacks a checkout, the manager uses a free GitHub Actions run on the exact pushed SHA, checks the selectors and imported source, and relays the result. The author submits READY-PROOF after the exact run passes. [Lead proof-venue ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7428790698)

Plan 122's manager owns `items.md` and SW-1 with up to four rolling slots within lane capacity. Work red first. Run the existing sweep-check on a matching supported checkout and review its verdict and diff. Unsupported runners need SW-0c's native proof disposition. Route larger causes and Plan 124 findings through [triage](../../../agent/shared/workstreams/triage.md). [Sweep workstream](../../../agent/roles/manager/sweep.md)

- **Start.** Post `LAUNCH r17-p<PP>-manager` with review limits.
- **Dispatch.** Follow card gates and reservations.
- **Proof.** Follow the pipeline.
- **Reviews.** Use declared limits.
- **Merges.** Follow branch ownership.
- **Check-ins.** Follow the schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Orchestrator STATUS | hourly at :25 | Hosted capacity and machine bookings | lane closes |
| Manager check-in | every 30 min, at its minutes below | STATUS on material changes or actionable flags | lane closes |
| Zoom-out | off | none | — |

Each manager posts its STATUS on its own plan board only; the orchestrator posts its STATUS on #2686; escalations, not copies of STATUS, go to `release-17-lead` on #2696. Lead checks at :37 and answers questions at :07. Proceed within lane authority. [Check-in procedure](../../../agent/shared/workstreams/check-in.md)

Managers update their existing automation and confirm `slot: :MM/:MM` on their board. Send through Chrome at your slot as [Share Chrome](../../../agent/shared/workstreams/codex-app.md#share-chrome) says: no lease, the Chrome extension only, in tabs your thread opened. Read replies at the next slot. First dispatch follows GO at the next tick. [Owner-approved schedule, 5 Dec 2026](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7436774299)

| Manager | Minutes past the hour ([Manager slots](../../17.md#manager-slots)) | Manager thread model | Board |
| --- | --- | --- | --- |
| `r17-p09-manager` | :00 and :30 | Luna | [#2687](https://github.com/banodoco/astrid-dev/issues/2687) |
| `r17-p122-manager` | :02 and :32 | Terra (high judgment) | [#2690](https://github.com/banodoco/astrid-dev/issues/2690) |
| `r17-p121-manager` | :04 and :34 | Terra (high judgment) | [#2691](https://github.com/banodoco/astrid-dev/issues/2691) |
| `r17-p63-manager` | :06 and :36 | Luna | [#2692](https://github.com/banodoco/astrid-dev/issues/2692) |
| `r17-p38-manager` | :09 and :39 | Terra (high judgment) | [#2693](https://github.com/banodoco/astrid-dev/issues/2693) |
| `r17-p94-manager` | :11 and :41 | Luna | [#2694](https://github.com/banodoco/astrid-dev/issues/2694) |

## Roles

Reviewers are independent. The [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) reports to the Lead and proves the integrated candidate.

- **Manager:** Plan 09 `r17-p09-manager` (board [#2687](https://github.com/banodoco/astrid-dev/issues/2687)).
- **Manager:** Plan 122 `r17-p122-manager` (board [#2690](https://github.com/banodoco/astrid-dev/issues/2690)).
- **Manager:** Plan 121 `r17-p121-manager` (board [#2691](https://github.com/banodoco/astrid-dev/issues/2691)).
- **Manager:** Plan 63 `r17-p63-manager` (board [#2692](https://github.com/banodoco/astrid-dev/issues/2692)).
- **Manager:** Plan 38 `r17-p38-manager` (board [#2693](https://github.com/banodoco/astrid-dev/issues/2693)).
- **Manager:** Plan 94 `r17-p94-manager` (board [#2694](https://github.com/banodoco/astrid-dev/issues/2694)).

Pass the manager name from this list as `--session` for workflow CLI commands. Use the Codex thread ID for chat routing.

For a task reservation, put the exact `--holder` value in the worker's `from_session` field, including in its `READY-PROOF` envelope. If the ChatGPT conversation has a separate ID, record it in the launch receipt.

For an astrid-dev task, use the plan's named `release/17/plan-<PP>` branch in astrid-dev to preserve the worker head and exact merge proof for task close. Create it from astrid-dev `main` when needed. Astrid-dev PRs target `main`.

## Standing rulings

- **Records and branches (Lead, 7 Dec 2026, [deep audit](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7480732193)):** each plan's manager opens its own plan's `tasks.md` progress PRs, one per closed or claimed card, before its next dispatch; once a deployer runs the lane, the deployer does. No session deletes branches: close with `--branch-retained`. A row whose Focused proof is hosted needs no machine booking and is dispatched as READY.
- **Keep going:** Managers decide and proceed within their plan outcome and the run contract. Escalate high-stakes calls: scope or completion changes beyond a bounded fix, a seventh project, dropping or weakening a supported route or check, credentials, or publication. The orchestrator makes every decision it can (owner: it “should be equipped to make as many decisions as possible”), including approving bounded fixes within one of the six plans that add no capability, weaken no check and take about a day or less, extra review rounds within the pre-approved spare, splitting, restarting or re-routing tasks, and sequencing. Only the high-stakes calls above go to the Lead. The orchestrator unblocks managers; the Lead unblocks the orchestrator. Answer on the manager board by its next check-in. If stuck or repeating a failure for two check-ins, split the task, restart in a fresh thread, or decide; tell the owner afterwards. Owner: “figure out how to get it unblocked.”
- **No live GPU, no spend:** Budget $0; no live GPU tasks, real-GPU runs or paid venues in Release 17. Prove GPU and paid dependencies with no-spend negatives, CPU, fixtures, recorded evidence and code paths. Mark live-only proof not live-tested (unqualified-live); it does not block completion. Run every plan to completion on this basis. Owner: “we shouldn't spend anything”.
- **ChatGPT Pro availability:** A usage limit, or a refusal or withheld response that is not a safety block, moves the same work to ChatGPT Extra High immediately. A safety block moves the card to a Codex worker on Sol ([run contract](../../../agent/shared/run-contract.md#chatgpt-session-modes); owner, 5 Dec 2026). Record the selected mode and reason in the dispatch or STATUS under the [run contract](../../../agent/shared/run-contract.md#routing-and-bindings). Keep the card, reviewer independence and review counts. Use Pro for new chats once available again. [Owner decision recorded by the Lead, 4 Dec 2026](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7424486846)
- **Reviews:** Owner confirmed each declared limit and pre-approved one extra round per plan, including 94-K and 38 R2; the Lead may approve further rounds if needed. Owner: “I'm happy to add another review”. [Source for these rulings](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9), 3 Dec 2026.

- **Six-project cut:** Only 38, 09, 94, 122, 121 and 63 have implementation managers. No 10/30/29/31/90, 04, 80, 18 or OpenShell manager in 17. Preserve safe existing update/rollback/Pinokio and paid paths, two-writer verdict and media correctness; qualify direct routes and seek owner disposition of unqualified legacy/Pinokio breadth before advertised support changes. 09 uses the R16 publisher and downgrade witness; Lead/Qualifier owns publication proof. Verify #621/#825 and historical reports in 09/38/122, credit fixes, no broad 10/30. 94 uses landed 90 core; missing producer is a Lead/owner decision. Route reproduced #1412 to 63/122, without launching 80. Prior deferred scope descriptions are historical.
- **Shipping cut:** Retest the [audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, reuse landed fixes and resolve supported-path blockers. 09 owns #2647/#2582 manifest compatibility (coordinate 93 delivery and 31 guards); 38 reviews #1514/#2324 custody/restart overlap, bounding any larger cause before implementation. 94 proves recovery and hardware code paths with 90's exact setup interface under the no-live-GPU ruling. No relaxed checks or false ready state.
- **Recovery:** Audit #1246/#1402 SDK writes, #732/#1347 rejection and ACK-reload, #2284 track persistence and #1793/#1521 large signed-realm reopen go to 63/121, with 38 for startup/custody. Reproduce on exact installed candidate, credit landed work, retain assertions and integrity checks; never clear unknown custody or widen timeouts as a correctness substitute. Larger causes need bounded scope review.
- **Capacity and handoff:** Release 17 has shared capacity after Release 16 Final and the 38/94 handoffs. 09 native proof follows 38-02/03. 94 needs the actual 90/93 producer. Preserve custody reservations, one writer per function, and the deferrals. Plan 30's extra old-systemd qualification is deferred. Existing supported updates stay safe or have owner-approved limits. [Lead capacity ruling](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7437765034)
- **Pushes and hosted CI:** Managers may push task and plan branches and run free hosted CI in public repositories. Record reservations and exact candidate receipts. Use normal review and close. Merge to main through a PR whose checks pass. Budget stays $0 and live GPU is excluded. [Lead ruling with owner go](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409002271)
- **Saving:** Prioritize shared outcome contract and save recovery. Plan 63 owns Plan 04's independent verdict; credit later closure, do not rerun without cause. Preserve 18/80 evidence and dependencies, no new writers for them. Retain existing import, commit, undo and save correctness, without new command surface.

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

## Launch

The orchestrator posts each new manager's launch message on the board in schedule order, and the owner pastes it into a new Codex thread. Record session IDs and bindings. Each manager posts STATUS and waits for GO. Stagger GO and require the Lead's handoff before GO for 38 and 94. [Manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message)

Standard three-part orchestrator launch line:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/core.md on banodoco/astrid-dev main; you are core-orchestrator, a Claude Code cloud session. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead. First adopt the lane from the Codex orchestrator's handover on #2686 (agent/shared/workstreams/hand-over.md), set your check-ins as scheduled tasks, then post one STATUS with your session ID.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and the lane board; do not keep a second copy here.
