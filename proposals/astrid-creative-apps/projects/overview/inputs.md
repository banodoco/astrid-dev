# Inputs — Browse mixed work quickly

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending. The request covers an architecture proposal for iteration. It does not settle implementation, placement, staffing or timing.

**Prior art:** [Generation projection tests](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/integrations/runtime/generationAccess.test.ts) cover source mismatch and variant paging. [Runtime thumbnail tests](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/tests/test_source_frame_thumbnails.py) cover repeat requests and wrong-project input. [Plan 80](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/80-use-media-in-place/plan.md) owns in-place media. [Plan 131](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/131-media-short-ids-follow-up/plan.md) owns wider identification and search.

**Approach:** Extend project queries and use thumbnails that already exist. Generating every proxy on open could waste time and change data. Keep creation an explicitly authorized operation. Add a shared cache only after the two consumers demonstrate duplicate work.

**Challenge:** Would fixing one gallery query and adopting the existing preview representation suffice? Remove the shared module if the picker has no independent need. Independent scope critique is still due before a decision. See the [review questions](../../review/DECISIONS.md).

**Proof and limits:** The idle-player and stale-result checks are deterministic. Performance claims require a compiled build on a named device with comparable data and working instruments.

**Review rounds:** Pending. Recommend one final round, at most one total, on the integrated evidence. The trial makes no platform-level design decision.

**Run start:** Pending. No run or product changes are authorized by this draft.

## Owner decisions

- **D1.** Is the second host worth a reusable public API? Require the gallery and picker first. Keep a shared internal module until an outside consumer needs it. Until a decision is recorded, keep the current scope unchanged. No deadline or automatic acceptance is proposed.

## Source identities

[Reviewed revisions and evidence](../../review/SOURCES.md) identify the source snapshots and the installed-version difference. Recheck the accepted base, dependency locks and any active writers before assigning work. The snapshot is a reference, never a branch reservation.

## References

[Shared architecture](../../VISION.md) · [Existing project ownership](../../ROADMAP.md) · [Test cases](../../review/ACCEPTANCE.md)
