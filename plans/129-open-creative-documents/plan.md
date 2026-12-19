# Open timeline format

**Project:** Open timeline format

**Goal:** A creator, agent or independent developer can author, inspect, validate, edit, exchange and render supported timelines without Astrid, using an open composition language and a shared semantic toolkit that hosts can adopt instead of reimplementing timeline rules.

**Status:** active

**Owner:** timeline-format-orchestrator

**Estimate:** 52–75 human engineering days, central estimate 62, including the independent reference implementation and conformance. OCD-6 retained this estimate. Reassess it after the demo.

**Waiting on:** Verify the text, inspection and rendering results. The bounded edit and render join at the Café demo, where the orchestrator records the OTIO decision before expanding the profile.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above define the catalog record; priority and release decisions remain separate.

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary) · [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md) (supporting).

**Contributes to closure:** LS-007: initial open timeline specification and independent timeline authoring/tool witnesses for E1 and E3; timeline-side resource and variant selection semantics toward E2. Cross-domain proof and full gap closure remain separate.

**Delivery lane:** [Release 18 · timeline-format](../../releases/18/briefs/timeline-format.md). Running under the approved standalone scope. The lane brief controls launch and the task table records dependencies.

## What we deliver

A creator should be able to edit one file. An agent should be able to ask what appears at a frame, target a placement by ID and preview a change without reading the whole interchange file. The reference implementation owns those rules. Keep OpenTimelineIO (OTIO) conversion behind the [document interface](end-state.md#what-a-creator-edits). The constrained v0 profile remains authoritative under [D2 and D15](inputs.md#owner-decisions).

At OCD-9c record three results separately in the [Café demo](acceptance.md#café-twice). Can stock OTIO read the cut? Does Teimlein recover authored intent? Which external changes can safely return? Record the choice, limits and smallest failing fixture alongside the revised estimate. Use the existing demo decision and keep independent work moving. A change of document authority requires a separate version and migration decision.

## Outcome and scope

Make the timeline format a useful standalone open standard, with Astrid as a consumer rather than a required host. The next design iteration aims at one reusable implementation of general-purpose timeline semantics, not just a common interchange schema. [Shared end-state and ownership](end-state.md) records the proposed repository shape, boundaries, cross-plan sequencing and effort. [Design principles](design-principles.md) govern the boundary: standardize composition, not creation; any audiovisual producer can participate through compatible rendered output or an adapter, with optional richer interfaces. The owner narrowed Plan 129 on 2026-12-07 to timelines only. Retain the broader aspiration and historical [design notes](design-notes.md); no writing/image/3D editor or universal creative-document schema in this project.

**Phase A — design and compatibility:** Inventory current TimelineConfig, Runtime shot composition and native commands, Agent show/code/sheet, media identity/variants, registered render elements (including raw timed JavaScript/Python files, optional named controls/defaults (evaluate explicit positional shorthand), local path and managed ID references, media slots, trajectories and live-world adapters) and relevant interchange standards (including OpenTimelineIO). Compare reusing/extending existing formats with a dedicated human-readable serialization. Specify a small core, exact timing, recursive composition and placement, layers, effects, transitions, external resources, variants, extension mechanism, validation and progressive inspection. Define an explicit feature/support matrix, minimal engine-neutral render boundary and a representative complex timeline fixture. Distinguish frame/sequence output, alpha, audio sync and optional adapter capabilities; do not make a pack or programming language part of core. Review [standard and tooling brief](standard-and-tooling.md) and challenge choices before freezing a v0 scope.

**Phase B — standalone format and tools:** Prepare for independent review a versioned, open specification, machine-readable schema/grammar, examples, validator, canonical formatter, common semantic operations and conformance fixtures. A person can create or edit a text file directly, validate it without a running Astrid installation, and use language-neutral tools to inspect, query and make edits. Provide a pure semantic library for time mapping, composition evaluation, validation, querying, typed edits, diffs and resource/parameter binding semantics, separated from storage, application authority and rendering I/O. Prove Python and TypeScript consumers against that one implementation through the Python reference implementation and versioned batch CLI. Measure before adding native bindings. No duplicate semantic engine per language. Provide a bounded standalone rendering witness for core features, a versioned extension contract that permits a simple script with no custom controls through to rich typed inputs, motion and scene controls, and independently authored extension witnesses, with explicit behavior when an extension is unavailable. Investigate adapters for existing editorial interchange and document representational losses.

**Move A — one portable Rust+WASM semantic core.** The one semantic implementation is a **portable Rust core**: a native library and versioned CLI for hosts such as Astrid Runtime and the CLI, and a **WASM build for speculative Browser preview**. Python and TypeScript reach that same core through reviewed bindings, so no language reimplements editing rules; measure before adding further bindings beyond Python and TypeScript, and treat WASM as the host-neutral preview target rather than a second semantic engine. Astrid adopts this core as its single timeline authority in Release 20 (see [Release 19's Rulings](../../releases/19.md#rulings)); Plan 129 stays independently useful and complete without Astrid.

**Separate downstream projects:** [Plan 130 — Astrid adoption and migration](../130-adopt-open-timeline-format/plan.md) owns representation migration, client read/inspection adapters and renderer integration; [Plan 102 — One native timeline engine](../102-one-timeline-engine/plan.md) owns Astrid's authoritative edit-provider and preview cutover to this library, not a second generic engine. Plan 129 must be independently useful and complete without that work; Astrid is a prospective consumer and prior-art reference, not a required test environment or implementation dependency.

Out: Astrid integration, migration, production code changes or Astrid release qualification; other creative document formats, generic cross-domain variant infrastructure beyond what timeline use proves necessary, a mandatory Runtime storage rewrite, new application/editor suite, arbitrary code execution by a parser, unsupported format conversion presented as lossless, product work before its authorization, or Release 17 scope changes.

## Existing work and decision

Astrid already has a shared schema, an immutable shot/occurrence contract, revision-bound native edit operations and several textual projections. Build on those semantics and test whether a standard can extend existing interchange rather than duplicate it. Plan 100 separates resource contracts from domain engines; Plan 102 owns authoritative product edit integration; Plan 129 owns general-purpose deterministic timeline operations and the independently usable format, tools and conformance, not Runtime transaction authority. Use the existing [design notes](design-notes.md) as hypotheses; the narrower [standard and tooling brief](standard-and-tooling.md) is the active design input. See [inputs](inputs.md#planning-evidence).

## Sequence and readiness

Inventory and pin sources; derive core and complex fixture; design text/semantic model, resources and extensions in parallel; reconcile tooling, conformance and standards compatibility; independent challenge and v0 decision; then verify the independent repository and begin the authorized standalone implementation. The downstream adoption project has its own independent scope, evidence and release decisions. [Tasks](tasks.md) distinguish design cards from contingent implementation outcomes. Record exact repository, routes, checks, effort and review stops before dispatch. No product run or spend is authorized by this planning update.

Aim first for a bounded, independently useful timeline (roughly 20–30 engineering days of cumulative effort): ordinary media/audio, nested placement, exact timing, validate/format/edit and a small render witness. Expand only against the accepted complex and extension witnesses; this early milestone does not replace full Plan 129 completion.

## Interfaces and handoff

Consume exact TimelineConfig/Runtime/Agent/App revisions, Plan 106 findings when available, Plan 100 resource contracts, Plan 102 timeline semantics, Plan 126 statuses/shot plans and Plan 128 renderer boundaries. Produce the open spec, grammar/schema, pure semantic engine, language-neutral operation and evaluation contracts, bindings, portable fixtures and reference tools in an independently usable package/repository under the [approved terms](inputs.md#owner-decisions); hand off released/versioned artifacts, conformance corpus and supported-profile inventory to Plans 130 and 102. Coordinate with Plan 100 on resource/authority boundaries and Plan 102 on existing edit oracles without requiring their product implementation. Plan 43 can later learn from the results but is not a dependency or deliverable. Version the interchange and extension contracts independently of Astrid releases; do not silently assign a new owner to existing product data.

## Completion

- A small hand-written text document and a genuinely complex three-shot example validate, format and round-trip with the same authored semantics; stable IDs, units, nested timing, layer order, effects, resource references, alternatives and unknown extension data are preserved or explicitly refused.
- Python and TypeScript consumers independently access the same documented operation/validation surface backed by one reference implementation and conformance corpus; equivalent edit batches and time/evaluation queries give equivalent normalized results, and the library performs no authoritative workspace writes. A third party edits a file without Astrid and obtains useful diagnostics for invalid syntax, references, timing, cycles and unsupported capabilities.
- A standalone implementation renders a declared core subset; extension witnesses cover a timed script without custom controls, optional named controls/defaults and typed multiple media inputs, local path and managed ID resolution with the same semantics, a trajectory/cue-driven character, a world adapter with camera and time bindings, and an independent extension, including transparent/opaque and synchronized audio output and a sequence-only producer. Demonstrate generic inspection/editing and safe, explicit missing/unsupported capability behavior. See [the executable-element brief](standard-and-tooling.md#executable-elements-progressive-capability-not-a-mandatory-framework).
- An independent consumer, with no Astrid installed or imported, opens, edits, validates and renders a supported complex timeline using public contracts. Prepare the exact standalone artifacts, conformance results and compatibility documentation for handoff. Publication requires a separate owner decision. Astrid-specific migration and parity are not completion gates.
- All claims specify capability profile, source versions, actual test evidence and limits. Design completion alone does not establish these implementation outcomes or close LS-007.
