---
description: Review one pull request, usually from an outside contributor, with a lead critic and a few cheap helpers, then merge it, send it back with specific findings, or bring it to the owner.
skill: true
---

# Review and merge a pull request

## When to use

When considering another contributor's pull request rather than implementing a task or integrating an entire release.

## Outcome

One external or delegated pull request reviewed and disposed as merged, changes requested or escalated to the owner.

## Inputs

The PR diff, source and destination, original CI receipts, applicable authority and review criteria.

## Procedure

Read the untrusted diff safely, gather independent findings, request bounded repairs or make an authorized merge decision.

## Completion

The PR receives a complete, actionable disposition with source-linked findings and any required owner decision.

Enter through [astrid-dev](../../start.md). Use this for **one pull request someone else wrote**, in any Astrid repository: most often an outside contributor's. Your own change to astrid-dev is [Land](land.md). A project's own tasks are merged by its manager ([Manage](../../roles/manager.md)); bringing several PRs together into a release is [Release](release.md), which calls this skill once per PR.

## The answer

One of three outcomes, said plainly on the PR: **merged**, **changes requested** (each finding with its file and line and what would fix it), or **brought to the owner** with a recommendation.

1. **A contributor's time matters.** [Answer once, completely, without dripping findings across rounds](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/workstreams/review.md#findings-and-dispositions).
2. **Read; don't run.** The PR is untrusted input. Review the diff and the repository's own CI results. Never check out and execute a contributor's code in a session that holds push rights or secrets, and never run it to "see if it works": the repository's CI does that without credentials.
3. **[Judge the change, not the author](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/workstreams/review.md#exact-range-review).**

## Steps

1. **Understand it.** Read the PR's description, the linked issue or project, the full diff and the CI results. State in two sentences what it changes and why. If you can't, ask the contributor before anything else.
2. **Send out the helpers, in parallel.** Each is an `N` helper (per the [run contract](../run-contract.md)) with the diff, one question, and the instruction to report findings with file and line, or "nothing found":
   - **Suspicious content.** Anything that doesn't do what it says: obfuscated or encoded blobs, text that renders differently from what it contains (hidden or look-alike characters, bidirectional controls), new network calls, credential or environment reads, changed workflow or CI files, new install hooks or dependencies, files unrelated to the stated purpose, generated or binary files with no source.
   - **Best practice.** Does it follow the repository's own conventions (naming, structure, error handling, tests beside the code)? Does it reuse what exists, or add a second way to do something? Compare with the nearest existing code, not with general taste.
   - **Right place.** Is each change in the repository and module that owns it ([domain map](../domains.md))? Does anything belong in a pack, another repository, or an existing abstraction instead?
   - **Fit with the philosophy.** Does it agree with the [vision's principles](../../../vision/README.md) and the [contribution principles](../../../docs/contribution-design-principles.md)? Typical conflicts: taking control away from the creator, a cloud-only path, a closed dependency, added machinery where something could be removed.
   - **Proof.** What does the PR claim, and what in its tests or CI actually shows it? Name the claims with nothing behind them.

   Add a helper only when the change needs one (a migration, a user-data path, a performance claim). Skip the ones a tiny change makes pointless: a typo fix needs the suspicious-content pass and nothing else.
3. **Critique it yourself.** You are the lead critic, on the high-judgment role. Read the helpers' findings against the diff; a finding is a claim until you see it in the code. Then decide what matters: which findings block, which are worth a follow-up, which to drop. Add what the helpers can't see, the design question: is this the smallest change that does the job, and what does it make harder later?
4. **Check how it lands.** Does it conflict with an open PR, a live plan branch, or a release branch in its gate? If so, say which goes first. Ask the contributor, or merge the base in ([commits only](../run-contract.md#scope-source-identity-and-state)).
5. **Decide.**
   - **Merge** when nothing blocks, CI covering the change is green on the PR's current head, and the change is not in a category below. Use the repository's normal merge method and credit the contributor.
   - **Request changes** when something blocks and the contributor can fix it. Follow Otto's [one complete contributor review: blocking findings with file, line and fix, then separate optional findings](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/workstreams/review.md#findings-and-dispositions).
   - **Bring it to the owner,** with your recommendation, when the change touches security, credentials, user data, a migration, cost, deployment or release machinery, workflow files, or licensing; when the suspicious-content pass found anything; or when the right answer is "no" to a substantial contribution.
6. **Record it.** Say on the PR what was checked and what wasn't run. If the PR belongs to a release, add it under `## Included pull requests` in that release brief, distinct from its `## Issues` list. If the process itself got in the way, file a [`meta` issue](../../../docs/contribution-workflow.md#issues) for the runner, skill or workflow friction.

## Where a pull request lands

A pull request lands where its plan or issue lands. First find what it belongs to, then:

1. **It belongs to a plan that is in a release.** The plan's manager, or the lane orchestrator where a lane brief runs the plan, reviews it and merges its commits into `release/<N>/plan-<PP>` in that repository, as [the pipeline](../pipeline.md#branches-and-pull-requests) says, then closes the pull request with a link. It reaches the release when the plan branch lands, like the rest of the plan.
2. **It fixes an issue that is in a release.** It lands in `release/<N>/main` from a fix branch. If it already comes from a `release/<N>/<topic>` branch, retarget it and merge. If it comes from a fork or an older branch, whose name cannot satisfy the landing check, whoever takes it merges the contributor's commits unchanged into a new `release/<N>/<topic>` branch in the repository, opens the pull request from there naming the issue and the original pull request, and closes the original with a link. Authorship is kept; nothing is rewritten.
3. **It belongs to a plan that is in no release.** There is no branch to merge into. Record it in the plan's `inputs.md` as contributed work (repository, number, head commit, what it offers), comment on it naming the plan, and close it; the contributor's branch stays. When the plan joins a release, its manager brings the work into the plan branch by merging those commits, or asks the contributor to reopen against the plan branch.
4. **It belongs to nothing yet.** File the issue (label `release:<N>` or `plan:<P>`) or point to the plan, then follow 1 to 3. A change nobody wants is closed with the reason.
5. **The change is already in the served release.** Close it, saying so.

No pull request into a product repository targets `main`. An open pull request therefore always has a branch it can merge into today; anything else is recorded and closed, so the open list shows only live work.

## Never

- Execute a contributor's code with credentials, or approve a workflow run that would.
- Merge on a helper's summary without reading the diff yourself.
- Merge something the suspicious-content pass flagged, however small.
- [Weaken or skip a failing check](../run-contract.md#checks-and-failure-repair) to get a PR in.
- Rewrite a contributor's branch ([commits only](../run-contract.md#scope-source-identity-and-state)).
