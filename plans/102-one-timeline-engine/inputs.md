# Inputs — One native timeline engine

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — R19 scope settled — owner `$0` CPU-only product-write GO (21 Dec 2026, [#5140#issuecomment-7912320569](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569)): Release 19 runs only the reviewed **`TE-1` command corpus and reader-dependent rejection fixture freeze** at `astrid-agent/astrid/sdk/timeline/commit.py:1065-1106,1557`, plus the inherited performance gates ([Plan 75](../75-fast-saving/tasks.md) `FS-0`/`FS-1`). `TE-2+`, `RS1`, `TE-3a…TE-6c` and `R` are staged to Release 20 (recorded in [D5](#owner-decisions) and the release carry). Direction agreed in owner conversation, 2026-11-26: pursue a Rust native foundation, shared timeline semantics, React and managed Python/Node, replaceable agents, common local/cloud architecture, recorded in [idea #2038](https://github.com/banodoco/astrid-dev/issues/2038).

**Prior art:** Pinned Runtime timeline_commit_provider.py, timeline_commit_port.py, timeline_commit_auth.py/store.py and contract schemas; Agent astrid/sdk/timeline/commit.py; App timeline SDK and Remotion. Existing Plans 18, 63, 75, 76, 77, 86, 88, 89. See architecture. [Architecture proposal](../100-language-independent-foundation/architecture.md) records dated source observations, not live qualification.

**Approach:** Adopt Plan 129's single pure semantic kernel (Rust is a candidate, not an accepted implementation requirement). Keep current Python provider behind an adapter during parity qualification; existing protocol remains authoritative. Use the accepted common bindings or a coarse-grained pure service if warranted; reject costly leaf-by-leaf RPC, duplicate kernel implementations and independent client commits. Plan 130 owns representation migration and read/render adapters. See [Shared end-state and ownership](../129-open-creative-documents/end-state.md).

**Challenge:** Reviewed — Independent [lane sense check](../../releases/19/evidence/timeline-integration.md) and [combined check](../../releases/19/evidence/timeline-handoff.md) accepted the prepared placement on 11 Dec 2026. The deeper [foundations review](../../releases/19/evidence/timeline-foundations.md) held six product claims. A fresh reviewer accepted the revised planning requirements on 11 Dec 2026. Product proof remains open. The technical design challenge at RS1 remains outstanding.

**Proof and limits:** Completion in [plan.md](plan.md#completion) names positive and negative product evidence. Source review only, no executed tests or product qualification; selected release pins and actual fixtures must be refreshed, installed and recorded before implementation or acceptance. No inference of GPU, platform or migration support from CPU or source inspection.

**Review rounds:** Owner agreed 12 Dec 2026. RS1 at most 1 round on the transaction boundary, then R at most 2 rounds on the integrated plan result. Total at most 3. Planning sense checks are separate.

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. **Go recorded 21 Dec 2026** (owner `$0` CPU-only product writes, [#5140#issuecomment-7912320569](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569)); R19 agent branch `release/19/plan-102` cut from `release/19/main` at `895d76957cac23c8628673cfc33094444d6bb571`. Accountable owner: `timeline-integration-orchestrator`. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-21 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:4d141a89b8f83cc8a170e1a0bcd781d19bbb9f31ad30b86c3cf91aa783e79298
## Owner decisions

- **D1 — Pending (26 November 2026):** Exact semantic contract, supported command floor and numeric time/rounding representation; preserve accepted behavior unless a reviewed change explicitly revises it.
- **D2 — Pending (26 November 2026):** Transition ABI (pure FFI vs coarse-grained service) and optional browser WASM/Python bindings; measure before adding bindings.
- **D3 — Pending (26 November 2026):** Which timeline performance gates and fixture/revision constitute acceptance; reuse current approved gates rather than inventing optimistic targets.

- **D4 — Proposed (2026-12-09):** Owner requested a coordinated planning revision after examining the codebase and effort. Move generic kernel implementation to Plan 129 and retain authoritative edit-provider/preview integration, history/recovery and product qualification here. Net provisional estimate 15–25 days (previously 30–60). No independent architecture review, binding decision, implementation or release authorization is implied; re-estimate if Plan 129 cannot supply the needed contract.

- **D5 — Release placement (owner, 11 Dec 2026).** The owner requested the entire independent build in Release 18 and an integration lane in Release 19. This plan belongs to [Release 19 · timeline-integration](../../releases/19/briefs/timeline-integration.md). Placement supersedes earlier scheduling notes only. Scope, review budget and run authority remain pending.

## Source identities

**Release 19 base decision before cut.** Record the overlap check on each repository, its locks and producer pins. Plan 130 stages on the agreed release base. Use that release base directly for disjoint 102 surfaces. For shared contracts or dependencies stack the affected 102 branch on the accepted 130 staging SHA, land after 130 and recheck after any forward merge. Record the actual choice and SHAs here before dispatch. No branch has been cut by this placement.

Planning reference observations (not a run base): Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`, App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`, Dev `890f8acafa2cd5b5e0b68dbc2d1576e0f7856202`. See [Architecture proposal](../100-language-independent-foundation/architecture.md) for exact file links. Pin the integrated published/candidate tuple, retained work, actual dependencies and selected release branch bases before code. Release 19 placement is recorded. Product bases and run authority remain pending.

## References

- [Architecture proposal](../100-language-independent-foundation/architecture.md) — common rationale, source findings, cross-project requirements, alternatives and sequencing.
- [LS-006](../../vision/gaps/LS-006-independent-creative-foundation.md) — independently assessable outcome and closure route.
- [Idea #2038](https://github.com/banodoco/astrid-dev/issues/2038) — owner direction and coordination reference.
- [Planning workstream](../../agent/shared/workstreams/plan.md) and [strategy](../../strategy.md).
