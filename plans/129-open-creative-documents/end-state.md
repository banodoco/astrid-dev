# Open timeline: shared end-state and ownership

2026-12-09 — proposed refinement after the owner's discussion of the actual Astrid codebase and human engineering effort. This is a joint planning design for [129](plan.md), [130](../130-adopt-open-timeline-format/plan.md) and [102](../102-one-timeline-engine/plan.md), not accepted implementation scope, a release assignment or a run start. Preserve the existing [design principles](design-principles.md) and [standard/tooling requirements](standard-and-tooling.md). Independent challenge and exact source/profile selection still precede implementation.

## Goal

An open, human-readable, machine-editable timeline describes **composition, not creation**. A person, agent or external developer can compose ordinary audiovisual media with arbitrary compatible creative producers, validate and edit it, and render a declared supported profile without Astrid. Astrid uses the same semantic implementation, while providing the collaborative editing environment, generation and media management, authoritative revision storage, grants, recovery and execution infrastructure.

The end state is not merely an export format alongside a private timeline engine. For supported semantics the standard is authoritative about what a document and edit mean; the independent library provides one reference implementation; Astrid Runtime remains authoritative about what is admitted and committed. Other conforming implementations remain free to implement the public standard in any language.

## Target architecture

```text
Standalone editor / CLI / Python / TypeScript       Astrid App / Agent / CLI
                     |                                       |
                     |                              Astrid Runtime commit
                     |                              (one writer, grants,
                     |                               revisions and history)
                     |                                       |
                     +------------ Open Timeline ------------+
                                   pure semantics
                   parse / format / validate / query / edit
                   time / placement / evaluation / bindings
                                         |
                        engine-neutral render contract
                  +----------------------+-------------------+
               reference              Remotion            FFmpeg / custom
               compositor               adapter            engine adapters
```

Local App and Agent queries, validation and optimistic previews may invoke the same pure engine directly without obtaining write authority. Runtime admits typed batches with a revision basis and idempotency key, obtains or verifies a pure result, commits atomically and returns an authoritative receipt/event. A stale local preview is reconciled, never independently persisted. The independent library does not own application storage, permissions, history, process execution or media catalogs; it can return deterministic changes/diffs and help derive inverses without storing history.

### Proposed standalone codebase

```text
open-timeline/
  spec/          normative semantics, grammar/schema, extension ABI
  core/          model, parse/format, structural/semantic validation,
                 exact time, resource reference contracts, composition
                 evaluation, query, edit, diff, capability declarations
  rendering/     bounded reference compositor, adapter contract,
                 ordinary media and independent Python/JS witnesses
  bindings/      Python and TypeScript access to the common implementation
  cli/           stable machine-readable inspect/validate/edit/render
  examples/      minimal handwritten and complex nested timeline
  conformance/   independent reader/editor/renderer fixtures and oracles
```

Rust for the pure engine, PyO3 or an equivalent Python binding, and WASM for a browser binding are leading design candidates given Plan 102's prior direction. Compare reuse of existing code, a portable executable and coarse-grained CLI/protocol before choosing. A shared implementation matters more than a specific language; a normative public specification cannot require Rust. Profile expensive paths before choosing FFI/WASM versus batched calls. Do not duplicate the general-purpose editing rules in Python and TypeScript, or force every host to use the reference renderer.

The portable model includes precise time and placement, tracks, nested compositions, references, ordering and AV semantics, with explicit capability profiles for richer effects, curves, variants and extensions. A minimal file should need no pack or custom schema. Typed optional controls and inputs allow a raw timed JS/Python element to evolve into a sophisticated world or motion element. The grammar remains declarative. The resource resolver and adapter execute only in an explicitly admitted context; parse/format/show/validate must not execute arbitrary referenced code. Distinguish structural, semantic, resource and renderer-capability diagnostics; unsupported does not automatically mean structurally invalid. The first reference renderer proves core media/audio/alpha compositing and the existing complex/extension witnesses; it is not a mandate to replace all production rendering engines.

Candidate operation vocabulary: inspect/show/query/diff, duration/at-time/map-time, insert/remove/move/trim/split, nest/reorder, parameter and input binding, curves, resource/variant selection and usage queries. Agree the exact v0 subset and syntax at review; leave host-specific operations in product adapters or documented extensions. The same operation applied to the same semantic basis produces the same result independent of client language.

## Existing source evidence and disposition

Main-branch source observations from the planning discussion, **not an integrated release qualification or exact inventory of every consumer**. The first task of each project pins versions and actual sources before implementing or deleting anything.

| Current surface | Observed responsibility | Proposed destination |
| --- | --- | --- |
| [timeline-schema](https://github.com/banodoco/timeline-schema) / [Python validator](https://github.com/banodoco/timeline-schema/blob/main/python/banodoco_timeline_schema/validate.py) | Zod model, JSON Schema and generated Python types; structural validator | Reuse viable semantics; Plan 129 versioned spec/schema, types and semantic validation eventually supersede legacy representations (Plan 130 owns cutover). |
| [App vendored timeline-ops](https://github.com/banodoco/astrid-app/blob/main/vendor/timeline-ops/typescript/src/ops.ts) | Pure CRUD on TimelineConfig, including millisecond-rounded move | Plan 129 owns equivalent generic operations; Plan 102 wires them into existing edit authority and retires duplicated product operations after parity. |
| [timeline-composition](https://github.com/banodoco/timeline-composition/blob/main/typescript/src/index.ts) and [TimelineComposition](https://github.com/banodoco/timeline-composition/blob/main/typescript/src/TimelineComposition.tsx) | Remotion composition, effect/theme dispatch and duration helpers | Retain/consolidate as a renderer implementation/adaptor; consume shared time/evaluation rather than define independent semantics. |
| [Agent timeline SDK](https://github.com/banodoco/astrid-agent/tree/main/astrid/sdk/timeline) and [Python duration mirror](https://github.com/banodoco/astrid-agent/blob/main/astrid/core/timeline/duration.py) | High-level authoring, commit candidate, Python mirror of TS timing including JS rounding | Keep authoring ergonomics and product command wrappers, delegate general-purpose calculations to shared bindings and retain product intent/authority in Plan 102. |
| [App timeline SDK](https://github.com/banodoco/astrid-app/tree/main/src/sdk/video/timeline) / [TimelineOps contract](https://github.com/banodoco/astrid-app/blob/main/src/sdk/video/timeline/timelineOps.ts) / [TimelineRenderer](https://github.com/banodoco/astrid-app/blob/main/src/tools/video-editor/compositions/TimelineRenderer.tsx) | Editor read/proposals/gesture and save surfaces, live previews and separate render dispatch | Retain editor UX, session/optimistic interaction and rendering UI; map read/render representation in 130 and edits/previews in 102. |
| [Runtime composition schema](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json), [commit-provider seam](https://github.com/banodoco/astrid-runtime/blob/main/runtime_protocol/timeline_commit_provider.py), [Agent provider](https://github.com/banodoco/astrid-agent/blob/main/astrid/sdk/timeline/commit.py) | Immutable revision/occurrence closure and one authoritative commit path; provider loaded for Astrid profile | Keep Runtime as writer and coordinator. Plan 130 migrates payload semantics with identity/history preservation; Plan 102 adapts the existing provider to the shared engine. |
| [Rendering pack](https://github.com/banodoco/astrid-agent/tree/main/astrid/packs/rendering) and Plans 125/128 | Existing engine/pack renderer and adapter paths | Keep renderer capabilities and pack-specific creative behavior; adopt open adapter boundary where compatible under Plan 130. |

One logical semantic model may be stored as structured, revisioned payloads with lossless text interchange; a literal text file in Runtime is not required. Never create a second authoritative document writer for text edits. Preserve immutable historical payloads and pinned dependencies or an explicitly qualified compatibility route, rather than silently rewriting their digests. Plan 130's reviewed migration design decides how this is achieved.

## Ownership — one implementation, three outcomes

| Concern | Accountable project |
| --- | --- |
| Independent specification, parser/formatter, validation, timing, composition/evaluation, general-purpose edit/query/diff primitives, resource/extension contracts, bindings, reference renderer and independent conformance | [129](plan.md) |
| Old/new representation mapping, import/export, reversible migration, product resource resolver, Agent/App read and inspection adapters, production renderer integration, canonical payload conversion, real-project migration and retirement of obsolete schemas/representation bridges | [130](../130-adopt-open-timeline-format/plan.md) |
| Authoritative edit-provider and product command/closure adapters, optimistic edit previews, Python/TS editing routes, product conflict/undo/recovery/performance parity, retirement of duplicate edit implementations | [102](../102-one-timeline-engine/plan.md) |
| Shared creative-resource/authority protocol and eventual Runtime foundation | [100](../100-language-independent-foundation/plan.md) and [103](../103-native-workspace-runtime/plan.md), outside this revision's scope |

Plan 129 must finish independently of Astrid. Plan 130/102 may contribute compatibility requirements and existing oracles during design but cannot make product adoption a standalone completion condition. An upstream missing capability is an explicit gap or supported-profile limit, not a private dialect. Plan 126 status/shot-plan semantics and Plan 125/128 render adapters remain prior art and product constraints, not authority to expand those projects. None of the three plans should build another full editor, new asset store, plugin marketplace, new Runtime or generic other-modality engine.

## Sequence and handoff

1. **Independent design and v0 (129).** Inventory source semantics and prior standards (including OpenTimelineIO), agree the exact portable core/extension profile and language/binding choice, then implement the independent tools, render witnesses and conformance. Publish versioned library, schema, diagnostics, operation/evaluation ABI, fixture results and support/loss matrix at OCD-12.
2. **Prove interchange before migration (130 AOT-1–3).** Pin the accepted standalone artifacts and integrated product tuple, inventory all consumers, prove mapping on representative legacy snapshots and review migration/rollback. Supply the mapping and command oracle to Plan 102. TE-1 and TE-2 can prepare in parallel using the accepted engine and reviewed mapping; Plan 100's reviewed seam remains required.
3. **Stage product adapters (130 AOT-4/5 and 102 TE-3).** Build export/import, conversion and read/render adapters, resource resolution, and the authoritative product command adapter. Keep live state on the existing authority; no irreversible migration. Exchange exact candidate pins, not just plan-complete flags.
4. **Integrate editing (102 TE-4/5).** Wire clients/provider and optimistic edit previews against the staged 130 candidate; prove command, revision, conflict, undo and heavy-timeline performance parity. TE-5 hands its exact candidate and receipts to AOT-6; this handoff does not wait on final Plan 130 completion.
5. **Qualify and cut over (130 AOT-6/7, coordinated with 102 review).** On an approved guarded migration candidate, prove real-project reopen, text/visual/API edits under one authority, render/audio and history parity, backup/rollback and negative cases. Retire only demonstrably superseded representation and operation paths after accepted proof and separately authorized release integration. Keep a single retirement ledger with retained compatibility routes and reasons; do not count common qualification or deletion twice.

## Effort and milestones

Provisional **human engineering effort**, not wall-clock commitments, agent-runtime estimates or measured productivity. Assume an experienced engineer familiar with Astrid, five engineering days per week, reuse of existing viable code and tests, one shared core, and bounded portable support plus real migration/parity evidence. Re-estimate after the design challenge, actual source inventory, representative migration and performance baselines. No budget or staffing allocation is authorized.

| Project | Range (days) | Central estimate | Five-day weeks |
| --- | ---: | ---: | ---: |
| 129 — Independent open timeline | 40–65 | 55 | 8–13 |
| 130 — Astrid adoption and migration | 30–50 | 40 | 6–10 |
| 102 — Product authoritative editing cutover | 15–25 | 20 | 3–5 |
| Total (non-overlapping) | 85–140 | 115 | 17–28 |

Central breakdown (engineering days, indicative only):

- **129 (55):** specification/model 8; parser/formatter/validator 8; timing/evaluation/operations 12; references/extension boundary 7; reference renderer/adapters 10; bindings/CLI 5; conformance/docs/examples 5.
- **130 (40):** existing semantics/dependency mapping 5; conversion/migration 8; Python read/inspection integration 5; TypeScript read/editor representation integration 6; renderer adapters 5; Runtime persistence/revision representation 5; integrated migration/parity and representation retirement 6.
- **102 (20):** authoritative commit integration 5; editing and optimistic preview routes 5; conflict/undo/recovery parity 4; performance qualification 3; duplicate operation retirement 3. Previous 30–60 day estimate reduced on the condition Plan 129 supplies a qualified reusable engine, not on an assumption Rust is automatically faster.

| Useful milestone | Indicative cumulative human engineering days |
| --- | ---: |
| Bounded working independent format and reference render (not full Plan 129 acceptance) | 20–30 |
| First bounded Astrid compatibility demonstration, read-only export/bridge | 30–45 |
| Substantial product adoption on supported ordinary cases | 60–90 |
| Full agreed transition and qualification | 85–140 |

Early demonstrations may overlap work or use pre-release artifacts in isolated fixtures; no product write/cutover or completion claim before accepted contract and evidence. These cumulative bands are provisional sequencing targets, not a promise that production integration starts before Plan 129 acceptance. Parallel staffing changes calendar time, not total engineering effort; actual migration breadth, prior-standard compatibility and binding/performance results may materially change the estimates.
