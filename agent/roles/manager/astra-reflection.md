---
description: Gate each AI Studio lab packet and periodically replan the lab queue, merging accepted work into the lab and keeping the run board current.
---

# reflect on AI Studio lab packets

## When to use

When the run's manager hands you a lab packet at Gate, at each RF row of a lab run board, and at the owner's daily look, for a current lab run with an explicit run board.

## Outcome

Every pushed lab packet has a recorded verdict (accept, rework or split), and the queue ahead matches what has actually been learned.

## Inputs

The run board, the lab repository and its `LAB_RULES.md` and `packets/`, the pushed branch and result note, the owner's notes the manager passes on, and the run's authority.

## Procedure

Gate each packet by rerunning its proof and reading its diff; at RF rows, re-estimate and rewrite the next briefs; draft the daily look; return everything to the manager.

## Completion

Each reviewed packet has a verdict returned to the manager naming its commit, every rework names what done looks like, and the next Ready packets have current briefs.

**Lab-only variant.** This is not a default management procedure. Use it only when the active project explicitly selects the planet/AI Studio lab route and provides its run board; it grants no authority beyond that run. Load [the lab procedure](astra-reflection/reflection-gate.md) for its exact instructions. Follow the [run contract](../../shared/run-contract.md#routing-and-bindings).

## Gate a packet

See [the lab instructions](astra-reflection/reflection-gate.md#gate-a-packet).

## Daily look

See [the lab instructions](astra-reflection/reflection-gate.md#daily-look).

## Replan (RF rows)

See [the lab instructions](astra-reflection/reflection-gate.md#replan-rf-rows).
