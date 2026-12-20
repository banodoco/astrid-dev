# Inputs — Investigate the creative foundation

[Plan](plan.md) · [Tasks](tasks.md) · [Investigation brief](investigation.md)

## Planning evidence

**Scope decision:** Accepted — R19 phase: a Dev-only, read-only source/authority trace (FI-1..FI-10) with no authorization step, recorded by the owner's 20 Dec 2026 go (PR #5144) and the [lane brief](../../releases/19/briefs/timeline-integration.md). The standalone placement was decided 26 November 2026 (PR #2042). Open for later phases, owner-owned: the exact source baseline (D2), the reviewer and stop bounds (D3) and the retain/generalise/delete disposition taken from the findings (D4); none of them gates the R19 read-only trace.

**Prior art:** [Native foundation architecture](../100-language-independent-foundation/architecture.md), [merged initial investigation](https://github.com/banodoco/astrid-dev/pull/2042), [umbrella issue #2038](https://github.com/banodoco/astrid-dev/issues/2038), [Plan 18](../18-timeline-editing/plan.md) command layer, [Plan 35](../35-one-home-for-user-state/plan.md) state custody, [Plan 78](../78-live-custom-element-editing/plan.md) trusted live authoring. The moved investigation brief names exact App/Agent/Runtime sources and relevant existing projects for each lane; these are observations, not product qualification.

**Approach:** Move the existing research scope and task rows into this standalone project; use pinned source traces and the smallest discriminating witness to decide which contracts and implementations to keep, remove or generalize. Compare alternatives, including doing less or retaining Python where appropriate. Do not duplicate product ownership or equate native code with elegance.

**Challenge:** Not needed — no separate challenge before row `R` of [tasks.md](tasks.md), which performs the independent check under the [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries): an independent advisor must still verify source observations, project overlap and that this investigation is decision-changing. The FI-6/7/8 disposition mapping each folded obligation to a named successor acceptance gate is recorded in [the R19 readiness record](../../releases/19/evidence/r19-plan-readiness-and-106-disposition.md). The author is not an independent reviewer.

**Proof and limits:** Completion is a reviewed decision/evidence pack with explicit blockers, not shipped functionality. No product tests or benchmarks were run during planning. Product probes require separate bounded authorization; no inference of GPU/platform/security support from source or CPU fixture results.

**Review rounds:** Agreed — R at most 1 round (owner budget, 12 Dec 2026: at most one RS1 and two R rounds per plan; Release 19 Lead directive, 20 Dec 2026), by a fresh independent reviewer. Planning sense checks are separate.

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); a Dev-only, read-only source/authority trace with no authorization step. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:daf49ec44d2b03191ed7bece1edbb7123cfdc2233f63066925a354814ff1ebef
## Owner decisions

- **D1 — Decided, 26 November 2026:** The architectural investigation is a separate numbered project, not part of Plan 100's execution tasks. Move the original brief/task scope; preserve the downstream Plan 100 dependency and do not double-count effort.
- **D2 — Decided, 20 December 2026:** Agree exact source baseline and permissible investigation/probe scope. Recommend source-only investigation as default; no product modifications or paid hardware. Recorded evidence: the owner's 20 Dec 2026 go ([PR #5144](https://github.com/banodoco/astrid-dev/pull/5144)) with the [lane brief](../../releases/19/briefs/timeline-integration.md).
- **D3 — Decided, 20 December 2026:** Agree independent reviewer, stop criterion and review bounds. Recommend one review round examining actual source and removal/reuse evidence, with concrete unresolved issues handed off rather than expanding the research indefinitely. Recorded evidence: the owner's 12 Dec 2026 review budget (at most one `RS1` and two `R` rounds per plan) and the `R` row of [tasks.md](tasks.md) (at most 1 round).
- **D4 — Open (taken from FI-10 findings):** Decide from findings what to retain, generalize or delete, the minimum independent-tool and second-domain proof, and any revised product plan scopes. No automatic product execution or release assignment.

## Source identities

Dev base `5057c94c237e545c9a1c461b3c86b94e3dfd87c1`; original research merged by [PR #2042](https://github.com/banodoco/astrid-dev/pull/2042). Prior planning observations: Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`, App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`. They are not the actual run pins. FI-1 resolves exact shipped and integrated candidate tuples, retained branches, contract versions and source-vs-installed limits; product repositories remain read-only.

## References

- [Investigation brief](investigation.md) — seven lanes, source links, independent-tool test and evidence/decision pack.
- [Plan 100](../100-language-independent-foundation/plan.md) — downstream contract implementation and conformance owner.
- [Plan 100 architecture](../100-language-independent-foundation/architecture.md) — proposed design and comparative rationale.
- [LS-006](../../vision/gaps/LS-006-independent-creative-foundation.md) — outcome supported by this research; no closure claimed.
- [Planning workstream](../../agent/shared/workstreams/plan.md) · [Shared run contract](../../agent/shared/run-contract.md) · [Strategy](../../strategy.md).
