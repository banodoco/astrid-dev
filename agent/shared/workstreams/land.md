---
description: Get your own change into astrid-dev main and leave no pull request behind. Planning PRs merge automatically once checks pass; everything else is merged, closed or handed to the owner before the session ends.
skill: true
---

# Land a change in astrid-dev

## When to use

Whenever you open a pull request against astrid-dev `main` for your own work: a plan, task or record update, evidence, a release brief, a docs fix, or a change to `agent/`, `scripts/` or `templates/`. Someone else's pull request goes through [Merge](merge.md). Product repositories land through their release branches, continuously ([Release](release.md#land-continuously)).

## Outcome

Your change is on `main`, or its pull request has a single clear next step that someone owns. Nothing you opened is left waiting with nobody to pick it up.

## Inputs

Your branch, the change's plan or issue, and the PR's required checks: `documentation` and `vision-consumer-contract`.

## Procedure

### Merging is automatic for planning content

A pull request **merges itself** once its required checks pass, when all of these hold:
- it is not a draft;
- its author has write access to the repository;
- every changed path is under `plans/`, `releases/`, `vision/` or `docs/`, or is `strategy.md` or `README.md`;
- it has no `hold` label, and its description does not contain `Owner decision needed`;
- if it edits `releases/<N>.md`, it does not change `## Included plans`, a plan line in that list, `**Kind:**` or `**State:**`, and it does not rename a release brief.

The [planning auto-merge workflow](../../../.github/workflows/auto-merge.yml) applies these rules using [`scripts/auto_merge.py`](../../../scripts/auto_merge.py), and enables a squash merge. Required checks still gate it.

So for planning content: **open it ready for review, not as a draft, and don't merge it by hand.** It lands within minutes of going green.

The workflow evaluates a pull request when it is opened, pushed to, edited, labelled, or marked ready. A PR opened before a rule changed needs one of those events (an edit to its description is enough) before it is evaluated again.

### Everything else is merged deliberately

A change outside those paths, such as `agent/`, `scripts/`, `templates/`, `.github/` or `env/`, never auto-merges. Neither does a release-scope change. Whoever has the authority merges it once its checks are green on its current head:
- your own task's change: you, when the [run contract](../run-contract.md#who-answers-for-a-run) gives you that authority;
- a change to a role, workstream, check or template: [Improve](improve.md) governs it;
- release scope (`## Included plans`, `Kind`, `State`): the owner, with `Owner decision needed` in the description.

### Holding a change on purpose

To stop a planning PR merging, add the `hold` label, or put `Owner decision needed` on its own line in the description, followed by the decision needed. Removing the label or the line lets it merge again. Do not use a draft for this: a draft is invisible as a request and nobody picks it up.

### Record plan completion

After the authorized plan PR has actually merged into its recorded landing branch in each repository, and every card and required review is closed, the accountable manager outside a lane or the lane orchestrator runs `plan complete` (see [workflow commands](../../../docs/workflow-transitions.md)). The recorded landing branch is `main` in astrid-dev, whose `release/<N>/main` rows reserve names only, and `release/<N>/main` in a product repository with release branches; a plan PR merged into `main` before that branch was cut also counts, when the release's recorded Cut at contains its merge commit. A product repository that merged its plan branch straight into `release/<N>/main` records no plan PR: its recorded plan tip already on that branch is the evidence. It records `Status: done`, links the merged PR evidence, refreshes the catalog, posts closing STATUS and closes the plan board. The Lead ensures this is done by the accountable role, not by a worker or reviewer. It does not merge PRs, run qualification or grant publication authority. A release-less dev-only project keeps its existing authorized completion record path; the shipped command requires release placement.

### Leave nothing behind

Before your session ends, every pull request you opened is in one of these states:
1. **merged**, or set to merge automatically;
2. **closed**, with a one-line comment saying why and what replaced it;
3. **waiting on the owner**, with `Owner decision needed` and the exact question.

A PR left open with no owner is how astrid-dev reached 72 open PRs in November 2026 ([cleanup record](../../../docs/handoffs/2026-11-30-open-pr-cleanup.md)).

### What goes in a pull request

- **One change per PR, landed soon.** `main` takes over a hundred merges a day. A PR left open for a day is hundreds of commits behind and starts to conflict.
- **Replace, then close.** When you redo work in a new PR, close the old one in the same step and link the new one. Never leave two versions of the same change open.
- **Evidence goes on `main`.** Commit reports, receipts and run summaries into the plan's or release's `evidence/` folder through a planning PR, which lands automatically. Don't keep a report on a draft PR as storage.
- **Raw data stays out of git.** Raw profiles, traces and large logs (anything over about 1 MB, or thousands of files) are not committed. Land the run's `README.md` or summary, and link the full output at a commit or in external storage.
- **Keep cited branches.** When you close a PR whose commits are linked from `main`, keep its branch.

### When a check fails

Fix the cause in your change. If a required check fails on `main` too, that is not your PR's fault. Re-run the failed job once. If it fails again, follow [Get to green](green.md) for that check, and say so on your PR. [Never weaken or skip a check](../run-contract.md#checks-and-failure-repair) to get a PR in.

## Completion

Your change is on `main`, or each PR you opened is set to merge automatically, closed with a reason, or waiting on the owner with the question written down.
