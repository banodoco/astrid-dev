# Lane brief — host

**Lane:** host
**Releases:** 17
**State:** prepared; awaiting the owner's go
**Go:** Pending
**Orchestrator:** route S; `host-orchestrator`; session not started
**Reviewer:** each plan's manager starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** not opened yet (`board: lane host`)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Guard and characterize the execution host, then make a measured extraction without changing behavior; use that evidence to bound Plan 83.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [13 execution host refactor](../../../plans/13-execution-host-refactor/plan.md) | 17 | Mapping and behaviour-pinning tests only now on owner go; first measured move after Release 16 cut. | Plan `release/17/plan-13` in each affected repository; not yet cut, base `release/16/main`. |
| [83 execution host in modules](../../../plans/83-execution-host-in-modules/plan.md) | 17 | After Plan 13 lands and the owner accepts its EX-3 re-estimate. | Plan `release/17/plan-83` in each affected repository; not yet cut, base `release/16/main`. |

## Queue

Execution units are in [Plan 13](../../../plans/13-execution-host-refactor/tasks.md), [Plan 83](../../../plans/83-execution-host-in-modules/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

Plan 13’s Release 15 slice landed: the map and characterization, growth guard, first leaf extraction and EX-3 estimate, with eight review repairs. It reduced the host from 18,888 to 18,446 lines; exact plan-head full CI was cancelled. Only a small part is done: write the remaining Release 17 rows before dispatch, refresh the map and safety net, then measure the next move. Do not repeat the landed extraction; remaining modular decomposition is Plan 83.

## How it runs

**Option:** hosted. The lane holds execution-host landing order and pins with Plan 38. Hosted fits the bounded extraction cards once the reopened work is carded.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); at most two units in flight per plan, first unit alone. Card missing work before dispatch.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** Managers run the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** Managers merge tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `host-orchestrator`.
- **Managers:** one per plan; each owns its task queue, task merges and reviews and has `board: lane host plan <PP>`.
- **Reviewer:** each manager starts an independent reviewer per review.
- **Advisor:** managers ask the orchestrator; cross-lane and release calls go to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Early work:** After this brief's go, work independent of unfinished Release 16 work may start. Until `release/17/main` exists, cut task and plan branches from `release/16/main`; merge `release/17/main` in when cut and repeat focused proof before landing (owner, 30 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plan 13’s first measured extraction.
- **Slips first:** Plan 83 beyond its measured seam.
- **Other lanes:** Plan 66 custody repair and Plan 38-06/38-07 touch the host in Release 16. Make no move before its cut; coordinate later landing order and pins with dependable and the Lead.
- **CI:** Stagger with H3, host, dependable and green; at most two Agent CI runs across releases. Release 16’s critical path takes priority for CI, the Chrome lease and real machines until its cut.

## Owner only

- Owner go for mapping and behavior-pinning tests before Release 17 opens; Plan 83 starts only after the owner accepts the EX-3 re-estimate.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/host.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
