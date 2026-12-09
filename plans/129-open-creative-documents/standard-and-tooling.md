# Open timeline standard and standalone tooling — design brief

2026-12-07: current project focus. Earlier broader creative-document discussion is retained in [design notes](design-notes.md) but other formats are out of scope. This is a proposal, not an accepted normative specification.

The concise [design principles](design-principles.md) govern this investigation: standardize composition, not creation. Any compatible audiovisual producer can participate through materialized media or a generic adapter, and optional pack abstractions do not become mandatory format dependencies.

The 2026-12-09 planning refinement in [shared end-state and ownership](end-state.md) proposes a single independent semantic engine for these tools and for Astrid's eventual adoption; it does not freeze the grammar or implementation language.

## Project boundary

The owner separated independent format development from Astrid adoption. The standard, tools, adapters, conformance corpus and reference renderer must work without Astrid; existing Astrid contracts are research and compatibility inputs, not dependencies. No Astrid integration, migration, production parity or release qualification is in Plan 129. [Plan 130](../130-adopt-open-timeline-format/plan.md) consumes the standalone versioned outputs and owns the later adoption. Where this brief describes integrated authority, it specifies the future consumer boundary, not a Plan 129 implementation task.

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

## Executable elements: progressive capability, not a mandatory framework

Owner direction, 2026-12-07: an element may be as simple as a Python script that produces visuals for a timed interval, or expose increasingly rich controls, image/video/audio inputs, multiple slots, trajectories and other structured creative instructions. Do not require a bespoke UI, full parameter schema, or specialized motion language to place a simple renderer. Do not force a complex scene to be decomposed into primitive clips. A single extensible element/placement contract should support both ends.

### Five illustrative uses of the same element contract

These examples explore notation, not a frozen grammar or five distinct extension systems. For portable execution, the script/package must identify its entry, declared rendering interface, version or content identity, required runtime and output contract. A local file is a valid authoring reference; a portable or published document must resolve and retain its exact dependency closure. Bare arbitrary scripts are not automatically compatible renderers.

**1. A simple executable source, with no custom controls**

```text
track foreground:
  swing: python("./elements/swing.py") 0s..7s
```

The implementation can generate the entire animation internally. The host gives it a bounded local-time/frame window, dimensions, frame rate and declared inputs; it returns RGBA frames or another defined visual output. Normal timeline placement, trim, transforms, opacity, blend and effects are still available at the host level even if the script exposes no internal properties. A renderer may produce a full opaque image or an alpha-bearing overlay; its output contract must make that distinction clear. A sequence renderer is acceptable as well as a frame-addressable implementation: define time/range, seek, caching, state and deterministic replay capabilities instead of pretending all engines support random access.

**2. Optional exposed controls**

```text
track foreground:
  swing: python("./elements/swing.py") 0s..7s
    speed: 1.4
    amplitude: 30deg
    color: "#d9b677"
```

The component declares typed, optional controls, defaults, ranges, units and whether a control is animatable or constant. Generic visual inspectors and textual tools can read the declarations and edit those values without understanding the algorithm. An implementation may expose nothing, a few scalar controls, or richer typed records. An undeclared control is not silently accepted as a functioning input.

**3. Explicit resource slots, including multiple inputs**

```text
track foreground:
  reveal: python("./elements/reveal.py") 0s..7s
    inputs:
      picture: $portrait-v2
      mask: $portrait-mask
      texture: $paper-grain
      music: $score
    intensity: 0.6
```

The component contract declares named typed slots, cardinality (one or many), required/optional status and supported media kinds. The host resolves typed immutable references and grants only the admitted resources, not unrestricted workspace paths. The same image family can be used by multiple timelines, a 3D world or another component. Changing a binding is an edit to this occurrence, not a mutation of the underlying resource. Specify input clocks, trim/sample semantics and how an effect consumes an upstream composite versus independent resource inputs. A missing required slot or incompatible type is an actionable diagnostic, never fabricated input.

**4. Shared trajectory/automation, with domain-specific behavior**

```text
track foreground:
  mink: performer() 0s..7s
    inputs:
      sprites: $mink-sheets
    size: 25%
    trajectory:
      space: canvas-normalized
      interpolation: ease-in-out
      points:
        0s: [-9%, 78%]
        2s: [44%, 78%]
        5s: [85%, 60%]
    cues:
      2s: wave for 1s
      5s: jump for 0.5s
```

Investigate reusable typed curves, trajectories, anchors, events and bindings as optional standard capabilities. A trajectory is creative data with an explicit coordinate space, local time base, interpolation, boundary behavior and target. Distinguish a host placement transform (moves the complete output) from an element's internal motion input (the element interprets the path, animation gait and occlusion); do not apply both accidentally. An element can opt into a trajectory port, provide a specialized cue grammar, or keep motion entirely in code. Tools can visualize and edit a standard curve without executing the renderer. The component owns its action/pose semantics, not the general timeline parser.

**5. A separately implemented world or richer scene**

```text
track picture:
  approach: threejs("./worlds/village/") 0s..8s
    camera: street-approach
    world-time: 0s..8s
  window: threejs("./worlds/village/") 8s..16s
    camera: cafe-window
    world-time: 4s..12s
track foreground:
  mink: performer() 2s..14s
```

The world retains its scene geometry, occlusion, lighting, internal events and animation. The timeline controls its occurrence, camera binding and time mapping when exposed by its contract. A 2D Mink overlay is a separate compositing element; a Mink inside the world is a world-specific object, not implicitly depth-sorted with the flat overlay. The format is not a universal 3D scene language. Python, browser/Three.js, Remotion and contributed adapters should follow the same declared element/output and timing boundary where applicable.

### Direct source files, resource identities and optional named bindings

Owner direction, 2026-12-07: support local raw JavaScript and Python sources without a heavyweight pack, optional named variables/controls (including none), defaults and resource inputs addressed either by ordinary file locations or by IDs supplied by an integrating host such as Astrid. A developer working in a terminal should be able to author a small project with just files and a timeline, and use the same semantic format in a managed workspace. These are requirements to investigate; notation and adapter ABI are illustrative, not frozen.

**Resource identity is not placement identity.** Give each placed element its own stable ID/address (including generated elements that have no media asset). Refer to its source separately: a materialized media resource, a code/module resource or a composition. Do not assign a fake media ID to a procedural clip. A managed host may use its own media IDs for images, video, audio and materialized outputs, and appropriate typed resource/file IDs for executable sources; a local project can use paths instead. A document alias is optional, not the authority of the resource or clip. Multiple placements can refer to one resource with separate timing, values and variants.

Illustrative references (names are not committed syntax):

```text
track picture:
  background: file("./media/street.mp4") 0s..7s
track foreground:
  mink: js("./elements/mink.js") 0s..7s

# Equivalent style of binding in a managed workspace:
track picture:
  background: media("media_024") 0s..7s
track foreground:
  mink: js(resource("file_087")) 0s..7s
```

Define a typed reference/resolver boundary, not Astrid-specific syntax or a universal filesystem layout. A file path and a managed ID may resolve to the same content; do not make all references opaque IDs or assume an ID is a path. Prefer document-relative paths for named documents so moving a portable project directory does not change semantics; the CLI resolves the document argument relative to the terminal's working directory, and an explicit base (such as `--base .`) can support a working-directory-relative authoring mode, including stdin. Specify relative reference bases for included documents/modules and imported packages. No implicit search of the machine, path traversal outside an admitted scope or fallback from a missing ID to an unrelated local file. Resolve, validate and report the exact resource kind, revision/digest, location and missing dependencies; retain immutable closure for published/rendered revisions. A portable export can carry files plus a relocation map rather than require another tool to understand Astrid's database. Local paths are ordinary authoring conveniences, not blanket permission for a renderer to read the host filesystem.

**Optional named arguments instead of mandatory custom schemas.** The useful analogue is named/keyword arguments with default values. A simple file can implement an adapter's conventional render entry point with only the required host context; a named export/function can be selected explicitly where the adapter supports it. An element author may expose no custom variables, a short list of named variables, or a full typed declaration. Evaluate a concise inline exposure list as a lightweight allowlist of public parameter names; `expose: []` explicitly exposes none. Omission uses declared adapter/module metadata if available, otherwise no custom controls; never discover variables by executing untrusted code or guessing arbitrary local/global variables. Do not require a separate manifest for a simple script following an adapter convention. An optional adjacent declaration, explicit inline declaration, or safe static module metadata can add type, default, units, range, label, resource-slot kind/cardinality, animatability and constraints when needed. A list of names alone does not establish those richer facts or make an inferred value type authoritative.

```text
element mink = js("./elements/mink.js", export="render")
  expose: [speed, size, sprite]
  defaults: {speed: 1.4, size: 0.25}
  inputs:
    sprite: image

track foreground:
  mink-1: mink() 0s..7s
    sprite: file("./media/mink.png")

  mink-2: mink() 8s..15s
    speed: 0.8
    sprite: media("media_103")

# No exposed controls required:
track effects:
  grain: js("./effects/grain.js") 0s..15s
    expose: []
```

A Python implementation might accept `def render(context, *, speed=1.4, size=0.25, sprite=None): ...`; a JavaScript implementation might accept a host context plus an object of named arguments with defaults. The adapter defines the calling convention, not the timeline parser or a particular language signature. Resolve omitted values using the versioned public defaults where declared or the implementation's agreed defaults at execution; distinguish omitted, explicit null, explicit zero and invalid values. Decide and document precedence and mismatch handling for inline values, declarative defaults and implementation defaults, and pin the effective defaults/implementation when reproducibility matters. Required media slots must be supplied or fail, not replaced with invented content. Validate known names and types when declarations are available; with name-only or opaque sources report the extent of static validation honestly. A generic inspector can expose name-only controls conservatively and richer typed controls when a schema provides the information; it must not imply that every parameter is animatable or that every script implements the expected renderer interface.

**Minimal rendering interface, not arbitrary execution.** A raw JavaScript file may be a module implementing a documented frame or sequence renderer; it may itself use Three.js or another library. A Python file may implement the corresponding adapter. The caller supplies bounded time/frame context, output geometry and explicit admitted resource handles/arguments; the renderer supplies its declared visual/audio output. File/module references do not themselves authorize execution, installation, network access, arbitrary imports, or top-level introspection. Open/parse/show/validate/format must remain non-executing; resolve static declarations without running scripts. Execute only through a supported adapter with explicit trust, dependency and permission checks, and report unsupported renderer or missing resources accurately.

**Calling syntax and alias options (retained from the concurrent D6 planning record).** Investigate Python-like positional and keyword arguments versus a named-only property map with optional shorthand; do not select a final grammar yet. If positional binding is retained, bind it only against an explicit stable order and version changes to names/order; reject duplicate positional/named bindings, extra arguments, unknown names and missing required arguments. Named arguments can be supplied in any order. Explicit null, zero, false and empty lists are distinct from omission. Evaluate a single binding model across languages and packs. A document can optionally declare reusable named resource aliases for files or managed IDs and reuse a source with distinct occurrence parameters. For example (illustrative):

```text
resources:
  portrait: file("./images/portrait.png")
  grain: media("media_grain")
  reveal: file("./effects/reveal.js")

track foreground:
  reveal-one: run($reveal, picture=$portrait, texture=$grain) 0s..7s
  reveal-two: run($reveal, picture=$portrait, intensity=0.3) 7s..14s
```

Specify external absolute references, symlink/path traversal handling, explicit project/package root and nested declaration bases. Never implicitly fetch, upload, execute or rewrite external references. Test duplicate binding and positional shorthand if adopted, false/empty list vs omission, wrong locator kind and revoked access. Avoid competing sources of defaults or exposing private variables through language reflection.

### Additional conformance witnesses for standalone and managed use

Design and later prove the same simple timeline in an ordinary project directory (relative image/video and raw JS/Python module paths, no Astrid installed) and an integrating host (managed media and code/file IDs), with equivalent normalized timing, bindings and output for identical admitted content. Relocate a portable file project; invoke the CLI from a different directory and with an explicit base; ensure resolution is predictable rather than implicit. Exercise two placements of one executable source, one using defaults and one overriding a named argument or media slot. Compare no exposed controls, a lightweight name list and richer typed declarations, including explicit null versus omission, required slot, unknown variable, wrong type, unresolved ID, denied/out-of-scope path, incompatible adapter or unavailable dependency. Parsing and inspection must not import or execute the raw files. Independently validate the element and resource identity distinction, and preserve pinned source and input digests in a published witness. Reuse existing media selectors and element adapters from Plans 125/128 where they satisfy the contract; do not require standalone users to install Astrid or introduce a second resource authority.

### Existing evidence to reuse

- [Into the Minkhole native example timeline](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/examples/into-the-minkhole/timeline.json) references named pack elements and separate parameter specification files, alongside ordinary audio media. Its chat clip begins at 17 seconds and lasts about 22.333 seconds. This is a checked-in example, not the inaccessible local .astrid project.
- [Mink performer declaration](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/mink-performer/element.yaml), [movement model](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/shared/mink/model.ts) and [Remotion component](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/mink-performer/component.tsx) separate anchors, timed run/settle/wave cues and typed parameters from sprite rendering, interpolation, facing and validation. The performer can already render with transparency.
- [Python chat-handoff descriptor](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/chat-handoff/element.yaml) and [renderer](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/python/chat_handoff.py) expose a question, cutFrames and mediaBindings, consume pack assets and emit RGBA frames; substantial choreography and occlusion remain implementation-specific. The existing sequence fixes design FPS/frame count, so arbitrary retiming or random access cannot be assumed.
- [Three.js world authoring contract](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/rendering/docs/references/worlds-authoring.md) distinguishes timeline/source time, world time, authored cameras, named events, free view and deterministic frame evaluation. Reuse its separation of world implementation and placement rather than embedding a new scene engine in the timeline.

Inventory exact source revisions and current Plan 125/128 adapter interfaces before choosing the extension protocol. Do not assume the illustrative syntax or generic trajectory support exists today.

### Required discriminating witnesses

The design and later separately authorized implementation should exercise an opaque or transparent seven-second script with no custom controls, the same class of source with one editable scalar and one or multiple media slots, a Mink-like trajectory/cue element, a Three.js source with exposed camera/world-time, and an independently contributed pack element/effect. Demonstrate ordinary timeline edits, placement/compositing and local-time behavior without modifying implementation code, and generic controls generated from declarations. Test that changing only a media binding or trajectory does not alter unrelated fields. Verify exact dependency resolution, missing required inputs, incompatible media, invalid units or curves, unsupported renderer/seek, unknown parameters/versions, and explicit refusal of unauthorized executable code. A reader without the renderer still parses, inspects, formats and preserves the declaration; it reports inability to render when needed. A source must never execute merely because a person or agent opens, validates, searches, or formats a document.

## Interchange and open stewardship

Review OpenTimelineIO and other relevant editor/renderer interchange before choosing a new standard. Document which semantics translate losslessly, which need extension metadata and which cannot be represented; provide explicit degradation reports. Reuse existing primitives and libraries when they meet the outcome. Define public spec versioning, a suitable open license, transparent change proposals, compatibility/deprecation policy, independent implementation tests and examples. Package layout and governance details are decisions to review, not assumed standards-body acceptance.

The independent conformance suite should cover syntax/semantic round trips, exact timing, source and composition identity, layer order, masks/effect targets, missing assets and incompatible variants, cycles, unknown fields, extension version mismatch, malformed input, deterministic formatting, equivalent edits from Python and TypeScript, and core rendering witnesses. Define comparison oracles per profile (semantic equality or stated pixel/audio tolerance), not universal pixel equivalence across arbitrary backends.

Start with the smallest genuinely useful timeline language and reference tools. Prove a rich example and a third-party extension before promoting broad support. Generalizing to writing or other creative document formats is outside this project; preserve independently reusable resource references without forcing those future domains into timeline semantics.
