# Inputs — Trim a shared shot and keep its sound in sync

## Planning evidence

**Scope decision:** Pending — On 13 December 2026 the owner requested projects from the five investigations, including potential Release 18 prerequisites. Next: decide whether to include this bounded product fix alongside the independent format in R18.

**Prior art:** [Issue #2990](https://github.com/banodoco/astrid-dev/issues/2990) reports ripple and adjacent-cut failures. [Plan 18 TL-3r](../18-timeline-editing/tasks.md) owns registry and ripple work. [Validation](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline/validation.py#L482-L525) checks the child against the changed bound. [Projection](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L449-L468) already clips playback. [App track merge](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/data/shotCompositionProjection.ts#L313-L337) and [Agent track merge](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L357-L384) retain the first matching audio ID.

**Approach:** First try a single guarded change of occurrence B’s duration. Compare a true placement window with a source edit and a new independent copy. Use occurrence identity for local lanes and an explicit destination for shared sound. Preserve demonstrated legacy mixes. If the distinction is unknowable, show it and retain the original. Avoid a second command registry.

**Challenge:** Reviewed — [independent scope check](../136-shot-windows-and-sound/evidence/sense-check.md) accepted the proposal. All three corrections were adopted. This is separate from task readiness and product review.

**Proof and limits:** The provider with an in-memory Runtime accepted 3000 → 2500 ms when the child ended at 2500 and refused when it ended at 3000. The 7000/6999 ms boundary replicated it. Swapping ordinals while retaining clip times changed the sole projected audio track between muted at 0.2 and audible at 1.0. This establishes projected settings only. Separate audio ignored the picture offset in an App helper. Verify linked and independent cases with real decoded samples.

**Review rounds:** Proposed maximum one RS1 on window semantics, compatibility and audio ownership and one final R on the combined result. Confirm before work.

**Run start:** Pending — no implementation or product access granted. Next: record authority, accountable session, bases and limits before dispatch.

## Owner decisions

D1. Recommend the single-use cut and explicit sound mapping in R18. Alternative: carry the fixtures into R19 if representation changes exceed the patch. Default on 13 December 2026 until decided: no start, no implicit reinterpretation of older projects.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-136` per repository. Coordinate with 121 and 126 on guards and output status. Runtime remains the writer. No Runtime schema change assumed.

## References

[Café twice](../129-open-creative-documents/acceptance.md#café-twice) · [Plan 106 clock investigation](../106-creative-foundation-investigation/investigation.md) · [Timeline editing](../18-timeline-editing/tasks.md)
