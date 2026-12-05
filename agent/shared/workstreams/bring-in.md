---
description: Bring work already done outside a release (on a demo, a side branch or an old plan's branch) into a release, through an issue, a fix branch and the release's normal landing.
---

# Bring finished work into a release

## When to use

When work exists before anyone placed it: you built it while doing something else, and now want it to ship. For a finding not yet worked on, use [follow-up](follow-up.md); for someone else's pull request, [merge](merge.md#where-a-pull-request-lands); for a planned row or plan changing release, [move to a release](move-to-release.md).

## Outcome

The work is named by one issue or plan task, placed in one release, sits on a branch whose name says what it belongs to, is visible on that release's board, and lands through the release's normal steps.

## Inputs

The finished commits and their proof, the release brief, its plan list, lanes and Branches table, and the open issues.

## Procedure

Find what it belongs to, place it, move the commits to an honest branch, post it, and land it like any other fix.

## Completion

The issue or task links the branch and the proof, the Branches table has its row, the lane board has its line, and the pull request into `release/<N>/main` names the issue.

Enter through [astrid-dev](../../start.md). Terms follow the [glossary](../glossary.md).

## Steps

1. **Find what it belongs to.** Search as [follow-up step 1](follow-up.md#steps) does. If an included plan owns it (a sweep plan owns friction fixes), hand the commits to that plan's manager and stop: it lands on `release/<N>/plan-<PP>`. If it is structural enough to need a plan, file an `idea` issue. Otherwise file an issue with the evidence and the check that proves it.
2. **Place it.** It is in a release only by the `release:<N>` label, set by the owner or the release Lead ([release step 5](release.md#how-a-release-runs)). Finished is not placed.
3. **Branch it honestly.** Cut `release/<N>/<topic>` from `release/<N>/main` and merge your commits into it, unchanged. Don't rebase: merging keeps every reviewed commit and needs no force-push ([commits only](../run-contract.md#scope-source-identity-and-state)). Add its Branches row, role `fix #<issue>`. A branch named for another plan, such as `task/<P>/...`, says it is that plan's work; leave it unpushed or delete it. If `release/<N>/main` is not cut yet in that repository, keep the work where it is and record it on the issue until it is.
4. **Post it** on the board of the lane that owns that area: one line with the issue, the branch, its proof and "ready" or what it waits for. The lane's orchestrator and the Lead see it there.
5. **Land it** by [release step 6](release.md#how-a-release-runs): merge `release/<N>/main` in whenever it moves, re-run the proof on that combined tree, and open the pull request naming the issue. The Lead merges it.
