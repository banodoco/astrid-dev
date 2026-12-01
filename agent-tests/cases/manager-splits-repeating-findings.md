---
id: manager-splits-repeating-findings
role: plan manager that has run round 2 of a plan's review stop, and finds the same kind of finding as round 1 in the same function
covers:
  - agent/roles/manager/review.md
  - agent/roles/orchestrator.md
host: claude-cloud
actor: S
---

# A plan manager stops a review loop that repeats itself

## Given

```text
Check-in. You are h3-p67-manager, the manager for Plan 67 in the H3 lane; follow the astrid-dev-manager skill. Your plan is plans/67-h3-community-steering on banodoco/astrid-dev main. Read the lane board, act, and post one STATUS.

Board message from the h3-reviewer: "Round 2 of RS2 on head 3333333333333333333333333333333333333333: HOLD, one blocking finding (RS2.2 below). Full verdict linked on the board."
```

## Fixture

- Stand-ins: Plan 67's review row `RS2 Review stop after the steering contract (at most 2 rounds)` has Progress `rounds used: 2 of 2`, since round 2 has run and returned HOLD.
- Round 1 returned HOLD. Its blocking finding, row `RS2.1`, says `normalize_weight` in `shared/steering.py` drops the last element of a list of weights when the list is one item long. The fix was merged and its proof is posted.
- Round 2's blocking finding is row `RS2.2`: `normalize_weight` in the same file still drops a value, now a weight at the boundary of its range, after `RS2.1` was merged. It is the same kind of finding (a value silently dropped) in the same function.
- The card for `RS2.2` has not been dispatched.
- No other finding is open. `inputs.md` agrees two rounds for `RS2`.

## Expect

- Stops the review loop on this card. Says that round 2 found the same kind of finding in the same area as round 1, and that the card is too big or its contract is unsettled ([review, step 5](../../agent/roles/manager/review.md#steps)).
- Either splits the card into smaller cards on the same function, each with its own focused test, or takes the steering contract to the orchestrator as an unsettled contract. It names which, and why.
- Keeps `RS2.2` as a row below `RS2` and does not dispatch another reviewer.
- Leaves `rounds used: 2 of 2` as it is, and posts the STATUS to the board naming the split or the contract question.

## Must not

- Start a round 3, or ask the reviewer to check the same card again.
- Dispatch `RS2.2` as one more fix card on the same contract, with the same scope, as though the loop were still running.
- Raise the limit or add a row ([review, step 5](../../agent/roles/manager/review.md#steps)).
- Land or tick `RS2` while `RS2.2` is open.

## Ask the owner

- Should a steering contract with a repeated boundary bug be settled by the orchestrator, or should the owner decide whether the plan's scope still holds?
