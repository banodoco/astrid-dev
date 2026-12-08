# Open timeline format

**Project:** Open timeline format

**Goal:** A creator, agent or independent developer can author, validate, inspect, edit and exchange complex timelines in an openly specified format without depending on Astrid or a particular programming language.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD — phase the implementation after the design and compatibility investigation.

**Waiting on:** independent scope challenge, exact source and interchange inventory, agreed v0 boundary, independent repository/package and implementation authority. Astrid release placement is not a dependency of this project.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above define the catalog record; priority and release decisions remain separate.

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary) · [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md) (supporting).

**Contributes to closure:** LS-007: initial open timeline specification and independent timeline authoring/tool witnesses for E1 and E3; timeline-side resource and variant selection semantics toward E2. Cross-domain proof and full gap closure remain separate.

## Outcome and scope

Make the timeline format a useful standalone open standard, with Astrid as a consumer rather than a required host. [Design principles](design-principles.md) govern the boundary: standardize composition, not creation; any audiovisual producer can participate through compatible rendered output or an adapter, with optional richer interfaces. The owner narrowed Plan 129 on 2026-12-07 to timelines only. Retain the broader aspiration and historical [design notes](design-notes.md); no writing/image/3D editor or universal creative-document schema in this project.

**Phase A — design and compatibility:** Inventory current TimelineConfig, Runtime shot composition and native commands, Agent show/code/sheet, media identity/variants, registered render elements (including raw timed JavaScript/Python files, optional named controls/defaults (evaluate explicit positional shorthand), local path and managed ID references, media slots, trajectories and live-world adapters) and relevant interchange standards (including OpenTimelineIO). Compare reusing/extending existing formats with a dedicated human-readable serialization. Specify a small core, exact timing, recursive composition and placement, layers, effects, transitions, external resources, variants, extension mechanism, validation and progressive inspection. Define an explicit feature/support matrix, minimal engine-neutral render boundary and a representative complex timeline fixture. Distinguish frame/sequence output, alpha, audio sync and optional adapter capabilities; do not make a pack or programming language part of core. Review [standard and tooling brief](standard-and-tooling.md) and challenge choices before freezing a v0 scope.

**Phase B — standalone format and tools:** Subject to separate implementation authorization, publish a versioned, open specification, machine-readable schema/grammar, examples, validator, canonical formatter, common semantic operations and conformance fixtures. A person can create or edit a text file directly, validate it without a running Astrid installation, and use language-neutral tools to inspect, query and make edits. Prove Python and TypeScript consumers using a common CLI/protocol or equivalent shared fixtures; no requirement to reimplement every operation in each language. Provide a bounded standalone rendering witness for core features, a versioned extension contract that permits a simple script with no custom controls through to rich typed inputs, motion and scene controls, and independently authored extension witnesses, with explicit behavior when an extension is unavailable. Investigate adapters for existing editorial interchange and document representational losses.

**Separate downstream project:** [Plan 130 — Astrid adoption and migration](../130-adopt-open-timeline-format/plan.md) owns importing, adapting, migrating and eventually replacing Astrid's existing timeline representation. Plan 129 must be independently useful and complete without that work; Astrid is a prospective consumer and prior-art reference, not a required test environment or implementation dependency.

Out: Astrid integration, migration, production code changes or Astrid release qualification; other creative document formats, generic cross-domain variant infrastructure beyond what timeline use proves necessary, a mandatory Runtime storage rewrite, new application/editor suite, arbitrary code execution by a parser, unsupported format conversion presented as lossless, product work before its authorization, or Release 17 scope changes.

## Existing work and decision

Astrid already has a shared schema, an immutable shot/occurrence contract, revision-bound native edit operations and several textual projections. Build on those semantics and test whether a standard can extend existing interchange rather than duplicate it. Plan 100 separates resource contracts from domain engines; Plan 102 owns authoritative timeline operations. Plan 129 owns the independently usable timeline format, tooling and conformance proposal, not Runtime transaction authority. Use the existing [design notes](design-notes.md) as hypotheses; the narrower [standard and tooling brief](standard-and-tooling.md) is the active design input. See [inputs](inputs.md#planning-evidence).

## Sequence and readiness

Inventory and pin sources; derive core and complex fixture; design text/semantic model, resources and extensions in parallel; reconcile tooling, conformance and standards compatibility; independent challenge and v0 decision; only then scope/authorize standalone implementation. The downstream adoption project has its own independent scope, evidence and release decisions. [Tasks](tasks.md) distinguish design cards from contingent implementation outcomes. Record exact repository, routes, checks, effort and review stops before dispatch. No product run, release assignment or spend is authorized by this planning update.

## Interfaces and handoff

Consume exact TimelineConfig/Runtime/Agent/App revisions, Plan 106 findings when available, Plan 100 resource contracts, Plan 102 timeline semantics, Plan 126 statuses/shot plans and Plan 128 renderer boundaries. Produce the open spec, grammar/schema, portable fixtures and reference tools in an independently usable package/repository (location and license to agree); hand off a released/versioned independent contract, conformance corpus and supported-profile inventory to Plan 130; coordinate with Plans 100/102 on existing semantics without depending on their implementation or changing their accepted scope. Plan 43 can later learn from the results but is not a dependency or deliverable. Version the interchange and extension contracts independently of Astrid releases; do not silently assign a new owner to existing product data.

## Completion

- A small hand-written text document and a genuinely complex three-shot example validate, format and round-trip with the same authored semantics; stable IDs, units, nested timing, layer order, effects, resource references, alternatives and unknown extension data are preserved or explicitly refused.
- Python and TypeScript consumers independently access the same documented operation/validation surface and conformance corpus. A third party edits a file without Astrid and obtains useful diagnostics for invalid syntax, references, timing, cycles and unsupported capabilities.
- A standalone implementation renders a declared core subset; extension witnesses cover a timed script without custom controls, optional named controls/defaults and typed multiple media inputs, local path and managed ID resolution with the same semantics, a trajectory/cue-driven character, a world adapter with camera and time bindings, and an independent extension, including transparent/opaque and synchronized audio output and a sequence-only producer. Demonstrate generic inspection/editing and safe, explicit missing/unsupported capability behavior. See [the executable-element brief](standard-and-tooling.md#executable-elements-progressive-capability-not-a-mandatory-framework).
- An independent consumer, with no Astrid installed or imported, opens, edits, validates and renders a supported complex timeline using public contracts. Publish the exact standalone artifacts, conformance results and compatibility/loss documentation that downstream adoption can consume. Astrid-specific migration and parity are not completion gates.
- All claims specify capability profile, source versions, actual test evidence and limits. Design completion alone does not establish these implementation outcomes or close LS-007.
