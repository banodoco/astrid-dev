---
description: Scope every release before its plans start: the incoming Lead turns carried work, open issues, open PRs and research into the release page's outcome, plan list, order and qualification bar for the owner to accept.
skill: true
---

# Scope a release

## When to use

For every release, before any of its plans start. The **incoming Lead** owns it and sets the release up. Anyone may pre-scope earlier, by researching a question, drafting a proposal or running a [sense check](sense-check.md). The incoming Lead picks that work up rather than redoing it.

## Outcome

`releases/<N>.md` has an Intent saying what users get, a proposed Included plans list with one sentence per plan, an order with its critical path, and a draft [qualification bar](release-qualification.md#the-bar). The owner accepts the scope by approving the Included plans pull request, or sends it back. Every carried entry, open release issue and open pull request has a disposition.

## Inputs

- The served release, and the newest unpublished one.
- The page's **Moved in** table.
- Open issues labelled `release:<N>`, and friction logs from real runs.
- Open pull requests in astrid-dev and in every repository the release touches.
- The [plans catalog](../../../plans/index.md) and the [gaps](../../../vision/README.md).
- Any pre-scoping already on `main`.

## Procedure

1. **Start from what users have.** Name the served release and the newest unpublished one. Write in a few sentences what this release should give users that they don't have now. That is the page's Intent.
2. **Collect what is already asked for.** On taking over a release, check the Moved in table and run `python3 scripts/astrid_dev.py sync` before starting if the Carried section is absent or the table stale. Include each carried entry in this release's plan or ask the owner to move it on; resume from its `continue` ref and re-bind each plan's accountable owner to a live session or `unassigned`. Run the [pick-up steps](move-to-release.md#pick-up-work-in-the-next-release) on the Moved in table. Run [Triage](triage.md) on the release's open issues and frictions. Sort open pull requests as in [take stock of open pull requests](release.md#take-stock-of-open-pull-requests). A finding that doesn't belong in this release goes through [Follow-up](follow-up.md).
3. **Check each candidate plan against the source.** Is it still needed? What is already done, and what can be cut? Aim for the smallest release that gives the Intent. Prefer extending an existing plan to adding one ([Plan](plan.md) for anything new).
4. **Research what the records can't answer.** Give bounded questions to helpers on the [run contract's routes](../run-contract.md#routing-and-bindings). A question that needs an independent, strong read goes to a [research chat](../../roles/manager/chatgpt-chats.md#research-and-review-chats). Every report lands on `main` under `releases/<N>/evidence/scoping/` ([Land](land.md)). Scoping reads; it changes no product code.
5. **Order the work.** Name the real dependencies, the shared writers, the critical path, and what can run in parallel. Don't serialise work just to make room for a refactor. The lane grouping follows from this order ([lanes](../../roles/leader/lane-orchestrators.md#1-propose-two-or-three-groupings)).
6. **Sense check it.** Run a [sense check](sense-check.md) on the proposed page before the owner sees it. Fix each blocking finding, or tell the owner why not.
7. **Hand it to the owner.** Open one pull request that sets the Intent and the `## Included plans` list, with `Owner decision needed: accept Release <N> scope` in its description. Write the draft bar in `releases/<N>/qualification.md`. The release then runs from [step 1 of How a release runs](release.md#how-a-release-runs).

Scoping does not start a plan, cut a release or implementation branch, or publish anything. Accepting scope is the owner's decision.

## Completion

The owner has approved the Included plans pull request, or sent it back with reasons. Every carried entry, open `release:<N>` issue and open pull request has a disposition. Every research report is on `main`.
