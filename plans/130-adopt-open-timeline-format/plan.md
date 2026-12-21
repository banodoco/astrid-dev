# Adopt the open timeline format in Astrid

**Project:** Adopt the open timeline format in Astrid

**Goal:** Astrid uses the independent open timeline semantic representation for existing and new projects, with lossless supported migration, interoperable text/visual/API views and compatible render adapters, preserving authoritative workspace identity, editable work, history and rendering behavior.

**Status:** active

**Owner:** timeline-integration-orchestrator

**Estimate:** Provisional 30–50 human engineering days (6–10 five-day weeks; central estimate 40), excluding the open format spec and conformance oracle in Plan 129 and the Rust+WASM production core and authoritative edit cutover in Plan 102 (Release 20). See [Shared end-state and ownership](../129-open-creative-documents/end-state.md); re-estimate after mapping real projects.

**Waiting on:** Plan 129's accepted versioned specification, tooling and conformance evidence; exact Astrid baseline and independent migration scope review; coordinate Plan 102's provider cutover before integrated qualification; owner run authority and an agreed Release 19 base.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above define the catalog record; priority and release decisions remain separate.

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary) · [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md) (supporting).

**Contributes to closure:** LS-007: real Astrid interchange, migration and authoritative text/visual/API edit and render parity toward E1 and E3, and timeline-side resource selection/reproducibility toward E2.

**Delivery lane:** [Release 19 · timeline-integration](../../releases/19/briefs/timeline-integration.md). Prepared for planning. The lane brief controls launch and the task table records dependencies.

## Outcome and scope

Adopt the released, independently usable output of [Plan 129](../129-open-creative-documents/plan.md) as Astrid's timeline format. Inventory all existing consumers, authored and compiled representations, media and code references, shot and occurrence revisions, pack rendering contracts, native editing and history paths. Establish exact mapping of supported existing semantics and extension fields, report any gaps, and plan a safe staged conversion for existing projects and tools. Use the independent parser, validation, formatting, query/evaluation and rendering contracts through version-pinned bindings; preserve Astrid's storage, grants, commit authority and UX. Plan 130 owns read/inspection and representation adapters, migration and the renderer bridges; Plan 102 owns authoritative edit and optimistic edit-preview wiring to the same engine, not a second implementation. [Shared end-state and ownership](../129-open-creative-documents/end-state.md) defines the boundary. Preserve existing editable work and behavior; eliminate obsolete duplicate schema/serialization/operation paths only after verified migration and parity.

Out: owning or redesigning the independent standard, requiring Astrid for standalone implementation, unrelated modality editors, a speculative rewrite of Runtime or its authoritative commit infrastructure, silent loss of unsupported content, destructive migration or release authorization from this planning record. A missing standard capability is an explicit upstream compatibility question, not justification for a private incompatible dialect. Keep the current Runtime as single writer; canonical payloads may remain structured, revisioned data rather than literal text files. Decide this only against exact semantics, digests and recovery evidence.

## Existing work and decision

Owner direction on 2026-12-07: first build the open timeline format independently; Astrid adoption and migration are a separate project. Plan 129 provides public semantics, standalone tools and witness corpus; this project is the product consumer. Reuse existing shared TimelineConfig, Runtime revisions/commit authority, Agent SDK/show/native sheet and App editor as migration donors. Coordinate Plan 100/102 on shared resource and deterministic editing boundaries; retain Plan 125/128 adapter work and Plan 126 status/shot-plan semantics wherever compatible. [Inputs](inputs.md#planning-evidence) records evidence and decisions.

## Sequence and readiness

Pin the accepted Plan 129 artifacts and actual integrated Astrid tuple; inventory consumers and semantic mapping; challenge migration/cutover alternatives; prove export/import and read-only adapters on representative projects first; build reversible migration and client/renderer candidate adapters; integrate the Plan 102 authoritative edit-provider candidate before real-project migration, recovery and parity qualification; retire old representation paths only after accepted evidence. Prepare conversion, not destructive writes, before the jointly agreed cutover gate. [Tasks](tasks.md) are an outline, not dispatch authority. Resolve all unsupported data, capability and rollback decisions before write/cutover. No product run authorized.

**Move A — read-only in Release 19, atomic cutover and deletion exit gates in Release 20.** Release 19 stages the read-only mapping and `AOT-1…AOT-5` rehearsal against the existing engine; Release 20 cuts `130 + 102` over atomically onto one portable Rust+WASM semantic core and deletes the competing timeline mutation and dispatch paths (see [Release 19's Rulings](../../releases/19.md#rulings)). Removal runs through AOT-7's retirement ledger and only after **differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures**; Release 19 retires no path.

## Interfaces and handoff

Consumes exact independent specification/grammar, supported profiles, Python reference parser/validator/formatter/oracle tools, renderer/adapter boundary, conformance corpus and compatibility reports from Plan 129 (production Rust+WASM semantic core and bindings are built solely in Plan 102 TE-3a for Release 20). Provides the approved mapping and staged migration/adapter candidate to Plan 102; consumes its authoritative commit and preview parity receipt (TE-5) before AOT-6. Share one integrated baseline and review rather than count integration twice. Consumes the actual Astrid Runtime/Agent/App/schema and pack revisions, current supported behavior and Plan 100/102/125/126/128 handoffs. Produces source-linked inventory and migration mapping, versioned conversion and compatibility tools, host resource resolver and renderer adapters, supported integrated candidate, data-preservation and rollback evidence, and a retirement ledger. Preserve one authoritative workspace writer. Product repository landing, release qualification and old-path removal require their separately authorized routes.

## Completion

- A representative set of real legacy Astrid projects converts and reopens in the open format; compare exact identities, timing, layer order, asset/variant references, shot definitions/occurrences, parameters, opaque extension fields, statuses, revision/history and render/audio behavior for the supported profiles. Document any unrepresentable material and its approved preservation or refusal; no silent drop.
- The same migrated document is inspected/edited through text, visual editor and API with the existing authority, conflict/undo and publication semantics; independent tools can consume supported exported documents without Astrid. Verify rendering against agreed profile tolerances.
- Exercise interrupted migration, duplicate identity, missing dependency, incompatible capability/version, unauthorized/stale writes, unknown extensions, backup and rollback. Existing publications remain reproducible; unresolved data remains accessible rather than corrupted.
- Retire only proved superseded representation and compatibility paths after parity and approved release integration; coordinate operation/provider retirement with Plan 102. Record the retained status of timeline-schema, vendored timeline-ops and timeline-composition rather than assuming every consumer can be deleted. Record exact candidate, conformance/version pins, test results and limitations. This is contribution to LS-007, not automatic closure or authorization to change releases.
- **Move A exit gates.** Old-path deletion is Release 20 work: the competing timeline mutation semantics (`timeline-mutation-engine.ts:175-211,266-271`), the timeline mutation dispatch (`element-adapter.ts:212-385`, retaining mounted-editor authority and element catalog operations) and the Python `commit.py` mutation semantics each retire only after differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures, through AOT-7's single retirement ledger.
