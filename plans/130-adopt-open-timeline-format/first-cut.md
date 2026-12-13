# The first cut through Teimlein

[Plan 130](tasks.md) · [Plan 102](../102-one-timeline-engine/tasks.md) · [R19 lane](../../releases/19/briefs/timeline-integration.md) · [Original investigation](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-7664266556)

Can Astrid export a film, edit one occurrence through the public Teimlein API and bring it back with the same picture and sound? Prove that on one disposable example before widening conversion. Then prove a save and undo on an isolated Runtime before connecting the broader client set. Use the existing [Café twice](../129-open-creative-documents/acceptance.md#café-twice) example and [authoring requirements](authoring.md). Keep OTIO knowledge inside interchange.

## Mapping decisions

AOT-2 records each forward and reverse mapping, owner and test on the pinned build. RS1 checks the choices. AOT-3 records the supported subset before implementation.

| Concern | Rule to verify | Failure that must be caught |
| --- | --- | --- |
| Absolute positions | In each visual or audio lane, preserve the original identity and order. Encode positive spaces between non-overlapping items as exact gaps. Reconstruct starts by summing durations and gaps. Preserve the film end and source in points. | On one lane, overlap two items by one frame. A sequential representation must name the affected IDs and loss, keep the original and refuse editable conversion unless a reversible mapping is proved. The same applies to a multi-track shot body. Never silently flatten or move a clip to a different layer. |
| Paint order | Astrid currently draws the first visual track on top. Teimlein draws the last on top. Reverse the visual stack once at the conversion boundary and invert that mapping on return. Preserve audio order, track IDs, masks and group membership. | Overlap a half-transparent red square and an opaque blue square above the plate. Freeze expected decoded pixels and alpha before conversion. Test a reversed stack, a double reversal and a muted audio control. Inspect the same pixels in preview and final output. |
| Exact time | Carry the declared rational rate and absolute start and end through export and reimport. Quantize each boundary once per the accepted profile. Derive the displayed duration by subtraction. | Run 24, 30 and 24000/1001 fps, nonzero source offsets and adjacent cuts. Detect a gap or duplicate frame from rounding start and duration independently. Reject an unknown rate and an unrepresentable saved duration. Never guess 30 fps. |
| Revision selection | Preserve explicit pins, including across default changes. Use follow only on an explicit supported action. Retain the resolved revision on a publication. | Moving a default must leave a pinned use and earlier export untouched. If follow is unavailable, name the gap at AOT-3. It remains a required journey until the owner changes scope. |

The observations come from [Agent paint order](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/duration.py#L318-L336), [the App renderer](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/compositions/TimelineRenderer.tsx#L1640), [the stacking ruling](../129-open-creative-documents/evidence/ocd-8c.md#layer-order) and the [v0 body rule](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/spec/contract.md#47-definition-body). Verify those observations against OCD-12 and the actual R19 pins. For an exact-time gap the Runtime schema owner assesses storage and the Agent owner assesses conversion. Change neither field until the smallest failing case is reproduced and the contract change is agreed.

## Early replay

1. **AOT-4p, Agent only.** Use AOT-4a’s immutable export and the approved package on a generated fixture. Through the public API dry-run, then apply on a detached copy. Trim only B from 72 to 60 frames. Read the result back through the independent reader and render the supported local reference profile. Verify source labels 95, 24 and 83 at frames 71, 72 and 131, black through 132–143, 144 total frames and all 288,000 score samples per channel. A, both source revisions and the original workspace hashes must stay fixed. Include the stack and gap controls as separate variations. Store exact commands, hashes, before and after windows and diagnostic output in the receipt. Hold broader import on loss of required meaning.
2. **TE-3p, Runtime only.** Use the accepted provider build and the same sanitized vectors on a scratch Runtime. Replay one guarded edit, drop its reply, retry the same key and read one receipt. Reopen, undo through the authoritative inverse and compare the restored state with the basis. Inject one stale read and the moved-neighbour case below. Both must leave the head untouched. Record before and after identities and event counts. Never deploy from this test.
3. **First joined run.** Before widening the client wiring, the orchestrator reconciles both receipts and verifies a single authorized local run using one synthetic workspace, the exact Agent and Runtime builds and their public entry points. Export, preview, commit, reopen, render the saved edit and undo. Compare the saved cut with the detached reference. Use the installed test venue through its authorized operator. An absent venue holds the join. The release Qualifier repeats the journey with the mounted editor, browser and worker exports on the frozen installation. No synthetic result substitutes for migration or rollback evidence.

AOT-4p does not depend on Plan 102. Keep AOT-5a/b and TE-1 preparation independent. TE-3p needs the approved provider, the AOT-4p vectors and a disposable Runtime. It does not need the full converter or App. The two client rows need the joined run as well as AOT-4 and AOT-5.

## Guard the intended edit

The old investigation predates [OCD-9d](https://github.com/banodoco/teimlein/commit/5df3df1a684557a0298b1870df59f12b5a70703a). Teimlein now reports moved neighbours. A report of movement alone grants no permission to move them.

- **TE-2** binds the approved placement path, original revision, read set, source window, allowed downstream movement and inverse to one proposal. Use the structured per-operation results and compare derived ranges independently. Check every patch path. A name match or a changed-ID list alone is insufficient.
- **TE-3a and TE-3p** shorten A on a reset copy. In the sequential control B moves from [72,144) to [60,132). The result must disclose B. With no ripple authorized, require a proven gap-preserving operation or refuse before any write. Repeat with the target swapped, a missing neighbour window and a valid guard for the wrong use. None may silently pass. The positive B trim must still succeed.
- The Agent registry owner resolves missing placement commands with [Plan 18](../18-timeline-editing/plan.md). The Teimlein maintainer owns missing portable operations. Plan 102 owns client translation. Return a failing vector to the appropriate owner and hold only the affected claim. No second command vocabulary.

## Add a renderer without editing core

AOT-5e uses the installed [Plan 128 CR-6](../128-pack-renderers-assembled/tasks.md) author path and [Plan 125](../125-element-runtime-adapters/tasks.md) capabilities. A fresh pack author supplies a tiny new local test renderer with a unique ID and an asymmetric, moving alpha pattern. Restrict changes to the test pack, fixture and test harness. Compare against a clean host and record the changed paths. A provider-specific branch in Teimlein, Runtime, the Agent resolver or the editor fails this exercise.

Discover the renderer, inspect without executing, explicitly render the authorized range, compare first, middle and last frames, then remove the pack. Check missing capability, stale output after a parameter change, wrong-version rejection and recovery after reinstall. Never silently substitute the last output for a current render. Show how a pre-rendered file remains usable. Treat an unsupported adapter as an open extensibility claim. Send any required interface work to its existing owner. The Qualifier checks App preview, worker output and local resource use on the same installed candidate.

## Retire duplicate paths

TE-5 contributes call sites and traces to the single AOT-7 ledger. Start with App and Agent shot projection, the editor’s local trim and snapshot history helpers, the interim placement patch, legacy readers and render-time re-evaluation. Confirm each still exists before proposing changes.

For each path record the owning repository and maintainer, remaining callers, replacement, exact proof, last supported reader, fallback need and removal condition. Classify as **replace**, **retain with reason** or **already gone**. In the staged candidate deliberately disable the old edit fallback and replay a supported edit, retry and undo. Reject silent fallback or a second writer. Keep recovery and historical reads separately testable. After approved activation and the rollback window, the Lead routes proven removals as bounded changes with regression tests. No deletion under this plan.

## Possible later work

Use [139](../139-layered-shot-round-trips/plan.md) for a demonstrated layered-shot representation gap and [140](../140-bring-back-editorial-changes/plan.md) for reviewing external editorial changes. Neither project changes the agreed R19 minimum, authorizes a lossy conversion or blocks independent preparation.
