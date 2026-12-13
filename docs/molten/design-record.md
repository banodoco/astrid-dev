# Molten design record — v0.1

Use one record for one product or bounded capability. A record is a working architectural decision artifact, not proof by itself. Retain the identity and history as skills revise it; do not silently overwrite prior accepted decisions. Use "unknown" when evidence is unavailable.

## Context and intent

- Product, scope, owner and source revisions:
- Framework version and record revision:
- User goal and constraints:
- Representative existing and desired journeys (including a case where current tools fail):
- Observed behavior, source evidence and separate assumptions:
- Explicit non-goals and authority to act:

## Durable domain model

For each resource: identity, meaning, owner, relationships, authored versus derived state, invariants, authoritative operations, preservation/export and recovery needs. Explain what work must survive replacement of the interface, agent and execution environment.

## Boundary map

For every consequential candidate record the state (solid foundation, molten, ephemeral, or solidified invention), rationale, consumers, shared invariants, ownership, change/reload method, and compatibility requirements. Compare narrower and broader foundations and name the rejected alternatives. Mark provisional decisions. Describe any required core migration separately.

## Extension and composition contract

For each seam name the participants, versioned input/output semantics, binding and resource identity, supported operations, validation, permissions, concurrency, extension-owned state, discovery, failure isolation and recovery. Identify which default tool exercises the seam and which independent tool could substitute for it. Avoid tying the design to an agent or UI toolkit unless that is an explicit product constraint.

## Change and persistence plan

Record the current capability, requested change, smallest proposed variation, how work continues during change, permission/approval boundary, test and rollback plan, and whether the result should remain temporary, become a private reusable tool, be shared or be proposed as a default. State how saved behavior and data survive restart, upgrade and removal.

## Evidence and critique

List positive and negative journeys, expected observations, actual observations and exact sources/revisions, or mark unrun. Identify the weakest assumption, plausible counterexamples, trade-offs and limits to conformance. Record the review verdict (ACCEPT DESIGN, HOLD, or NOT APPLICABLE) and the separate demonstrated capability status (PROVEN for named scope, PARTIAL, or UNPROVEN). The verdict is advice, not implementation authorization.

## Decisions and next step

Record accepted owner decisions, unresolved questions, evidence needed, smallest next experiment, and responsible person. Record reusable lessons separately from product-specific constraints. No speculative plan is evidence of a working capability.
