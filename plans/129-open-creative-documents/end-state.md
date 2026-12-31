# Open timeline: shared end-state and ownership

Updated 12 Dec 2026 for [Plan 129](plan.md) under [D15](inputs.md#owner-decisions). The receiving boundaries for [130](../130-adopt-open-timeline-format/plan.md) and [102](../102-one-timeline-engine/plan.md) describe the intended handoff. Their activation and product decisions remain separate.

## Goal

An open, human-readable, machine-editable timeline describes **composition, not creation**. A person, agent or external developer can compose ordinary audiovisual media with arbitrary compatible creative producers, validate and edit it, and render a declared supported profile without Astrid. Astrid uses the same semantic implementation, while providing the collaborative editing environment, generation and media management, authoritative revision storage, grants, recovery and execution infrastructure.

The end state is not merely an export format alongside a private timeline engine. For supported semantics the standard is authoritative about what a document and edit mean; the independent library provides one reference implementation; Astrid Runtime remains authoritative about what is admitted and committed. Other conforming implementations remain free to implement the public standard in any language.

## What a creator edits

The [v0 contract](https://github.com/banodoco/teimlein/blob/20f5a6537f0402b6d1bc69a664514d45ac35d750/spec/contract.md) defines one logical document in two encodings. The normal workflow starts with the editable JSON. A profile-aware reader can also open a conforming OTIO file. Pick one input revision for an edit. Never reconcile two independently modified files by timestamp or require the author to keep both.

| Artifact | Who uses it | What stays stable |
| --- | --- | --- |
| [Editable JSON](https://github.com/banodoco/teimlein/blob/20f5a6537f0402b6d1bc69a664514d45ac35d750/examples/tiny.json) | Creator or agent | Definition revisions, placement IDs, exact times, selectors, notes and extensions. The v0 header retains its profile ID and OTIO version. No mandatory companion file. |
| [Guarded operation](https://github.com/banodoco/teimlein/blob/20f5a6537f0402b6d1bc69a664514d45ac35d750/corpus/cafe/ops/trim.json) and result | CLI, Python, TypeScript and future hosts | A basis, target, preconditions, semantic changes, affected IDs and diagnostics. Clients can issue a small edit without patching serialized OTIO objects. |
| OTIO profile and interchange report | Editorial tools and the profile reader | Generate native tracks, clips, gaps, references and rates from the accepted revision. Check them against profile metadata on import. Report exact, requires convention, export only or refused for each feature. |
| Evaluation and media output | Render and producer adapters | Resolve time, inputs and required capabilities for a declared range. Keep generated pictures, samples and proxies separate from editable instructions. Opening the document invokes no producer. |
| Versioned handoff | Plans 130 and 102 | One implementation, operation examples, capability and loss matrix, artifact hashes and independently checked fixtures. The receiving host owns persistence, authorization, commits and undo. |

**Worked edit.** Starting from [the original cut](https://github.com/banodoco/teimlein/blob/20f5a6537f0402b6d1bc69a664514d45ac35d750/corpus/cafe/inputs/basis.json), target `C0/picture/u2` and change its duration from 72 to 60 frames. The film stays 144 frames long. The evaluator derives a 12-frame picture gap. The OTIO writer emits the gap and updates native ranges. The agent never edits the gap or duplicates the trim on the score. The later pin and default changes are separate operations.

**Demo choice.** Keep the profile when the stock reader sees a useful cut and one edit preserves all authored intent through the profile reader. If an external tool changes only native timing or strips required metadata, diagnose the mismatch and preserve the original. Limit the compatibility claim to demonstrated behavior. If routine edits require duplicate manual maintenance, a second embedded document or OTIO-specific client logic, compare the same failing case against an adapter over a native model. Before any switch, document old-file readback, version negotiation, migration, rollback and the effect on both clients. File size alone cannot decide the outcome.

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

Local App and Agent queries, validation and optimistic previews may invoke the same pure engine directly without obtaining write authority. Runtime admits typed batches with a revision basis and idempotency key, **executes the engine**, commits atomically and returns an authoritative receipt/event; it does **not** "obtain or verify", re-derive or re-prove a result the engine already produced, so no replay-proof machinery is carried into the cutover (see [Plan 102 `TE-6d`](../102-one-timeline-engine/tasks.md)). A stale local preview is reconciled, never independently persisted. The independent library does not own application storage, permissions, history, process execution or media catalogs; it can return deterministic changes/diffs and help derive inverses without storing history.

### Proposed standalone codebase

```text
open-timeline/
  spec/          normative semantics, grammar/schema, extension ABI
  core/          model, parse/format, structural/semantic validation,
                 exact time, resource reference contracts, composition
                 evaluation, query, edit, diff, capability declarations
  interchange/   OTIO projection, consistency checks and per-feature losses
  rendering/     bounded reference compositor, adapter contract,
                 ordinary media and independent Python/JS witnesses
  bindings/      Python and TypeScript access to the common implementation
  cli/           stable machine-readable inspect/validate/edit/render
  examples/      minimal handwritten and complex nested timeline
  conformance/   independent reader/editor/renderer fixtures and oracles
```

These are responsibilities. Keep the existing Python modules in place where practical. The v0 reference path is Python behind one language-neutral batch CLI. Keep OTIO object construction, native time conversion and metadata mapping inside the interchange implementation. The core owns exact clocks, placement resolution and change semantics. Test ordinary JSON inspection and editing with the OTIO adapter disabled. Test OTIO conversion separately with the pinned reader. Measure before adding native or browser bindings.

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
- **102 (20):** authoritative commit integration 5; editing and optimistic preview routes 5; conflict/undo/recovery parity 4; performance qualification 3; duplicate operation retirement 3. Under Move A (19 Dec 2026), Plan 129 supplies the qualified spec, schema, conformance corpus and Python reference oracle rather than a separate runtime engine, and Plan 102 `TE-3a` (Release 20) builds the sole production Rust+WASM semantic core against those fixtures.

| Useful milestone | Indicative cumulative human engineering days |
| --- | ---: |
| Bounded working independent format and reference render (not full Plan 129 acceptance) | 20–30 |
| First bounded Astrid compatibility demonstration, read-only export/bridge | 30–45 |
| Substantial product adoption on supported ordinary cases | 60–90 |
| Full agreed transition and qualification | 85–140 |

Early demonstrations may overlap work or use pre-release artifacts in isolated fixtures; no product write/cutover or completion claim before accepted contract and evidence. These cumulative bands are provisional sequencing targets, not a promise that production integration starts before Plan 129 acceptance. Parallel staffing changes calendar time, not total engineering effort; actual migration breadth, prior-standard compatibility and binding/performance results may materially change the estimates.
