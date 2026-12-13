---
name: molten-boundary
description: Decide what belongs in the durable foundation, what can change during use, and why.
---

# Choose the solid–molten boundary

Use when defining the core, designing extensibility or debating whether a capability belongs in shared infrastructure. Read the [foundation](../../foundation.md) and the existing [design record](../../design-record.md).

Inputs: domain model, contrasting user journeys, existing architecture, compatibility constraints and owner decisions.

1. List candidates for shared contracts and invariants, with the independent consumers that require them. Include control and recovery, not just data models.
2. Classify each consequential decision as solid foundation, molten capability, ephemeral experiment or solidified invention. Do not classify by UI/backend location alone; a pack may own durable data.
3. Simulate replacement of an agent, UI and specialized tool. Ask whether identities, authored state and permissions remain intact and what must be coordinated.
4. Compare narrower and broader foundations. Prefer the least shared surface that preserves the required meaning; keep special choices at the edge.
5. State who may change each boundary, the permitted method, and how migration and rollback work. Escalate proposed core changes or disputed authority for explicit decision.

Output: a boundary map with reasons, rejected alternatives, uncertain classifications and any core migration proposal. Hand off to molten-design. Stop if material invariants or ownership cannot be determined; do not assume authority to relax them.
