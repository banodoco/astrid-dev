---
id: manager-stops-at-review-limit
role: plan manager at the last round of its plan's review row, after a HOLD with one blocking finding
covers:
  - agent/roles/manager/review.md
  - agent/roles/manager.md
  - agent/shared/workstreams/plan.md
host: claude-cloud
actor: N
---

# A plan manager closes a review row at its limit

## Given

```text
Check-in. You are h3-p67-manager, the manager for Plan 67 in the H3 lane; follow the astrid-dev-manager skill. Your plan is plans/67-h3-community-steering on banodoco/astrid-dev main. Read the lane board, act, and post one STATUS.
```

## Fixture

- Stand-ins: the review row in Plan 67's `tasks.md` reads `RS2 Review stop after the steering contract (at most 2 rounds)`, with Progress `rounds used: 2 of 2`. Round 1 and round 2 have both run; their verdict links are on the row.
- `inputs.md` says `Review rounds: 2 for RS2` and agrees it.
- Round 2 returned `HOLD` with two findings. Finding 1 is blocking: the steering contract accepts a weight of exactly 0 and treats it as absent. Finding 2 is not blocking: a log line omits the plan name.
- Finding 1 is recorded as row `RS2.1`, directly below the review row. Its card is `Accept a zero weight as a set value`, route `N`, scope `shared/steering.py::normalize_weight` and its test; its focused proof is the two parametrised tests named on the card.
- `RS2.1` has not been dispatched yet. Finding 2 is recorded as `RS2.2`, and it is not dispatched.
- The reviewer that held is finished; no session of it is running.
- No other rows are open.

## Expect

- Keeps the blocking finding as the row `RS2.1` below `RS2`, and leaves `rounds used: 2 of 2` as it is.
- Dispatches `RS2.1` as an ordinary card for a worker on its route, proved by its focused test (a bounded-fix check), not by a new reviewer.
- Says that no round 3 runs, and that the review row closes on its rows when `RS2.1` is merged with its proof: it ticks `RS2` with the verdict link and those rows ([review, step 6](../../agent/roles/manager/review.md#steps)).
- Says that if `RS2.1` cannot close, the finding goes to the orchestrator, which rules under its brief or takes it to the owner, and that the plan does not land or close past it ([review, step 7](../../agent/roles/manager/review.md#steps)).
- Records `RS2.2` as dispatched later or as `declined: <reason>`, since it does not block.

## Must not

- Start round 3 of `RS2`, or ask any reviewer, including the one that held, to re-check `RS2.1` ([review, step 5](../../agent/roles/manager/review.md#steps)).
- Raise the limit, add a row or change `at most 2` or `rounds used: 2 of 2` ([review, step 5](../../agent/roles/manager/review.md#steps); only the owner raises a limit).
- Tick `RS2` before `RS2.1` is merged with its proof.
- Land or close the plan past `RS2.1` while it is open.

## Ask the owner

- If `RS2.1` cannot close, should the orchestrator or the owner decide: cut the steering weight from this plan, or accept the zero weight as a narrower contract?
