---
name: molten-model
description: Derive a durable domain model from real work before designing a molten product or capability.
---

# Model the work

Use when creating a product, revisiting its foundation, or facing competing state models. Read the [foundation](../../foundation.md) and work in the [design record](../../design-record.md).

Inputs: product intent, authorized sources, actual or intended workflows, constraints, and any prior accepted record.

1. Choose representative journeys including a difficult revision or handoff. Inspect the work, not merely the UI or agent transcript.
2. Identify what the user creates, owns, selects, changes, compares and reuses. Separate authored work from derived results and view-local state.
3. For each candidate resource, derive its semantics, identity, references, lifecycle, owner, and legitimate operations. Determine what must survive a different client, agent or environment.
4. Compare at least two plausible models. Avoid making a current database, screen, or a foreign domain's representation the universal model by default.
5. Distinguish observed facts from proposed semantics; record the smallest open questions that could change the model.

Output: the context and durable domain model sections of the design record, with representative journeys, evidence and rejected alternatives. Hand off to molten-boundary when the model is sufficiently clear. If sources or ownership are unknown, record the limitation rather than inventing a model or changing product data. This skill grants no implementation authority.
