# Lane brief — hardening

**Lane:** hardening
**Releases:** 17
**State:** prepared; the owner's go is recorded and the launch is held until the owner says to start (owner, 2 Dec 2026)
**Go:** “I'm happy to go with what you recommend, please. Can you get all this updated for release 17? ... make sure that lane is all updated and ready to go ... for a ChatGPT orchestrator to deploy.” The orchestrator is “a codex manager on top of ChatGPT” (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
**Orchestrator:** Codex-app thread on the owner's computer, route S (Sol), signing `hardening-orchestrator`; session identity recorded at launch
**Reviewer:** each manager starts an independent reviewer at declared review rows by the [review workstream](../../../agent/roles/manager/review.md), within their limits
**Board:** [`board: lane hardening`](https://github.com/banodoco/astrid-dev/issues/2428)

This is the lane's master document. For this lane it wins over the orchestrator skill where they differ; the [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches and merges follow the [pipeline](../../../agent/shared/pipeline.md).

## Outcome

Safe install, update and recovery preserve lived-in state and refuse harm. Existing generation, preview, render/export and task restart/recovery work on advertised supported setups, without developer intervention.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | R17-0, disposable systemd 249/252 probe and cards B/C now; disjoint UR-15 platform work after the probe; final Linux proof after 38-08U | `release/17/plan-30` in affected repositories; early base per release ruling |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | R17-0, 09-B disk check code and 09-C writing now; 09-A takes the Qualifier’s journey-file handoff at freeze (3 Dec 08:00Z); 09-C runs after 38-03 | `release/17/plan-09` in affected repositories; early base per release ruling |
| [10 Pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | PIN-0′ records, PR-1 paired recovery and KS-1 Linux kill-while-busy witness now; RB-1 after Release 16 is announced, based on 09-A’s workflow changes | `release/17/plan-10` in affected repositories, including astrid-pinokio; early base per release ruling |
| [122 Release 17 friction sweep](../../../plans/122-release-17-friction-sweep/plan.md) | 17 | SW-0a/b/c reconcile intake, causes and rebuildable checks on Release 16 base; then SW-1 formal sweep (four rolling slots, red first), SW-2 routing and R | `release/17/plan-122` in affected repositories, not yet cut |

At Release 17 open, the carried rows of [Plan 29](../../../plans/29-update-and-release/plan.md), [Plan 31](../../../plans/31-releases-from-astrid-dev/plan.md) and [Plan 38](../../../plans/38-one-process-identity/plan.md) join after handover, together with [Plan 94](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) 94-C/D/I/J/P and the needed unlanded [Plan 90](../../../plans/90-workflow-setup-exact-plan/plan.md) setup/recovery rows; cut their plan branches then. Preserve the running Release 16 manager and all current branches until the handoff; one owner per shared function.

## Queue

The execution units in [09](../../../plans/09-install-and-update-confidence/tasks.md), [30](../../../plans/30-update-everywhere/tasks.md), [10](../../../plans/10-pinokio-qualification/tasks.md), [122](../../../plans/122-release-17-friction-sweep/tasks.md), and the carried rows of [29](../../../plans/29-update-and-release/tasks.md), [31](../../../plans/31-releases-from-astrid-dev/tasks.md) and [38](../../../plans/38-one-process-identity/tasks.md) plus [94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md) and the needed [90](../../../plans/90-workflow-setup-exact-plan/tasks.md) rows are the queue. Each ordinary plan manager first rewrites its plan's cards to its locked scope review as R17-0; Plan 122 uses SW-0a/b/c instead of duplicating its preparation. Card missing units before dispatch; never weaken a check.

## How it runs

**Option:** chatgpt. Each plan's Codex-app manager runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), proves and merges tasks; the orchestrator proves each plan. Plan 122 additionally follows the existing [manager sweep workstream](../../../agent/roles/manager/sweep.md): its manager `r17-p122-manager` owns items.md and the standing SW-1, uses up to four rolling ChatGPT worker slots (within lane capacity), escalates failed attempts with evidence and sends larger causes to [triage](../../../agent/shared/workstreams/triage.md). The ordinary ChatGPT-chat workstream owns dispatch, exact-head proof and branch handoff; worker runs the existing sweep-check on a matching supported checkout and the manager reviews its verdict and diff. For ChatGPT chats without that checkout, the manager arranges the exact check on the permitted host; Runtime-only and other unsupported runner paths need the explicit native proof disposition in SW-0c. No claimed verdict without execution. Create its manager board and record actual session/bindings at authorized launch. New issues from Plan 124 join through triage, never by bypassing an existing project owner.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the lane board and post STATUS. Open `board: lane hardening plan <PP>` for each manager and post its [launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) as `LAUNCH r17-p<PP>-manager`, naming review rows and limits. The owner pastes it into a new Codex-app thread.
- **Dispatch.** Each manager sends each task to a fresh ChatGPT chat in its route mode. Continue an active unit in its chat; keep function ownership disjoint. Start every manager on lane launch; each works every unit whose own gates are met. Carried rows wait until Release 17 open.
- **Fallback.** Codex is permitted only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; name the exception in the post.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). Before Release 16 is announced use focused local proof only; no hosted product CI or full test runs.
- **Reviews.** Managers run only declared review rows, preserving their limits, rounds used and reviewed candidate. Follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for route order.
- **Merges.** Managers merge proved tasks to plan branches. The orchestrator accepts plans and opens plan PRs; the Lead merges into `release/17/main`.
- **Check-ins.** Managers and orchestrator post hourly STATUS under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 16 capacity and booking table | lane closes |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for the lane, signs `hardening-orchestrator`, opens manager boards and launch messages, and hands ready plan PRs to the Lead.
- **Managers:** One Codex-app `r17-p<PP>-manager` per plan, each on `board: lane hardening plan <PP>`; dispatches chats, merges tasks and runs reviews.
- **Reviewer:** independent of the work, started by its manager at each declared review row.
- **Advisor:** the Lead for cross-lane and release calls.
- **Owner:** see Owner only.

## Standing rulings

- **0.1 shipping cut (owner, 2 Dec 2026):** Retest the [shipping issue audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, first reuse landed fixes, and resolve supported-path blockers. Plan 09 owns the #2647/#2582 manifest compatibility witness (coordinate Plan 93 delivery/Plan 31 release guards). Plan 38 owns the custody/restart overlap review for #1514 and #2324; any gap beyond it becomes a bounded cause before new implementation. Plan 94 restores its needed real-hardware and recovery proof, with Plan 90's exact setup interface; RunPod safety is required without expanding paid authority. The independent [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) verifies the integrated candidate and reports to the Lead. Fixing proof gaps is not permission to relax existing checks or accept a false ready state.

- **Release gates:** Hosted product CI waits until Release 16 is announced. At Release 17 open, hand over carried rows of 29, 31, 38, 94 and needed 90 from `dependable-orchestrator`, cut `release/17/plan-<PP>` branches, merge `release/17/main` into early branches and re-run focused proof. Final Mac/Windows proofs for 09 and 10 wait for 38-02 and 38-03 (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Process ownership:** 09 UR-15d/i, 10 adapter edits and 30 LA-5 remain held on Plan 38's Agent change (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Chrome:** use the [shared lease](../../../agent/shared/workstreams/codex-app.md#share-chrome), release promptly and, if busy, wait five minutes and retry (owner, 1 Dec 2026).
- **Old systemd:** Plan 30 keeps support; UR-16a moves to Release 18 (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Real machines:** from freeze Release 16's Linux LM-6/LM-R, attended GPU qualification row 2e and frozen tuple come first (Lead, 30 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` and scope review record the decisions and reasons.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), [hand-over](../../../agent/shared/workstreams/hand-over.md) and the plans' guides.

## Cut line and coordination

- **Never slips:** No harm on supported install and update journeys.
- **Slips first:** Plan 30 UR-16a moves to Release 18.
- **Shared functions:** Coordinate 09-B installer functions in `core.py`/`outcome.py` and overlapping Plan 30 UR-15 functions with Agent #697 (38-08U), one writer per function. At open credit Plan 29 Settings and Fully to Plan 30 B/C, and A to 09 `core.py:update_required`; no second UI writer. Plan 30 B/C precede Plan 31 RL-2a/RL-3; Plan 30 proof reuses Plan 10’s real Update driver. 09-A takes the Qualifier’s freeze handoff; RB-1 follows announcement on 09-A’s workflow changes. Hand over carries from `dependable-orchestrator` at open.
- **Pinokio:** astrid-pinokio `main` ships immediately; Plan 10 launcher changes land on `release/17/plan-10` and fast-forward `main` only at publish.
- **CI:** Release 16 takes capacity first; no hosted product CI until announced, focused local proof only beforehand.

## Machine booking

The hardening orchestrator keeps this single booking table current and coordinates with saving and openshell. Batch one Windows and one Mac owner session for Plans 09, 10 and 30 and Plan 80's optional checks; Release 16's LM-6/LM-R, attended GPU qualification row 2e and frozen tuple come first.

| Machine | Work to batch | Booking |
| --- | --- | --- |
| Windows | 09, 10, 30; saving 80 optional checks | Not booked |
| Mac | 09, 10, 30; saving 80 optional checks and phase 2 clone proof if retained | Not booked |
| Windows | openshell Plan 123 Windows proofs | Not booked |
| Mac (Apple Silicon) | openshell Plan 123 proofs | Not booked |
| Linux | Plan 10 Pinokio kill-while-busy witness | Not booked |
| Disposable systemd 249/252 venue | Plan 30 probe and older Linux proof | Not booked |

## Owner only

- Scope or completion changes, spending, access, real machines, credentials and publication. Bring release-level landing order and pins to the Lead.
- Plan 38 D1 for 38-12 and any remaining owner decisions recorded in the plans.

## Launch

The owner pastes this line into a new Codex-app thread on their computer ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
