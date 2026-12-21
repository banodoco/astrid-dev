# Inputs — Adopt the open timeline format in Astrid

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — R19 phase: the read-only `AOT-1…AOT-5` staging/conversion rehearsal (inventory, authored-state mapping, staged reversible conversion and read/render adapters) against the existing engine, recorded by the owner's 20 Dec 2026 go (PR #5144) and the [lane brief](../../releases/19/briefs/timeline-integration.md). The owner approved read-only preparation on 12 Dec 2026 and requested a separate adoption/migration project after independently building the open format on 2026-12-07. `AOT-6`/`AOT-7` and the atomic `130 + 102` Rust+WASM write cutover are Release 20. Open for later phases, owner-owned: the bounded migration/cutover scope and its linked approval (`D2`–`D4`); none gates the R19 read-only rehearsal.

**Prior art:** [Plan 129 design](../129-open-creative-documents/plan.md), [TimelineConfig](https://github.com/banodoco/timeline-schema/blob/main/typescript/src/schemas.ts), [Runtime composition schema](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json), [Agent authoring capabilities](https://github.com/banodoco/astrid-agent/blob/main/docs/timeline-authoring-capabilities.md), [Plan 102](../102-one-timeline-engine/plan.md), [Plan 126](../126-timeline-statuses/plan.md), [Plan 128](../128-pack-renderers-assembled/plan.md). Initial source observations are not integrated release qualification; inventory exact source revisions and consumers before implementation.

**Approach:** Adopt the versioned independent contract rather than build an Astrid-specific fork. [Shared end-state and ownership](../129-open-creative-documents/end-state.md) proposes the consumer boundary: representation/read/renderer migration here, generic engine in Plan 129, authoritative edit-provider and optimistic edit-preview cutover in Plan 102; compare in-place conversion, compatibility bridges and staged migration, preserving existing Runtime authority, IDs, history and render semantics. Prefer removing duplicate paths only after parity. No choice of storage migration or cutover strategy yet.

**Challenge:** Reviewed — independent [lane sense check](../../releases/19/evidence/timeline-integration.md) and [combined check](../../releases/19/evidence/timeline-handoff.md) accepted the prepared placement on 11 Dec 2026. The deeper [foundations review](../../releases/19/evidence/timeline-foundations.md) held six product claims. A fresh reviewer accepted the revised planning requirements on 11 Dec 2026. Product proof remains open. The technical design challenge at RS1 remains outstanding.

**Proof and limits:** Require migration fixtures from real supported Astrid projects, lossless semantic and profile-specific render/audio parity, text/visual/API authority and recovery negative cases; exact fixtures and checks pending. Plan 129 can complete without this product proof.

**Review rounds:** Owner agreed 12 Dec 2026. RS1 at most 1 round on identity mapping and recovery, then R at most 2 rounds on the integrated plan result. Total at most 3. Planning sense checks are separate.

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); R19 runs the read-only `AOT-1…AOT-5` staging/conversion rehearsal only, and product writes and migration wait for Release 20. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:d1f6ddf6676a2afcfc5a3417df65787f45ea05ce0709a6b565f6571584a0240d
## Owner decisions

- D1 — 2026-12-07: owner explicitly separated Astrid adoption/migration from the independent open timeline format. Plan 129 must build standalone; this project owns product adoption and migration. No run or release assignment was given.
- D2 — Open: how to migrate canonical persisted documents, bridge older supported projects, preserve histories and retire obsolete paths. Recommend reversible staging and a single authority; decide from exact inventory and witnessed parity.
- D3 — Open: exact supported profile and integration dependencies. Resolve with the owner after Plan 129's accepted version is available.

- D4 — Proposed 2026-12-09 planning revision: stage export/import first, then shared library/read/render adapters, guarded migration and joint qualification with Plan 102 before removing old paths. Keep one authoritative Runtime writer and avoid a mandatory text-file storage rewrite. 30–50 days is a provisional planning estimate net of Plans 129 and 102, not a migration or release authorization. Exact support/mapping and cutover decisions remain open.

- **D5 — Release placement (owner, 11 Dec 2026).** The owner requested the entire independent build in Release 18 and an integration lane in Release 19. This plan belongs to [Release 19 · timeline-integration](../../releases/19/briefs/timeline-integration.md). Placement supersedes earlier scheduling notes only. Scope, review budget and run authority remain pending.

## Source identities

**Release 19 base decision before cut.** Record the overlap check on each repository, its locks and producer pins. Plan 130 stages on the agreed release base. Use that release base directly for disjoint 102 surfaces. For shared contracts or dependencies stack the affected 102 branch on the accepted 130 staging SHA, land after 130 and recheck after any forward merge. Record the actual choice and SHAs here before dispatch. No branch has been cut by this placement.

Planning snapshot: astrid-dev main f4658a4c522f7921256bf8cf1e760540fe2ed0a3. Product source links are initial reference only. Before product work pin exact standalone version and digests, Runtime/Agent/App/schema/pack source tuple, base/donor branches and intended release/plan landing.

**Actual overlap/base disposition (records, timeline-integration-orchestrator, 21 Dec 2026; RS1.15).** The branch cut above has **not** happened: no `release/19/plan-130` branch exists on `astrid-runtime`, `astrid-agent`, `astrid-app` or `astrid-dev`, so the R19 candidate is the three `release/19/main` tips — `astrid-runtime@889a4159bb84699a6be51a7e886291446d3bb938`, `astrid-agent@895d76957cac23c8628673cfc33094444d6bb571`, `astrid-app@857acedc05305576a2d998579e697004e46068ee` — plus `astrid-dev` `main`. No overlap branch has been stacked on a 130 staging SHA, because no staging SHA exists yet. **Pin invalidation:** any change to a pinned SHA or a cited blob invalidates every dependent AOT-1/AOT-2 claim until it is re-fetched at the new pin; record the new SHA here in the same PR that moves a pin. The planning snapshot line below is **context only** and is not a base decision.

## References

[Plan 129](../129-open-creative-documents/plan.md) · [Design principles](../129-open-creative-documents/design-principles.md) · [LS-007](../../vision/gaps/LS-007-open-creative-documents.md) · [Plan 100](../100-language-independent-foundation/plan.md) · [Plan 102](../102-one-timeline-engine/plan.md).
