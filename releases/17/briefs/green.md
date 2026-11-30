# Lane brief — green

**Lane:** green
**Releases:** 17
**State:** prepared; awaiting the owner's go
**Go:** Pending
**Orchestrator:** route X; `green-orchestrator`; session not started
**Reviewer:** each plan's manager starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** not opened yet (`board: lane green`)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Runtime, App and Agent main are green by cause and stay green; recorded boundaries support the shipping tuple.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [39 green mains](../../../plans/39-green-mains/plan.md) | 17 | After owner decisions D14, D15 and its other open decisions; Runtime quarantine expires 1 Dec. | Plan `release/17/plan-39` in each affected repository; not yet cut, base `release/16/main`. |
| [91 agent main green](../../../plans/91-agent-main-green/plan.md) | 17 | After the coordinated move from Release 16; resume `release/16/plan-91` at `514499de`. | Agent `release/16/plan-91` at `514499de`; coordinate move before retargeting. |
| [50 recorded boundaries](../../../plans/50-recorded-boundaries/plan.md) | 17 | After owner decision D1. | Plan `release/17/plan-50` in each affected repository; not yet cut, base `release/16/main`. |

## Queue

Execution units are in [Plan 39](../../../plans/39-green-mains/tasks.md), [Plan 91](../../../plans/91-agent-main-green/tasks.md), [Plan 50](../../../plans/50-recorded-boundaries/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** hosted. The orchestrator coordinates complete plans and routine dispatch; managers and reviewers hold the technical judgments. Hosted fits their existing bounded cards.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); at most two units in flight per plan, first unit alone. Card missing work before dispatch.
- **Proof.** Managers prove tasks on the merged tree; the orchestrator runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** Managers run the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** Managers merge tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `green-orchestrator`.
- **Managers:** one per plan; each owns its task queue, task merges and reviews and has `board: lane green plan <PP>`.
- **Reviewer:** each manager starts an independent reviewer per review.
- **Advisor:** managers ask the orchestrator; cross-lane and release calls go to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Early work:** After this brief's go, work independent of unfinished Release 16 work may start. Until `release/17/main` exists, cut task and plan branches from `release/16/main`; merge `release/17/main` in when cut and repeat focused proof before landing (owner, 30 Nov 2026).
- **Green by cause:** Use per-test baselines and repair root causes; never weaken current-behaviour assertions. Include VibeComfy and launcher checks where they affect the shipping tuple (owner, 25 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plans 39 and 91 green by cause.
- **Slips first:** Plan 50.
- **Other lanes:** Coordinate Plan 91’s move before target-dependent dispatch or landing; preserve its branch, evidence, mailbox and rulings. Coordinate App save failures with dependable and execution-host failures with host.
- **CI:** Stagger with H3, host, dependable and green; at most two Agent CI runs across releases. Release 16’s critical path takes priority for CI, the Chrome lease and real machines until its cut.

## Owner only

- Plan 39’s D14, D15 and other open decisions, including any assertion or quarantine decision reserved in its inputs; Plan 50 D1.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/green.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
