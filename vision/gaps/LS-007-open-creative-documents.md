# LS-007 — Creative work is not yet a portable, independently extensible document

**Aspiration:** [Open, composable creative documents](../pillars/liquid-software.md#open-composable-creative-documents) (primary) · [Continuity and iteration](../pillars/artistic-ambition.md#continuity-and-iteration) (supporting) · [Built to be found and reused](../principles/open-by-design.md#built-to-be-found-and-reused) (supporting) · **Assessment:** Open; source-observed limitations, 2026-12-07; not live product qualification.

## Desired state

A creator and agent can inspect, edit, exchange and resume the same rich creative document with compatible independent tools, retaining its structure, creative intent, alternatives, relationships and shared resource references. The creator can inspect a compact overview or precise local details, choose alternatives at their appropriate scope, and reproduce published work without dependence on a particular editor.

## Current state

The [shared timeline schema](https://github.com/banodoco/timeline-schema/blob/main/typescript/src/schemas.ts) and [Runtime composition contract](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json) define structured data; the latter explicitly specifies one-level shot composition. The [show implementation](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/timeline/cli_show.py) provides cuts, script, code and sheet projections. The [native authoring capabilities](https://github.com/banodoco/astrid-agent/blob/main/docs/timeline-authoring-capabilities.md) document restricted native sheet writes and held broader mutations. [Plan 126](../../plans/126-timeline-statuses/plan.md) extends shot inputs/statuses, while [Plan 100](../../plans/100-language-independent-foundation/architecture.md#creative-domains-one-resource-contract-separate-engines) proposes shared domain contracts. These are useful foundations; the inspected textual projections are not a complete independently editable interchange representation. The broader cross-resource variant and portability behavior remains to be inventoried; absence of a demonstrated feature is not proof of its absence everywhere.

## Gap

Creators cannot yet rely on a rich timeline document being independently exchanged and edited with all of its creative structure and alternatives intact. This is a document-level outcome, not a particular notation or storage mechanism. LS-006 concerns independent operation of the foundation and its clients, LS-003 extension composition, and LS-004 breadth of useful modality foundations. Those can succeed without preserving all editable document meaning across independent tools; conversely this outcome can be demonstrated for a timeline before a mature second editor or native core ships.

## Closure evidence

- E1 — An independently implemented tool reads and edits a complex timeline using a documented, versioned interchange contract, and Astrid reopens it without losing authored structure, stable identities, extension fields, timing, layering, intent or alternatives. Compare normalized semantics before/after, including an actual rendered witness and a text/visual edit; malformed or unsupported data is refused or explicitly preserved rather than silently discarded.
- E2 — A shared resource with alternative media is used by multiple documents and a non-timeline consumer. An explicit local choice and a following reference behave as declared, impact is inspectable, and a published revision remains reproducible after the default changes. Missing revisions, invalid selections, unauthorized changes and incompatible replacements fail visibly without corrupting other consumers.
- E3 — A person and agent can independently navigate the same substantial creative document from overview to specific element, inspect alternatives and dependencies, and use a separately built tool to make a bounded change with the same authoritative editing/undo semantics. Stale writes and unsupported operations do not silently overwrite work.

## Closure approach

First investigate existing formats, native editing, resources, variants, and the proposed shared foundation. Establish what is missing and compare a full textual serialization, structured interchange with a faithful text view, and improvements to current projections. Focus the first project on an independently usable timeline format, direct text editing, validation, generic tools and extensions. Other formats are outside its scope; broader resource interoperability remains part of the gap's closure evidence. Agree an evidence-backed domain boundary and handoff before authorizing implementation. Preserve the existing authoritative storage and commit paths unless evidence and a separately approved migration justify change.

## Route to closure

| Step | Plan | Contributes (closure evidence it delivers) | Milestone |
|---|---|---|---|
| 1 | [Plan 129](../../plans/129-open-creative-documents/plan.md) | Open timeline specification and independent timeline authoring/tool witnesses toward E1 and E3; timeline-side resource semantics toward E2 | A: reviewed direction |
| 2 | [Plan 130](../../plans/130-adopt-open-timeline-format/plan.md) | Astrid adoption, migration and real document round-trip/edit/render parity toward E1 and E3; timeline-side pinned-resource integration toward E2 | B: Astrid adoption |
| — | unplanned | E2: shared resource selection and immutable publication | C: reusable alternatives |
| — | unplanned | Remaining E1/E3 evidence beyond the standalone format and Astrid adoption, if needed | D: interchangeable tools |

Critical path: reviewed timeline format design and independent standalone implementation (Plan 129), separately authorized Astrid adoption and migration (Plan 130), then remaining resource/interoperability proof for E1–E3. No release placement implied.

## Sources and reassessment

Source links above; [Plan 106](../../plans/106-creative-foundation-investigation/plan.md), [Plan 102](../../plans/102-one-timeline-engine/plan.md), [Plan 43](../../plans/43-nonvideo-editors/plan.md), and [initial design discussion](../../plans/129-open-creative-documents/design-notes.md). Reassess against pinned source revisions and real interchange and creative journeys; a format proposal, plan completion or prettier text output alone does not close this gap.
