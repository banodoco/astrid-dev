---
description: Submit one completion PR from the exact integrated candidate and existing completion assessment contract.
---

# Project completion submission

## Submit a completed project

Once the required product changes are integrated into their intended destinations and the **combined result** has been qualified, the project owner (its accountable agent: the lane orchestrator in a lane, otherwise its manager; see [the pipeline](../../../shared/pipeline.md#who-does-what)) submits one Astrid-dev completion PR using the [completion template](../../../../.github/PULL_REQUEST_TEMPLATE/project-completion.md):

```text
Project: plans/NN-project-name/plan.md
Review request: completion
```

It changes the `**Status:**` line in that project’s `plan.md` to `done` and includes the existing `## Completion assessment — Plan NN`: actual evidence, implementation PRs in every repo, the exact integrated candidate, **Routes used**, what remains unproven and a justified disposition for each linked vision gap (or the enabler exception). This concise PR summary is the **review evidence pack**: link real receipts, do not create another required file.

CI enforces the mechanical completion contract and current references. A reviewer judges actual integrated behavior against the project’s agreed acceptance criteria. A maintainer merges only after required independent review and authorization. Completing the project does **not** automatically close a vision gap or deploy the result.
