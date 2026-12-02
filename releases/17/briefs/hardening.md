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
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | R17-0, 09-B disk check code and 09-C writing now; 09-A takes the Qualifier’s journey-file handoff at freeze (3 Dec 08:00Z); 09-C runs after 38-03 | `release/17/plan-09` in affected repositories; early base per release ruling |
| [122 Release 17 friction sweep](../../../plans/122-release-17-friction-sweep/plan.md) | 17 | SW-0a/b/c reconcile intake, causes and rebuildable checks on Release 16 base; then SW-1 formal sweep (four rolling slots, red first), SW-2 routing and R | `release/17/plan-122` in affected repositories, not yet cut |

At Release 17 open, the carried rows of [Plan 38](../../../plans/38-one-process-identity/plan.md) (38-02/03/08U/10/10W/12/13/14) and [Plan 94](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) (94-C/D/I/J/P) join after the R16 handoff. Their canonical row markers and Included plans lines are recorded on the release page. Until Release 16 closes, its dependable lane owns both; do not make a second active lane-plan row or dispatch an overlapping writer. At open, record exact continuations and transfer their manager/inputs pointer once, then add them to the lane table. 29/31/90 broader carry and Plans 10/30 go to 18. 09 retains the A downgrade witness; 94 needs the actual Plan 90 producer, not a duplicate installer.

## Queue

The execution units in [09](../../../plans/09-install-and-update-confidence/tasks.md), [122](../../../plans/122-release-17-friction-sweep/tasks.md) and the carried rows of [38](../../../plans/38-one-process-identity/tasks.md) and [94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md) are the queue. At launch prepare all four managers together; Plan 122 uses SW-0a/b/c, others reconcile scope and exact bases. 38-02/03 native and 38-08U if applicable take priority; 09-B disk/pack-check and proof preparation, 94 independent venue/compute preparation and 122 intake can start in parallel. 09 final native proof follows 38-02/03; 94-J follows its retained producer and setup inputs. Card missing units before dispatch; never weaken a check.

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

- **Six-project cut (owner, 2 Dec 2026):** hardening has exactly four implementation managers (38, 09, 94, 122); saving has two. No separate 10/30/29/31/90 manager in 17. Preserve safe existing update/rollback/Pinokio and paid paths; qualify direct routes and seek explicit owner disposition of unqualified legacy/Pinokio breadth before any advertised support changes. Plan 09 uses the R16 publisher and existing downgrade witness; the Lead/Qualifier owns exact publication proof. For #621, #825 and other routed historical reports, verify supported journey in 09/38/122 and credit existing fixes; do not implement broad 10/30 here. Plan 94 uses the landed Plan 90 core; missing producer is a Lead/owner dependency decision, not a new automatic dispatch. Plan 122 preserves #1412 media correctness in 122/63 if reproduced, without launching 80. The prior locked-scope descriptions of deferred projects are historical only.

- **0.1 shipping cut (owner, 2 Dec 2026):** Retest the [shipping issue audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) on installed builds, first reuse landed fixes, and resolve supported-path blockers. Plan 09 owns the #2647/#2582 manifest compatibility witness (coordinate Plan 93 delivery/Plan 31 release guards). Plan 38 owns the custody/restart overlap review for #1514 and #2324; any gap beyond it becomes a bounded cause before new implementation. Plan 94 restores its needed real-hardware and recovery proof, with Plan 90's exact setup interface; RunPod safety is required without expanding paid authority. The independent [Plan 124 Qualifier](../../../plans/124-release-17-qualification/checks.md) verifies the integrated candidate and reports to the Lead. Fixing proof gaps is not permission to relax existing checks or accept a false ready state.

- **Release gates:** Hosted product CI waits until Release 16 is announced. At Release 17 open hand over carried rows of 38 and 94, cut/reconcile their branches against the exact release base and rerun focused proof. Final native 09 proof waits for 38-02/03; 94 setup needs the actual 90/93 producer. All four manager preparations can run together only after handoff.
- **Process ownership:** 09 UR-15d/i where retained waits on Plan 38's Agent change. Reserve overlapping functions with saving, maintain the existing custody reservations, and do not dispatch deferred 10/30/OpenShell.
- **Chrome:** use the [shared lease](../../../agent/shared/workstreams/codex-app.md#share-chrome), release promptly and, if busy, wait five minutes and retry (owner, 1 Dec 2026).
- **Old systemd:** Plan 30's additional qualification is deferred; existing supported update routes still require safe behavior or explicit owner-approved support limits.
- **Real machines:** from freeze Release 16's Linux LM-6/LM-R, attended GPU qualification row 2e and frozen tuple come first (Lead, 30 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` and scope review record the decisions and reasons.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), [hand-over](../../../agent/shared/workstreams/hand-over.md) and the plans' guides.

## Cut line and coordination

- **Never slips:** No harm on supported install and update journeys.
- **Cut:** defer broader 10/30 update and Pinokio projects and new OpenShell; retain only verified shipping blockers in the four projects. No unsafe existing path waived.
- **Shared functions:** Coordinate 09-B installer functions in `core.py`/`outcome.py` with Agent #697 (38-08U), one writer per function. Credit Plan 29 A to 09 `core.py:update_required`. Existing update/rollback journey is reused, not replaced by the deferred Plan 31 automation. Coordinate 94's transfer/approval seam with the actual Plan 90 producer.
- **Pinokio:** do not launch Plan 10 or change the launcher pin as part of this cut; retain existing safe behavior and prove or explicitly limit the advertised routes with the owner.
- **CI:** Release 16 takes capacity first; no hosted product CI until announced, focused local proof only beforehand.

## Machine booking

Hardening coordinates the single machine booking table with saving and the Qualifier. Reuse Release 16 receipts where inputs are unchanged, then qualify the frozen candidate. Owner authorizes machines and GPU use separately.

| Machine | Work to batch | Booking |
| --- | --- | --- |
| Windows | 38/09 native installed lifecycle, 94 supported Windows Portable and compute | Not booked |
| Mac (Apple Silicon) | 38/09 native installed lifecycle, 63/121 installed save/reopen where supported | Not booked |
| Linux | 38/09 lifecycle, 94 managed setup and recovery, 122 supported reproduction | Not booked |
| Approved GPU / paid venues | 94-I/J/P proof as separately authorized, no-spend negatives first | Not booked |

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
