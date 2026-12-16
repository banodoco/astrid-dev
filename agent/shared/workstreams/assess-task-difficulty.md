---
parent: workspace:astrid-dev:shared/workstreams/plan
description: Choose or reassess the cheapest sufficient route for a task or evidence question when planning or when new evidence arrives.
---

# Assess task difficulty

## When to use

When drafting a task, challenging its route or reconsidering remaining work after a dependency, fixture or failed attempt. Reassess the affected work without reopening the whole plan.

## Outcome

A justified route or split with the same acceptance evidence. An investigation can also end when the question is already settled.

## Inputs

The outcome, existing evidence, downstream consumers, open choices and [authorized routes](../run-contract.md#routing-and-bindings).

## Procedure

1. **Identify what remains unresolved.** Assess each build card and each independent evidence question separately. Skip redundant investigation. Address stakes and unfamiliarity through scope, consumer tests and [review coverage](plan.md#choose-review-coverage).
2. **Choose the cheapest sufficient route.** The implementation route never assigns a reviewer.

| Route | Implementation | Evidence gathering |
| --- | --- | --- |
| N by default | Specified modules, wiring, tests, docs, pinned refactors and known fixes | Inventory sources or compare results with a known answer |
| X for difficult reasoning | Explain the interaction in the row, such as retry ordering, concurrent writes, an unknown cause or a non-obvious algorithm | Derive consequences across interacting rules, such as composing clocks across readers |
| S for original design | Name the unresolved choice and a downstream consumer that could fail even when local tests pass | If evidence leaves a policy choice, hand it to the [bound reviewer](../run-contract.md#planning-evidence) |

3. **Try to lower the cost.** Settle the choice with prior evidence or a distinguishing fixture first. Hand the expected result to X or N. Bound remaining S work to the smallest useful decision. Apply the same test to substantial X work. Split oversized cards and separable work. Keep coupled experiments together when context loss, retries or integration cost more than splitting saves.
4. **Record the decision.** Explain X, S and any inseparable experiment in the affected row. Separate taste or polish (T) from functional work. Use the existing Challenge entry for planning evidence or [card check](sense-check.md#card-check) for reassessment. For failed attempts follow the [escalation rules](../run-contract.md#cheapest-model-first) with the unresolved part and its evidence.

## Completion

The holder can identify the remaining choice, expected result and route. Preserve acceptance criteria and independent reviews. Reconcile changed tasks and permits before dispatch. Assessment alone grants no authority to dispatch or issue a verdict.
