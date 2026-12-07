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

### Existing evidence to reuse

- [Into the Minkhole native example timeline](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/examples/into-the-minkhole/timeline.json) references named pack elements and separate parameter specification files, alongside ordinary audio media. Its chat clip begins at 17 seconds and lasts about 22.333 seconds. This is a checked-in example, not the inaccessible local .astrid project.
- [Mink performer declaration](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/mink-performer/element.yaml), [movement model](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/shared/mink/model.ts) and [Remotion component](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/mink-performer/component.tsx) separate anchors, timed run/settle/wave cues and typed parameters from sprite rendering, interpolation, facing and validation. The performer can already render with transparency.
- [Python chat-handoff descriptor](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/elements/effects/chat-handoff/element.yaml) and [renderer](https://github.com/banodoco/astrid-marketing/blob/main/resources/video/rendering/python/chat_handoff.py) expose a question, cutFrames and mediaBindings, consume pack assets and emit RGBA frames; substantial choreography and occlusion remain implementation-specific. The existing sequence fixes design FPS/frame count, so arbitrary retiming or random access cannot be assumed.
- [Three.js world authoring contract](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/rendering/docs/references/worlds-authoring.md) distinguishes timeline/source time, world time, authored cameras, named events, free view and deterministic frame evaluation. Reuse its separation of world implementation and placement rather than embedding a new scene engine in the timeline.

Inventory exact source revisions and current Plan 125/128 adapter interfaces before choosing the extension protocol. Do not assume the illustrative syntax or generic trajectory support exists today.

### Required discriminating witnesses

The design and later separately authorized implementation should exercise an opaque or transparent seven-second script with no custom controls, the same class of source with one editable scalar and one or multiple media slots, a Mink-like trajectory/cue element, a Three.js source with exposed camera/world-time, and an independently contributed pack element/effect. Demonstrate ordinary timeline edits, placement/compositing and local-time behavior without modifying implementation code, and generic controls generated from declarations. Test that changing only a media binding or trajectory does not alter unrelated fields. Verify exact dependency resolution, missing required inputs, incompatible media, invalid units or curves, unsupported renderer/seek, unknown parameters/versions, and explicit refusal of unauthorized executable code. A reader without the renderer still parses, inspects, formats and preserves the declaration; it reports inability to render when needed. A source must never execute merely because a person or agent opens, validates, searches, or formats a document.

## Resource references and flexible element arguments

Owner direction, 2026-12-07: support both ordinary local project files (including raw JavaScript and Python sources) and stable managed IDs in hosts such as Astrid. Element authors may expose no arguments, a few defaulted controls, named media inputs or richer data. Keep the invocation lightweight and language-neutral; do not make a local creator set up a media database, pack registry or full UI schema merely to use a script.

### Identity is separate from location

Distinguish (1) the stable identity of an element occurrence on a timeline, (2) the identity/reference of the media or executable source it consumes, and (3) the resolved immutable artifact or file content at a particular revision. A path is a locator, not necessarily a stable identity; a managed media ID is not a filesystem path. A reference can resolve through an explicitly typed local-file, managed-resource or package resolver. Hosts must not infer that a string is an ID merely because it looks like one, or pass arbitrary paths as managed IDs.

Illustrative equivalent forms (notation and locator syntax are not settled):

```text
track picture:
  background: file("./media/street.mp4") 0s..7s
track foreground:
  swing: js("./elements/swing.js") 0s..7s
  mink: python("./elements/mink.py") 0s..7s
    sprite: file("./media/mink.png")
```

```text
track picture:
  background: media("media_abc") 0s..7s
track foreground:
  swing: element("element_xyz") 0s..7s
  mink: element("element_mink") 0s..7s
    sprite: media("media_def")
```

The same logical composition and operation model applies to both. A managed host can resolve resource IDs through its own authorized resolver and retain revision/digest pins; standalone tooling can resolve paths without the host. A script source may also be a managed/versioned resource; keep the script reference distinct from the media input and from the occurrence ID. A reusable named resource alias is optional, not a prerequisite for the simplest local document.

```text
resources:
  portrait: file("./images/portrait.png")
  grain: media("media_grain")
  reveal: file("./effects/reveal.js")

track foreground:
  reveal-one: run($reveal, picture=$portrait, texture=$grain) 0s..7s
  reveal-two: run($reveal, picture=$portrait, intensity=0.3) 7s..14s
```

Proposed default: resolve relative paths from the declaring document (or an explicitly declared project/package root), not from whichever terminal directory happens to invoke the renderer. The CLI may accept the document path relative to the shell or an explicit base for stdin; nested files must retain an unambiguous resolution base. Moving the whole project should not break internal relative links. Distinguish portable relative references, explicitly external absolute references and managed IDs. Define packaging/export of dependencies, relocation, resolver permissions, missing references, path traversal/symlinks and pinning. Never silently upload, fetch, execute, or rewrite an external reference. Publication or reproducible render records the exact resolved dependencies; editing a source can remain live in a working document.

### Lightweight argument binding with optional declarations

Investigate Python-like positional and keyword arguments, or a single named property map with equivalent shorthand. No custom arguments is a valid invocation; omit empty parameter sections. A component can expose a small argument declaration independent of its execution language. A richer schema can be supplied when a creator needs media pickers, sliders, trajectory editors, animation or validation. Prefer a single calling/binding model rather than separate frameworks for Python, JavaScript and packs.

```text
element reveal:
  source: file("./effects/reveal.js")
  arguments:
    picture: image
    texture: image? = null
    intensity: number = 0.6
    direction: string = "east"
    trajectory: trajectory2d? = null
  output: rgba

track foreground:
  a: reveal($portrait) 0s..7s
  b: reveal($portrait, intensity=0.3) 7s..14s
  c: reveal(picture=$portrait, texture=$grain, direction="west") 14s..21s
```

Arguments without defaults can be required; explicitly nullable/optional slots may be omitted or supplied as null only as declared. Omitted values use declared defaults; an explicit null, zero, false or empty list must not be mistaken for omission. Named arguments can be supplied in any order. If positional shorthand is retained, bind it only against an explicit stable order; reject duplicate positional/named binding, extra/unknown arguments and missing required arguments. Define versioning if parameter names or positional order change. Evaluate whether a named-only core with optional positional sugar is simpler. Values may be scalars, arrays, structured values, typed resource references or time-dependent curves/trajectories as declared. The host can discover names, defaults, required media slots and supported controls without executing the script. Do not make Python signature reflection or JavaScript module evaluation the normative way to discover defaults.

A completely raw local script can be referenced directly with no custom manifest when it conforms to a documented minimal adapter calling/output convention (or a small explicit wrapper). The renderer receives host context such as local time, frame window, size, FPS and admitted input bindings separately from user arguments. A script can ignore optional host features. It must not be assumed that any arbitrary JS/Python file can render frames; document entry selection, e.g. a standard export/function, or explicit entry, without fixing syntax prematurely. Imported modules must not execute during parse, format or validation. Optional declarations can live alongside the script, in the document or in a registered pack manifest if the design proves these equivalent; avoid competing default sources.

### Required proof additions

Use a standalone folder with a relative media file and raw JS and Python element sources, and the same logical fixture resolved through a mock or actual authorized managed-ID provider. Move the folder and invoke the CLI from another working directory; equivalent references still resolve. Verify no-argument invocation, omitted defaults, named overrides, positional shorthand if adopted, one and multiple media slots, invalid argument names/types, duplicate binding, null versus omitted, absent paths/IDs, wrong locator kind, untrusted script and revoked resource access. Verify ID/alias/occurrence distinction, immutable publication pins and equivalent normalized binding semantics from Python and TypeScript tooling. A read-only validator can report structural validity and unresolved capabilities without executing any user code.

## Interchange and open stewardship

Review OpenTimelineIO and other relevant editor/renderer interchange before choosing a new standard. Document which semantics translate losslessly, which need extension metadata and which cannot be represented; provide explicit degradation reports. Reuse existing primitives and libraries when they meet the outcome. Define public spec versioning, a suitable open license, transparent change proposals, compatibility/deprecation policy, independent implementation tests and examples. Package layout and governance details are decisions to review, not assumed standards-body acceptance.

The independent conformance suite should cover syntax/semantic round trips, exact timing, source and composition identity, layer order, masks/effect targets, missing assets and incompatible variants, cycles, unknown fields, extension version mismatch, malformed input, deterministic formatting, equivalent edits from Python and TypeScript, and core rendering witnesses. Define comparison oracles per profile (semantic equality or stated pixel/audio tolerance), not universal pixel equivalence across arbitrary backends.

Start with the smallest genuinely useful timeline language and reference tools. Prove a rich example and a third-party extension before promoting broad support. Generalizing to writing or other creative document formats is outside this project; preserve independently reusable resource references without forcing those future domains into timeline semantics.
