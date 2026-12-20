# Inputs — Investigate the creative foundation

[Plan](plan.md) · [Tasks](tasks.md) · [Investigation brief](investigation.md)

## Planning evidence

**Scope decision:** Pending — The owner requested the investigation be its own plan on 26 November 2026, superseding its placement inside Plan 100 in [PR #2042](https://github.com/banodoco/astrid-dev/pull/2042). The standalone placement is decided; detailed run bounds, source baseline and independent review have not been accepted. Next: confirm the read-only scope, review and run authority before dispatch.

**Prior art:** [Native foundation architecture](../100-language-independent-foundation/architecture.md), [merged initial investigation](https://github.com/banodoco/astrid-dev/pull/2042), [umbrella issue #2038](https://github.com/banodoco/astrid-dev/issues/2038), [Plan 18](../18-timeline-editing/plan.md) command layer, [Plan 35](../35-one-home-for-user-state/plan.md) state custody, [Plan 78](../78-live-custom-element-editing/plan.md) trusted live authoring. The moved investigation brief names exact App/Agent/Runtime sources and relevant existing projects for each lane; these are observations, not product qualification.

**Approach:** Move the existing research scope and task rows into this standalone project; use pinned source traces and the smallest discriminating witness to decide which contracts and implementations to keep, remove or generalize. Compare alternatives, including doing less or retaining Python where appropriate. Do not duplicate product ownership or equate native code with elegance.

**Challenge:** Pending — independent advisor must verify source observations, project overlap, whether this investigation is decision-changing, and proposed simplification/negative proof. Next: review the actual evidence and scope, then record accepted, rejected and unresolved findings. The author is not an independent reviewer.

**Proof and limits:** Completion is a reviewed decision/evidence pack with explicit blockers, not shipped functionality. No product tests or benchmarks were run during planning. Product probes require separate bounded authorization; no inference of GPU/platform/security support from source or CPU fixture results.

**Review rounds:** Pending — propose one independent final review round, with targeted correction rows as needed under the shared run contract. Next: owner confirms exact review bounds and reviewer.

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); a Dev-only, read-only source/authority trace with no authorization step. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

## Owner decisions

- **D1 — Decided, 26 November 2026:** The architectural investigation is a separate numbered project, not part of Plan 100's execution tasks. Move the original brief/task scope; preserve the downstream Plan 100 dependency and do not double-count effort.
- **D2 — Pending:** Agree exact source baseline and permissible investigation/probe scope. Recommend source-only investigation as default; no product modifications or paid hardware.
- **D3 — Pending:** Agree independent reviewer, stop criterion and review bounds. Recommend one review round examining actual source and removal/reuse evidence, with concrete unresolved issues handed off rather than expanding the research indefinitely.
- **D4 — Pending:** Decide from findings what to retain, generalize or delete, the minimum independent-tool and second-domain proof, and any revised product plan scopes. No automatic product execution or release assignment.

## Source identities

Dev base `5057c94c237e545c9a1c461b3c86b94e3dfd87c1`; original research merged by [PR #2042](https://github.com/banodoco/astrid-dev/pull/2042). Prior planning observations: Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`, App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`. They are not the actual run pins. FI-1 resolves exact shipped and integrated candidate tuples, retained branches, contract versions and source-vs-installed limits; product repositories remain read-only.

## References

- [Investigation brief](investigation.md) — seven lanes, source links, independent-tool test and evidence/decision pack.
- [Plan 100](../100-language-independent-foundation/plan.md) — downstream contract implementation and conformance owner.
- [Plan 100 architecture](../100-language-independent-foundation/architecture.md) — proposed design and comparative rationale.
- [LS-006](../../vision/gaps/LS-006-independent-creative-foundation.md) — outcome supported by this research; no closure claimed.
- [Planning workstream](../../agent/shared/workstreams/plan.md) · [Shared run contract](../../agent/shared/run-contract.md) · [Strategy](../../strategy.md).
