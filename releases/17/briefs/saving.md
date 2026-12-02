# Lane brief — saving

**Lane:** saving
**Releases:** 17
**State:** prepared; the owner's go is recorded and all Release 17 work is held until Release 16 is done and the owner says to start (owner, 2 Dec 2026)
**Go:** The owner accepted the Lead's recommended split and asked for it to be added (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
**Orchestrator:** Codex-app thread on the owner's computer, route S, signing `saving-orchestrator`; session identity recorded at launch
**Reviewer:** each manager starts an independent reviewer at declared review rows by the [review workstream](../../../agent/roles/manager/review.md), within their limits
**Board:** not opened yet (`board: lane saving`); the Lead opens it.

This is the lane's master document. For this lane it wins over the orchestrator skill where they differ; the [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches and merges follow the [pipeline](../../../agent/shared/pipeline.md).

## Outcome

Safe saving preserves lived-in state and refuses harm; eligible Undo/Redo responds quickly, packs can run phase A commands, and media can be used in place.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | R17-0 and DS-1–DS-3 implementation now; DS-3 parity consumes Plan 121 DS-4's reply fixture; DS-4 moved to Plan 121; DS-5 after Plan 79 LM-R; DS-6 after DS-5 | `release/17/plan-63` in affected repositories; early base per [release ruling](../../17.md#rulings) |
| [121 timeline commit contract](../../../plans/121-timeline-commit-contract/plan.md) | 17 | R17-0 pins an R16 base containing Agent `ee2d63f6`; DS-4 and Runtime CC-4 start in parallel now; RS1 before CC-3 and CC-13/14, then parity corpus | `release/17/plan-121` in Agent and Runtime; early base per release ruling |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | Plan 63's manager includes its independent verdict as a Plan 63 row, alongside DS-R within its review budget | No product branch or separate manager |
| [80 use media in place](../../../plans/80-use-media-in-place/plan.md) | 17 | R17-0, IP-1 and IP-4a now; IP-5 after IP-1; IP-4b after Plan 63 DS-6; phase 2 clone after must work | `release/17/plan-80` in affected repositories; early base per release ruling |
| [18 extensible timeline editing](../../../plans/18-timeline-editing/plan.md) | 17 | Starts at lane launch in parallel with Plan 121; proof rows after Plan 121 RS1 and CC-13/14; slips first after Plan 80 clone phase | `release/17/plan-18` in Agent and astrid-dev; not yet cut |

## Queue

The execution units in [63](../../../plans/63-dependable-saving/tasks.md), [121](../../../plans/121-timeline-commit-contract/tasks.md), [04](../../../plans/04-concurrent-edits/tasks.md), [80](../../../plans/80-use-media-in-place/tasks.md) and [18](../../../plans/18-timeline-editing/tasks.md) are the queue. Each manager first rewrites its plan's cards to its locked scope review as R17-0; Plan 63 includes Plan 04's verdict. Card missing units before dispatch; never weaken a check.

## How it runs

**Option:** chatgpt. Each plan's Codex-app manager runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), proves and merges tasks; the orchestrator proves each plan.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the lane board and post STATUS. Open `board: lane saving plan <PP>` for each manager and post its [launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) as `LAUNCH r17-p<PP>-manager`, naming review rows and limits. The owner pastes it into a new Codex-app thread. Start all managers on lane launch; each works every unit whose own gates are met.
- **Dispatch.** Each manager sends each task to a fresh ChatGPT chat in its route mode. Continue an active unit in its chat; keep function ownership disjoint.
- **Chrome.** Use the [shared lease](../../../agent/shared/workstreams/codex-app.md#share-chrome), release promptly and, if busy, wait five minutes and retry (owner, 1 Dec 2026).
- **Fallback.** Codex is permitted only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; name the exception in the post.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). Before Release 16 is announced use focused local proof only; no hosted product CI or full test runs.
- **Reviews.** Managers run only declared review rows, preserving their limits, rounds used and reviewed candidate. Follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for route order.
- **Merges.** Managers merge proved tasks to plan branches. The orchestrator accepts plans and opens plan PRs; the Lead merges into `release/17/main`.
- **Check-ins.** Managers and orchestrator post hourly STATUS under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 16 capacity and shared machine bookings | lane closes |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for the lane, signs `saving-orchestrator`, opens manager boards and launch messages, and hands ready plan PRs to the Lead.
- **Managers:** four Codex-app managers: `r17-p63-manager`, `r17-p121-manager`, `r17-p18-manager` and `r17-p80-manager`, each on `board: lane saving plan <PP>`; dispatches chats, merges tasks and runs reviews. Plan 18’s manager signs `r17-p18-manager`. Plan 63's manager owns Plan 04's verdict; no separate manager.
- **Reviewer:** independent of the work, started by its manager at each declared review row.
- **Advisor:** the Lead for cross-lane and release calls.
- **Owner:** see Owner only.

## Standing rulings

- **Release capacity:** Release 16 takes capacity first; hosted product CI waits until it is announced. From freeze its Linux LM-6/LM-R, attended GPU qualification row 2e and frozen tuple have first claim on real machines (Lead, 30 Nov 2026).
- **Bookings:** Coordinate Plan 80's optional Mac and Windows checks with hardening's single machine booking table, batching them with Plans 09, 10 and 30 (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` and scope review record the decisions and reasons.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md) and the plans' guides.

## Cut line and coordination

- **0.1 recovery checks (owner, 2 Dec 2026):** [Shipping issue audit](../evidence/scoping/2026-12-02-shipping-issue-audit.md) routes #1246/#1402 stuck/overlapping SDK writes, #732/#1347 rejection and ACK-reload recovery, #2284 native track-edit persistence and #1793/#1521 large signed-realm reopen to Plans 63/121 (Plan 38 for actual startup/custody seam). Reproduce on exact installed candidate, credit already-landed work, retain every existing assertion and integrity check; do not clear unknown custody or widen timeouts as a substitute for correctness. [Plan 124](../../../plans/124-release-17-qualification/checks.md) independently proves the joined result. Existing 63/121 ownership remains unchanged; larger causes need bounded scope review.

- **Never slips:** No harm on supported save journeys.
- **Slips first:** Plan 80's phase 2 clone (D10), then Plan 18 Phase A.
- **Shared functions and fixtures:** Agent #720 merged #718, #2576 and #2595 in `ee2d63f6`. Plan 121 owns commit-contract repairs in `sync.py` failure handling and `_commit_patch.py` inverse images; The saving lane obtains Plan 91 AG-A8, AG-B7 and AG-B10 failing selectors and proves the joined result itself, coordinating with test owners. The broader Plan 91 programme is deferred; these witnesses remain required. Reserve only overlapping functions; AG-B9 checks Plan 11’s rendering manifest and H3 imports before editing. Coordinate Plan 79 LM-R with Plan 63 DS-1/DS-5; DS-3 parity consumes Plan 121’s reply fixture. Plan 80 IP-1 proceeds independently in `media_add.py:_selection`; IP-4b follows Plan 63 DS-6 in `dataProvider.ts`.
- **App handoff and Runtime coordination:** Assign one writer per overlapping function between US-1/US-2 and DS-1/DS-5 in the App handoff. Extend the existing lost-ack/restart test in App `localSaveSession.test.ts` to prove named-command identity. Saving runs the existing green RN-4/5 refusal selectors on the joined Runtime after Plan 121 US-3; the full green programme is not a prerequisite.
- **Plan 18 coordination:** One writer at a time on `cli-surface.json` with Plan 80 and DS-6. Plan 18 never edits Plan 121’s `sync.py`, `commit.py`, `_commit_*.py` or `native_media_admission.py`; it only calls DS-4’s decoder. Take turns with Plan 63 CC-12 on `packs/timeline/docs/SKILL.md`. At most two Agent writers for Plan 18 within the lane cap of four.
- **CI:** Release 16 takes capacity first; no hosted product CI until announced, focused local proof only beforehand.

## Owner only

- Scope or completion changes, spending, access, real machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner pastes this line into a new Codex-app thread on their computer ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/saving.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
