---
description: Submit a product or Astrid-dev implementation candidate with exact evidence and the existing review intake contract.
---

# Implementation review submission

## Submit work for review

A project can have **multiple PRs across Runtime, Agent, App and other repositories**. Each product PR links the project/task, states exact source/dependency revisions, describes the claim and actual checks, and names what remains unproven. Use the small [review submission](../../../../templates/product-pr/review.md) in a target product repo; the product repo’s own CI, reviewers, branch and release rules remain authoritative.

If the contributor needs an Astrid-dev PR to review a project handoff or implementation evidence, use [the implementation-review template](../../../../.github/PULL_REQUEST_TEMPLATE/implementation-review.md) (select it when creating the PR) and identify the canonical plan:

```text
Project: plans/NN-project-name/plan.md
Review request: implementation
```

**PR intake requires those two exact opening lines** (`Project:` and `Review request:`). The generic GitHub PR template doesn't infer a project or review request from checkboxes; add those lines explicitly or choose the matching template. Small bug PRs don't need them.

The low-permission [review-intake workflow](../../../../.github/workflows/review-intake.yml) checks the GitHub PR author against the **Owner line in the project's `plan.md` on live `main`**. A matching, non-draft request receives `needs-review` and an acknowledgement. Scope PRs are also queued when they add a new project's three files or change an existing project's `plan.md`. This means **accepted into the review queue**, **not approved**. Reviewers watch the [open queue](https://github.com/banodoco/astrid-dev/pulls?q=is%3Apr+is%3Aopen+label%3Aneeds-review). A label is not a reviewer assignment: a maintainer must take responsibility or request a reviewer through GitHub's normal review UI. This workflow does not run fork code, approve, merge or deploy.

**Independent review:** A fresh qualified reviewer examines actual diff and retained implementation, claims versus tests, first failures, negative cases, route provenance, dependencies and risks. They return concrete blocking findings or a justified acceptance with limitations. The contributor repairs the same failing cases on the new candidate. Human approval remains necessary for consequential changes, security, user data, migrations, costs and deployment under the product repositories’ policies. A CI pass or an agent’s advice alone does not override these authorities.

**Integration:** Freeze the intended target revisions and reuse unchanged proof only where justified. Separate green product PRs do not qualify a combined Runtime/Agent/App installation. The [release workstream](../release.md) governs cross-repository integration and separately authorized promotion.
