---
name: molten-critique
description: Independently challenge a molten software design or implementation and distinguish compelling architecture from demonstrated capability.
---

# Challenge molten conformance

Use for consequential design review, a claim of molten functionality, or a proposal to move the solid–molten boundary. Read the [foundation](../../foundation.md) and [design record](../../design-record.md). Do not rely solely on the author's summary; inspect the supplied authorized sources and actual evidence.

Inputs: proposed record or implementation, exact scope/revisions, journeys, existing decisions and evidence.

1. Challenge the domain model. What meaningful work disappears if the tool or agent is replaced? Is authored state duplicated, flattened or coupled to a private view?
2. Challenge the core from both directions. Is it bloated with specialized features? Is it too thin to preserve shared semantics and safe operations? Identify a concrete counterexample, not an aesthetic objection.
3. Trace an independent tool through its seam. Can it use the same validated resources as defaults, retain state across change and be removed or recovered? Distinguish composable behavior from rearranged UI alone.
4. Examine the phase-change path. Can an actual user reshape a useful capability during a task, choose whether to save it, reopen it later, and keep the original work? Can someone else build on it within the declared sharing scope?
5. Test or inspect the evidence for relevant adverse cases and user control. Do not infer proof from plans, mockups, manifests or generated code.
6. Identify the smallest correction and the evidence that would change your mind. Do not invent a requirement for flexibility without a concrete reason.

Output: independently reasoned ACCEPT DESIGN, HOLD, or NOT APPLICABLE; separate PROVEN (named scope), PARTIAL, or UNPROVEN status; concrete findings with source anchors, counterexamples and closure evidence. If access or evidence is missing, narrow the claim or mark it unproven. Do not silently fix the design while reviewing it, or grant implementation or release authority.
