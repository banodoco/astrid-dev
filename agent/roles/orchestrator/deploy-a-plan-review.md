---
parent: workspace:astrid-dev:roles/orchestrator/lane-orchestrator
description: Deploy a plan's reviewer when, and only when, the plan's tasks.md has an RS or R review row that is due; every other card is proved by its own focused tests.
---

# Deploy a plan's review

## When to use

When a plan's `tasks.md` has a review row (`RS<n>` or `R`) whose dependencies are all merged, and you are the orchestrator or manager who runs it ([who runs a review](../manager/review.md#who)). Not for any card without such a row.

## Outcome

One independent reviewer, started once per round on the exact head, whose verdict is filed on the review row. Nothing else in the lane is reviewed.

## Inputs

The plan's `tasks.md` (its review rows and `**Review rounds:**` line in `inputs.md`), the head SHA and its base, and the proofs already posted on the cards the review covers.

## Procedure

**Principle: a plan has one or two reviews, at the end, and they are rows in its `tasks.md`.** Cards are written and proved by their own units: a card on `N`, `X` or `S` is done by its route's author and closed on its focused proof ([run contract](../../shared/run-contract.md#review-and-promotion-boundaries)). The route label chooses who writes a card; it never adds a review. `S` means Opus writes the card, not that Opus reviews it. The [review workstream](../manager/review.md) says how a round runs; this page says when you start one.

1. **Read the plan's review rows** (`grep -n '^| RS\|^| R ' plans/<plan>/tasks.md`). If the card you hold has no such row, there is no review: do not start one, whoever asks (a Lead's ruling, a deployer, a route label, a hold). A bounded-fix check of a finding against its focused proof is not a review.
2. **Wait until the row is due.** An `RS<n>` runs once the load-bearing part it names is merged; `R` runs once every other row is done. Do not start it early to "check progress".
3. **Start the round** by the [review workstream](../manager/review.md#steps): one fresh Opus subagent (or the route the plan names) that wrote none of the plan's code, with the brief in [the reviewer brief](../manager/review.md#the-reviewer-brief), on the exact base and head. It reads; it never edits, posts, merges or widens scope. Count it with `review start`.
4. **File the verdict** (`review verdict`), turn each finding into a row the manager dispatches or declines, and run the next round only inside the plan's round limit.
5. **A reviewer you did not start is not a review.** If a card seems to need one to land, post the question as a REQUEST to the Lead instead of starting one; only the owner adds a row ([review workstream](../manager/review.md#steps)).

## Completion

The review row is ticked with the verdict's link, and a plan's review count equals the rows it declares. No reviewer ran for a card without a row.
