# H1: how the editor app previews each clip kind (read-only)

Commits read:
- /home/user/astrid-app HEAD: `8187f39` (Merge PR #436, release/17/visualize-one-sheet) (observed, `git log --oneline -1`)
- /home/user/r17/ro-agent HEAD: `84602b4d3` (Plan 66 CC-2.2, matches release/17/main per request; branch name not printed, likely detached) (observed)

Paths below: APP = /home/user/astrid-app/src/, AGENT = /home/user/r17/ro-agent/

## 1. Preview player (observed)

- The preview is the Remotion Player: `RemotionPreview.tsx:737` `<Player component={PreviewComposition} ...>`; `PreviewComposition` wraps `TimelineRenderer` (`RemotionPreview.tsx:122-125`). Import at `RemotionPreview.tsx:5`.
- There is one composition for every clip. Per-clip dispatch happens inside `TimelineRenderer.tsx` (the big `clipType` if-chain at `TimelineRenderer.tsx:1447-1570`).
- `renderRouter.ts:676-712` is export/managed-render admission, not preview. `LIVE_SCENE_CLIP_TYPE = 'haus.astrid.liveScene'` (`:677`). `managedRenderSelector` returns `'rendering.threejs'` (`:712`) only when a live-scene clip exists and the rest is supported (live-scene or text on visual tracks, media on audio tracks, no effects/transition/animation/opacity). Otherwise it throws (`:693-695`). The "live-scene means rendering.threejs" rule is real. Note: RemotionPreview imports do not include renderRouter (`RemotionPreview.tsx:1-27`), so the rule does not select the preview (inferred from imports).

## 2. Per clip kind

| clip kind | preview mechanism | live or pre-rendered | evidence |
|---|---|---|---|
| media video | `ReadinessVideo` in `VisualClip`; poster `thumbnailUrl` only on media failure (`ClipFailurePoster`) | live | `VisualClip.tsx:353`, `VisualClip.tsx:273-290` (observed) |
| media image | `ReadinessImage` | live | `VisualClip.tsx:343` (observed) |
| media audio | Remotion `Audio` (`Html5Audio`) in `AudioTrack` | live | `AudioTrack.tsx:207` (observed) |
| timeline strip thumbnails | `assetEntry.thumbnailUrl` or `src` for image; `thumbnailUrl` for video | pre-registered still, not a render | `TimelineEditorCore.tsx:487-495`, `TimelineEditorCoreBody.tsx:487-488` (observed) |
| text | `TextClipSequence` (dispatch) | live | `TimelineRenderer.tsx:1451-1452` (observed); TextClip body not read (inferred live) |
| hold | `'hold'` is a builtin in `BUILTIN_CLIP_TYPES` (`sdk/video/timeline/clipTypes.ts:20-27`), but no `'hold'` dispatch found in TimelineRenderer | unknown; falls through to placeholder or VisualClip | not verified (gap) |
| effect-layer | returns null (no visual) | n/a | `TimelineRenderer.tsx:1447-1449`, `VisualClip.tsx` effect-layer early return (observed) |
| shot (nested) | `ShotClipSequence` with resolved child config | live | `TimelineRenderer.tsx:1455-1456`, child config cache near `:115` (observed) |
| audio-reactive-colour | `AudioReactiveColourSequence` (first-party parity renderer) | live | `TimelineRenderer.tsx:1463-1464` (observed) |
| built-in effects, animations (legacy clipType) | `AstridEffectPreviewSequence` via `host.resolveComponent` | live | `TimelineRenderer.tsx:1472-1486` (observed) |
| effects, animations (elementRef, admitted pack) | `AstridEffect/AnimationPreviewSequence` if the host has the component | live | `TimelineRenderer.tsx:1394-1416`, `:340-380`, `:440-470` (observed) |
| transitions | excluded from the elementRef branch (`kind !== 'transition'`); handling not traced | unknown | `TimelineRenderer.tsx:1394` (observed); gap |
| materials (deterministic vs other) | `VisualClip` shows `PendingMaterialPlaceholder` when status is missing/pending/stale/failed; deterministic defaults to resolved and plays the clip's own asset | live or placeholder; no pre-rendered swap found in preview | `VisualClip.tsx:192-212`, `:422-434`; `PendingMaterialPlaceholder.tsx:47-53` labels "materializing…", "live-only preview", "pending materialization" (observed) |
| project elements (Plan 69, admitted pack) | pack component resolved from host descriptors; missing component gives `GeneratedModulePlaceholderSequence` reason `element_source_missing` | live (in-browser pack React) | `admitted-elements.ts:27`, `:72-160` (refresh), `TimelineRenderer.tsx:70-72`, `:1394-1431`, `:478-485` (observed). Plan 69 doc not in repo. |
| live custom elements (Plan 78) | extension clipType renderer via `ctx.clipTypes.registerClipType`, rendered in `ExtensionClipSequence` | live, in-browser React | `clipTypeRegistrationService.ts:172`; `TimelineRenderer.tsx:1211-1300` (renderer call near `:1294`); blocked preview cap gives `UnknownClipPlaceholderSequence` reason `unsupported` at `:1526-1538` (observed). Plan 78 doc not found. |
| three.js worlds (`haus.astrid.liveScene`) | pack-registered clipType (`LIVE_SCENE_CONTRIBUTION` clipTypeId, `extension.tsx:89-90`), `registerClipType(..., LiveSceneClip)` at `extension.tsx:126-131`; `LiveSceneClip` lazy-loads `SceneSurface` (`extension.tsx:56-57`, `:80`) | live, in-browser React (no iframe found in extension.tsx) | `extension.tsx:89-131` (observed). Allowed in production only via `extensionReleaseControls.ts:6-9`, `:16-22` (observed). `ui/threejs-live-editor` is in AGENT `astrid/packs/rendering/ui/threejs-live-editor/`. Export side: `remotion/src/LiveSceneClip.tsx:7-17` (delayRender gate), `ThreeTimelineComposition.tsx:1-60` (ThreeCanvas, text drawn to canvas). Route: `renderRouter.ts:677-712`. |
| Python elements (Plan 125) | catalog marks `preview: "blocked"`, `browserExport: "blocked"`, `workerExport: "supported"` for adapter `python` | blocked in preview; no pre-rendered proxy yet | AGENT `astrid/core/element/catalog.py:278-285`, comment at `:282-284` ("no live editor preview ... a rendered proxy is the later stage") (observed). App maps it to `capabilities.browserPreview` at `APP admitted-elements.ts:190-197` (observed). No app code found that displays a "blocked" message for this (inferred: it falls to the element_source_missing placeholder, `TimelineRenderer.tsx:1427-1431`, since there is no host component for it). |

## 3. Proxy, placeholder, render-then-show mechanisms

- Placeholders found: `PendingMaterialPlaceholder` (`VisualClip.tsx:422-434`), `UnknownClipPlaceholderSequence` with reasons `unsupported` / `missing-asset` (`UnknownClipPlaceholder.tsx:36-41`), `GeneratedModulePlaceholderSequence` (`TimelineRenderer.tsx:488-...`). Observed.
- `derivedFrom.role: 'thumbnail' | 'proxy' | 'render-output'` exists in the type (`types/index.ts:617`). `buildDerivedProxyAssetEntry` is defined (`lib/derivedAssetRegistry.ts:72-74`) but I found no caller outside the module (observed grep). The proxy builder is not wired into preview.
- `materialRef`, `RenderMaterialRef`, `producerExtensionId` appear in `renderRouter.ts:60,164,404`, `renderPlanner.ts:2244-2289`, `MaterialBrowser.tsx`. The planner's `materialStatuses` are computed for export (`useRenderState.ts:1288` `planRender`). No producer of `materialStatuses` reaches `TimelineRenderer` or the Player (grep of `TimelineRenderer.tsx` and `RemotionPreview.tsx` finds none) (observed). So in preview, `VisualClip` gets default statuses from `statusForMaterial` (`VisualClip.tsx:202-209`) (inferred from the absence of a producer).
- `renderStatus` is only used by export controls (`TimelineRenderControls.tsx:161-342`, `TimelineExportMenu.tsx:67`). Not a preview input (observed).
- `filmstrip`: no hits in APP src (observed).
- `proxy` in APP src: only the type and `buildDerivedProxyAssetEntry` (observed). No proxy video is swapped into the Player.
- Frame cache: `TimelineFramePreview.tsx:3,110,195` uses Remotion `Thumbnail` of `TimelineRenderer` plus `FramePreviewCache`. It is a live frame capture, not a file (observed).
- Swap of a pre-rendered asset into the Player: not found. The closest is `posterUrl` on media error (`VisualClip.tsx:273-290`).
- "Release 18" and "Plan 125/69/78" text: not found in either repo's src or docs (`grep -i "release 18"` empty in AGENT docs and astrid; `Plan 125` only in `docs/design/visual-compile-contract.md`, unrelated). Observed.

## 4. Can a pack add a clip preview without app code? (partly, inferred from the code)

- Yes for live browser preview: a pack calls `ctx.clipTypes.registerClipType(id, Renderer, ...)` (`extension.tsx:126-131`, `clipTypeRegistrationService.ts:172`). The app renders it in `ExtensionClipSequence` (`TimelineRenderer.tsx:1211-1300`) with `live` and params props. Requirements: the extension id is in the production allowlist (`extensionReleaseControls.ts:6-9`, `:16-22`) and the preview capability is not blocked (`TimelineRenderer.tsx:1526-1538`).
- Pre-rendered or non-browser previews need app code: material placeholder and status wiring are in the app (`VisualClip.tsx`), and the planner statuses are not passed to preview (see section 3). Export routing is hard-coded to the one live-scene composition (`renderRouter.ts:677-712`).

## 5. What a Python or Blender renderer needs in the app to appear on the timeline (inferred; no such code exists yet)

- Placeholder while rendering: reuse the material model. `RenderMaterialRef.determinism` (`types/index.ts:742` or `:762`, `preview-only`/`process-dependent`) with status `pending`/`stale`/`failed` already draws `PendingMaterialPlaceholder` (`VisualClip.tsx:211-212`). Needs `materialStatuses` passed into the preview (currently missing).
- Proxy video once ready: needs a `derivedFrom.role: 'proxy'` asset entry (`types/index.ts:617`, builder at `derivedAssetRegistry.ts:72`) and the clip's `assetEntry.src` (or a `materialRef` resolution) pointing at it. Not wired.
- Invalidation on edit: planner marks `stale` (`renderPlanner.ts:2368`, `missing|stale` pass status) and `VisualClip` shows stale (`PendingMaterialPlaceholder.tsx:24-28`, label at `:55-56`). Preview does not consume these statuses today.
- Element side: an admitted Python element needs `preview` other than `blocked` in `catalog.py:285`, plus a host component or a proxy path, or it stays on `element_source_missing`.

## Gaps

1. Preview never receives planner material statuses; deterministic/pending is decided locally in `VisualClip` (`VisualClip.tsx:202-209`). Pre-rendered swap is not implemented in preview (inferred).
2. Transitions and `hold` clip preview paths not traced.
3. Plans 69, 78, 125 and Release 18 docs not in the repos; the Python "blocked" copy shown to users was not found (not verified for the exact text).
4. `GeneratedModulePlaceholderSequence` message text (`TimelineRenderer.tsx:488-520`) and `TextClip.tsx` body not read.
5. `buildDerivedProxyAssetEntry` has no caller found in APP src (observed grep), so no proxy pipeline exists.
6. Whether the three.js `SceneSurface` uses an iframe: not searched beyond `extension.tsx` (no iframe match there).
