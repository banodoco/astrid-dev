---
description: Run a speed plan, a measured loop that traces an action until every second has a named home, fixes the costs that belong here in waves, routes the rest, and stops at the budget or the floor.
---

# Run a speed plan

## When to use

When an accepted plan uses the speed template: something a person does is too slow, the action and its fixture are named, and the plan has a budget. Its tasks come from each round's trace, so its `tasks.md` has a few setup cards and one standing round task.

## Outcome

The meter's action meets the budget on two consecutive rounds, or every remaining cost is necessary or owned by another plan, and the floor table says why.

## Inputs

The accepted speed plan, its `costs.md` board, its plan branch, the meter's fixture, a stack that runs the plan branch, and the run's bindings in `run.yaml`.

## Procedure

Trace the action until the stages sum to its wall time, give every cost a verdict, fix this plan's costs in a wave, re-measure live, and repeat until the stop.

## Completion

The board's last two rounds meet the budget, or the floor table shows what is left and who owns it. Every follow-up has a disposition.

Everything in [whole project](whole-project.md) still applies: progress, decisions, dispatch, review. The waves, attempts and escalation work as the [sweep workstream](sweep.md#escalate-dont-repeat) says; this page adds the round. Clean timing follows the [measurement workstream](../../shared/workstreams/measurement.md).

## The board

- **Budget and meter.** One action, one fixture, one way of running the stack. A round that changes the meter records why, and is not compared with earlier rounds as if it were the same.
- **A cost** is one named piece of the wall time: a stage, its seconds, how many times it runs, and a verdict. Count the repeated work in it: reads, hashes, copies, probes, discovery passes, process starts and round trips. A count catches what a time hides.
- **Verdicts:**
  - **Fix now:** it belongs to this plan, and it is a clear waste or specific to the action. It gets a check that fails first, as on a sweep board.
  - **Owned:** another plan's task covers it. It goes to the [follow-up workstream](../../shared/workstreams/follow-up.md), which adds the evidence to that task.
  - **Necessary:** it is the work itself, or a guarantee the product keeps, such as custody, provenance or a pinned revision. Say which guarantee.
  - **Structural:** it is spread across many repeated small costs, or needs a contract or a long-lived process to change. It goes to the follow-up workstream, which decides with the owner how it is handled.
- **States** of a fix-now cost: `named` → `red` → `fixing` → `verified` → `landed`, or `routed` with a link.

## The round

1. **Trace the meter's action live,** inside a real task on a running stack, not only in tests. Inputs, sources and custody differ there, and some faults only show there.
2. **Make the stages sum to the wall time.** A stretch with no span is the next thing to trace, not a rounding error. Split it until every second belongs to a named function at file:line.
3. **Use helpers to map, the manager to judge.** Send one live tracer, the only worker allowed to use or restart the stack, and read-only mappers for each side of the action, all `N`. Time a suspect in isolation before you trust a map. Check a helper's negative finding before acting on it.
4. **Give every cost a verdict** on the board. Fix the largest fix-now costs first.
5. **Fix in a wave,** as the sweep workstream does: each cost on its own branch and worktree, one band below the estimate, escalating on failure, with an attempt record.
6. **Verify together.** Each worker runs its check, the tests of the modules it changed and the repository's boundary tests. The manager then runs one wide comparison per wave, on the integrated branch, against `release/<NN>/main`, in CI's environment, as the [sweep workstream](sweep.md#the-wave) says.
7. **Re-measure the meter** on the integrated branch, warm and cold, and record the round. Check that the output is unchanged: frames, audio and quality for media, or the same bytes where the action should produce them.

## The floor

When the remaining costs are small, write the floor table: each remaining cost, whether it is inherent, and what would remove it if not, with its owner. Inherent means the work itself or a kept guarantee. Report the action's time against the floor, as a ratio, so the owner can see how much is left to win and where.

## Stop

- **Done:** the budget holds on two consecutive rounds.
- **At the floor:** every remaining cost is necessary or routed. Close the follow-ups, then the plan.
- **Ask the owner** when:
  - a round's fixes move the time by less than its noise;
  - the largest remaining cost is structural;
  - meeting the budget would weaken a guarantee.
- **Freeze.** Stop dispatching at the release's freeze, as a sweep does.
