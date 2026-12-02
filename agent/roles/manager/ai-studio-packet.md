---
description: Drive one planet-lab packet through a fresh Google AI Studio session, push its branch and report it for the reflection gate.
---

# run one packet in AI Studio

## When to use

When an operator (normally a Codex agent with browser control of the owner's AI Studio account) is given a Ready packet from a lab run board for the specified active lab run.

## Outcome

One lab packet executed by a fresh AI Studio session and pushed to its own `lab/<id>` branch with a result note, ready for the reflection gate.

## Inputs

The run board, the packet brief and `LAB_RULES.md` at the lab's `main` head, the owner's latest instructions, the AI Studio workspace linked to the lab repository.

## Procedure

Check the packet is Ready, open a fresh AI Studio session on `main`, paste the start prompt, supervise to the result note, push `lab/<id>`, then report to the owner.

## Completion

The branch exists at a recorded commit with `packets/<id>.result.md`, and the owner has a short report (or a blocker) naming the packet, branch, commit and AI Studio's own check output.

**Lab-only variant.** This is not a default management procedure. Use it only when the active project explicitly selects the planet/AI Studio lab route and provides its run board; it grants no authority beyond that run. Load [the lab procedure](ai-studio-packet/packet-operator.md) for its exact instructions. Follow the [run contract](../../shared/run-contract.md#routing-and-bindings).

## Run one packet

See [the lab instructions](ai-studio-packet/packet-operator.md#run-one-packet).

## Start prompt

See [the lab instructions](ai-studio-packet/packet-operator.md#start-prompt).
