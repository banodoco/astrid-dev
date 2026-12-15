# Inputs — Shot timing and sound

## Planning evidence

**Scope decision:** Accepted — [Owner go](../../releases/18/briefs/timeline-fit.md), 13 Dec 2026, recorded by `release-18-lead` ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)): it confirms the [scope request](https://github.com/banodoco/astrid-dev/pull/4428) (all three plans in one Release 18 lane), its D1 defaults and its four review limits. Placement carries no start or spending authority beyond that go.

**Prior art:** [Issue #2990](https://github.com/banodoco/astrid-dev/issues/2990) reports ripple and adjacent-cut failures. [Plan 18 TL-3r](../18-timeline-editing/tasks.md) owns registry and ripple work. [Validation](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline/validation.py#L482-L525) checks the child against the changed bound. [Projection](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L449-L468) already clips playback. [App track merge](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/data/shotCompositionProjection.ts#L313-L337) and [Agent track merge](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L357-L384) retain the first matching audio ID.

**Approach:** First try a single guarded change of occurrence B’s duration. Compare a true placement window with a source edit and a new independent copy. Use occurrence identity for local lanes and an explicit destination for shared sound. Preserve an explicit shared mix. If the distinction is unknowable, show it and retain the original. Avoid a second command registry.

**Challenge:** Reviewed — [Original investigation review](../136-shot-windows-and-sound/evidence/sense-check.md) and [revised lane rehearsal and sizing](../../releases/18/evidence/timeline-fit.md). Product review is separate.

**Proof and limits:** The provider with an in-memory Runtime accepted 3000 → 2500 ms when the child ended at 2500 and refused when it ended at 3000. The 7000/6999 ms boundary replicated it. Swapping ordinals while retaining clip times changed the sole projected audio track between muted at 0.2 and audible at 1.0. This establishes projected settings only. Separate audio ignored the picture offset in an App helper. Verify linked and independent cases with real decoded samples.

**Review rounds:** Owner agreed 13 Dec 2026 (brief Go). RS1 at most 1 round on placement, inverse and audio ownership before the four consumers, then R at most 1 round after SWN-7. Total at most 2. Planning sense checks are separate.

**RS1 outcome and Lead decision (13 Dec 2026).** RS1 round 1 of 1 returned HOLD on the mapping (https://github.com/banodoco/astrid-dev/issues/4450#issuecomment-7669255025). It found the request representable, guarded and reversible. It also found four blocking gaps: no production caller for the App session the mapping called mounted (RS1.1); the Agent's `_sync_film_length` reverting the cut on save, publish and `timeline.restructure` (RS1.2); the App whole-graph shot publish resetting the window (RS1.3); and the App reading the window from content, with no owning card (RS1.4). The Release 18 Lead decided under the owner's go (https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7669266862):

- **(a) Re-scope approved inside the brief, +4 to +6 engineering days.** The new cards are SWN-2b, SWN-3a, SWN-4a, SWN-4b and SWN-6a. SWN-3, SWN-4, SWN-5, SWN-6 and SWN-7 are re-scoped. Every new or re-scoped card's focused proof includes a save, publish and reload round trip showing the cut survives.
- **(b) No reader fence for older App clients.** This is recorded as a claim left and a release-notes limitation, below. Bring it back if Plan 137 transfer tests show an older install importing an archive that contains a cut.
- **(c) The explicit bus is carried to R19.** V7, the bus-gain rule (replace or multiply) and the picture-mute proposal are out of SWN-5 and SWN-6 and carried to R19 under D1's alternative. No projection card writes a bus field. Any spelling is written first in Runtime (`contract/schemas/edit-command.json`, `runtime_protocol/schemas/timeline-commit-bundle.json`), then in the Agent (`astrid/core/timeline/schema/edit-command.schema.json`, `astrid/sdk/timeline/_doc_patch_schema.py`).
- **(d) The outer-edge resize handle is in scope (SWN-4a).** Its mounted interaction, retry and undo are proven only by the installed replay in TF-1.
- **(e) The revised mapping goes to review R at the end, not a second RS1.** The review budget stays at most 2 rounds: RS1 is used, R is unused.

**Claims left (Plan 136, carried into the plan PR and qualification):**

- App clients at or before `ddea1744` show and play the cut-off part of a shortened use. There is no reader fence (decision (b)).
- Agent or SDK writers at or before `a70022ae4` lengthen a cut last use back to its content on checkout save, publish or `timeline.restructure` (RS1.2). The Lead confirmed this is covered by the same no-fence ruling (decision (b), [15 Dec 2026](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7738853014)); it remains a claim left.
- A cut on a stored chapter film (`timeline_restructure.flatten` and `split`) is not covered.
- A window that is not a whole millisecond (for example on 24000/1001 or 30000/1001 timelines) is refused, not rounded.
- Decoded audio samples, mounted editor interaction, retry and undo are proven only in TF-1 on the installed build.
- V7 and the bus rules are carried to R19.

**Release-notes limitation (older App, command line and SDK):** "Shortening one use of a shot that appears more than once needs this Astrid release on every computer that opens the project. An older Astrid app, or an older Astrid command-line or SDK version, still opens the project. The older app shows and plays the part you cut off; saving, publishing or restructuring there may lengthen that use again. Update Astrid on every computer before sharing such a project or a transfer archive made from it."

**Trigger to revisit (b):** any Plan 137 transfer test (ARC rows) in which an install at or before App `ddea1744` imports an archive containing a cut use. The orchestrator then returns the fence question to the Lead before Release 18 qualification. Also return any evidence that an older Agent or SDK outside an installed build writes a post-cut project ([Lead ruling](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7738853014)).

**Run start:** Lane [timeline-fit](../../releases/18/briefs/timeline-fit.md): the brief records the owner's go, authority and limits. **Check-ins:** hourly after activation until pause or closure.

**Readiness:** 2026-12-13 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:86b631a50fa591f3e31bea60966b9456bb475e08e445e950f9a904f068141bbf
## Owner decisions

D1. Recommend the single-use cut and explicit sound mapping in R18. Alternative: carry the fixtures into R19 if representation changes exceed the patch. Default on 13 December 2026 until decided: no start, no implicit reinterpretation of older projects.

D1 applied (Lead, 13 Dec 2026, decision (c) above). The single-use cut and the occurrence-local sound mapping (V1 to V6, V8, V9) stay in R18. The explicit bus, its gain rule and the picture-mute proposal take D1's alternative and move to R19.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-136` per repository. Coordinate with 121 and 126 on guards and output status. Runtime remains the writer. No Runtime schema change assumed.

## References

[Café twice](../129-open-creative-documents/acceptance.md#café-twice) · [Plan 106 clock investigation](../106-creative-foundation-investigation/investigation.md) · [Timeline editing](../18-timeline-editing/tasks.md)
