# Lane brief — host

**Lane:** host
**Releases:** 17, continuing in 18
**State:** prepared; deferred to the provisional Release 18 patch backlog, no new launch until the owner scopes and authorizes it (owner, 2 Dec 2026)
**Go:** Pending new Release 18 scope and owner launch; the earlier Release 17 go is superseded by the 2 December shipping cut.
**Orchestrator:** Codex-app thread on the owner's computer, route S, signing `host-orchestrator`; session identity recorded at launch
**Reviewer:** each manager starts an independent reviewer at the plan’s declared review rows by the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane host`](https://github.com/banodoco/astrid-dev/issues/2427)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Guard and characterize the execution host, then make a measured extraction without changing behavior; use that evidence to bound Plan 83 and make Three.js a repeatable pack.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [13 execution host refactor](../../../plans/13-execution-host-refactor/plan.md) | 18 | Refreshed map and characterization alongside Plan 83 tracks and Plan 11 baseline, per the owner's partial-completion ruling; | Plan `release/18/plan-13` in each affected repository; not yet cut, base per the [Early work ruling](../../18.md#rulings). |
| [83 execution host in modules](../../../plans/83-execution-host-in-modules/plan.md) | 18 | EX-4 → EX-5 and EX-6 → EX-7 as two tracks alongside Plan 13 and Plan 11 baseline; EX-8, RS2 and EX-9 are Release 18 unless the lane is ahead; EX-8 after Plan 38 custody rows 38-12/13 and EX-9 after RS2. | Plan `release/18/plan-83` in each affected repository; not yet cut, base per the [Early work ruling](../../18.md#rulings). |
| [11 Three.js as a pack](../../../plans/11-threejs-pack/plan.md) | 18 | R17-0 and step 0 baseline and installed-renderer check, then step 1 contract; steps 0–4 are in scope, and step 5 only if step 0 confirms an installed pack can run a renderer; packaging joins Plan 93 default-pack delivery and App projection before claiming installed parity | `release/18/plan-11` in affected repositories; early base per [release ruling](../../18.md#rulings) |

On lane launch, split into sibling modules now, preserving the `-m` entry point, patched lookups, class identity and source-closure measurement; Plan 38's and Plan 66's functions are reserved until they land in Release 16 ([Shared execution host ruling](../../17.md#rulings)).

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-host.md) to Plans 13 and 83, and rewrite Plan 11 cards to its locked scope; re-base and update stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 13](../../../plans/13-execution-host-refactor/tasks.md), [Plan 83](../../../plans/83-execution-host-in-modules/tasks.md), [Plan 11](../../../plans/11-threejs-pack/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

Plan 13’s Release 15 slice landed: the map and characterization, growth guard, first leaf extraction and EX-3 estimate, with eight review repairs. It reduced the host from 18,888 to 18,446 lines; exact plan-head full CI was cancelled. Only a small part is done: write the remaining Release 17 rows before dispatch, refresh the map and safety net alongside the next measured move. Do not repeat the landed extraction; remaining modular decomposition is Plan 83.

## How it runs

**Option:** chatgpt. A Codex-app orchestrator on the owner's computer supervises one Codex-app manager per plan, proves each plan, accepts plans and reports; each manager runs ChatGPT chats. Follow [How it runs](../../../agent/roles/leader/lane-orchestrators.md#how-it-runs) and [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md).

- **Start.** Open the lane board and post STATUS. On lane launch, open `board: lane host plan <PP>` and post the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) there as `LAUNCH r17-p<PP>-manager`, with review rows and limits filled in. The owner pastes it into a new Codex-app thread on their computer. Each manager starts on lane launch and works every unit whose own gates are met.
- **Dispatch.** Each manager opens one fresh ChatGPT chat per task in its route mode. First R17-0, then work every eligible unit with one writer per shared function, including Plan 11. The orchestrator sequences Plans 13, 83 and 11 by function reservation in `generic_host.py` and the Remotion runtime under the [shared execution host ruling](../../17.md#rulings). Card missing work before dispatch.
- **Chrome.** Follow the [shared lease](../../../agent/shared/workstreams/codex-app.md#share-chrome): lease briefly, release after use; if busy, wait five minutes and retry. Hold only for a real dependency, a same-branch collision or an owner decision.
- **Fallback.** Codex only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; the post names the exception.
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

- **Deferred (owner, 2 Dec 2026):** This is preserved planning material for Release 18 or its later split, not current dispatch authority. No new Release 17 work or landing from this lane. Retain existing branches, proofs, reservation history and boards. Release 17's Lead handles only bounded shipping blockers, required checks and expiring quarantines. Reconcile this brief, branch destinations, cut lines, timing and proofs before any later launch.

- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plan 83 EX-4, the next measured extraction.
- **Slips first:** Plan 83 beyond EX-7.
- **Other lanes:** Plan 66's custody merge (Agent `8ed2842a`) changed `_run_task_impl`. Coordinate with the Lead under the [Shared execution host ruling](../../17.md#rulings); host-orchestrator keeps the function reservation list for Plans 13, 83 and 11 on its board.
- **Plan 18 coordination:** Plan 11’s clip contributions use the existing extension registry (sidecar files), the same style as Plan 18’s `timeline.operation` point.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- EX-3’s re-estimate is accepted; the work above starts on this brief’s go.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

**Held:** the launch text below is historical preparation; do not send it until the later release is scoped and the owner gives fresh go.

The owner pastes this line into a new Codex-app thread on their computer ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/host.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
