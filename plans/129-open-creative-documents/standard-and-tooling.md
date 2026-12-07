# Open timeline standard and standalone tooling — design brief

2026-12-07: current project focus. Earlier broader creative-document discussion is retained in [design notes](design-notes.md) but other formats are out of scope. This is a proposal, not an accepted normative specification.

## Adoption test

Someone who has never installed Astrid can write a timeline in a text editor, validate it, inspect it at different depths, programmatically modify it and render its declared portable subset. Another implementation can consume the same document without importing Banodoco private code. Astrid must not be required for the specification, parser, validator, formatter or standalone editing tools. Aim for Markdown-like ease at the simple end and precise compositional semantics at the complex end.

## Format boundary

Separate the normative semantic model, human-readable notation/serialization, resource resolution, extension capability declarations, and operation contracts. A text file may be the portable source of truth outside Astrid; inside Astrid, import/export and guarded edits must preserve authoritative revisions without creating a second writer. Investigate whether a standalone text representation or an existing structured format with a complete text notation best satisfies this. Readability and direct editing are required; exact punctuation and storage implementation are not predetermined.

A deliberately small portable core should express media, tracks, timed placements, nested compositions, explicit order/alpha, source trims, speed, basic text, audio, simple fades and effects, exact time units, references and stable identities. Define profiles for richer curves, masks, transitions, procedural renderers, cross-track targeting and variants, rather than make every implementation support all features. Preserve the full complex design as future capability candidates. Decide whether unknown data can be preserved in a compatible extension envelope or must be rejected; never claim rendering success when essential semantics were skipped.

Illustrative minimal text (not fixed grammar):

```text
# Winter
fps: 24
track picture:
  intro: $street 0s..8s
  cafe: @cafe 8s..20s
track music:
  score: $winter throughout
```

A complex fixture should include overlapping/nested shots, independent global layers, fades that reveal lower imagery, a parent effect across multiple shots, a procedural Python element with declared parameters, a resource used in multiple timelines with local selection, and a missing/unsupported extension. Specify the mapping between source, local and film time and the exact expected evaluation at boundaries.

## Tools for any programming language

Prefer a small shared semantic API plus a standalone CLI with stable machine-readable inputs/outputs, so any language that can invoke a process or protocol can use the tools. Evaluate native bindings, a portable executable or WASM only when useful; do not duplicate core editing rules per language. Python and TypeScript are the initial cross-language witnesses, not the limit. Use a typed operation contract and structured diagnostics with stable codes, source ranges, object IDs, severity, explanation and suggested fix when possible.

Illustrative commands (names to settle in design):

```text
timeline validate film.tl --json
timeline format film.tl --check
timeline show film.tl --depth 1
timeline show film.tl --at 9s --json
timeline inspect film.tl /picture/cafe
timeline query film.tl --type effect
timeline edit film.tl --ops changes.json --dry-run
timeline diff before.tl after.tl
timeline render film.tl --range 8s..12s
timeline capabilities
```

A direct hand edit runs through parse → structural and semantic validation → capability/resource checks → optional canonical format, preview or render. A programmatic edit can return a proposed patch, normalized result and diagnostic report, with expected revision/hash where relevant; it must not overwrite on stale state. Tools should work on files offline and not require a service for simple edits. Where authoring is integrated with Astrid, use its existing permission, idempotency, undo and commit route. Avoid shell-specific or language-specific expressions in the normative document.

## Extending the format without fragmenting it

Define a minimal extension envelope with stable namespace/type/version, typed parameter schema, declared input/output media or composition ports, units/defaults/animatability, deterministic evaluation assumptions, required capabilities and optional fallback/proxy. Specify version negotiation, compatibility, unknown-field preservation, diagnostics and portable dependencies. Separate an extension's declaration from its executable implementation; parsing, validation, formatting and inspection must not execute referenced Python/JS/shaders or implicitly install packages. Rendering is a deliberate action with trust/permission policy, pinned implementation and explicit unsupported outcomes. A custom type can expose parameters to a generic inspector even if no compatible renderer is installed.

Illustrative declaration and use:

```text
extension org.example.running-character@1:
  inputs: {sprite: image}
  params:
    speed: {type: number, min: 0.1, max: 3}
    position: {type: vector2, animatable: true}
  output: rgba
  requires: [python-renderer]

track character:
  mink: org.example.running-character@1() 1s..10s
    sprite: $mink-sprites
    speed: 1.4
```

Challenge the distinction between standard built-ins, optional capability profiles, vendor extensions and external resources. An independent contributor should be able to define an effect, source, transition or tool without changing the core grammar or forking Astrid. Extension data should remain editable/round-trippable when another reader does not support execution. Critical unknown features must cause explicit inability to validate/render fully; optional opaque metadata is not the same as missing render semantics. Establish conformance levels for reader, editor, validator and renderer rather than a single vague compatibility label.

## Interchange and open stewardship

Review OpenTimelineIO and other relevant editor/renderer interchange before choosing a new standard. Document which semantics translate losslessly, which need extension metadata and which cannot be represented; provide explicit degradation reports. Reuse existing primitives and libraries when they meet the outcome. Define public spec versioning, a suitable open license, transparent change proposals, compatibility/deprecation policy, independent implementation tests and examples. Package layout and governance details are decisions to review, not assumed standards-body acceptance.

The independent conformance suite should cover syntax/semantic round trips, exact timing, source and composition identity, layer order, masks/effect targets, missing assets and incompatible variants, cycles, unknown fields, extension version mismatch, malformed input, deterministic formatting, equivalent edits from Python and TypeScript, and core rendering witnesses. Define comparison oracles per profile (semantic equality or stated pixel/audio tolerance), not universal pixel equivalence across arbitrary backends.

Start with the smallest genuinely useful timeline language and reference tools. Prove a rich example and a third-party extension before promoting broad support. Generalizing to writing or other creative document formats is outside this project; preserve independently reusable resource references without forcing those future domains into timeline semantics.
