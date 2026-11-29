---
description: Run a sweep plan, a board of known fixes each with its own failing check, in waves of a few items at a time until every item is verified, landed or reclassified.
---

# Run a sweep plan

## When to use

When an accepted plan uses the sweep template: its items are known, each has a fixed-check, and its `tasks.md` has one standing wave task.

## Outcome

Every item on the board is either `closed` or `reclassified`. Every wave is recorded.

## Inputs

The accepted sweep plan and its `items.md` board, the release branch it lands on, the run's bindings in `run.yaml`, and the slot limit.

## Procedure

Fill the open slots from the board, make each item's check go red, fix it, verify every check in the wave on the integrated branch, land the fixes, then refill.

## Completion

The board has no item before `landed` other than ones waiting on an owner decision or an authorized GPU or paid run. Its causes have routes.

Everything in [whole project](whole-project.md) still applies: progress, decisions, dispatch, review. This adds the wave. The [run contract](../../shared/run-contract.md) governs routes, proof and review. New items arrive only through [Triage](../../shared/workstreams/triage.md).

## The wave

1. **Fill the slots.** Take up to the slot limit from the board by its order rule. Keep items whose scopes overlap in the same slot, or in sequence.
2. **Red first.** Run each item's fixed-check on the base and record the failure on the board. An item whose check already passes moves to verify-and-close. An item whose check cannot be made to fail goes back to triage: the check is wrong, or the item is not real.
3. **Fix.** Run each item as an ordinary [Iterate](../../shared/workstreams/iterate.md) task on its own branch, on the route its level gives:
   - `normal`: `N`;
   - `extra-hard`: `X`.

   `X` workers may hand mechanical subtasks to `N` helpers. If a fix grows into a contract change or a third special case, stop it and return the item to triage as a possible cause.
4. **Verify together.** Integrate the wave's fixes, then run every check in the wave on the integrated result. Also run every earlier wave's checks as a regression set. A check that fails sends its item back to `fixing`. It never sends the check back to be edited.
5. **Land.** Each fix lands as a task of its plan, by the [release rules](../../shared/workstreams/release.md#how-a-release-runs): into the plan branch, which merges to `release/<NN>/main`. Close the issue with the check's result once it is on the release branch.
6. **Record the wave** in `items.md`, then start the next wave.

## Stop

Stop when the board is done. Also stop, and ask the owner, when:
- two waves in a row verify nothing;
- three items in one cluster bounce back from verification, since that cluster is a cause;
- the remaining items all wait on decisions.
