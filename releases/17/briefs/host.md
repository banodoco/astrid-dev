# Lane brief — host

**Lane:** host
**Releases:** 17
**State:** prepared; the owner gave the go and holds the launch until they say it is time (owner, 30 Nov 2026); launch order green, host, hardening, a few hours apart
**Go:** given 30 Nov 2026 by the owner in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I'm happy to go with what you recommend"
**Orchestrator:** route S; `host-orchestrator`; session not started
**Reviewer:** each manager starts an independent reviewer at the plan’s declared review rows by the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane host`](https://github.com/banodoco/astrid-dev/issues/2427)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Guard and characterize the execution host, then make a measured extraction without changing behavior; use that evidence to bound Plan 83.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [13 execution host refactor](../../../plans/13-execution-host-refactor/plan.md) | 17 | Refreshed map and characterization tests alongside Plan 83, per the owner's partial-completion ruling; | Plan `release/17/plan-13` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [83 execution host in modules](../../../plans/83-execution-host-in-modules/plan.md) | 17 | EX-4 → EX-5 and EX-6 → EX-7 as two tracks; EX-8 after Plan 38 custody rows 38-12/13; EX-9 after RS2. | Plan `release/17/plan-83` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |

On this brief's go, split into sibling modules now, preserving the `-m` entry point, patched lookups, class identity and source-closure measurement; Plan 38's and Plan 66's functions are reserved until they land in Release 16 ([Shared execution host ruling](../../17.md#rulings)).

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-host.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 13](../../../plans/13-execution-host-refactor/tasks.md), [Plan 83](../../../plans/83-execution-host-in-modules/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

Plan 13’s Release 15 slice landed: the map and characterization, growth guard, first leaf extraction and EX-3 estimate, with eight review repairs. It reduced the host from 18,888 to 18,446 lines; exact plan-head full CI was cancelled. Only a small part is done: write the remaining Release 17 rows before dispatch, refresh the map and safety net alongside the next measured move. Do not repeat the landed extraction; remaining modular decomposition is Plan 83.

## How it runs

**Option:** chatgpt. The route-as-named Claude cloud orchestrator writes no code; it supervises, proves, merges records, accepts plans and reports. Follow [How it runs](../../../agent/roles/leader/lane-orchestrators.md#how-it-runs) and [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md).

- **Start.** Open the lane board and post STATUS. When each plan's Starts-when is met, open `board: lane host plan <PP>` and post the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) there as `LAUNCH r17-p<PP>-manager`, with review rows and limits filled in. The owner pastes it into a new Codex-app thread on their computer. Start only eligible managers to keep open threads few.
- **Dispatch.** Each manager opens one fresh ChatGPT chat per task in its route mode. First R17-0, then two extraction writers and one characterization writer, with one writer per shared function. Card missing work before dispatch.
- **Chrome.** Follow the [shared lease](../../../agent/shared/environments/codex-app.md#share-chrome): lease briefly, release after use; if busy, wait five minutes and retry. Hold only for a real dependency, a same-branch collision or an owner decision.
- **Fallback.** Codex only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; the post names the exception. The orchestrator hosts it by [Codex in Claude cloud](../../../agent/shared/environments/codex-in-claude-cloud.md).
- **Proof.** Chats prove their cards; managers prove the merged tree by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). The orchestrator runs full plan proof on the appropriate machine. Preserve all assertions and release capacity limits.
- **Reviews.** Managers run only the plan's declared review rows, preserving their limits, consumed rounds and reviewed candidate: ChatGPT Pro first, then Codex Astra at highest effort; follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for the route order.
- **Merges.** Managers merge proved tasks to plan branches by the pipeline. The orchestrator accepts plans and opens plan PRs; the Lead merges them into `release/17/main` when it exists.
- **Check-ins.** Managers and orchestrator post hourly STATUS on their boards under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `host-orchestrator`.
- **Managers:** one Codex-app `r17-p<PP>-manager` per plan runs its queue, task merges and reviews; each signs its name and uses its own plan board.
- **Reviewer:** independent of the work reviewed; started by the manager at each declared review row.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plan 83 EX-4, the next measured extraction.
- **Slips first:** Plan 83 beyond EX-7.
- **Other lanes:** Plan 66's custody merge (Agent `8ed2842a`) changed `_run_task_impl`. Coordinate with hardening and the Lead under the [Shared execution host ruling](../../17.md#rulings); host-orchestrator keeps the function reservation list on its board.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- EX-3’s re-estimate is accepted; the work above starts on this brief’s go.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/host.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
