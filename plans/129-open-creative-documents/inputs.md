# Inputs — Open timeline format

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — by owner on 12 Dec 2026 after the [native guide](https://github.com/banodoco/astrid-dev/blob/d2c372aa921f19d5f4414b33388ac9a72d3ff42b/agent/roles/deployer/native-astra.md) went live. Start the investigation and design tranche through RS1. Use the [lane record](https://github.com/banodoco/astrid-dev/issues/4074). Stop before OCD-6 for a separate decision on v0 and implementation. No production changes, paid usage or publication.

**Prior art:** [TimelineConfig TS/Zod](https://github.com/banodoco/timeline-schema/blob/main/typescript/src/schemas.ts), [Runtime composition](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json), [Agent show](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/timeline/cli_show.py), [cut sheets](https://github.com/banodoco/astrid-agent/blob/main/astrid/sdk/timeline_sheet.py), [fixture](https://github.com/banodoco/astrid-agent/blob/main/tests/fixtures/timeline_editing/tiny.sheet), [native authoring limits](https://github.com/banodoco/astrid-agent/blob/main/docs/timeline-authoring-capabilities.md). Current main source inspection in the conversation showed one-level nesting and partial native sheet edit coverage. [Plan 100](../100-language-independent-foundation/architecture.md#creative-domains-one-resource-contract-separate-engines) already proposes shared resources with separate engines. [Plan 126](../126-timeline-statuses/plan.md) supplies status/shot-plan direction; [Plan 37](../37-generate-time-destination/plan.md) captures generation variants/destination. Further media/3D inventory is pending. The [Astrid Video checked-in timeline and renderer examples](standard-and-tooling.md#existing-evidence-to-reuse) provide concrete prior art for optional controls, media bindings, cue-driven movement and world time; the local .astrid project was not accessible.

**Approach:** Timeline-only. Adopt the proposed shared-engine boundary in [Shared end-state and ownership](end-state.md): Plan 129 owns the portable semantic implementation, Plan 130 the product representation and rendering migration, Plan 102 the authoritative editing cutover. Compare existing interchange (including OpenTimelineIO), full textual serialization and structured interchange with a faithful text view. Aim for independent spec, direct text editing, validator/formatter, language-neutral operations, extension declarations, independent render and conformance witnesses. Evaluate a single Rust core with Python/TypeScript bindings (including WASM where useful) against simpler shared CLI/protocol and reuse options; measure the integration surface before committing. Astrid is prior art, not a dependency; its authoritative integration and migration belong to Plan 130. See [standard and tooling brief](standard-and-tooling.md).

**Challenge:** Reviewed — independent [lane sense check](../../releases/18/evidence/timeline-format.md) and [combined check](../../releases/19/evidence/timeline-handoff.md) accepted the prepared placement on 11 Dec 2026. Findings and dispositions are linked there. The technical design challenge at RS1 remains outstanding.

**Proof and limits:** Investigation and design only. Define core and complex fixtures, exact validation/round-trip and independent-tool oracles, extension negative cases and render witness. Implementation phases require separate scope and evidence; no live CLI run or product qualification performed.

**Review rounds:** Owner agreed 12 Dec 2026. RS1 at most 1 round on portable semantics and the reuse decision, then R at most 2 rounds on the integrated plan result. Total at most 3. Planning sense checks are separate.

**Run start:** Lane [timeline-format](../../releases/18/briefs/timeline-format.md): the brief records the owner's go, authority and limits. Owner go through RS1 only. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:a3830faaa34e4c73471ad6c1ff9e2af847de9edbbc9069c16f3a7870323525d5
## Owner decisions

- D1 — 2026-12-07: owner requested recording the aspiration, gap and investigation on main, then narrowed the project to the open timeline format. Direct human text editing and validation, language-neutral tool interaction and extensibility are explicit goals. Writing and other domains remain vision context only; no implementation run or release is assigned.
- D2 — Open: whether text is the primary interchange representation or a complete view of a structured format. Recommend testing both before choosing.
- D3 — Open: how much common variant behavior belongs in shared contracts versus domain implementations. Recommend minimizing shared assumptions and proving resource and placement cases.

- D4 — Open: minimum portable feature profile, existing interchange compatibility, implementation/package location, licensing and specification governance. Recommend an independent spec, no Astrid runtime dependency for standalone tools, and explicit capability profiles rather than renderer-specific mandatory features.

- D5 — 2026-12-07: the owner requires the element contract to span simple timed executable sources with no exposed custom controls and progressively richer elements with optional controls, one or more typed media slots, trajectories and specialized parameters. Preserve code/data separation and investigate common spatial/time primitives without requiring all renderers to adopt them. Exact grammar, adapter protocol and v0 support remain open. See [examples and witness scope](standard-and-tooling.md#executable-elements-progressive-capability-not-a-mandatory-framework).

- D6 — 2026-12-07: the owner wants direct raw JavaScript/Python file references, optional named variables (including no exposed variables), defaults, and resource inputs addressable by ordinary local paths or host-supplied IDs such as Astrid media IDs. Keep placement identity separate from reusable resource/implementation identity. Investigate Python-like positional/named arguments and simpler named-only alternatives. Proposed document-relative default with an explicit CLI base, typed resource resolution and a lightweight name-list-to-full-schema progression are design choices to review, not a frozen grammar or ABI. See [direct file and binding examples](standard-and-tooling.md#direct-source-files-resource-identities-and-optional-named-bindings).

- D7 — 2026-12-07: owner direction is to keep the open format as pure and small as possible while allowing anything that produces image/audio to be composed via compatible output or a generic render adapter. Independent file contributions, host-specific resource resolution, optional higher-level controls and optional Astrid/Remotion packs must not impose a required framework. The timeline remains declarative; engine computation remains external. See [design principles](design-principles.md). Output profiles, ABI, transport, core feature set and renderer support remain design decisions, not accepted implementation contracts.

- D8 — 2026-12-07: owner explicitly separated the independent open timeline format and standalone implementation from Astrid adoption and migration. Plan 129 is complete on its own independent witnesses; [Plan 130](../130-adopt-open-timeline-format/plan.md) owns the later Astrid integration, data migration and retirement of superseded paths. No product implementation or release is authorized by this planning decision.

- D9 — Proposed 2026-12-09 planning revision requested by the owner after the codebase/effort discussion: make the independent library the home of general timeline semantics shared by Astrid and other tools. Reconcile Plans 129/130/102 using the [Shared end-state and ownership](end-state.md). The 40–65 day estimate and Rust/binding recommendation are provisional author proposals, not accepted scope, implementation authorization, or measured forecasts. Preserve prior owner requirements and the independent review gate.

- **D10 — Release placement (owner, 11 Dec 2026).** The owner requested the entire independent build in Release 18 and an integration lane in Release 19. This plan belongs to [Release 18 · timeline-format](../../releases/18/briefs/timeline-format.md). Placement supersedes earlier scheduling notes only. Scope, review budget and run authority remain pending.

## Source identities

Planning snapshot: astrid-dev main aa8032132e32741e4bf984935280e16dff256279. Source links above were inspected on main, not pinned as an integrated release tuple; before investigation record exact Runtime/Agent/App/schema and media/3D revisions, current plan states and evidence. This earlier snapshot did not identify a product branch.

## References

[Design notes](design-notes.md) · [LS-007](../../vision/gaps/LS-007-open-creative-documents.md) · [Plan 106](../106-creative-foundation-investigation/plan.md) · [Plan 100](../100-language-independent-foundation/plan.md) · [Plan 102](../102-one-timeline-engine/plan.md) · [Plan 43](../43-nonvideo-editors/plan.md).
