---
description: Claim an existing unassigned project and preserve the separate scope, activation and handoff authorities.
---

# Claim an existing project

## When to use

When a contributor wants to own an existing queued, unassigned project not listed in a running lane.

## Outcome

A reviewed owner-only claim or a clear refusal; no execution authority is inferred.

## Inputs

The live project record, existing accepted scope, waiting-on dependencies, and owner or maintainer authority.

## Procedure

Check eligibility, submit the owner-only PR, then independently check whether scope and run authority exist. Use the exact steps below.

## Completion

The claim is merged or refused, and any start or handoff has its own reviewed authority.

## Claim a project

1. Find an existing `queued`, `Unassigned` [catalog project](../../../plans/index.md), read its `plan.md`/`inputs.md`/`tasks.md`, and check blockers.
2. In a clone (fork if needed), open that project's `plans/<id>/plan.md` and change **only its Owner line** from `**Owner:** Unassigned` to `**Owner:** @GitHubUsername`, with your own username. Change nothing else; the catalog refreshes itself on `main` after merge. Open a PR using [the claim template](../../../.github/PULL_REQUEST_TEMPLATE/claim.md).
3. The claim bot merges the PR once CI passes, where a maintainer has turned it on; otherwise a maintainer merges it. If two people compete, the second claim conflicts on the same Owner line and is not merged.
4. **This is ownership only.** It neither changes status to `active` nor accepts unresolved scope, grants code execution, incurs cost, or permits release. Honor the project’s accepted scope and its existing authority and stop controls (the repository’s pause and stop instructions: a paused status, or a plan or brief that says stop).

No extra registration service, OAuth application for contributors or duplicate owner record.

### After claiming: start, pause or hand back

1. Check the project's `Waiting on` field, `inputs.md` planning decision and existing run controls. If the scope is already accepted **and** a specific authorized start is recorded, follow it; do not request the same approval again.
2. If scope is unresolved, open a [scope-review PR](../../../.github/PULL_REQUEST_TEMPLATE/project-scope.md) against the *existing* project. If the scope is settled but execution authority is missing, ask the maintainer in a [question issue](https://github.com/banodoco/astrid-dev/issues/new?template=question.yml) for an explicit go specifying the task, permitted environment/cost and destination. Record that decision in the existing project/run context and, when authorized, use an ordinary reviewed PR that changes the `**Status:**` line in its `plan.md` to `active`. **Claiming alone never activates work.**
3. If you cannot continue, preserve your work, open PRs and blockers. For a **non-active** project, submit a small reviewed PR changing your own `@handle` to `Unassigned`. For an **active** project, first arrange a reviewed handoff to another owner or a reviewed transition to `paused` alongside release; CI doesn't permit an active project without an owner. None of these are auto-claims. Don't rewrite project history.

No lease timer or separate ownership system. The `**Owner:**` line in each plan's `plan.md` is authoritative, and normal GitHub history records claims and handoffs.
