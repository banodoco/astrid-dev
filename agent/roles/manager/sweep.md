---
description: Run a sweep plan, a board of known fixes each with its own failing check, in waves of a few items at a time on the plan branch until every item is landed or reclassified.
---

# Run a sweep plan

## When to use

When an accepted plan uses the sweep template: its items are known, each has a fixed-check, and its `tasks.md` has one standing wave task.

## Outcome

Every item on the board is `landed` or `reclassified`, and every wave is recorded.

## Inputs

The accepted sweep plan, its `items.md` board, its plan branch, the release's freeze, and the run's bindings in `run.yaml`.

## Procedure

Fill the open slots from the board, make each item's check fail on the base, fix it, verify the wave on the plan branch, then refill. Stop dispatching at the freeze.

## Completion

No item is left before `landed` other than ones waiting on an owner decision or an authorized GPU or paid run. Every cause has a route.

Everything in [whole project](whole-project.md) still applies: progress, decisions, dispatch, review. This adds the wave. New items arrive only through [Triage](../../shared/workstreams/triage.md).

## The board

- **Fixed-check.** Each item has one rebuildable check: a test, a command and its expected output, a render, or a message that must no longer appear. A documentation fix is checked by an [agent-test](../../../agent-tests/README.md) case.
  - The check never needs the owner's projects, a real GPU or paid services. An item that does is marked `needs-gpu` or `needs-paid`, and waits for an authorized run.
- **Route.** The item's route follows the [run contract](../../shared/run-contract.md#routing-and-bindings):
  - `N` for ordinary fixes;
  - `X` for very hard ones.

  Work that would need `S` is a cause, not an item.
- **States.** `triaged` → `red` → `fixing` → `verified` → `landed`. An item can also be `reclassified`, with a note saying where it went.

## The wave

1. **Fill the slots,** normally four at a time, in this order:
   - items that unblock others first;
   - then items in the same cluster or file;
   - then those with the cheapest checks.

   Items whose scopes overlap share a slot or go in sequence.
2. **Red first.** Run each item's check on the plan branch's current base and record the failure. A check that cannot be made to fail sends its item back to triage: either the check is wrong, or the problem is not real.
3. **Fix** each item as an ordinary [Iterate](../../shared/workstreams/iterate.md) task on its route. A fix that grows into a contract change, or adds another special case, stops, and its item goes back to triage as a possible cause.
4. **Verify together.** Merge the wave's fixes into the plan branch, in a batch, as [release step 4](../../shared/workstreams/release.md#how-a-release-runs) lands tasks. Then run the wave's checks there, plus earlier checks whose scope the wave touched. A failure sends its item back to `fixing`.
5. **Record the wave** in `items.md`: its items, base, red and green results, and reclassifications. Then refill.

The plan branch lands in `release/<NN>/main` by [release steps 5–6](../../shared/workstreams/release.md#how-a-release-runs), unless the owner chose per-item fix branches. Close each issue with its check's red and green results once the fix is on the release branch.

## Stop

- **Freeze.** Stop dispatching at the release's freeze. Open items move to the next release's sweep. A sweep does not gate qualification.
- **Ask the owner** when:
  - two waves in a row verify nothing;
  - three items in one cluster bounce back from verification, because that cluster is a cause;
  - the remaining items all wait on decisions.
