# Inputs — Three.js Worlds as a removable pack

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner requested a Release 18 Portable Generation demo and orchestrator handoff on 16 December 2026. Next: confirm scope and placement with the orchestrator and Release Lead on [#4080](https://github.com/banodoco/astrid-dev/issues/4080).

**Prior art:** [Plan 128](../128-pack-renderers-assembled/tasks.md) supplies world assembly. [47](../47-pack-stress-tests/plan.md) proves generation backend installation. [142](../142-pack-relationships/tasks.md) supplies bundled source management. None demonstrates removal of a renderer with an editor.

**Approach:** Extend the installed lifecycle proof to a trusted bundled renderer. A separate pack keeps the ownership visible. An editor switch alone leaves the renderer installed. Store delivery needs a separate execution decision.

**Challenge:** Reviewed — An independent design review on 16 December found that the original demo could pass with a hard-coded renderer. The [Astra sense check](evidence/sense-check.md) covers the execution order. The [source audit and acceptance matrix](architecture.md) require a second pack without handwritten host changes and distinguish source discovery from removal on an installed build. Implementation proof is pending.

**Proof and limits:** Require both a clean build without the pack and installed removal and restoration. Record which assets stay in the restore source. No claim for arbitrary installed code or cloud execution.

**Review rounds:** Pending — Recommend one review of the installed demo and failure cases. Next: agree the review boundary at intake.

**Run start:** Pending — The lane has an existing dispatch scope. Next: name the holder, pin landed revisions and record readiness, reservations and authorized commands before dispatch.

## Owner decisions

D1. The requested demonstration belongs with Portable Generation. The lane should escalate missed dependencies to the Release Lead before changing release scope. No new spend or retry authority is requested.

D2. On 16 December the owner requested an editor action for a single lower-resolution clip preview and full-quality rendering on export. Exercise both live and rendered clips together. Use the existing Python fixture for this proof. A new third-party runtime is unnecessary.

## Preview evidence

- The [App CR-5 implementation](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/compositions/VisualClip.tsx#L122-L147) offers Render clip and Render again. [Its client](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/lib/clipCopyClient.ts) requests a saved clip. This is branch evidence. Confirm the installed candidate separately.
- [CR-6 example](https://github.com/banodoco/astrid-agent/tree/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/tests/fixtures/renderer_packs/hello_renderer) supplies a transparent Python element with an editable color. [Focused checks](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7537897933) left the joined editor proof open.
- [Plan 125](../125-element-runtime-adapters/tasks.md) owns distinct preview quality and automatic refresh. Use the actual landed quality contract. Choose a test canvas larger than its preview and record both sizes. Verify resolution, quality, producer identity and source changes distinguish cache entries. Never turn a display resize into a renderer-quality claim.

## Source identities

Inspection snapshots only. Refresh at intake and before each cross-lane handoff.

- Agent [Release 18 main 071537de](https://github.com/banodoco/astrid-agent/blob/071537de40df1e04005ede995447e1cf7b5fdc9b/astrid/packs/rendering/editor/catalog.ts) imports the editor. [Plan 128 d7fce4e3](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py#L521) still identifies the Three.js runner directly.
- App [b4bd88b4](https://github.com/banodoco/astrid-app/blob/b4bd88b4d09b6dc8be533cc3abe499867e829f9c/src/tools/video-editor/lib/renderRouter.ts#L677-L712) selects the older route. Runtime [889a4159](https://github.com/banodoco/astrid-runtime/blob/889a4159bb84699a6be51a7e886291446d3bb938/runtime_protocol/store.py) validates saved scenes.
- Record actual plan branches and the candidate based on Release 18 main after placement. Keep planning on astrid-dev main through scope review.

## References

[Release assignments](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211) · [Installer baseline](https://github.com/banodoco/astrid-dev/issues/4091#issuecomment-7645496955) · [Historical fixtures](../11-threejs-pack/evidence/2026-12-02-scope-review.md)
