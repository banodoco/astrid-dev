---
description: Contribute work already done outside a release (on a demo, a side branch or an old plan's branch) to a release as a miscellaneous release contribution, through an issue, a fix branch and the release's normal landing.
---

# Contribute work to a release (miscellaneous release contribution)

## When to use

When work exists before anyone placed it: you built it while doing something else, and now want it to ship. For a finding not yet worked on, use [follow-up](follow-up.md); for someone else's pull request, [merge](merge.md#where-a-pull-request-lands); for a planned row or plan changing release, [move to a release](move-to-release.md).

## Outcome

The work is named by one issue or plan task, placed in one release, sits on a branch whose name says what it belongs to, is visible on that release's board, and lands through the release's normal steps — integrated by the Release Lead, who takes custody as soon as it is pushed.

## Inputs

The finished commits and their proof, the release brief, its plan list, lanes and Branches table, and the open issues.

## Procedure

Find what it belongs to, move the commits to an honest branch, ask the Lead to place it, then hand its integration to the Lead, who lands it like any other fix.

## Completion

The issue or task links the branch and the proof, the Branches table has its row, the Lead's board has its request, and the pull request into `release/<N>/main` names the issue and shows, against its base, that it adds no failing test. Custody never returns to the contributor: every row ends `landed`, `carried` or `declined` in the release's standing contributions view ([`release contributions <N>`](release.md#track-release-contributions), which reads the Lead board: nothing is typed in twice).

Enter through [astrid-dev](../../start.md). Terms follow the [glossary](../glossary.md).

## Custody

Finished work is the contributor's to prove and the **Release Lead's to integrate**. Custody transfers the moment the contributor pushes the branch or pull request and adds one row to the release's standing contributions or sweep plan (or posts the REQUEST in step 3), and it never moves back: the Lead and the release's active `fixes` or `contributions` lane own landing it, and the contributor is not asked to merge the release branch or chase CI.

- **Clean and green.** When the row's pull request is green and its declared base has not moved, the Lead merges it directly, in the order the row declares — one pull request per repository, the one others depend on first — and as a **merge commit** (never a squash), so the SHAs the other repositories were proved against stay on `release/<N>/main`.
- **Moved base or red CI.** When `release/<N>/main` moved under the branch (a merge conflict) or CI is red, the Lead **does not hand the row back**. The Lead, or the `fixes` / `contributions` lane on the Lead's behalf, dispatches a worker on the row: merge `release/<N>/main` into the branch, resolve the conflict or the failing job by cause, re-run the branch's proof on the combined tree, and land it. Each attempt is recorded on the row's `Attempts` table, and custody stays with the Lead until the row is `landed`, `carried` or `declined`.
- **One home per release.** Every release names its standing contributions home — the REQUESTs on its Lead board, read by [`release contributions <N>`](release.md#track-release-contributions), or, when it runs a sweep, that sweep's [items board](../../../templates/project/sweep/) — on its first day, assigned to an active lane. The Lead's check-in advances and merges its open rows ([check-in](../../roles/leader/run-a-lead-check-in.md#gates-and-landings)).

## Steps

1. **Find what it belongs to.** Search as [follow-up step 1](follow-up.md#steps) does. If an included plan's own scope covers it, hand the commits to that plan's manager and stop: it lands on `release/<N>/plan-<PP>`. If a plan covers only part of it, keep the branch whole and ask the Lead in step 3 where that part lands. If it is structural enough to need a plan, file an `idea` issue. Otherwise file the issue the change answers, with the evidence and the check that proves it: a `bug` for a failure, an `observation` for something wrong, slow or awkward. A finished improvement is an `observation`, not an `idea`. Work that answers several issues takes one umbrella issue for the branch, plus a comment on each answered issue naming its commits, red test and what remains.
2. **Branch it honestly, locally.** Cut `release/<N>/<topic>` from `release/<N>/main` and merge your commits into it, unchanged: one combined branch per repository, however many issues it answers, so each repository lands once. Don't rebase: merging keeps every reviewed commit and needs no force-push ([commits only](../run-contract.md#scope-source-identity-and-state)). A branch named for another plan, such as `task/<P>/...`, says it is that plan's work; leave it unpushed or delete it. Prove it there: tests that fail without the change, plus the existing tests in the files it touched ([the pipeline](../pipeline.md#who-proves-what)). When the work spans repositories, run each side's tests against the other side's branch, and compare against the base with the same pairing: a base run against your own changed Runtime hides failures your branch caused. If `release/<N>/main` is not cut yet in that repository, keep the work where it is and record it on the issue until it is.
3. **Ask for it.** Finished is not placed: it is in a release only by the `release:<N>` label, set by the owner or the release Lead ([release step 5](release.md#how-a-release-runs)). Post one REQUEST to the Lead on the Lead's board ([where to post](../run-contract.md#coordination-boards-and-check-ins)): the issue, the branch, its proof, and the label it needs. It carries one fixed line per branch and repository, which is how `release contributions <N>` tracks it to landing:

   ```text
   contribution: <repository> <branch> <sha> issues: #a #b
   ```

   Post it with the command, which writes those lines and the mailbox header; the body file holds the proof and the label:

   ```sh
   python3 scripts/astrid_dev.py release contribution-request <N> --as <your mailbox name> --branch <repository>:<branch>:<sha>:<issues> [--branch …] --body <file>
   ```

   `<repository>` is `astrid-agent`, `astrid-runtime`, `astrid-app` or `VibeComfy` (or `agent`, `runtime`, `app`, `vibecomfy`), the branch is `release/<N>/<topic>`, and `<issues>` is comma-separated (`#3264,#3265`). `--dry-run` prints it without posting. A pull request from any other branch names the REQUEST's id in its body. The Lead rules on it within the hour: `task pulse` flags it `CONTRIBUTION UNPLACED` after that. An agent may set the label only when the owner asked it to; say so in the REQUEST, and the work counts as placed.
4. **Once it is placed,** push the branch; the REQUEST is its row, and a release whose home is a sweep plan records it on that plan's items board. In one pull request to `releases/<N>.md`, refresh the Issues block ([issues](release.md#pull-and-freeze-issues)) and add its Branches row (role `fix #<issue>`); the check refuses a row whose issue isn't listed. Open it even while Dev `main` is frozen; it merges after the freeze.
5. **The Lead lands it** by [release step 6](release.md#how-a-release-runs). From the push on, the Lead owns integration ([custody](#custody)): it merges `release/<N>/main` in whenever the branch moves (or has a worker do it on the row), re-runs the branch's proof on that combined tree, and lands the pull requests, one per repository, each body led with that step's comparison with its base. It opens the one others depend on first (usually the Runtime) and names it in the rest, merges it first and as a merge commit, not a squash, so the SHAs the other repositories were proved against stay on `release/<N>/main`. (The 2084 contribution taught these: one branch per repository, the Runtime first, a structured request and a ruling within the hour.)
