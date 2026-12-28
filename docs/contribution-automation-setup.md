# Maintainer setup for contribution automation

The [contributor workflow](contribution-workflow.md) is public and works without automation. This document is **operational setup for maintainers**, not another approval process.

## Security boundary

The contribution workflows have separate responsibilities:

| Workflow | Runs when | Permission | May do |
| --- | --- | --- | --- |
| [Review intake](../.github/workflows/review-intake.yml) | A PR opens or changes | `contents:read`, `pull-requests:write`, `issues:write` | Check an owner against the project's `plan.md` on live `main`; label a valid request `needs-review`; comment. **Never merge, approve or deploy.** |
| [Issue intake](../.github/workflows/issue-intake.yml) | An issue opens or is edited | `contents:read`, `issues:write` | Add the type label and `plan:`/`gap:` labels, nothing else; triage applies release candidate labels. |
| [Claim merger](../.github/workflows/claim-project.yml) | Unprivileged documentation CI succeeds on a PR | Dedicated repository-scoped GitHub App | Auto-merge **only** a validated change to the Owner line of a queued, unassigned project's `plan.md`. Never checkout or execute fork code. |
| [Planning auto-merge](../.github/workflows/auto-merge.yml) | A PR opens or changes | Dedicated repository-scoped GitHub App: `contents:write`, `pull-requests:write` | Enable squash auto-merge for eligible planning content; remove only this App's request when eligibility is lost. If the required checks were already green when the PR became eligible, squash-merge it directly, pinned to the inspected head. |
| [Records conflict resolver](../.github/workflows/records-conflicts.yml) | `main` changes | The planning auto-merge App: `contents:write`, `pull-requests:read` | Merge `main` into an eligible records-only PR (only project `tasks.md` and `inputs.md` files) whose conflicts are whole table rows whose cells the two sides did not change differently; push an ordinary merge commit. Anything else is left for a person. |

The merge bots are disabled by default. They cannot skip GitHub's first-time contributor CI approval. All use trusted `main` code; PR code and metadata are untrusted input.

## One-time configuration

1. **Protect `main` first.** In GitHub **Settings → Rules → Rulesets**, require pull requests, the Documentation integrity check and an independent human approval for ordinary changes. Restrict force pushes and direct pushes. Configure normal product-repository review rules separately. The claim script also refuses privileged merging unless the main branch reports `protected: true`.
2. **Create/install a dedicated GitHub App** scoped to `banodoco/astrid-dev` only, with **Contents: write**, **Pull requests: write**, and **Issues: write** (for claim confirmation). Allow this App a narrow *pull-request-only* bypass of the main review requirement. No broad personal access token or blanket organization bypass.
3. In repository **Settings → Secrets and variables → Actions**, set `CLAIM_BOT_APP_ID` (variable), `CLAIM_BOT_PRIVATE_KEY` (secret), and finally `CLAIM_AUTO_MERGE_ENABLED=true` (variable). Leave the last flag unset/false until the prior controls are tested. If your organization's rules cannot provide a PR-only bypass, keep auto-merge off and handle claim PRs manually.
4. **Assign review ownership.** The low-permission intake adds `needs-review` (creating it if missing). Have maintainers watch [the review queue](https://github.com/banodoco/astrid-dev/pulls?q=is%3Apr+is%3Aopen+label%3Aneeds-review), or configure GitHub's ordinary reviewer/CODEOWNERS mechanisms. A label is **a request**, not an assigned human or completed review.

These settings cannot be created merely by merging workflow files. GitHub repository administrators must configure the ruleset/App and verify their permissions.

## Planning auto-merge

Enable squash merging and auto-merge in repository settings, keeping required checks and reviews on `main`. Install a dedicated App on this repository with **Contents: write** and **Pull requests: write**, without protection bypass; set secret `AUTO_MERGE_PRIVATE_KEY`, then variable `AUTO_MERGE_APP_ID`. An empty App ID skips the job. The [records conflict resolver](../.github/workflows/records-conflicts.yml) and the [Otto pin bump](../.github/workflows/otto-pin-bump.yml) share this App, but only this workflow may enable auto-merge with it: the API's `auto_merge.enabled_by` Bot login identifies its requests, but cannot distinguish workflows sharing an App. Requests enabled by people or other identities are preserved. The App token lets merges trigger the `main` push workflows for generated views and vision publication; the default `GITHUB_TOKEN` would suppress them. Verify eligibility, holds, required-check gating and both push workflows before relying on it.

The planning workflow requires the author to have repository write or admin access. It checks the current repository permission because the App may not see private organization membership; a public repository's read permission is not sufficient. A GitHub App is not a repository collaborator, so its permission response is `none`; the pinned planning worker App is therefore trusted by identity instead — its exact login (`WORKER_APP_BOT_LOGIN`, default `astrid-worker-c954b8f9[bot]`) and numeric account id (`WORKER_APP_BOT_ID`, default `370383414`) must both match a same-repository pull request, or it is refused like any other bot. If authorization cannot be checked, the workflow refuses to enable auto-merge and attempts to cancel its own existing request. Permission changes do not themselves trigger this workflow, so review existing requests when access is revoked.

GitHub will not arm auto-merge on a pull request that is already mergeable. When eligibility arrives after the required checks passed (a body edit or a removed `hold` label), the workflow instead merges with `PUT /pulls/{n}/merge`, squash, pinned to the head it inspected, and only when every check required by the base branch's rules has succeeded on that exact commit. It reads checks with the job's read-only `GITHUB_TOKEN`.

Two records PRs that edit the same or adjacent rows of one project's `tasks.md` or `inputs.md` conflict. On each push to `main`, the [records conflict resolver](../.github/workflows/records-conflicts.yml) runs `scripts/records_conflicts.py sweep` with the same App: for an eligible same-repository PR whose every changed file is a project `tasks.md` or `inputs.md` and which GitHub reports as conflicted, it merges `main` into the PR branch when each conflict is a run of table rows. A row (keyed by the first word of the first cell) that both sides changed is merged cell by cell against the merge base: a cell changed on only one side takes that side, and a cell changed identically on both takes either. Each side keeps the rows it changed and the rows it added; a cell changed differently on both sides, prose, or both sides adding, removing or reordering rows in one conflict are refused. Locally, `python3 scripts/records_conflicts.py [--dry-run] resolve <pr>` does the same for one PR with your own credentials. The App only pushes here; it never enables auto-merge, so `auto_merge.enabled_by` still identifies the planning workflow.

Existing pull requests need a new pull request event, such as an edit, before the planning workflow evaluates them. Drafts remain ineligible until marked ready.

## Adversarial smoke test before enabling claim merges

From a second GitHub account, submit one owner-only claim PR from a fork against a queued unassigned project. Confirm that the merged `**Owner:**` line in the project's `plan.md` names the PR author, the source revision is correct, and the bot's reply links to the real plan. Then verify that *none* of the following can auto-merge:

- A claim for somebody else's `@handle`, or a blocked/active/already-owned project
- Two projects in one PR, an edited goal/status, any changed workflow/code or an extra file
- A stale PR after somebody else claims the **same project** or changes that project's `plan.md`. An edit to another project's `plan.md` should **not** invalidate the claim; GitHub's normal merge must preserve both changes.
- A PR whose CI failed or did not run, or a PR with changing head SHA
- A PR while `main` protection is absent

For review intake, confirm that a proposal with the required scope pack is labelled but **not** approved, and an owner's implementation/completion request is queued. The generic PR template must include explicit `Project:` and `Review request:` lines (or the contributor chooses a specialized template); check that an invalidated PR loses its `needs-review` label. A non-owner's attempt must not enter the owner-specific review queue. Repeat after editing the PR body.

Check the GitHub workflow logs, repository ruleset history and generated vision feed. Do not interpret local unit tests as a full live security verification.

## Failure and recovery

If protection, App credentials or GitHub Actions policies prevent claiming, the exact same owner-only PR can be merged by an authorized maintainer. No separate claim database is needed. If intake fails or a label isn't applied, the PR stays open for normal manual review; **nothing should be auto-approved because routing failed**. An existing label doesn't prove the current commit is qualified.

**Cross-repository scope:** the current `needs-review` automation runs on **Astrid-dev PRs**. Implementation PRs in Runtime, Agent, App or other product repositories use their own native GitHub review/branch protections and the [common review submission](../templates/product-pr/review.md). Do not mistake this single-repository workflow for product-wide automated review. A final Astrid-dev completion PR links the externally reviewed and integrated work.

Do not create a mandatory conversation issue for each project; [Issues](contribution-workflow.md#issues) says where questions go.
