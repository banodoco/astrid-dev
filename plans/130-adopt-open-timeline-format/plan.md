# Adopt the open timeline format in Astrid

**Project:** Adopt the open timeline format in Astrid

**Goal:** Existing and new Astrid timelines use the independently developed open timeline format without losing editable work, resource identity, supported capabilities, revision history or rendering behavior.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD — assess the migration after the standalone specification and supported capability profiles are available.

**Waiting on:** Plan 129's accepted versioned specification, tooling and conformance evidence; exact Astrid baseline and independent migration scope review; owner run authority and release placement.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above define the catalog record; priority and release decisions remain separate.

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary) · [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md) (supporting).

**Contributes to closure:** LS-007: real Astrid interchange, migration and authoritative text/visual/API edit and render parity toward E1 and E3, and timeline-side resource selection/reproducibility toward E2.

## Outcome and scope

Adopt the released, independently usable output of [Plan 129](../129-open-creative-documents/plan.md) as Astrid's timeline format. Inventory all existing consumers, authored and compiled representations, media and code references, shot and occurrence revisions, pack rendering contracts, native editing and history paths. Establish exact mapping of supported existing semantics and extension fields, report any gaps, and plan a safe staged conversion for existing projects and tools. Use the independent parser, validation, formatting, operation and rendering contracts where appropriate; keep Astrid-specific storage, grants, commit authority and UX in Astrid. Preserve existing editable work and behavior; eliminate obsolete duplicate schema/serialization/operation paths only after verified migration and parity.

Out: owning or redesigning the independent standard, requiring Astrid for standalone implementation, unrelated modality editors, a speculative rewrite of Runtime or its authoritative commit infrastructure, silent loss of unsupported content, destructive migration or release authorization from this planning record. A missing standard capability is an explicit upstream compatibility question, not justification for a private incompatible dialect.

## Existing work and decision

Owner direction on 2026-12-07: first build the open timeline format independently; Astrid adoption and migration are a separate project. Plan 129 provides public semantics, standalone tools and witness corpus; this project is the product consumer. Reuse existing shared TimelineConfig, Runtime revisions/commit authority, Agent SDK/show/native sheet and App editor as migration donors. Coordinate Plan 100/102 on shared resource and deterministic editing boundaries; retain Plan 125/128 adapter work and Plan 126 status/shot-plan semantics wherever compatible. [Inputs](inputs.md#planning-evidence) records evidence and decisions.

## Sequence and readiness

Pin the accepted Plan 129 artifacts and actual integrated Astrid tuple; inventory consumers and semantic mapping; challenge migration/cutover alternatives; qualify imports/exports and bridges on representative existing projects; migrate with backup, recovery and independently checked parity; route and retire superseded paths only after accepted evidence. [Tasks](tasks.md) are an outline, not dispatch authority. Resolve all unsupported data, capability and rollback decisions before write/cutover. No release or product run assigned.

## Interfaces and handoff

Consumes exact independent specification/grammar, supported profiles, reference parser/validator/formatter/edit tools, renderer/adapter boundary, conformance corpus and compatibility reports from Plan 129. Consumes the actual Astrid Runtime/Agent/App/schema and pack revisions, current supported behavior and Plan 100/102/125/126/128 handoffs. Produces source-linked inventory and migration mapping, versioned conversion and compatibility tools, supported integrated candidate, data-preservation and rollback evidence, and a retirement ledger. Preserve one authoritative workspace writer. Product repository landing, release qualification and old-path removal require their separately authorized routes.

## Completion

- A representative set of real legacy Astrid projects converts and reopens in the open format; compare exact identities, timing, layer order, asset/variant references, shot definitions/occurrences, parameters, opaque extension fields, statuses, revision/history and render/audio behavior for the supported profiles. Document any unrepresentable material and its approved preservation or refusal; no silent drop.
- The same migrated document is inspected/edited through text, visual editor and API with the existing authority, conflict/undo and publication semantics; independent tools can consume supported exported documents without Astrid. Verify rendering against agreed profile tolerances.
- Exercise interrupted migration, duplicate identity, missing dependency, incompatible capability/version, unauthorized/stale writes, unknown extensions, backup and rollback. Existing publications remain reproducible; unresolved data remains accessible rather than corrupted.
- Retire only proved superseded paths after parity and approved release integration. Record exact candidate, conformance/version pins, test results and limitations. This is contribution to LS-007, not automatic closure or authorization to change releases.
