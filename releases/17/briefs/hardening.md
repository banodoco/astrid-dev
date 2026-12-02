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

Safe install, update and save journeys preserve lived-in state and refuse harm; media can be used in place and Three.js is a repeatable pack.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | Wave 1: R17-0, DS-1–DS-3 now; DS-3 consumes Plan 121 DS-4 reply fixture; DS-5 after Plan 79 LM-R; DS-6 after DS-5 | `release/17/plan-63` in affected repositories; early base per [release ruling](../../17.md#rulings) |
| [121 timeline commit contract](../../../plans/121-timeline-commit-contract/plan.md) | 17 | Wave 1: R17-0; DS-4 after #2576; CC-4, CC-3, CC-13/14, then parity corpus | `release/17/plan-121` in Agent and Runtime; early base per release ruling |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | Plan 63's manager includes its independent verdict as a Plan 63 row, alongside DS-R within its review budget | No product branch or separate manager |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | Wave 1: R17-0, disposable systemd 249/252 probe and cards B/C now; UR-15 code after the probe and 38-08U settles | `release/17/plan-30` in affected repositories; early base per release ruling |
| [80 use media in place](../../../plans/80-use-media-in-place/plan.md) | 17 | Wave 1: R17-0, IP-1 and IP-4a now; IP-5 after IP-1; IP-4b after DS-6; phase 2 clone after must work | `release/17/plan-80` in affected repositories; early base per release ruling |
| [11 Three.js as a pack](../../../plans/11-threejs-pack/plan.md) | 17 | Wave 2: R17-0, step 0 baseline and installed-renderer check, then step 1 contract | `release/17/plan-11` in affected repositories; early base per release ruling |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | R17-0 records only in wave 1; wave 2 from freeze: 09-B disk check code, 09-A after Qualifier releases journey files; 09-C written now, run after 38-03 | `release/17/plan-09` in affected repositories; early base per release ruling |
| [10 Pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | Wave 2 from freeze: PIN-0′ records, PR-1 paired recovery and KS-1 Linux kill-while-busy witness; RB-1 after Release 16 is announced | `release/17/plan-10` in affected repositories, including astrid-pinokio; early base per release ruling |

## Queue

The execution units in [121](../../../plans/121-timeline-commit-contract/tasks.md), [63](../../../plans/63-dependable-saving/tasks.md), [04](../../../plans/04-concurrent-edits/tasks.md), [30](../../../plans/30-update-everywhere/tasks.md), [80](../../../plans/80-use-media-in-place/tasks.md), [11](../../../plans/11-threejs-pack/tasks.md), [09](../../../plans/09-install-and-update-confidence/tasks.md) and [10](../../../plans/10-pinokio-qualification/tasks.md) are the queue. Each manager first rewrites its plan's cards to its locked scope review as R17-0; Plan 63 includes Plan 04's verdict. Card missing units before dispatch; never weaken a check.

## How it runs

**Option:** chatgpt. Each plan's Codex-app manager runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), proves and merges tasks; the orchestrator proves each plan.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the lane board and post STATUS. Open `board: lane hardening plan <PP>` for each eligible manager and post its [launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) as `LAUNCH r17-p<PP>-manager`, naming review rows and limits. The owner pastes it into a new Codex-app thread.
- **Dispatch.** Each manager sends each task to a fresh ChatGPT chat in its route mode. Continue an active unit in its chat; keep function ownership disjoint. At most four plan managers are active; Wave 2 managers start as capacity permits.
- **Fallback.** Codex is permitted only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; name the exception in the post.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). Before Release 16 is announced use focused local proof only; no hosted product CI or full test runs.
- **Reviews.** Managers run only declared review rows, preserving their limits, rounds used and reviewed candidate. Follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for route order.
- **Merges.** Managers merge proved tasks to plan branches. The orchestrator accepts plans and opens plan PRs; the Lead merges into `release/17/main`.
- **Check-ins.** Managers and orchestrator post hourly STATUS under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 16 capacity, waves and booking table | lane closes |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for the lane, signs `hardening-orchestrator`, opens manager boards and launch messages, and hands ready plan PRs to the Lead.
- **Managers:** `r17-p121-manager` owns Plan 121; one Codex-app `r17-p<PP>-manager` per plan, each on `board: lane hardening plan <PP>`; dispatches chats, merges tasks and runs reviews. Plan 63's manager owns Plan 04's verdict; no separate records manager.
- **Reviewer:** independent of the work, started by its manager at each declared review row.
- **Advisor:** the Lead for cross-lane and release calls.
- **Owner:** see Owner only.

## Standing rulings

- **Waves:** Wave 1 starts now with four managers: 63, 121, 30 and 80. Plan 09 R17-0 is records only in wave 1, subject to the four-manager cap. Wave 2 starts at Release 16 freeze, Thu 3 Dec 08:00Z, with 11, 09 and 10 as their rows allow. After Release 16 is announced, hosted product CI may run, including Ubuntu 22.04, Linux, Mac and Windows rows. After Release 16 is Final and Release 17 opens, hand over carried rows of 29, 31 and 38 from `dependable-orchestrator`, cut `release/17/plan-<PP>` branches, merge `release/17/main` into early branches and re-run focused proof. After carried 38-02 and 38-03 land, run final Mac/Windows proofs for 09 and 10; batch one Windows and one Mac owner session for 09, 10, 30 and 80 in the orchestrator's single booking table (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Process ownership:** 09 UR-15d/i, 10 adapter edits and 30 LA-5 remain held on Plan 38's Agent change (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Chrome:** use the [shared lease](../../../agent/shared/environments/codex-app.md#share-chrome), release promptly and, if busy, wait five minutes and retry (owner, 1 Dec 2026).
- **Old systemd:** Plan 30 keeps support; UR-16a moves to Release 18 (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Real machines:** from freeze Release 16's Linux LM-6/LM-R, attended GPU qualification row 2e and frozen tuple come first (Lead, 30 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` and scope review record the decisions and reasons.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), [hand-over](../../../agent/shared/workstreams/hand-over.md) and the plans' guides.

## Cut line and coordination

- **Never slips:** No harm on supported install, update and save journeys.
- **Slips first:** Plan 80's phase 2 clone (D10).
- **Shared functions:** Agent #697 (38-08U) overlaps 09-B and Plan 30 UR-15: one writer per function. Plan 30 cards B/C write before Plan 31 RL-2a/RL-3. Coordinate Plan 79 LM-R with Plan 63 DS-1/DS-5, and Release 16 #2576/#2595 with Plan 121 DS-4 and its Agent files. Plan 63 DS-3 consumes Plan 121's reply fixture.
- **Other lanes:** Reserve `_selection` in `media_add.py` for Plan 80 IP-1; Plan 121 works in `commit.py` and `native_media_admission.py`. Merge astrid-agent #718 forward. The Release 16 Qualifier holds journey files against 09-A and 10 RB-1 until freeze. Plan 11 coordinates shared execution host functions with host lane Plans 13/83 under the [shared execution host ruling](../../17.md#rulings). Hand over carried rows from `dependable-orchestrator` at Release 17 open.
- **Pinokio:** astrid-pinokio `main` ships immediately; Plan 10 launcher changes land on `release/17/plan-10` and fast-forward `main` only at publish.
- **CI:** Release 16 takes capacity first; no hosted product CI until announced, focused local proof only beforehand.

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
