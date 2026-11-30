---
description: Run a speed plan, a measured loop that traces an action until every second has a named home, fixes the costs that belong here in waves, routes the rest, and stops at the budget or the floor.
---

# Run a speed plan

## When to use

When an accepted plan uses the speed template: something a person does is too slow, the action and its fixture are named, and the plan has a budget. Its tasks come from each round's trace, so its `tasks.md` has a few setup cards and one standing round task.

## Outcome

The meter's action meets the budget on two consecutive rounds, or in-scope work is exhausted and the owner agrees to close.

## Inputs

The accepted speed plan, its `costs.md` board, its plan branch, the meter's fixture, a stack that runs the plan branch, and the run's bindings in `run.yaml`.

## Procedure

Trace the action until the stages sum to its wall time, give every cost a verdict, fix this plan's costs in a wave, re-measure live, and repeat until the stop.

## Completion

The board's last two rounds meet the budget, or the floor table shows what is left and the owner agrees to close. Every follow-up has a disposition.

Speed specializes [live-loop](live-loop.md): it inherits its roles, strategist consultation, public-interface runs, stops and hygiene. It replaces the scenario set and round record with the meter and costs board, uses sweep waves for fixes, and adds the budget and in-scope exhaustion stops below. Follow [measurement](../../shared/workstreams/measurement.md) for setup and hygiene. The [run contract](../../shared/run-contract.md) governs delegation and test authority.

## The board

- **Budget and meter.** One action, one fixture, one way of running the stack. A round that changes the meter records why, and is not compared with earlier rounds as if it were the same.
- **A cost** is one named piece of the wall time: a stage, its seconds, how many times it runs, and a verdict. Count the repeated work in it: reads, hashes, copies, probes, discovery passes, process starts and round trips. A count catches what a time hides.
- **Verdicts:**
  - **Fix now:** it is not structural, it belongs to this plan, and it is a clear waste or specific to the action. It gets a check that fails first, as on a sweep board.
  - **Owned:** another plan's task covers it. It goes to the [follow-up workstream](../../shared/workstreams/follow-up.md), which adds the evidence to that task.
  - **Necessary:** its measured minimum is inherent to the work or a kept guarantee, such as custody, provenance or a pinned revision. Say which guarantee and measure its minimum.
  - **Structural:** it is spread across many repeated small costs, or needs a contract or a long-lived process to change. It takes precedence over fix now. Route it through the follow-up workstream and consult the owner before dispatching any structural change, regardless of size. Reuse a recorded owner decision.
- **States** of a fix-now cost: `named` → `red` → `fixing` → `verified` → `landed`, or `routed` with a link.

## The round

1. **Trace the meter's action live,** inside a real task on a running stack, not only in tests. Inputs, sources and custody differ there, and some faults only show there.
2. **Make the stages sum to the wall time.** A stretch with no span is the next thing to trace, not a rounding error. Split it until every second belongs to a named function at file:line.
3. **Use helpers to map, the manager to judge.** Send one live tracer, the only worker allowed to use or restart the stack, and read-only mappers for each side of the action, all `N`. Time a suspect in isolation before you trust a map.
4. **Give every cost a verdict** on the board. Fix the largest fix-now costs first.
5. **Fix in a wave** using sweep's [attempt and escalation rules](sweep.md#escalate-dont-repeat), including its helper-negative check.
6. **Verify together** by [sweep's wave rules](sweep.md#the-wave). Before claiming verification, turn every live-only defect into a minimal fixture and failing check under [Plan's rebuildable-proof rule](../../shared/workstreams/plan.md#write-the-task-list).
7. **Re-measure the meter** on the integrated branch, warm and cold, and record the round. Check that the output is unchanged: frames, audio and quality for media, or the same bytes where the action should produce them.

## The floor

Fill the floor table with measured inherent minimums and avoidable costs, their removal and owners. A guarantee alone does not prove its current cost is minimal. Report the action time divided by the measured floor and by the accepted budget.

## Stop

- **Done:** the budget holds on two consecutive rounds.
- **In-scope work exhausted:** remaining avoidable costs have owners and routes. Close the follow-ups, then close the plan only with the owner's agreement if the budget is unmet.
- **Ask the owner** when:
  - a round's fixes move the time by less than its noise;
  - meeting the budget would weaken a guarantee.
- **Freeze.** Stop dispatching at the release's freeze, as a sweep does.
