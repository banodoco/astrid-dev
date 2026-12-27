# Inputs — Three.js Worlds as a removable pack

[Plan](plan.md) · [Tasks](tasks.md)

## Release 19 replay

On 27 December 2026 the [Release Lead’s condition](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8107912150) cleared with [Plan 128 at 26405061](https://github.com/banodoco/astrid-agent/commit/26405061f01dcae2578d0bd35f018c6ffe5c5dbb). Follow the [lane handoff](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8111502895) on the existing Plan 145 branches. Check current custody and replay both accepted inputs before editing. The local merge projection from Agent 8f52097c had four conflicts in the renderer pack fixtures. Reconcile against the accepted producer and preserve all five TH-1 controls. App 857acedc was an ancestor of ae379c5b. Check again if either reference moves.

TH-3 owns the physical move into `astrid/packs/threejs_worlds/`. Reserve the named shared files with their current holders first, including package metadata and generated catalogs. Edit shared files only for the move. Regenerate the manifests and vendor output from the accepted source. Limit test updates to the relocated imports and ownership expectations. Preserve the existing selectors, compatibility aliases, authorization checks and quality thresholds.

A 320 × 180 plain FFmpeg export succeeded before omission. Removing the old capture module alone broke the ordinary export at `ffmpeg/elements.py`. Removing the editor alone left a dangling import in `editor/catalog.ts`. Check the ordinary build and a plain export with the pack omitted, then restore and rerun the mixed export. Continue to require separate installed proofs and review.

## Planning evidence

**Scope decision:** Accepted — the owner requested a Release 18 Portable Generation demo and orchestrator handoff (owner, 16 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)); the Lead placed it in the Portable Generation lane under [R37](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7762987375).

**Prior art:** [Plan 128](../128-pack-renderers-assembled/tasks.md) supplies world assembly. [47](../47-pack-stress-tests/plan.md) proves generation backend installation. [142](../142-pack-relationships/tasks.md) supplies bundled source management. None demonstrates removal of a renderer with an editor.

**Approach:** Extend the installed lifecycle proof to a trusted bundled renderer. A separate pack keeps the ownership visible. An editor switch alone leaves the renderer installed. Store delivery needs a separate execution decision.

**Challenge:** Reviewed — An independent design review on 16 December found that the original demo could pass with a hard-coded renderer. The [Astra sense check](./evidence/sense-check.md) covers the execution order. The [source audit and acceptance matrix](./architecture.md) require a second pack without handwritten host changes and distinguish source discovery from removal on an installed build. Implementation proof is pending.

**Proof and limits:** Require both a clean build without the pack and installed removal and restoration. Record which assets stay in the restore source. No claim for arbitrary installed code or cloud execution.

**Review rounds:** Agreed at intake — R runs at most 1 round; plan total budget 1 round (the lane brief's Reviews rule sets one final R per plan; recorded by portable-generation-orchestrator, 20 Dec 2026).

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits. Pending for product work — The lane has an existing dispatch scope. Next: name the holder and record readiness, reservations and authorized commands before dispatch. Landed revisions are pinned in [Source identities](#source-identities) under [R37](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7762987375).

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:dda08a3672538d3bd47c393bb275129f2255f739fb6fbbbd1054f239741ace64
## Owner decisions

D1. The requested demonstration belongs with Portable Generation. The lane should escalate missed dependencies to the Release Lead before changing release scope. No new spend or retry authority is requested.

D2. On 16 December the owner requested an editor action for a single lower-resolution clip preview and full-quality rendering on export. Exercise both live and rendered clips together. Use the existing Python fixture for this proof. A new third-party runtime is unnecessary.

## Preview evidence

- The [App CR-5 implementation](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/compositions/VisualClip.tsx#L122-L147) offers Render clip and Render again. [Its client](https://github.com/banodoco/astrid-app/blob/b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f/src/tools/video-editor/lib/clipCopyClient.ts) requests a saved clip. This is branch evidence. Confirm the installed candidate separately.
- [CR-6 example](https://github.com/banodoco/astrid-agent/tree/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/tests/fixtures/renderer_packs/hello_renderer) supplies a transparent Python element with an editable color. [Focused checks](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7537897933) left the joined editor proof open.
- [Plan 125](../125-element-runtime-adapters/tasks.md) owns distinct preview quality and automatic refresh. Use the actual landed quality contract. Choose a test canvas larger than its preview and record both sizes. Verify resolution, quality, producer identity and source changes distinguish cache entries. Never turn a display resize into a renderer-quality claim.

## Source identities

Main-backed pins for Release 18. The [Lead ruling R37](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7762987375) of 16 December 2026 is their authority. They replace the `071537de` inspection snapshot. All four commits were confirmed on their named branches on 16 December 2026. Refresh before each cross-lane handoff.

| Repository and ref | Commit |
| --- | --- |
| `banodoco/astrid-agent` `release/18/main` | `20a90665a9f9c14fa14efca9e54fde4ef38cec4a` |
| `banodoco/astrid-app` `release/18/main` | `b4bd88b4d09b6dc8be533cc3abe499867e829f9c` |
| `banodoco/astrid-runtime` `release/18/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` `release/18/plan-128` | `d7fce4e35ece5bbc618c51fbf279a8f984b1157a` |

- Agent [Release 18 main 20a90665](https://github.com/banodoco/astrid-agent/blob/20a90665a9f9c14fa14efca9e54fde4ef38cec4a/astrid/packs/rendering/editor/catalog.ts) imports the editor; this file is unchanged from `071537de`. [Plan 128 d7fce4e3](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py#L521) still identifies the Three.js runner directly. It heads `release/18/plan-128` and is not an ancestor of `release/18/main`.
- App [b4bd88b4](https://github.com/banodoco/astrid-app/blob/b4bd88b4d09b6dc8be533cc3abe499867e829f9c/src/tools/video-editor/lib/renderRouter.ts#L677-L712) selects the older route. Runtime [889a4159](https://github.com/banodoco/astrid-runtime/blob/889a4159bb84699a6be51a7e886291446d3bb938/runtime_protocol/store.py) validates saved scenes.
- Record actual plan branches and the candidate based on Release 18 main after placement. Keep planning on astrid-dev main through scope review.

**TH-1 fixture and command pins (16 December 2026).** Each path was checked in the pinned trees. No test was run. The Agent runner `scripts/worker-env/agent-pytest.sh` exists at both Agent pins and takes test paths, as in the [47 IP1 and IP3A commands](../47-pack-stress-tests/tasks.md).

- Agent `release/18/main` `20a90665` holds `tests/packs/rendering/test_threejs_backend.py` and `tests/packs/rendering/test_live_scene_composition.py`: `bash scripts/worker-env/agent-pytest.sh tests/packs/rendering/test_threejs_backend.py tests/packs/rendering/test_live_scene_composition.py`.
- Plan 128 `d7fce4e3` holds three files that `release/18/main` lacks: `tests/packs/rendering/test_ffmpeg_worlds.py`, `tests/fixtures/renderer_packs/test_renderer_example.py` and the `hello_renderer` fixture under `tests/fixtures/renderer_packs/hello_renderer/`. Run them at that pin only: `bash scripts/worker-env/agent-pytest.sh tests/packs/rendering/test_ffmpeg_worlds.py tests/fixtures/renderer_packs/test_renderer_example.py`.
- The 47 IP1 and IP3A fixtures are on `release/18/plan-47` at `74fb98e708008dcddb35d91df772612fe63ac4dd`: `tests/fixtures/portable_generation/installed/`, `tests/core/extensions/test_portable_install.py`, `tests/core/pack/test_portable_rollback.py` and `tests/core/pack/test_transaction_integrity.py`. Only the last is on `release/18/main`.
- App `release/18/main` `b4bd88b4` holds `tests/e2e/local/direct-journey.spec.ts`: `playwright test --config playwright.direct.config.ts`. `TimelineRenderer.rendered.test.tsx` and `clipCopyClient.test.ts` are absent there. They are on App `release/18/plan-128` at `b2d3bebf81ea4a6fff7993fa0f871c51ac55e27f` as `src/tools/video-editor/compositions/TimelineRenderer.rendered.test.tsx` and `src/tools/video-editor/lib/clipCopyClient.test.ts`, for the App unit runner `vitest run --config config/testing/vitest.config.ts`.
- Installed fixture paths are not pinned because no installed candidate exists. Record them with the installed build IDs at TH-4.

## References

[Release assignments](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211) · [Installer baseline](https://github.com/banodoco/astrid-dev/issues/4091#issuecomment-7645496955) · [Historical fixtures](../11-threejs-pack/evidence/2026-12-02-scope-review.md)
