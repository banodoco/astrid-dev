# Inputs — Shot timing and sound

## Planning evidence

**Scope decision:** Accepted — [Owner go](../../releases/18/briefs/timeline-fit.md), 13 Dec 2026, recorded by `release-18-lead` ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)): it confirms the [scope request](https://github.com/banodoco/astrid-dev/pull/4428) (all three plans in one Release 18 lane), its D1 defaults and its four review limits. Placement carries no start or spending authority beyond that go.

**Prior art:** [Issue #2990](https://github.com/banodoco/astrid-dev/issues/2990) reports ripple and adjacent-cut failures. [Plan 18 TL-3r](../18-timeline-editing/tasks.md) owns registry and ripple work. [Validation](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline/validation.py#L482-L525) checks the child against the changed bound. [Projection](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L449-L468) already clips playback. [App track merge](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/data/shotCompositionProjection.ts#L313-L337) and [Agent track merge](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L357-L384) retain the first matching audio ID.

**Approach:** First try a single guarded change of occurrence B’s duration. Compare a true placement window with a source edit and a new independent copy. Use occurrence identity for local lanes and an explicit destination for shared sound. Preserve an explicit shared mix. If the distinction is unknowable, show it and retain the original. Avoid a second command registry.

**Challenge:** Reviewed — [Original investigation review](../136-shot-windows-and-sound/evidence/sense-check.md) and [revised lane rehearsal and sizing](../../releases/18/evidence/timeline-fit.md). Product review is separate.

**Proof and limits:** The provider with an in-memory Runtime accepted 3000 → 2500 ms when the child ended at 2500 and refused when it ended at 3000. The 7000/6999 ms boundary replicated it. Swapping ordinals while retaining clip times changed the sole projected audio track between muted at 0.2 and audible at 1.0. This establishes projected settings only. Separate audio ignored the picture offset in an App helper. Verify linked and independent cases with real decoded samples.

**Review rounds:** Owner agreed 13 Dec 2026 (brief Go). RS1 at most 1 round on placement, inverse and audio ownership before the four consumers, then R at most 1 round after SWN-7. Total at most 2. Planning sense checks are separate.

**Run start:** Lane [timeline-fit](../../releases/18/briefs/timeline-fit.md): the brief records the owner's go, authority and limits. **Check-ins:** hourly after activation until pause or closure.

**Readiness:** 2026-12-13 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:86b631a50fa591f3e31bea60966b9456bb475e08e445e950f9a904f068141bbf
## Owner decisions

D1. Recommend the single-use cut and explicit sound mapping in R18. Alternative: carry the fixtures into R19 if representation changes exceed the patch. Default on 13 December 2026 until decided: no start, no implicit reinterpretation of older projects.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-136` per repository. Coordinate with 121 and 126 on guards and output status. Runtime remains the writer. No Runtime schema change assumed.

## References

[Café twice](../129-open-creative-documents/acceptance.md#café-twice) · [Plan 106 clock investigation](../106-creative-foundation-investigation/investigation.md) · [Timeline editing](../18-timeline-editing/tasks.md)
