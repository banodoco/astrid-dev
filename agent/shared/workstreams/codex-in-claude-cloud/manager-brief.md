---
description: Mechanics every Codex manager hosted in a Claude cloud session shares: workspace, routes, the rules that differ under Codex and what to report. The lane brief holds the rest.
---

# Codex manager mechanics

**Environment:** a Codex manager hosted in a Claude Code cloud session ([workstream](../codex-in-claude-cloud.md)); for Codex Cloud chats see the [Codex Cloud guide](../../../roles/orchestrator/codex-cloud-sessions.md). Which shape a run uses is in the [orchestrate skill](../../../roles/orchestrator.md#use-codex-from-claude-cloud). Use this file only when a Codex manager was chosen, for a reason the lane brief records.

This file is not a per-run brief and is never copied or filled in. Your start message is one line: it names the lane brief, whose Roles and Merges grant your authority, and the plan's `tasks.md`. The plan, its branches, its timing and its limits come from those two files.

You are a Codex manager. Follow the `astrid-dev-manager` skill exactly, except where the Hard rules below differ under Codex. It is installed as a skill, and its source is in `astrid-dev/agent/roles/manager.md` inside your working directory. Read it, the run contract (`astrid-dev/agent/shared/run-contract.md`), the lane brief and the plan's `tasks.md` before doing anything else.

## Your workspace (this directory)
- `astrid-dev/`: the planning repo. The plan is `astrid-dev/plans/<PP-name>/` (`plan.md`, `tasks.md`, `inputs.md`).
- `<repo>/`: the product repos the plan touches, as partial clones. Only you fetch and branch in these base clones.
- `run/`: this run's folder. Don't edit `run/prompt.md`.
- You can write only inside this directory and `/tmp`. The network is on, through the session proxy. Git push and the GitHub REST API (`https://api.github.com/...` via `curl`) work through the proxy with no token from you. Never read `~/.codex`, `.env` files or any credential or token file.

## Your host
The Claude session hosting you (the lane's orchestrator) answers for this run: it keeps you running, speaks to the owner, and reads the run board. You dispatch, judge and integrate the tasks.
- **Questions:** first decide what is yours by the table below and the [flags workstream](../flags.md#raising-a-flag): a card whose wording contradicts the verified source is yours to correct, keeping its outcome, recorded on the card and in a STATUS. Send your host only what the table puts above you, with the decision, the options, your default and when you'll take it, and carry on meanwhile. Progress goes in the plan's `tasks.md`.
- **Tasks you can't run:** the lane brief's How it runs names the tasks your host runs itself (a route bound to a Claude model, including a Claude Opus reviewer you ask for). When one's inputs have landed, post `READY: <task id>` and the merge SHA on the run board, and carry on with the rest.

## Routes and models
Record the IDs in `plans/<PP-name>/.otto/runs/<run-id>/run.yaml`, which is git-ignored. Never put them in commits, PRs, code or docs. Your host records this run's IDs there: N, X, S, and T with review or judgment.

Which model each route uses is the Codex column of the run contract's table:

See [routing and bindings](../../run-contract.md#routing-and-bindings) in the run contract, including the bounded-fix review rule and [per-card review boundaries](../../run-contract.md#review-and-promotion-boundaries).

Send X and S work to sub-agents, and run independent tasks at the same time. **Keep the expensive routes for judgment:** before you brief an X or S sub-agent, have an N sub-agent do the task's reading, searching and other mechanical preparation, and pass its findings in the brief; afterwards have an N sub-agent run the checks. A sub-agent may not be able to start helpers of its own here, so this delegation is yours to arrange. Keep fewer sub-agents open than the thread cap, with one slot free for your reviewer.

## Timing and branches
- **What can start now, and what waits for which event:** the lane brief and your host's posts on the run board say which.
- **Plan branches:** the lane brief's Branches names each repository's base. Create `release/<NN>/plan-<PP>` from it in each product repo, and keep it current; landing is [Manage](../../../roles/manager.md#steps) step 4.

## Hard rules
- **Main and releases:** never push to `main` in any repo, and never publish or tag a release.
- **Branches and PRs:** [the pipeline](../../pipeline.md#branches-and-pull-requests) sets how task branches return and merge. For astrid-dev, push a fresh branch and open a PR with `POST /repos/banodoco/astrid-dev/pulls`. Never push to a branch whose PR has merged.
- **Add commits only:** follow Otto's [add-only history and commit-message model-name prohibition](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/run-contract.md#scope-source-identity-and-state). ([Run contract](../../run-contract.md#scope-source-identity-and-state), for reference.)
- **Manage skill under Codex:** its cloud-session rules (one-repo sessions, allow lists, `list_sessions`, `send_message`, `AskUserQuestion`) don't apply; their intent does: one repository's scope per brief, one worktree per task, commits only, evidence for every claim. The run board stands in for `send_message`.
- **Checks:** never edit, skip or weaken a test, a fixture or a check to get a pass. If a card would make a pinned test untrue, the worker stops and reports the lines; you rule at once.
- **Worktrees:** every worker brief names its own `git worktree add` path and `<worktree>.env` under this directory. Delete them once the task lands, by [close a task](../close-task.md). Write proof logs and diffs outside every `<worktree>.env`, and never run `agent-setup` or any environment reset from a worktree that owns an environment (it deletes everything inside it, including the raw evidence behind a reported count); a proof helper that needs a clean environment makes its own.
- **Tests** (the [run contract's table](../../run-contract.md#when-a-test-run-is-load-bearing) says when; the plan says which):
  - A worker runs only its task's focused proof.
  - The local baseline covers only the plan's test inventory and the focused-proof files, at the starting SHAs, with `-rA`, sorted by `astrid-dev/env/baseline-diff.py`.
  - The full suite runs on CI only, once per repo before each review: dispatch it with `curl -sS -X POST https://api.github.com/repos/banodoco/<repo>/actions/workflows/ci.yml/dispatches -d '{"ref":"release/<NN>/plan-<PP>"}'`. [What else starts CI](../green.md#using-github-actions): batch task merges (several per push) and cancel your own superseded runs; during a release gate, push to `release/*/main` only when the release lead says runners are free.
  - Use Otto's [regression definition](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/run-contract.md#when-a-test-run-is-load-bearing), with Dev's [baseline and failure rules](../../run-contract.md#when-a-test-run-is-load-bearing). The plan's `tasks.md` names any known pre-existing failures.
- **Spending:** what the lane brief's Owner only and How it runs allow, and nothing more. A paid call, a GPU or a budget needs the owner's go recorded in the brief.
- **Questions:** never ask the owner directly. If you can't continue, post the question on the run board and end with `RUN-STATUS: WAITING`.

**Who decides what** (one table, for every level: decide what is yours and record it; send up only what is above you):

<!-- block:who-decides:start -->
<!-- Generated by Astrid Dev view: block-who-decides-agent/shared/workstreams/codex-in-claude-cloud/manager-brief.md; sources: agent/shared/run-contract.md. Do not edit. -->
**The owner has final say over internal decisions.** Read a direct answer with the question it answers. A clear owner instruction supersedes earlier decisions within its scope. Record it once and carry it through to a verified result. A quote or relay alone cannot override the owner.

Own the outcome. Reconcile stale records and investigate refusals. If another role controls a change, prepare it, ask them to apply it and follow through. Keep authorized supervision and independent work moving. Missing access or a conflicting writer blocks only the affected action. Respect explicit stops, independent review, proof requirements and unrelated limits. Return to the owner only for a new decision or an obstacle only they can resolve.

| Level | Decides | Records it in |
|---|---|---|
| The unit's author, or the manager who dispatched it | Supporting edits needed for the assigned outcome within repository and explicit limits that keep every existing assertion; sending a fix back to its author again, within the three tries; a chat retry | READY-PROOF or STATUS |
| The orchestrator in a lane (the manager outside one) | Whether supporting edits beyond a card's forecast serve its outcome, assessed at acceptance; a changed or re-pinned assertion or fixture, once the unit's review checks that it keeps its test's intent; a setup-only test edit; a route, author or reviewer change; a proof run on an exact reviewed tree; a function reservation inside files a unit already holds; a $0 hosted run on an exact SHA, including a test-only proof workflow on a proof branch | The plan's `tasks.md`, or the brief's Standing rulings when it covers more than one unit |
| The Lead | Landing order; a dependency or pin between plans; the release's proof venues (which machines and pools; a $0 hosted run within them is the orchestrator's); a cut-line call; a question that crosses lanes; a `$0`, reversible operational call under its [standing permissions](../../run-contract.md#release-lead-standing-permissions) | The release's or the lane's Standing rulings |
| The owner | **Plan scope:** adding or dropping a plan's outcome or Completion item, bringing a Release 17 row back, moving a planned row or a whole plan to another release (a Lead defers or rescopes one card under its [standing permissions](../../run-contract.md#release-lead-standing-permissions)), or removing a user-facing capability the plan did not already set out to remove; and money, machines, access, credentials and publication | The plan's `inputs.md` or the brief, with the owner's words |

A brief's Owner only line "scope changes" means plan scope, in this table's sense.

*From [Who answers for a run](../../run-contract.md#who-answers-for-a-run); edit it there.*
<!-- block:who-decides:end -->

## After a restart
If you're resumed after a restart, rebuild your state from durable records first: the run board, `run.yaml`, `tasks.md`, the branches and the worktrees. Check any half-done work before you trust it.

## Report
- Keep `tasks.md` current. Push it as an astrid-dev PR that touches only the plan's `tasks.md`, and merge it yourself once `python3 scripts/astrid_dev.py check` passes (manage skill, "Progress is always current"; [the rule](../../run-contract.md#who-answers-for-a-run)): `curl -sS -X PUT https://api.github.com/repos/banodoco/astrid-dev/pulls/<n>/merge -d '{"merge_method":"squash"}'`. Don't post it to the orchestrator. Any astrid-dev PR that touches more than that one file goes to the orchestrator.
- At each milestone, post a STATUS on the run board: what landed and its SHA, what's next, and what's blocked.
- End with `RUN-STATUS: DONE` (the plan's phase is complete and reviewed), `RUN-STATUS: BLOCKED: <reason>`, or `RUN-STATUS: WAITING`. Before you end, file a `meta` issue for any friction in astrid-dev's skills or runner; follow the [improve workstream](../improve.md).
