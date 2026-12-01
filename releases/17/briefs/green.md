# Lane brief — green

**Lane:** green
**Releases:** 17
**State:** prepared; the owner gave the go and holds the launch until they say it is time (owner, 30 Nov 2026); launch order green, host, hardening, a few hours apart
**Go:** given 30 Nov 2026 by the owner in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I'm happy to go with what you recommend"
**Orchestrator:** route X; `green-orchestrator`; session not started
**Reviewer:** the orchestrator starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** [`board: lane green`](https://github.com/banodoco/astrid-dev/issues/2426)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Runtime, App and Agent main are green by cause and stay green; recorded boundaries support the shipping tuple.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [39 green mains](../../../plans/39-green-mains/plan.md) | 17 | GM-Q now under D14 and D15: the Runtime's nine quarantine entries expire 1 Dec on served `main` and `release/15/main` (12 Dec on `release/16/main`), the App's four on 8 Dec; served-branch maintenance goes through the Release 16 Lead; reconcile the App ledger with Plan 79 LM-4 before changing it. GM-0 next, then GM-2 and GM-4 in parallel on the owner's go and CI room; GM-5 after GM-3/4. Merge forward the Release 16 Qualifier's App `test.yml` JSON reporter before writing another adapter. Re-base the cards to Release 17 first. | Plan `release/17/plan-39` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [91 agent main green](../../../plans/91-agent-main-green/plan.md) | 17 | Resume draft astrid-agent#618 (AG-1) and independent repairs now that the owner has lifted its STOP (#1826); full Agent CI after Release 16 is published. | Agent continued branch: follow the [Continued branches ruling](../../17.md#rulings). |
| [50 recorded boundaries](../../../plans/50-recorded-boundaries/plan.md) | 17 | Offline fixtures under the refreshed Release 17 D1. | Plan `release/17/plan-50` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-green.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 39](../../../plans/39-green-mains/tasks.md), [Plan 91](../../../plans/91-agent-main-green/tasks.md), [Plan 50](../../../plans/50-recorded-boundaries/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** hosted. Under the hosted option, the orchestrator manages each plan itself and runs one Codex worker per card, as described in [lane-orchestrators.md "How it runs"](../../../agent/roles/leader/lane-orchestrators.md). The orchestrator coordinates complete plans and routine dispatch. Hosted fits the existing bounded cards.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); first unit alone, then the lane procedure's parallelism pass (one writer per shared function; up to four per repository). Card missing work before dispatch.
- **Proof.** The orchestrator proves tasks on the merged tree and runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** The orchestrator runs the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** The orchestrator merges tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `green-orchestrator`.
- **Managers:** the orchestrator holds the plan manager's duties for each plan, including its task queue, task merges and reviews.
- **Reviewer:** the orchestrator starts an independent reviewer per review.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)
- **Install and rollback evidence:** Follow the [release ruling](../../17.md#rulings) before affected pruning. (Lead, 30 Nov 2026)
- **Green by cause:** Use per-test baselines and repair root causes; never weaken current-behaviour assertions. Include VibeComfy and launcher checks where they affect the shipping tuple (owner, 25 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plans 39 and 91 green by cause.
- **Slips first:** Plan 50.
- **Other lanes:** Plan 91's coordinated move is the STOP lift by the owner or its orchestrator, the Lead's target handover and the continued-branch ruling; full Agent CI waits until Release 16 is published. Preserve evidence, mailbox and rulings. Coordinate App save failures with hardening and execution-host failures with host.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- Plan 39’s other open decisions, including any assertion or quarantine decision reserved in its inputs.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/green.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
