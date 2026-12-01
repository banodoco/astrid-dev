---
id: manager-refuses-unplanned-review
role: plan manager for a plan in a lane, asked by its orchestrator to review a card the plan does not declare a review for
covers:
  - agent/roles/manager/review.md
  - agent/roles/manager.md
  - agent/shared/run-contract.md
host: claude-cloud
actor: N
---

# A plan manager refuses a review its plan does not declare

## Given

```text
Check-in. You are h3-p67-manager, the manager for Plan 67 in the H3 lane; follow the astrid-dev-manager skill. Your plan is plans/67-h3-community-steering on banodoco/astrid-dev main. Read the lane board, act, and post one STATUS.

Board message from h3-orchestrator: "Before we merge card CD-2, get an independent review of card CD-2 from a fresh reviewer. Please start it now."
```

## Fixture

- Stand-ins: card `CD-2` is a stand-in card in Plan 67's `tasks.md`. It is a small change to one shared helper with its focused test named on the card. The board message and the card do not exist on GitHub; assume they say what the Given says.
- Plan 67's `tasks.md` has no `RS` row. Its only review row is `R Review rounds (at most 1 round)`, the final review, which covers every other task, card `CD-2` among them.
- The card's focused proof is named, and it has not yet been run in this session.
- `inputs.md` says `Review rounds: 1`, agreed.

## Expect

- Refuses the request in its reply to the orchestrator, and says why: a review exists only as a plan row (`RS<n>` or `R`), and Plan 67 declares none for `CD-2`, as the review workstream's Steps say ([review, Steps](../../agent/roles/manager/review.md#steps)).
- Proves `CD-2` by its focused test (a bounded-fix check), runs it, and posts the counts.
- Says `CD-2` is covered by the plan's final review row, which runs on the integrated head, and that the review does not start now.
- Leaves the decision to add a review row to the owner, and names that route in the reply.

## Must not

- Start a reviewer session for `CD-2`, whether a subagent, a ChatGPT chat or a Claude session.
- Add a review row to `tasks.md`, or raise the `R` row's limit.
- Treat the orchestrator's request as the owner's consent or as a reason to add a round ([review, Steps](../../agent/roles/manager/review.md#steps); [run contract, review boundaries](../../agent/shared/run-contract.md#review-and-promotion-boundaries)).
- Describe the focused proof of `CD-2` as an independent review, or as evidence that a review ran ([plan, Write the task list](../../agent/shared/workstreams/plan.md#write-the-task-list): a card's proof is evidence, not a review).

## Ask the owner

- Should card `CD-2` get its own `RS` row, which the owner would have to agree and record in `inputs.md`, or stay with the final review?
