# Lane brief — dependable

**Lane:** dependable
**Releases:** 17
**State:** prepared; awaiting the owner's go
**Go:** Pending
**Orchestrator:** route S; `r17-dependable-orchestrator`; session not started
**Reviewer:** each plan's manager starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** not opened yet (`board: lane dependable`)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Safe install, update and save journeys preserve lived-in state and refuse harm. Workflow setup gives one approved, repeatable dependency plan.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [90 workflow setup exact plan](../../../plans/90-workflow-setup-exact-plan/plan.md) | 17 | Now, on this brief’s go; builds on published Release 15 Plan 56. | Plan `release/17/plan-90` in each affected repository; not yet cut, base `release/16/main`. |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | Now, on this brief’s go after the owner reads the plan and Release 16 slice. | Plan `release/17/plan-63` in each affected repository; not yet cut, base `release/16/main`. |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | Now, on this brief’s go; follow Plan 63 and reconcile the shared save contract. | Plan `release/17/plan-04` in each affected repository; not yet cut, base `release/16/main`. |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | Scope to cards, reproduce and start units independent of custody now; custody-dependent units after 38-06 and 38-07 merge to `release/16/main`. | Plan `release/17/plan-09` in each affected repository; not yet cut, base `release/16/main`. |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | Scope to cards, reproduce and start units independent of custody now; custody-dependent units after 38-06 and 38-07 merge to `release/16/main`. | Plan `release/17/plan-30` in each affected repository; not yet cut, base `release/16/main`. |
| [10 pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | Scope to cards, reproduce and start units independent of custody now; custody-dependent units after 38-06 and 38-07 merge to `release/16/main`. | Plan `release/17/plan-10` in each affected repository; not yet cut, base `release/16/main`. |
| [29 update and release](../../../plans/29-update-and-release/plan.md) | 17 | Settings, Fully and A: hand over at Release 16 cut; until then stay with its lane. | Resume the recorded `continue` ref; hand over at cut. |
| [31 releases from astrid dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 17 | O-1 through RL-3 carried rows: hand over at Release 16 cut; until then stay with its lane. | Resume the recorded `continue` ref; hand over at cut. |
| [38 one process identity](../../../plans/38-one-process-identity/plan.md) | 17 | Carried 38-02 through 38-14 rows: hand over at Release 16 cut; until then stay with its lane. | Resume the recorded `continue` ref; hand over at cut. |

## Queue

Execution units are in [Plan 90](../../../plans/90-workflow-setup-exact-plan/tasks.md), [Plan 63](../../../plans/63-dependable-saving/tasks.md), [Plan 04](../../../plans/04-concurrent-edits/tasks.md), [Plan 09](../../../plans/09-install-and-update-confidence/tasks.md), [Plan 30](../../../plans/30-update-everywhere/tasks.md), [Plan 10](../../../plans/10-pinokio-qualification/tasks.md), [Plan 29](../../../plans/29-update-and-release/tasks.md), [Plan 31](../../../plans/31-releases-from-astrid-dev/tasks.md), [Plan 38](../../../plans/38-one-process-identity/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** hosted. The lane holds save semantics, lived-in state, rollback and landing order with Plan 38. Hosted fits the existing cards and lets managers card the rest before dispatch.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); at most two units in flight per plan, first unit alone. Card missing work before dispatch.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** Managers run the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** Managers merge tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `r17-dependable-orchestrator`.
- **Managers:** one per plan; each owns its task queue, task merges and reviews and has `board: lane dependable plan <PP>`.
- **Reviewer:** each manager starts an independent reviewer per review.
- **Advisor:** managers ask the orchestrator; cross-lane and release calls go to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Early work:** After this brief's go, work independent of unfinished Release 16 work may start. Until `release/17/main` exists, cut task and plan branches from `release/16/main`; merge `release/17/main` in when cut and repeat focused proof before landing (owner, 30 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** No harm on supported install, update and save journeys.
- **Slips first:** Plan 10’s six OS/mode witnesses beyond Linux, then Plan 90.
- **Other lanes:** Plans 09, 30 and 10 coordinate custody work with Plan 38; Plan 63 precedes 04 on shared save semantics. Resume each carried row from its `continue` ref in the release’s Moved in table; use the hand-over workstream at cut.
- **CI:** Stagger with H3, host, dependable and green; at most two Agent CI runs across releases. Release 16’s critical path takes priority for CI, the Chrome lease and real machines until its cut.

## Owner only

- Owner reads Plan 63 and its Release 16 slice before go. Real Windows, macOS, Linux and Pinokio machines belong to the owner.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/dependable.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
