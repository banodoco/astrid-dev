# Lane brief — hardening

**Lane:** hardening
**Releases:** 17
**State:** prepared; the owner gave the go and holds the launch until they say it is time (owner, 30 Nov 2026); launch order green, host, hardening, a few hours apart
**Go:** given 30 Nov 2026 by the owner in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I'm happy to go with what you recommend"
**Orchestrator:** route S; `hardening-orchestrator`; session not started
**Reviewer:** the orchestrator starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** [`board: lane hardening`](https://github.com/banodoco/astrid-dev/issues/2428)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Safe install, update and save journeys preserve lived-in state and refuse harm. Workflow setup gives one approved, repeatable dependency plan.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [90 workflow setup exact plan](../../../plans/90-workflow-setup-exact-plan/plan.md) | 17 | WS-2 now on this brief’s go; builds on published Release 15 Plan 56. | Plan `release/17/plan-90` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | DS-1, DS-2, DS-3 and DS-4 start together on this brief's go; DS-3/4 share one outcome fixture with one writer. DS-6 after DS-3; DS-5 after DS-1/2/3. Follow the [Save path ruling](../../17.md#rulings). | Plan `release/17/plan-63` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | Map CE-FINAL selectors now on this brief’s go; final verdict after retained Release 17 rows and the installed tuple. | Plan `release/17/plan-04` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | IU-0/IU-1 now on this brief’s go; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-09` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | UR-16a/b, UR-17 and eligible LA rows now on this brief’s go; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-30` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [10 pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | PIN-0 and the engine investigation now on this brief’s go; PIN-1 consumes IU-1 recovery; PIN-3 needs PIN-2 and reviewed custody. Custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-10` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-hardening.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 90](../../../plans/90-workflow-setup-exact-plan/tasks.md), [Plan 63](../../../plans/63-dependable-saving/tasks.md), [Plan 04](../../../plans/04-concurrent-edits/tasks.md), [Plan 09](../../../plans/09-install-and-update-confidence/tasks.md), [Plan 30](../../../plans/30-update-everywhere/tasks.md), [Plan 10](../../../plans/10-pinokio-qualification/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** hosted. Under the hosted option, the orchestrator manages each plan itself and runs one Codex worker per card, as described in [lane-orchestrators.md "How it runs"](../../../agent/roles/leader/lane-orchestrators.md). The lane holds save semantics, lived-in state, rollback and landing order. Hosted fits the existing cards; the orchestrator cards the rest before dispatch.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); first unit alone, then the lane procedure's parallelism pass (one writer per shared function; up to four per repository). Card missing work before dispatch.
- **Proof.** The orchestrator proves tasks on the merged tree and runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** The orchestrator runs the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** The orchestrator merges tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `hardening-orchestrator`.
- **Managers:** the orchestrator holds the plan manager's duties for each plan, including its task queue, task merges and reviews.
- **Reviewer:** the orchestrator starts an independent reviewer per review.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Carried rows from Release 16:** Plan 29's rows Settings, Fully and A, Plan 31's rows O-1 to RL-3 and Plan 38's rows 38-02 to 38-14 stay in Release 16's dependable lane until Release 16's cut; at Release 17's open they are included in Release 17, handed over from `dependable-orchestrator` by the hand-over workstream, and added to this brief's Plans and order, resuming from each row's `continue` ref (owner, 30 Nov 2026).
- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)
- **38-08U:** Resume Runtime #133 together with its Agent half astrid-agent#697; prove the matched pair on one disposable systemd host. (Lead, 30 Nov 2026)
- **Real machines:** hardening-orchestrator keeps one booking table and batches one session per operating system; from the freeze Release 16’s Linux (LM-6/LM-R), attended GPU (qualification row 2e) and frozen tuple come first. (Lead, 30 Nov 2026)

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** No harm on supported install, update and save journeys.
- **Slips first:** Plan 10’s six OS/mode witnesses beyond Linux, then Plan 90.
- **Other lanes:** Plans 09, 30 and 10 coordinate custody work with Plan 38; Plan 63 precedes 04 on shared save semantics. Resume each carried row from its `continue` ref in the release’s Moved in table; use the hand-over workstream at cut.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- Plan 09’s Windows R0 choice for IU-7; Plan 38 D1 for 38-12. Real Windows, macOS, Linux and Pinokio machines belong to the owner.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
