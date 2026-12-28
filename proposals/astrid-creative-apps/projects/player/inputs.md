# Inputs — Play a cut outside the editor

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending. The request covers an architecture proposal for iteration. It does not settle implementation, placement, staffing or timing.

**Prior art:** [PreviewHandle](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/RemotionPreview.tsx#L36-L52), [preview state](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/previewRevision.ts), [Remotion](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/RemotionPreview.tsx) and [existing renderer bridge](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/tests/sdk/test_aot5d_renderer_bridge.py) supply controls, revision labels and snapshot evidence. [The demo](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/examples/embed-demo/vite.config.ts#L5-L18) still resolves checkout internals.

**Approach:** Prefer an adapter and independent build over a new playback engine. A pre-rendered video alone is cheaper for review, but cannot demonstrate an exact local draft. For an unsupported scene a verified saved copy may be the right first feature.

**Challenge:** Can the current provider supply a small standalone player without stabilizing private editor state? Test this before creating another public package. Independent scope critique is still due before a decision. See the [review questions](../../review/DECISIONS.md).

**Proof and limits:** Prove the supported cases on the current browser and record exclusions. Device decoding, GPU fidelity and phone playback remain separate claims.

**Review rounds:** Pending. Recommend one intermediate round at RS1 to protect the viewer input and lifetime rules used by both hosts and one final round, at most two total.

**Run start:** Pending. No run or product changes are authorized by this draft.

## Owner decisions

- **D1.** Should the first release of the package guarantee only committed content or also unsaved changes? Start committed-only outside the studio. Preserve existing local-draft behavior inside it. Until a decision is recorded, keep the current scope unchanged. No deadline or automatic acceptance is proposed.

## Source identities

[Reviewed revisions and evidence](../../review/SOURCES.md) identify the source snapshots and the installed-version difference. Recheck the accepted base, dependency locks and any active writers before assigning work. The snapshot is a reference, never a branch reservation.

## References

[Shared architecture](../../VISION.md) · [Existing project ownership](../../ROADMAP.md) · [Test cases](../../review/ACCEPTANCE.md)
