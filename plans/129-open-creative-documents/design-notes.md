# Initial design notes — open creative documents

Date: 2026-12-07. Derived from the creator/agent discussion. Illustrative notation, interfaces and architectural hypotheses, not a specification or implementation decision.

**Scope update:** Plan 129 is now focused solely on the open timeline format. The [standard and tooling brief](standard-and-tooling.md) is the active design input; the cross-modal examples below are retained as historical vision context, not project tasks.

## Motivation and scope

Creative documents should be open data formats, capable of rich edits with a person and agent, independently understandable in text, visualizable and programmatically inspectable/editable by tools. A timeline is one domain, not the universal container. Writing is a contrasting example: alternatives at passage, sentence and word level, contextual comparison and refinement with an agent. The owner explicitly said not to build that now. Shared media may be used in five timelines, a 3D asset, a generation workflow or a document outside any timeline. The abstraction should enable this without duplicating media or coercing words into clips.

## Existing architecture and questions

TimelineConfig has tracks and clips plus theme, metadata and extensions. Runtime has separate shot definitions, immutable internal timeline revisions and parent occurrences; currently one level. Agent show has cuts, script, code, sheet, native sheet, summary, time/clip inspection and JSON projections. The native sheet retains stable scoped row identities and a revision basis, with partial native editing; current views are not proven standalone lossless document formats. Reuse typed operations, permission/commit/history/undo, rendering and resource registries. See [inputs](inputs.md) for sources. Decide whether to retain structured persistence and expose full interchange or use a text-native format; the visual and textual interfaces must not become separate state authorities.

## Timeline notation and complexity

A compact outline should be readable while a fully expanded document can express exact semantics. Illustrative notation:

```text
# Winter
fps: 24
resolution: 1920x1080
track titles:
  title: text("Winter") 2s..8s
track foreground:
  snow: snowfall() 0s..30s
  reflection: @window-reflections 8s..24s
track picture:
  arrival: @street 0s..8s
  interior: @cafe 8s..20s
  departure: @bus 20s..30s
track background:
  landscape: $winter-landscape 0s..30s
track music:
  score: $winter 0s..30s
```

A shot definition is distinct from its occurrence. Independent local time/coordinates, parent placement, trim, speed, transforms and explicit overrides allow reuse; e.g. eight seconds of source played at 2x occupies four seconds. Time must be exact (frames or rational units), keyframe time bases explicit, and track ordering/overlap deterministic. Physical files may be separated for concurrent editing or combined in one portable document; resolution must preserve identity, pins and semantics. One logical document, independently addressable compositions. Recursive nesting is a hypothesis beyond today's one-level contract; prevent cycles and define group compositing, alpha, audio and retiming.

```text
# Shot @cafe
duration: 12s
> A warm interior contrasted with the cold street.
track titles:
  title: text("December, 1984") 2s..7s
    opacity: {0s: 0, 1s: 1, 4s: 1, 5s: 0}
track character:
  mink: @running-character 1s..10s
track reflection:
  glass: $reflection throughout
    mask: $window-mask
    blend: screen
    opacity: 25%
track upper-picture:
  outside: $street-v3 0s..8s
    fade-out: 2s
track lower-picture:
  inside: $cafe-v7 6s..12s
    opacity: {0s: 1, 4s: 1, 6s: 0}
track background:
  world: threejs.cafe() throughout
track audio:
  bell: $bell at 6.2s
  ambience: $ambience throughout

# Composition @running-character
duration: 9s
track character:
  mink: python.running-mink() throughout
    speed: 1.4
    position: {0s: [-10%,80%], 4s: [50%,80%], 9s: [110%,65%]}
track shadow:
  shadow() throughout opacity=30%
```

Above, higher visual tracks composite over lower ones; fade of the upper clip reveals the lower clip and a shot-level fade affects the isolated composite. Mask is an input, not automatically a visible layer. A materialized video of a 3D world is distinct from a live typed, versioned component. References, guides and drafts are separate from output status and shot plan intent; use Plan 126's semantics rather than a parallel tag system.

## Effects, transitions and scope

Effects may target clip, shot, track, group, full composition or named selection/time range. Distinguish applying independently to each input versus processing a combined image; define effect order and noncontiguous target semantics rather than relying on ambiguous stacking. Transitions consume two or more inputs with explicit source handles and overlap rules. Example:

```text
track effects:
  grade: color-grade() 0s..30s target=track.picture
    saturation: 80%
  dream: blur() 5s..24s target=track.picture
    radius: {0s: 0, 10s: 12, 19s: 0}
transition pixel-swarm():
  from: arrival
  to: interior
  duration: 1.5s
  direction: east
```

Global effect time continues across cut boundaries. A picture-track effect leaves independent titles/snow untouched; a film-level effect includes them. Explicit render graph/target resolution, including cross-level addressing, is a design question. Sources produce image/audio; compositions combine, effects transform, transitions combine across time. Renderers may be Python, JS, shaders, Three.js etc., via registered versioned contracts, not arbitrary execution by a parser.

## Resource ownership and variants

Distinguish immutable asset (what was produced), reusable resource/family (stable identity), variant (selectable alternative), placement (a use), status (render/working meaning), revision (historical state), and provenance (how produced). Media can exist independently of a timeline. Example:

```text
resource $oak-tree:
  default: v3
  variants:
    v1: media_001
    v2: media_002
    v3: media_003
    v4: media_004

# timeline A
tree: $oak-tree at 0s..8s  # follows default in working state

# timeline B
tree: $oak-tree:v2 at 4s..12s

# 3D world
tree-01: texture=$oak-tree:v3
tree-02: texture=$oak-tree:v4

# placement alternatives
variants tree-placement:
  close: {scale: 150%, position: [30%,50%]}
  distant: {scale: 40%, position: [80%,60%]}
  selected: distant
```

A media swap should preserve unrelated edit properties when compatible. A placement alternative can change source, timing, effects, transform; a composition alternative may replace internal structure. Parameter overrides or continuous ranges avoid duplicating entire compositions. Independent variant groups may combine only where compatible; define dependency/conflict/selection rules and duration/geometry checks. Selection scope (resource default, local override, pinned immutable revision) must be visible. Publishing pins resolved immutable assets/component versions and transitive dependencies; changes to a default cannot silently alter historical renders or authorize regeneration. Provide reverse references and impact inspection. General variant infrastructure is a hypothesis; first inventory existing generation/media variants and shot takes, reuse rather than invent duplicates.

## Progressive inspection and tools

One semantic model can have overview, nested, time-resolved, effect stack, parameter, variants, provenance, source, visual and actual-render views. Default show a compact outline with counts of alternatives (computed, not stored); zoom reveals local tracks, selected elements, parameters, referenced resource alternatives and other uses. Agents can inspect a particular element or query what contributes pixels at a film moment and see local/global time mapping. Examples of proposed tools: show film, show film/cafe, show film/cafe/character, show --at 9s, show --variants, inspect source, search references, diff, validate, render selection, compare takes, ripple, dependency impact. Views should share query/selection identities and resolve against the same revisions. Text cannot substitute for aesthetic visual evaluation.

An element's declared parameter types, ranges, animatability, input references and output capabilities should permit generic inspectors, keyframe editors and agent validation. Gallery for discrete media alternatives, aligned timelines for shot alternatives, sliders for continuous values, matrices for combinations. These tools operate on typed semantics rather than regex edits; unknown fields preserved or refused explicitly. No direct writes bypass authoritative guarded operations. Textual change, visual gesture and API command should have equivalent authoritative consequences, not separate ownership.

## Cross-modal challenge, not a writing project

Imagine a writing document with paragraph, sentence and word alternatives, reasons for a suggestion, a selected phrase and overlapping alternatives. The writing domain owns anchoring, ordering, formatting, grammar, conflict/rebase and what happens when the surrounding sentence changes. A shared alternative selection/revision/reference facility may help, but should not impose timeline timing, tracks or rendering. A 3D scene has its own nodes, materials and animation, and may reference the same media family as a timeline. Compare conventional structured formats and plain-text serialization for both. Shared resource contracts may include identity, typed references, variants, revisions, provenance, dependency and operation discovery; only generalize what witnesses justify.

## Design propositions and falsifiers

Open understandable documents; one authoritative state; visual/text/API parity; separate domain semantics; independently reusable media and components; nested composition; definition versus placement; explicit layer order and effect target; alternatives attached to their owner; variants distinct from revisions/status/assets; local overrides and pinning; progressive disclosure; schema-driven tools; reproducible publications. Challenge each, not irrevocable decisions. Test a complex shot sequence, lossless semantic round trip, unknown extension data, missing/unauthorized resources, conflicting alternatives, cycles, stale edits, different local/global time, and independent reader/editor against the same document. If an ordinary structured format plus a coherent text view is simpler and meets the same outcome, prefer it over a bespoke language.

No new editor, universal timeline model, storage rewrite, release assignment or product implementation is authorized by these notes.
