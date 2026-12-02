# Lane brief — green

**Lane:** green
**Releases:** 17, continuing in 18
**State:** prepared; deferred to the provisional Release 18 patch backlog, no new launch until the owner scopes and authorizes it (owner, 2 Dec 2026)
**Go:** Pending new Release 18 scope and owner launch; the earlier Release 17 go is superseded by the 2 December shipping cut.
**Orchestrator:** Codex-app thread on the owner's computer, route X, signing `green-orchestrator`; session identity recorded at launch
**Reviewer:** each manager starts an independent reviewer at the plan’s declared review rows by the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane green`](https://github.com/banodoco/astrid-dev/issues/2426)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Runtime, App and Agent main are green by cause and stay green; recorded boundaries support the shipping tuple.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [39 green mains](../../../plans/39-green-mains/plan.md) | 18 | After the hold, GM-Q under D14 and D15; coordinate any urgent served-branch maintenance with the Release 16 Lead: the Runtime's nine quarantine entries expire 1 Dec on served `main` and `release/15/main` (12 Dec on `release/16/main`), the App's four on 8 Dec; reconcile the App ledger with Plan 79 LM-4 before changing it. GM-0 next, then GM-2 and GM-4 in parallel on the owner's go and CI room; GM-5 after GM-3/4. Merge forward the Release 16 Qualifier's App `test.yml` JSON reporter before writing another adapter. Re-base the cards to Release 17 first. | Plan `release/18/plan-39` in each affected repository; not yet cut, base per the [Early work ruling](../../18.md#rulings). |
| [91 agent main green](../../../plans/91-agent-main-green/plan.md) | 18 | Preserve draft astrid-agent#618 (AG-1); carry the owner’s STOP lift into mailbox #1826 and complete the Lead’s target handover before target-dependent dispatch. Independent repairs may proceed; full Agent CI after Release 16 is announced. | Agent continued branch: follow the [Continued branches ruling](../../18.md#rulings). |
| [50 recorded boundaries](../../../plans/50-recorded-boundaries/plan.md) | 18 | Offline fixtures under the refreshed Release 17 D1. | Plan `release/18/plan-50` in each affected repository; not yet cut, base per the [Early work ruling](../../18.md#rulings). |
| [122 Release 17 friction sweep](../../../plans/122-release-17-friction-sweep/plan.md) | 18 | At lane launch after Release 16 is done; each item’s failing check first; stop at Release 17 freeze and route leftovers. | `release/18/plan-122` in astrid-dev and affected product repositories; not yet cut. |

## Queue

For Plans 39, 91 and 50, first unit R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-green.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Sweep execution units are in [Plan 122’s board](../../../plans/122-release-17-friction-sweep/items.md); its manager is `r17-p122-manager`.

Execution units are in [Plan 39](../../../plans/39-green-mains/tasks.md), [Plan 91](../../../plans/91-agent-main-green/tasks.md), [Plan 50](../../../plans/50-recorded-boundaries/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** chatgpt. A Codex-app orchestrator on the owner's computer supervises one Codex-app manager per plan, proves each plan, accepts plans and reports; each manager runs ChatGPT chats. Follow [How it runs](../../../agent/roles/leader/lane-orchestrators.md#how-it-runs) and [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md).

- **Start.** Open the lane board and post STATUS. On lane launch, open `board: lane green plan <PP>` and post the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) there as `LAUNCH r17-p<PP>-manager`, with review rows and limits filled in. The owner pastes it into a new Codex-app thread on their computer. Each manager starts on lane launch and works every unit whose own gates are met.
- **Dispatch.** Each manager opens one fresh ChatGPT chat per task in its route mode. First R17-0 for the carried plans; for Plan 122 reconcile intake and establish each red check first. Retain one writer per shared function. Card missing work before dispatch.
- **Chrome.** Follow the [shared lease](../../../agent/shared/workstreams/codex-app.md#share-chrome): lease briefly, release after use; if busy, wait five minutes and retry. Hold only for a real dependency, a same-branch collision or an owner decision.
- **Fallback.** Codex only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; the post names the exception.
- **Proof.** Chats prove their cards; managers prove the merged tree by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). The orchestrator runs full plan proof on the appropriate machine. Preserve all assertions and release capacity limits.
- **Reviews.** Managers run only the plan's declared review rows, preserving their limits, consumed rounds and reviewed candidate: ChatGPT Pro first, then Codex Astra at highest effort; follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for the route order.
- **Merges.** Managers merge proved tasks to plan branches by the pipeline. The orchestrator accepts plans and opens plan PRs; the Lead merges them into `release/17/main` when it exists.
- **Check-ins.** Managers and orchestrator post hourly STATUS on their boards under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Roles

- **Orchestrator:** accountable for the lane; signs `green-orchestrator`.
- **Managers:** one Codex-app `r17-p<PP>-manager` per plan runs its queue, task merges and reviews; each signs its name and uses its own plan board.
- **Reviewer:** independent of the work reviewed; started by the manager at each declared review row.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **Deferred (owner, 2 Dec 2026):** This is preserved planning material for Release 18 or its later split, not current dispatch authority. No new Release 17 work or landing from this lane. Retain existing branches, proofs, reservation history and boards. Release 17's Lead handles only bounded shipping blockers, required checks and expiring quarantines. Reconcile this brief, branch destinations, cut lines, timing and proofs before any later launch.

- **Early work:** All Release 17 work is held until Release 16 is done. Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)
- **Install and rollback evidence:** Follow the [release ruling](../../17.md#rulings) before affected pruning. (Lead, 30 Nov 2026)
- **Green by cause:** Use per-test baselines and repair root causes; never weaken current-behaviour assertions. Include VibeComfy and launcher checks where they affect the shipping tuple (owner, 25 Nov 2026).

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** Plans 39 and 91 green by cause.
- **Slips first:** Plan 50; Plan 122 stops at freeze and does not gate qualification.
- **Other lanes:** Plan 91 AG-A8, AG-B7 and AG-B10 supply failing selectors and verify the joined result; saving’s Plan 121 owns the commit-contract repairs in `sync.py` failure handling and `_commit_patch.py` inverse images. Reserve only overlapping functions. AG-B9 checks Plan 11’s rendering manifest and H3 imports before editing. Preserve evidence, mailbox and rulings; coordinate execution-host failures with host.
- **Saving coordination:** Run RN-4/5 refusal selectors on the joined Runtime after Plan 121 US-3.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- Plan 122: decide the `down` authority question in #2584 before any authority change.
- Plan 39’s other open decisions, including any assertion or quarantine decision reserved in its inputs.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

**Held:** the launch text below is historical preparation; do not send it until the later release is scoped and the owner gives fresh go.

The owner pastes this line into a new Codex-app thread on their computer ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/green.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
