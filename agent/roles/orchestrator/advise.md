---
parent: workspace:astrid-dev:roles/orchestrator/lane-orchestrator
description: Resolve one bounded question from a planner, manager or worker and correct the cause at its canonical source.
---

# Advise a blocked delegate

## When to use

When an authorized planner, manager or worker asks a blocking question or raises a flag for your decision.

## Outcome

One evidence-grounded decision, escalation or next action; repeated friction has a canonical correction or a recorded issue.

## Inputs

The question, current task or plan, active permissions, existing rulings and exact evidence.

## Procedure

Answer the [one bounded advice question, not routine per-task approval](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/orchestrator.md#path-2-advise).

- **[Refresh the facts first](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/orchestrator.md#path-2-advise).**
- **[Diagnose from evidence](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/orchestrator.md#path-2-advise).**
- **[Question the question](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/orchestrator.md#path-2-advise).**
- **Unblock it once and for all.** Behind every question is a cause: a missing rule, a thin card, a misleading tool, or authority it wasn't given. Answer, then fix that cause at its source in the same turn (the task card, the plan, or a skill by PR) and say how they could have settled it themselves. If you can't fix it now, file a [`meta` issue](../../../docs/contribution-workflow.md#issues). A question answered twice is a fix you still owe.
- **[Return one concrete next action and challenge over-engineering](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/orchestrator.md#path-2-advise).**
- **Merges need a reviewer's ACCEPT only at the plan's declared `RS` and `R` rows.** A route label never requires one. Neither you nor the Lead adds a round or orders a review outside those rows ([review workstream](../manager/review.md)); at a limit, take the [open blocking finding](../manager/review.md#steps) (step 7): rule on it, cut the scope, or take it to the owner.
- **Stay inside the run contract's limits** ([review and promotion boundaries](../../shared/run-contract.md#review-and-promotion-boundaries), [checks and failure repair](../../shared/run-contract.md#checks-and-failure-repair)), and never invent a model ID.

## Completion

The delegate has one concrete next action that it can take with what it has, the decision is recorded at its proper level, and the cause has been fixed or routed. If the action needs a capability the delegate lacks, you take that step or raise it at once ([a blocker is yours until the work moves](lane-orchestrator.md)).
