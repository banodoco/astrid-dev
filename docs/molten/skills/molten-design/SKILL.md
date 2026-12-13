---
name: molten-design
description: Design the supported seams that let people and agents reshape and compose useful software without losing work.
---

# Design the seams

Use when a boundary map exists but the architecture does not yet explain how independent tools actually interoperate. Read the [foundation](../../foundation.md) and [design record](../../design-record.md).

Inputs: boundary map, representative variation, source contracts, operational and permission constraints.

1. Begin with the smallest meaningful variation and an excellent default workflow. Reuse an existing supported seam before inventing another.
2. Define authoritative resources and typed, versioned operations, bindings, inputs and outputs. Make dependency and lifecycle explicit; give human and agent callers equivalent authority checks.
3. Specify how independently built extensions discover and compose capabilities, own or reference data, handle concurrent edits, and survive updates and removal.
4. Describe ordinary activation, reload/handover, persistence, rollback and error isolation. Identify what can change live, what requires a safe reload, and what requires reviewed migration.
5. Trace both a default and a substitutable independent tool through the same contracts. If a necessary operation bypasses the proposed seam, revise the design or document the limitation.
6. Specify an end-to-end positive journey and material adverse cases with expected observations. Avoid adding infrastructure whose only justification is theoretical generality.

Output: extension contract, smallest implementation proposal, test and recovery plan, and named unresolved decisions. Hand off for independent critique before consequential design acceptance. Do not implement or install without authority.
