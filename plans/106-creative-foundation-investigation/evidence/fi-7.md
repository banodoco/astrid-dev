# FI-7 - Audit media, rendering, clocks and performance

[Task index](../tasks.md) | [Investigation brief](../investigation.md) | [Inputs](../inputs.md) | [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-7` (route `X`, depends on `FI-1`). **Deliverable:** lane F's contract and renderer/clock ownership map, the reusable media primitives against the domain-specific ones, the real performance discriminators, the failure probes, and the preview/final-render parity acceptance criteria for one custom-element trace and one 3D-scene trace - reusing Plans 27/43/69/75/78/79/80/85/86/87/102/125/128/130/137/145, adding no second renderer, media store or clock.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, build, product test, GPU, paid provider or migration was performed. Every path, symbol and line range below was **re-resolved against the section 1 SHAs**, not against the 26 November 2026 planning observation in [investigation.md](../investigation.md) (which named `dc45d97c...` for the Agent and `cc1d48f0...` for the App and `686ca695...` for the Runtime). Nothing here is a run pin for product work; the product repositories stay read-only.

## 1. Pinned tuple and read locations

Verified read-only on 20 Dec 2026 from the base branches over `raw.githubusercontent.com/<repo>/<sha>/<path>` (and `api.github.com/repos/<repo>/contents` for directory listings), not from a working tree copy:

| Repository | Branch | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | read at the worktree `/home/ec2-user/wt-fi7` (HEAD `4e0baf6d`) |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

Per FI-1 section 1, all three product `release/19/main` tips are still the Release 18 forward-merge heads, so every finding here is a finding about the R18-era product - the correct subject for an R19 read-only trace. `banodoco/pinokio` is out of scope for this host's broker read (recorded as an evidence deficit in section 14, not a capability gap).

### 1.1 md5-verified file list

The md5 of each downloaded raw file was computed over the exact raw bytes at the pinned path. The git blob SHA-1 was also computed with `git hash-object --stdin`; for the files whose directory listing was read over the GitHub Contents API, that API `sha` field equals the locally computed blob SHA-1, which is a genuine cross-transport integrity check (two independent transports, api.github.com and raw.githubusercontent.com, agree on the content identity).

| Repo | Path | Bytes | md5 | git blob SHA-1 |
| --- | --- | --- | --- | --- |
| agent | `astrid/core/rendering/contracts.py` | 89875 | `ec3309de4972ae035dcf8e528dc2a968` | `8f234aa4bd23862f3cf152b99e17db2a45aacdbc` (API `sha` matched) |
| agent | `astrid/core/rendering/provenance.py` | 15984 | `6acfbe9d1bc39b989b00d86ae62c08ee` | `0d3f6bb396734b6fe8a709ad3af5141d0cc6f7b2` (API `sha` matched) |
| agent | `astrid/packs/rendering/ui/threejs-live-editor/authoring.ts` | 46606 | `e8cb1b48b2dc348a249efc07e3a0373c` | `86a8feeaa42607899b265c670e7526058c227074` |
| agent | `astrid/packs/rendering/ui/threejs-live-editor/runtime.ts` | 31729 | `de54068269e394b86dcc763f72523a92` | `70090d6bbfb613cf039a89cc056fc5b7acc5af75` |
| agent | `astrid/packs/rendering/ui/threejs-live-editor/identity.ts` | 226 | `be7cbcca5aad9c6d3f0a79a52d5c0976` | `7abaaaa67898cd8f2c375ebc64127261d64de176` |
| agent | `astrid/packs/rendering/shared/live_scenes/package.py` | 4133 | `f369caad53cfd14492215c5c7b439d60` | `65f1b5502ba80a7cd58b2bd9b52c3c2d84a7dd24` |
| agent | `astrid/packs/rendering/rendering/renderers/threejs/run.py` | 30234 | `642ed6d43ba6f45abf43384817368059` | `b973e5a3e1e15061f15807edf0e80057fdd9127e` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py` | 57620 | `24c8aeb4ef68027bc273102798bb959b` | `29f8943afa403ebb99982d480690e0ad7b578afe` |
| runtime | `runtime_protocol/cas.py` | 9848 | `3b75f1a1e2ef502d63dbe23f18486c8e` | `81a5a250aaac81200750d5b6df032017ffa4484b` |
| runtime | `runtime_protocol/service.py` | 674348 | `c0a8690a30efe139431c805fcfa92cbc` | `4264414d5c35b0698586633f8f2c6be4c522b859` |
| app | `src/tools/video-editor/compositions/TimelineRenderer.tsx` | 71934 | `32d63ac72bb841e12da9cc11e1589ebc` | `04e627061d3d2206540219ccea4f4140d78a1e9a` |
| app | `src/tools/video-editor/compositions/AudioTrack.tsx` | 14759 | `ad5d6cdf75dc9a5f0f6160e3bedb3139` | `de0fa726b1d99588e0c6f89a9f6b2e084321c03b` |
| app | `src/tools/video-editor/compositions/TextClip.tsx` | 3365 | `da7c8876abaf5e2b21a3c5f6fad0e916` | `a8b996a631005406488f3c63592fefe8434c3cee` |
| app | `src/tools/video-editor/data/timelineOutputProjection.ts` | 5069 | `b3bcfcf113b5f9fe0374aadd1e26f4d3` | `f465a2489ee6e179dffb13336e0a1698261dce28` |
| app | `src/integrations/runtime/dataProvider.ts` | 130548 | `401fbe2be2856e89e2ed972381bf6e28` | `3e5cc066f2b9ec56eadf69513dbcc7ae0afe5f4a` |
| app | `src/tools/video-editor/lib/clip-volume.ts` | 2664 | `434a4f7d91ef788dff3ba76619986360` | `801b7294a354d3956be26a9c04134779c52725f4` |
| app | `config/vite/vite.config.ts` | 9339 | `b3a5ee54a303460f9d485532af4520f6` | `11a9f0b711c4de9df4f29223a94558567a5ff8a2` |
| app | `config/vite/astridSource.ts` | 7089 | `493a01230f4f5d31b51d0683f0294b02` | `6f83e9c193c3915780af7e05a7b7a7fe97b79114` |

A path named in the 26 November planning observation, `astrid/core/rendering/package.py`, **does not exist at the Agent pin** (HTTP 404). The module it described is `astrid/core/rendering/_remotion_package.py` (5422 bytes, sha `1a3ae5b01fd2bdb44d6988cf4fe69fd038b72719`), re-resolved in section 3.


## 2. Agent rendering contract and the two renderers

The Agent contract is backend-neutral and deliberately admits **exactly two first-party renderers**, chosen for a request by readiness.

- `astrid-agent@895d7695 astrid/core/rendering/contracts.py:23` `SCHEMA_VERSION = 1`.
- `:25-27` `REMOTION_RENDERER_ID = "rendering.remotion"`, `FFMPEG_RENDERER_ID = "rendering.ffmpeg"`, with the comment "Qualified ids of the two renderers a host may choose between by readiness."
- Operations are a small fixed set: `RendererManifest.REQUIRED_OPERATION = "render"` (`:2106-2109`), `PlannerManifest` = "plan" (`:2149-2153`), `FinalizerManifest` = "finalize" (`:2174-2178`). Results cross the wire as `RenderResult` (`:1573`), `SupportReport` (`:866`), or a structured `RendererError` (`:1661-1669`), parsed by `parse_wire_result` (`:2209-2217`).
- Frame algebra is exact and half-open: `FrameWindow` "A half-open integer frame window [start_frame, end_frame)" (`:328-332`); `_require_rational` for a two-item `[numerator, denominator]` fps (`:253-258`); `_require_frame_range` (`:260-267`); `RenderProfile` carries `width`/`height`/`fps_rational` (`:391-395`).
- Request identity itself is a hash: `compute_request_digest` "Deterministic SHA-256 of a canonical, JSON-normalized render request. Uses sorted keys and compact separators so the digest is stable across ..." (`:174-181`); `_require_sha256` forces a lowercase 64-character digest (`:206-209`).
- Audio ownership is declared, not inferred: `AudioOwnership` is a `str` Enum (`RENDERED`/`NONE`/`PASSTHROUGH`, `:307-312`), and the required primary output is `VideoArtifact` (`:602-606`).
- Multi-backend planning: `LayerRef` "One z-layer: a renderer-owned contiguous visual-track range. z=0 is the bottom layer and the per-layer tiling key" (`:1263-1267`); `RenderSegment` "One complete temporal window assigned to one qualified backend" (`:1326-1330`); `RenderPlan` (`:1384-1388`).

Re-resolution note: the 26 November observation named `RENDER_ID_MAP`/`RENDERER_ID_MAP` and `SCHEMA_VERSION = "3.0"`. Neither is present at the pin; the schema value is the integer `1` and the renderer ids are the two `*_RENDERER_ID` constants above.

Result reproduction is the pair (request digest, provenance sidecar) from `astrid/core/rendering/provenance.py`:

- `:28` `PROVENANCE_SCHEMA_VERSION = 2`; `:29` `ADDITIVE_PROVENANCE_V2_CORE_KEYS = frozenset({"resolved_policy", "routing"})`; `:30-33` `CORE_OWNED_KEYS`.
- `:35-47` `validate_backend_fragments` rejects a backend fragment that tries to overwrite a core-owned key.
- `:310-350` `assemble_provenance_v2` (engine, output, timeline, resolved_policy, routing); `:375-379` `write_provenance_v2` "Assemble and atomically write a provenance v2 sidecar"; `:382-388` `hash_input_files` "stable SHA-256 input hashes"; `:390-393` `digest_manifest` "the SHA-256 digest used to pin one static manifest".

The two offline renderers in the rendering pack are distinct identities over a shared execution helper:

- `astrid/packs/rendering/rendering/renderers/threejs/run.py:5-9` (module docstring): "renders ... through the ``ThreeTimelineComposition`` in the Remotion project (three.js canvas, deterministic frame clock, texture text planes). It has its OWN identity and provenance (``engine="threejs"``, never claims ``rendering.remotion``) while reusing the Remotion backend's execution helper and the shared Remotion render lock."
- `threejs/run.py:297-308` `support()` returns features `deterministic_frame_clock: True` (`:305`), `capture_host: "remotion"` (`:306`), `media_textures: False` (`:307`), `effects: False` (`:308`). `:224-234` `_window_timeline` "Materialize only the requested frames with the shared timeline algebra" and refuses `source_range/speed` resampling (`:232-233`). `:105-115` `_canvas` requires integer fps (`denominator != 1` -> reject). `:253-256` `_binaries_reasons` requires `node`, `npx`, `ffprobe`.
- `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:50` `_TRACK_KINDS = frozenset({"visual", "audio"})`; `:130-134` `is_media_clip`; `:140-143` `_NON_ELEMENT_CLIP_TYPES` (includes `"haus.astrid.liveScene"` and `audio_reactive_colour.EFFECT_ID`); `:423-428` `structural_reasons`; `:765-783` `_audio_ownership`; `:1098-1101` `SILENCE_PEAK_DB = -70.0`; `:1117` `probe_audio_silent`; `:1400-1413` the features dict (`sequential_audio: True` `:1402`, `audio_reactive_colour` `:1403`, `element_pass` `:1411`, `audio_ownership` `:1412`).

## 3. The Remotion runtime and the composition-package pin

The Agent pins the App's and the offline renderer's shared composition package to one exact version, and validates it without importing JavaScript.

- `astrid/core/rendering/_remotion_package.py:7` `_COMPOSITION_PACKAGE_NAME = "@banodoco/timeline-composition"`; `:10` `_COMPOSITION_PACKAGE_VERSION = "0.0.19"`; `:11-20` `_REQUIRED_COMPOSITION_EXPORTS` (8 subpaths including `.`, `./evaluation`, `./theme-api`, `./registries`, `./effects.generated`); `:22` `INSTALL_COMMAND = "python3 scripts/reshape/remotion_gate.py install"`.
- `:30-99` `composition_package_problem(project)` reads `<project>/node_modules/@banodoco/timeline-composition/package.json`, rejects an unexpected `name` (`:51`) or `version` (`:54`), requires an `exports` map (`:57`), and requires each export to resolve to a built `./dist/` file inside the package (`:83-99`). The `:8-9` comment names the guarding test `tests/core/rendering/test_remotion_package_pin.py`.
- The App consumes the same package name: `config/vite/vite.config.ts:180` `dedupe: ['react', ..., 'remotion', '@banodoco/timeline-composition', '@banodoco/timeline-theme-2rp']`, and the App preview renderer imports `@banodoco/timeline-composition/theme-api` (`TimelineRenderer.tsx:36-40`).

So preview and offline render are bound to **one** composition package at version `0.0.19`, and the version drift is a detectable failure (section 12, probe 3). The 26 November `package.py` observation is re-resolved to this module (section 1).

## 4. Trace 1 - a custom element into preview and offline render

The App's custom element is a `ResolvedTimelineClip['elementRef']` of shape `{id, kind, packId, revision}` with `kind` in `effect | animation | transition`. Trace (all App line numbers are `astrid-app@857acedc src/tools/video-editor/compositions/TimelineRenderer.tsx` unless stated):

1. **Identity and dispatch.** `:1389` `if (clip.elementRef && clip.elementRef.kind !== 'transition')`; `:1390` `resolveHostComponent(host, clip.elementRef)`; effect -> `AstridEffectPreviewSequence` (`:380-430`, mounted at `:1391-1403`); animation -> `AstridAnimationPreviewSequence` (`:432-470`, mounted at `:1404-1414`). The lookup matches the *exact* revision: `:402-403` finds the descriptor "candidate.id === ref.id && candidate.kind === ref.kind && candidate.packId === ref.packId && candidate.revision === ref.revision".
2. **Preview never executes embedded source.** An unresolved element falls to `GeneratedModulePlaceholderSequence` (`:483-524`) with `reason="element_source_missing"` and `elementUnavailableDetail` (`:472-481`): "Element {id}@{revision} requires its exact admitted pack revision. Embedded source is preserved for migration and is not executed." A blocked embedded Remotion module shows `reason="worker_only"` / `blocked_module` (`:1431-1439`).
3. **Admission identity is enforced by the Runtime.** `astrid-runtime@889a4159 runtime_protocol/service.py:537-545` `_project_element_snapshot_bytes` verifies the selected receipt binding and closure and refuses a pre-release admit with `reason: "project_element_binding_missing"`; `:559-611` re-checks `snapshot_digest` (`:610`) with a 64 MiB ceiling (`:600`); `:630` re-checks the compiled element `sha256` against the descriptor digest. So media/element identity is minted by the Agent admission (`{packId, kind, id, revision}` plus `build_receipt_base64`) and validated by the Runtime at serve time.
4. **Offline render.** The same compiled module is staged for preview and render (Plan 69's "one compiler"). On the ffmpeg side, `ffmpeg/support.py:145` `is_element_clip` classifies an element clip and `:1411` reports the `element_pass` feature; element windows "become media clips, so they extend the picture" (`:571-573`) and may overlap each other "one window renders them together" (`:547-548`).
5. **Time mapping.** Effect/animation sequences use `clipSequenceTiming(clip, fps, predecessor)` (`TimelineRenderer.tsx:363, 399, 443`) and `premountFor={previewPremountFor(fps)}` (`:415`), preserving canonical half-open timing; the package applies `clip.opacity` to element clips (`:317-319`).

Asset/renderer versions: the admit carries `packId` + `revision` + `build_receipt_base64` (`service.py:561-566`); the renderer version is the composition package `0.0.19` (section 3). Provenance: `assemble_provenance_v2` records the engine (`remotion`/`ffmpeg`/`threejs`) and per-artifact `sha256` (`provenance.py:299-310`).

## 5. Trace 2 - a 3D scene into preview and offline render

The 3D scene is the first-party "live scene" element (`haus.astrid.liveScene`).

- **Identity.** `astrid/packs/rendering/ui/threejs-live-editor/identity.ts:1-3`: `THREEJS_LIVE_EDITOR_EXTENSION_ID = 'haus.astrid.threejs-live-editor'`, `LIVE_SCENE_CLIP_TYPE_ID = 'haus.astrid.liveScene'`.
- **Authoring verbs** (`threejs-live-editor/authoring.ts`): `importPreparedSceneFile` (`:146`), `parsePreparedScenePackage` (`:264`), `ingestPreparedPackage` (`:409`), `loadLiveSceneSource` (`:418`), `importPreparedScene` (`:682`), `placeLiveScene` (`:749`), `updateLiveSceneClip` (`:778`), `publishLiveSceneEdit` (`:812`), `executeLiveSceneAuthoring` (`:884`), `prepareBoundedLiveSceneEdit` (`:967`), `publishBoundedMapleEdit` (`:1056`); it imports `LiveSceneCapture` from `@astrid/editor-sdk` (`:12-13`).
- **Two time bases.** `runtime.ts:2-30` `SceneManifest {formatVersion:1, entry, duration, authoredFps}`; `:22-43` `SceneEvent` is in WORLD seconds (`window.astridScene.events`), `SceneShot` is in SOURCE seconds with an optional `worldStart`, `MAX_SCENE_EVENTS = 64`, `MAX_SCENE_SHOTS = 32`. The mapping rule is explicit (`:39-43`): "the world time inside a shot is worldStart + (sourceTime - start), and two shots can show the same event." `:45-73` `SceneExplore`/`SceneView`/`SceneFrame {sourceTime, width, height, view?, worldTime?}`; `:77-84` `MAX_STILL_*` and `sanitizeSceneStill`. So a scene has a source clock and a world clock, distinct from the timeline frame clock.
- **Package integrity.** `runtime.ts` `validateScenePackage` + `verifyScenePackageIntegrity` enforce `package.revision === source.revision`, the `packageBody` digest, the entry digest and the entry size. The Python side re-validates the same shape without executing it: `astrid/packs/rendering/shared/live_scenes/package.py:50-108` `validate_package` requires `manifest.formatVersion == 1`, `assets == []`, and the entry digest+size. This is a deliberate **two-language validator** (TS + Python) - noted as a duplication boundary in section 9, not a merge target.
- **Sandboxed transport.** `runtime.ts` `sceneDocument(source, instance)` builds an opaque-origin sandboxed iframe with a `postMessage` bridge (`protocol: 'astrid.scene/1'`); the comment says "This is deliberately not a general untrusted-JavaScript sandbox."
- **Preview.** The App renders live scenes inside `TimelineRenderer.tsx`: the `live-frame-preview`/`live-visual-preview` path (`:768`) and `LiveFramePreviewSequence` (`:1070-1108`), with `LiveBindingPlaceholderSequence` (`:979-1023`) for a missing live binding.
- **Offline render.** ffmpeg treats `"haus.astrid.liveScene"` as a non-element clip (`support.py:142`) - "live scenes that need another composition" (`:139`). The dedicated offline path is the Three.js renderer, whose `_support_reasons` (`threejs/run.py:138-192`) accepts "text or prepared live-scene clips only" (`:162`) and validates the package via `astrid.packs.rendering.shared.live_scenes.package.validate_package` (`:185-192`). Its result records the scene revisions: `:597-601` writes `live_scenes: [{clip_id, revision, ...}]`.

Asset/renderer versions: the scene's HTML entry and package are content-addressed (`revision` is a `sha256:` digest); the renderer identity is `engine="threejs"` (never `rendering.remotion`), reusing the Remotion capture host for the frame clock and the shared Remotion render lock (`threejs/run.py:5-9, 306`).


## 6. App preview, playback and asset adapters

All App line numbers are `astrid-app@857acedc`.

- **Preview composition entry.** `src/tools/video-editor/compositions/TimelineRenderer.tsx:1820` `export const TimelineRenderer` (memoized). The clip dispatch order lives in `VisualTrack` (`:1311-1601`): live-frame/live-visual (`:1361`), live-binding placeholder (`:1376`), element effect/animation (`:1389-1414`), missing element (`:1416-1425`), blocked embedded module (`:1431-1439`), `effect-layer` no-op (`:1442`), text (`:1446-1447`, `TextClipSequence`), shot (`:1450-1451`, `ShotClipSequence` `:215-289`), audio-reactive-colour (`:1458`), theme registry (`:1489`, `ThemeEffectSequence` `:341-378`), extension clip (`:1514-1537`, `ExtensionClipSequence` `:1206-1293` with a renderer error boundary at `:1288`), builtin fallback (`:1577-1587`), media (`:1589-1592`, `VisualClipSequence`).
- **Playback clock.** `:1609` `const environment = useRemotionEnvironment()`; `:1610` `const frame = useCurrentFrame()`. The component re-renders every frame during playback (comment `:1670-1673`), so per-frame work must stay memoized (the comment notes a fresh `Map` per frame previously invalidated the `visualContent` memo). `:1691-1698` `.isRendering` vs `.isClientSideRendering` selects the export postprocess fork only - preview and export share the same clip renderers.
- **Audio device clock.** `src/tools/video-editor/compositions/AudioTrack.tsx:3` imports remotion `Audio as Html5Audio`, `Internals`, `useBufferState`, `useRemotionEnvironment`; `:4` imports `Audio as MediaAudio` from `@remotion/media`. Constants: `:25` `AUDIO_PREMOUNT_SECONDS = 2`; `:31` `AUDIO_RETRY_DELAYS_MS = [500, 1000, 2000]`; `:40` `AUDIO_HOLD_LIMIT_MS = 10_000`. Backpressure: `:124-126` `buffer.delayPlayback().unblock` holds the Player while audio is not yet playable; `:189-193` a clip with no data holds the Player up to `AUDIO_HOLD_LIMIT_MS`. Volume: `:207-217` `Html5Audio ... useWebAudioApi={amplify || undefined}` "Remotion's Web Audio gain supports the renderer's boosted volume, including its per-frame fade ramp." Remount rule: `:253-257` the Sequence `key` includes `at/from/to/speed` because "Remotion's Sequence + Audio timing is not fully updated by prop changes during playback." The App never opens its own `AudioContext` for playback; the audio clock **is** the composition frame.
- **Frame/time mapping in the App.** `TimelineRenderer.tsx:7` imports `getClipDurationInFrames, getTimelineDurationInFrames, resolveTimelineConfig, secondsToFrames`; `:35` `materializeResolvedSequenceConfig`; `:63` `boundCanonicalConfigClips`; `:65` `projectOutputTimelineConfig`.
- **Source vs output tracks.** `src/tools/video-editor/data/timelineOutputProjection.ts:23` `trackRole` (omitted role defaults to `output` for legacy documents, `:22`); `:11` `InvalidTrackRoleError`; `:49` `outputTrackIds`; `:59` `outputTimeline`; `:90` `projectOutputTimelineConfig`; `:132` `outputClipBelongsToTrack`.
- **Media identity adapter.** `src/integrations/runtime/dataProvider.ts:1590-1599` resolves an asset to `entry.media_id` (a `sha256:` object id) and `entry.content_sha256`; `:1702-1721` `withManagedFileRoute`/`normalizeRegistry`; `:1948-1952` `acceptedDigest` requires `^sha256:[0-9a-f]{64}$`; `:2040-2043` accepts `document.dependency_manifest.media` with `media_id`/`content_digest`; `:2297-2305` `canonicalAssetDigest`; `:2338-2364` refuses an asset whose `object_id` differs from an already-seen one; `:2733-2734` `collectMedia` gathers `digest|content_digest|content_sha256|sha256`. The App never mints a media id; it resolves the Runtime's `sha256:` object id.
- **Cross-repo alias (the strongest reuse primitive).** `config/vite/vite.config.ts:158-161` maps `"@": src`, `"@astrid/editor-sdk": src/sdk/index.ts`, `"@astrid": astridSource.sourceRoot`, `"@astrid-rendering/shared": <sourceRoot>/packs/rendering/shared`; `:64-68` requires `ASTRID_CHECKOUT` or the bundled `vendor/astrid-browser` and validates the whole-Tool catalog. `config/vite/astridSource.ts` `resolveAstridSource` resolves the checkout and `sourceRoot = <checkout>/astrid`. So the App imports the Agent's rendering-pack TypeScript at build time: the App preview composition and the Agent offline render share source, not just a schema.

## 7. Runtime CAS and media identity

All Runtime line numbers are `astrid-runtime@889a4159 runtime_protocol/`.

- `cas.py:31-32` `class ContentAddressedStore` "Append-only SHA-256 store; transfer/hash precede immutable publication." `:19` `IO_CHUNK_BYTES = 1024 * 1024`; `:20` `DEFAULT_MAX_OBJECT_BYTES = 5 * 1024 ** 3`.
- `:41-92` `stage()` streams chunks, hashes them, enforces the byte limit, and raises a `ConflictError` when a supplied `expected_digest` does not match. `:94-118` `open()` refuses anything that is not a regular file ("CAS object must be a regular file"). `:126-140` `_verify_open_stream` re-hashes and checks `file_identity` stability ("CAS collision or corrupt existing object"). `:142-160` `wav_duration` "Read a verified WAV header without buffering the CAS object."
- `:162-192` `publish()` is a no-replace hardlink with dedupe and `fsync` (`os.link`, `FSYNC`). `:194-200` `put()` publishes and returns `{digest, size, deduplicated, identity}`. `:202-209` `current_identity` "One lstat". `:211-238` `read(verified=...)`: "Objects are immutable and published by a no-replace hard link, so a file whose identity (including ctime) is unchanged still holds the bytes that were hashed. A changed identity is hashed again." `:240-245` `verify()`.
- `service.py:686` `self.cas = ContentAddressedStore(self.store.cas_root)`; `:731-733` `self._verified_cas_objects` is an in-process digest->identity cache; `:526,530` `_recover_cas_publication_journals`; `:652-654` `RUNTIME_MAX_OBJECT_BYTES` bounded `1..5368709120`; `:347-398` `_probe_media_bytes` "Return verified stream facts for media bytes without a metadata service"; `:2066-2094` `_load_prepared_import` (managed object <= 64 MiB, `:2086` re-check `sha256_bytes(data) != digest`); `:1818-1819` a pinned text binding resolves through `self.cas.path_for(media["digest"])`; `:1802-1811` verifies a pinned event's `media_id == content_hash`; `:949-957` `health()` is "one cheap liveness read on a separate committed snapshot (WAL)" that "never waits behind a commit".

Media identity is therefore a single value, the `sha256:<64 hex>` object id, minted once by `ContentAddressedStore.put`, resolved by `path_for`, deduplicated by hardlink, and re-verified per process. The Runtime is the sole media-identity authority; App, Agent preview and every offline renderer resolve the same id.

## 8. Clock and timing ownership

Ownership map (contract -> owner -> clock):

| Concern | Owner | Clock / unit | Citation |
| --- | --- | --- | --- |
| Committed edit | Runtime `commitTimeline` | idempotency-keyed mutation, no frame clock | `service.py:446-449`, `:507-532` |
| Transient preview | Remotion Player | composition frame (`useCurrentFrame`) | `TimelineRenderer.tsx:1610` |
| Preview audio | Remotion `Audio`/`@remotion/media` | Remotion audio, Web Audio gain for fades | `AudioTrack.tsx:3-4, 207-217` |
| Offline (three.js) | `rendering.threejs` in a Node/Remotion host | `deterministic_frame_clock` | `threejs/run.py:305-306` |
| Offline (ffmpeg) | `rendering.ffmpeg` filtergraph | sequential frames + `sequential_audio` | `support.py:1402` |
| Media time | shared timeline algebra | half-open frames, rational fps | `contracts.py:328-332, 253-267` |
| Scene time | live-scene element | `sourceTime` and `worldTime` seconds | `runtime.ts:39-43, 62-73` |

- **Seek / backpressure / premount.** Remotion `useBufferState().delayPlayback()` (`AudioTrack.tsx:126`); shot premount "Premount the child renderer so its image/video elements are ready before the playhead reaches this shot" (`TimelineRenderer.tsx:260-262`); element premount (`:415`).
- **Cancellation.** Renderer failures are structured (`RendererError` / `RendererException`, `contracts.py:1661-1669`; `threejs/run.py:634-652` `_write_failure`). Authoring is cancellable by `AbortSignal` (`authoring.ts:146`, handling `AbortError` at `:171-174`).
- **Cache invalidation.** App: `TimelineRenderer.tsx:192` `invalidateReferencedTimelineCache` (shot clip child timelines). Runtime: the in-process verified-CAS cache (`service.py:731`). Build: the extension import map (`vite.config.ts:151` `createExtensionImportMapPlugin`).
- **Memory copies / large assets.** CAS streams in 1 MiB chunks and never buffers the whole object except `read()` (which may skip hashing when identity is unchanged); `wav_duration` reads only the header (`cas.py:142-160`). The App loads media by URL (`dataProvider.ts:182` `objectContentUrl`), not by reading bytes into JS.

**Separating transient preview from a committed edit.** The only per-frame work is Remotion's React re-render (`TimelineRenderer.tsx:1670-1673`); nothing in the traced preview path issues an RPC per frame, per pointer sample or per audio callback. The committed-edit path is `documentPatchIntent` -> Runtime `commitTimeline` (one idempotency-keyed mutation). The genuine discriminators are structural, not measured here: (a) whether a clip path is a Remotion `<Sequence>` vs a sandboxed scene iframe vs a native/ffmpeg element window; (b) whether media is decoded by the browser element vs the CAS-backed renderer; (c) whether the offline renderer is a Node/Remotion host (three.js, ffmpeg element pass) or a pure ffmpeg filtergraph. No performance numbers are asserted; measurement is Plan 85's venue (section 10).

## 9. Reuse boundaries - shared primitives vs domain-specific

Genuinely reusable across creative domains:

- **Media identity**: the Runtime CAS `sha256:` object id + `ContentAddressedStore` (`cas.py:31-245`). Any domain resolves the same id.
- **Preview transport**: the App `TimelineRenderer` clipType dispatch and the `@astrid` build alias reusing the Agent `astrid/packs/rendering` source (`vite.config.ts:158-161`). A non-video domain reuses `Sequence`/`useCurrentFrame`/`useRemotionEnvironment`, not the media clip types.
- **The composition package**: `@banodoco/timeline-composition` `0.0.19` (`_remotion_package.py:7-20`) plus its `./theme-api` and `./registries` subpaths.
- **Result/provenance contract**: `contracts.py` request/result/error + `provenance.py` v2 sidecar (`provenance.py:310`).
- **Exact frame algebra**: half-open `FrameWindow` and rational fps (`contracts.py:253-267, 328-332`).

Domain-specific (must stay; do not generalize):

- The Three.js execution helper and `ThreeTimelineComposition` (`threejs/run.py:5-9`), which declares `media_textures: False` and `effects: False` (`:307-308`).
- The live-scene sandbox and `postMessage` protocol (`runtime.ts` `sceneDocument`) and the two-language package validator (`runtime.ts` `parsePackageBody` vs `shared/live_scenes/package.py` `validate_package`).
- The ffmpeg filtergraph, `structural_reasons`, and the audio-reactive specialization (`support.py:423, 1403`).
- Specialized GPU/native pieces: the browser WebGL renderer inside the scene iframe (`runtime.ts`), the shared Remotion render lock (`threejs/run.py:5-9`), and the native `node`/`npx`/`ffprobe`/`ffmpeg` binaries (`threejs/run.py:253-256`).

**Duplication to flag (a boundary, not a merge directive).** Two implementations of the live-scene package check exist: the App-facing TS (`runtime.ts`, `parsePackageBody`/`validateScenePackage`/`verifyScenePackageIntegrity`) and the render-side Python (`shared/live_scenes/package.py`, `validate_package`). Both enforce the same digest/size/shape rules. A second, smaller duplication is media-digest extraction appearing in both `dataProvider.ts` (`canonicalAssetDigest`, `collectMedia`) and the renderer side. Each is a consolidation candidate with a proposed oracle in section 14; neither is asserted to be wrong.

## 10. Existing-plan overlap

Read locally at the worktree HEAD `4e0baf6d` (titles/status from each `plans/<n>-*/plan.md`). No unmerged plan is assumed assigned; FI-7 adds no second renderer, media store or clock.

| Plan | Title | Status | Boundary to FI-7 |
| --- | --- | --- | --- |
| 27 | Complete video rendering and export options | queued | Owns the export request (which clips/tracks/range) and capability checks; FI-7 owns renderer identity, clock and parity (sections 8, 13). |
| 43 | Non-video editors | queued | The other-domain test; FI-7 section 9 is the reuse boundary it consumes. |
| 69 | Editing a real clip: project elements | done (R15) | Admitted project elements; FI-7 section 4 is the element trace and does not re-plan it. |
| 75 | One acceptor (fast saving) | active | One acceptor per timeline; FI-7 declares no latency numbers, defers to it. |
| 78 | Live custom-element editing | active | Writing an element and applying it in one commit; FI-7 section 4 is the read-side. |
| 79 | Local media of any size | active | Import limits and identity; FI-7 section 7 is the CAS identity it consumes. |
| 80 | Use media in place | active | File/folder drop and identity; same boundary as 79. |
| 85 | One place to measure | queued | The measurement venue; FI-7 section 8/14 defers all numbers here. |
| 86 | The timeline feels fast | active | Open/scrub/play/drag/save budgets; FI-7 section 8 ownership map is its input. |
| 87 | The renderer works end to end | active | One product render matches the editor; FI-7 section 13 is its parity criteria input. |
| 88 | Timeline edits land and hold | done | Edit read-back; FI-7 does not re-trace edits. |
| 89 | Heavy saves in seconds | done | Save-path budget; FI-7 defers. |
| 102 | One native timeline engine | queued | One commit path; FI-7 section 8 assumes one. |
| 125 | Element runtime adapters | active | Non-browser element renderers (Python first); FI-7 section 4/9 name the element pass. |
| 128 | Pack renderers, assembled by FFmpeg | active | Multi-renderer assembly + audio mix; FI-7 section 2/9 name the two first-party renderers it extends. |
| 130 | Adopt the open timeline format | queued | The open semantic representation; FI-7 section 6 names the App `vendor/timeline-schema` fallback. |
| 137 | Predictable timeline transfers | done | Archive/identity; FI-7 section 7 is the media identity it depends on. |
| 145 | Three.js Worlds as a removable pack | active | The 3D scene domain; FI-7 section 5 is its preview/render trace. |

## 11. Two-track reversal and clap - projected vs decoded

Source: the local `plans/136-shot-windows-and-sound/tasks.md` (worktree HEAD `4e0baf6d`), section `#installed-sequence`, cross-checked against the sibling `plans/136-shot-windows-and-sound/evidence/audio.md` and `remotion-mix.md`. FI-7 re-runs none of it (read-only).

What the plan records as controls:

- SWN-2: "Reverse order at fixed times. Specify explicit bus, free score and linked clap controls."
- SWN-2a (merged `a8227cddaafb127ec9e43f13733015f39a1b42b0`): "read back two distinct tones on identically keyed child tracks."
- SWN-5/SWN-6: Agent and App project child `volume` and clip `muted`; one shared vector reads peak `0.10` at occurrence gain `0.5` x child `0.2` (RS1.6).
- SWN-5a (merged `eb3da161bde950cc273906934e4eca7f77ca453f`) / SWN-5b (merged `9dae51824`, `a561f4206`): the shared occurrence-media fixture is byte-identical Agent/App/Runtime, `sha256 af0efeb164491bc9d3b0a328836d19cc434218bd060811303664845d69fe84c6`.
- The installed sequence text: "Use Cafe twice at 24 fps with the source in at frame 24. Frames 71, 72, 131 and 132 must show 95, 24, 83 and black. Compare 288,000 score samples per channel. ... Use a separate fixture with a 1.001 s source shift at 30000/1001 fps. The clap follows picture by exactly 30 frames while the score remains fixed. Repeat 100 one-frame moves at 24000/1001 against one absolute move."

**Separating projected from decoded (the FI-7 row's Focused proof).**

- *Projected* results are the serializer/vector checks: Agent `tests/timeline/test_shot_composition_projection.py`, App `src/tools/video-editor/data/shotCompositionProjection.test.ts`, and the shared fixture test Agent `tests/editing_conformance/test_compile_contracts.py`. They assert the **projected** occurrence media only - V4 clips u2 at frame 132 (u2 clap 336,336 samples; u1 144,144), V3 mutes one instance, V8 status/collision - and never decode real audio. All of these are recorded as passing on the Plan 136 plan tips.
- *Decoded* results are the render checks: SWN-7 (Agent `tests/packs/rendering/test_managed_timeline_render.py`, merged `1f30c185ad84495d93b16b9ff82f10fdc69481b5`) asserts the fixed V4 frames 71/72/131/132 = 95/24/83/black; SWN-8 (`evidence/remotion-mix.md`, merged `62aa22d352932f1f23dd22d0dcdc0af9b6e81aa0`) renders V4 through `rendering.remotion` and decodes the mix length against the 5.5 s picture; SWN-9 (merged `424ce871d2ba5e0821d2964c21994d2d605e0a3c`) asserts ffmpeg mixes at timeline positions; SWN-10 (merged `e488ed20486ec9809e8c90f3730b3681dddc3da9`) lifts the two ffmpeg refusals so the real route admits V4.
- The R18 record marks every **decoded** claim as "claims left: the installed build is TF-1" (Plan 136 qualification). FI-7 does not assert decoded results; it records that the projected/decoded split is exactly the R18 carry, and that the two-track reversal ("reverse order at fixed times") and the linked clap ("the clap follows picture by exactly 30 frames while the score remains fixed") exist as **test/fixture evidence**, not as an installed-behaviour claim.
- Two qualifications the plan itself records: R1.7/RS1.7 - there is **no bus vector** in either projection (V7 and the bus-gain rule were declined and carried to R19 under Lead decision (c)); and SWN-5a's fallback names the V5 defect by sample counts (u2 clap `336,336 -> 288,288`; u1 `144,144`) if the shared-contract card had not been accepted. At the pinned product SHAs (R18 forward-merge heads) both are carry facts, not shipped behaviour.

**R1.12 correction — V2, V4 and V5 are separate Plan 136 vectors; the clap positions are not V4.** §11 attributed the clap sample positions to V4. The Plan 136 definition (`plans/136-shot-windows-and-sound/evidence/audio.md:170-175`) separates them:

| Vector | Meaning | Fixture | Projected values | Decoded comparison | Source SHA |
| --- | --- | --- | --- | --- | --- |
| V2 | reversed fixed-time identity | two identically keyed child tracks | order reversed at fixed times (SWN-2) | not decoded here | `a8227cddaafb127ec9e43f13733015f39a1b42b0` (SWN-2a, merged) |
| V4 | linked trim at 24 fps | occurrence-media fixture, source in at frame 24 | frames 71/72/131/132 = 95/24/83/black (SWN-5/SWN-7) | fixed-frame decode (SWN-7) | `1f30c185ad84495d93b16b9ff82f10fdc69481b5` (SWN-7, merged) |
| V5 | separate 1.001 s clap-source shift | separate fixture, 30000/1001 fps | clap follows picture by 30 frames while the score stays fixed | sample-count comparison | `eb3da161bde950cc273906934e4eca7f77ca453f` (SWN-5a, merged) |

The clap sample counts `336,336 -> 288,288` (u2) and `144,144` (u1) in §11 belong to **V5's** pre/post-fix sample-count comparison, not to V4's frame projection. The cited candidate `tests/timeline/test_shot_composition_projection.py:30-54` loads a **shared media-projection fixture**; its presence is not proof that it exercises every later Plan 136 vector, so which vector is reachable at which pin is recorded per row above (candidate at the pinned SHAs vs later merged Plan 136 evidence). Bus vectors, installed playback and performance claims stay deferred to their named gates (R19 / Plan 85).

## 12. Failure probes and negative oracles (design only)

No probe was executed. Each names the exact throw/refusal it would exercise.

1. **Element admission mismatch.** Place a clip whose `elementRef.revision` is not the admitted one -> Runtime `service.py:539-541` `project_element_binding_missing`; preview -> `TimelineRenderer.tsx:472-481` "requires its exact admitted pack revision".
2. **Live-scene tamper.** Flip a byte of `packageBody` -> `runtime.ts` `verifyScenePackageIntegrity` "Scene packageBody digest mismatch"; Python `shared/live_scenes/package.py` "scene packageBody digest mismatch."
3. **Composition-package drift.** Install `@banodoco/timeline-composition` != `0.0.19` -> `_remotion_package.py` `composition_package_problem` "unexpected version."
4. **Media identity collision.** Two assets with the same `asset_id` but different `object_id` -> `dataProvider.ts:2360` throws (`conflicts with object ...`).
5. **CAS tamper.** Change a stored object's bytes -> `cas.py:126-140` "CAS collision or corrupt existing object."
6. **ffmpeg structural refusals.** `support.py:580` "Overlapping audio at clip ..."; `:583` audio "ends after the picture ..." (SWN-10 lifts these).
7. **Starved premounted audio.** A clip with no data holds the Player > `AUDIO_HOLD_LIMIT_MS` -> starved (`AudioTrack.tsx:189-193`) and reported via `PreviewMediaFailureContext` (`:15, :133`).
8. **Swapped/short clap (Plan 136 R).** "Replay a deliberately swapped ID and a shifted clap; both must fail the comparison" (`tasks.md` R row).

## 13. Preview/final-render parity acceptance criteria

1. **One composition package.** Preview and every offline renderer resolve `@banodoco/timeline-composition` `0.0.19` (`_remotion_package.py:7-20`); the App pins it by dedupe (`vite.config.ts:180`).
2. **One clip renderer.** `TimelineRenderer` runs the same dispatch in preview and export; `environment.isRendering` (`TimelineRenderer.tsx:1692`) forks only the postprocess, not the clip renderer.
3. **One time base.** Half-open frames + rational fps (`contracts.py:253-267, 328-332`); the three.js `deterministic_frame_clock` (`threejs/run.py:305`) and the ffmpeg `sequential_audio`/whole-media rules (`support.py:876-881, 1402`) must agree frame-for-frame. The Plan 136 fixed sample (frames 71/72/131/132 = 95/24/83/black) is the concrete regression.
4. **One media identity.** The `sha256:` object id (`dataProvider.ts:1948`, `cas.py`) is the only identity a render may resolve; a render that resolves a different id is a failure.
5. **Declared audio ownership.** `AudioOwnership` on the request (`contracts.py:307-312`) and the renderer features (`support.py:1412`, `threejs/run.py:365`) must match.
6. **Provenance present.** `assemble_provenance_v2` writes engine + per-artifact `sha256` (`provenance.py:299-310`); `digest_manifest` pins the static manifest (`:390`).
7. **Observable acceptance.** A custom element (section 4) and a 3D scene (section 5) each render offline to the frame sequence the preview showed, resolving the same object ids, with provenance recording the same engine and asset digests. A frame, id or provenance mismatch is the failure this row exists to catch.

## 14. Evidence deficits and proposed oracles

1. **Installed build not verified.** Out of the read-only gate; the plan's TF-1 runs on the frozen Linux venue (Plan 136 qualification). Oracle: TF-1.
2. **No performance numbers.** Deliberately none asserted. Oracle: Plan 85's measurement venue.
3. **`banodoco/astrid-pinokio` read refused** by broker permissions (FI-1 §3). Out of scope; recorded, not a capability gap. (R1.9: the repository is `banodoco/astrid-pinokio`, not `banodoco/pinokio`.)
4. **App preview host not located.** The `Player` wrapper above `TimelineRenderer` (the file that renders `component={<TimelineRenderer/>}`) was not found by this session's tree search. Oracle: `git grep -n "component={TimelineRenderer}" src` in `astrid-app@857acedc`.
5. **Element offline renderer module not read.** Which renderer draws an `elementRef` animation/effect offline (vs the preview) was not read line-by-line. Oracle: read the renderer that consumes `ffmpeg/support.py:145 is_element_clip`.
6. **Two-language live-scene validator not diffed.** The TS/Python duplication (section 9) is asserted from both files' existence, not a line-by-line equivalence check. Oracle: diff `runtime.ts parsePackageBody` against `shared/live_scenes/package.py validate_package`.

## 15. Handoff

- **To the orchestrator:** FI-7 completeness is the contract/renderer map (sections 2-3), the two traces (sections 4-5), the App adapters (section 6), the Runtime CAS identity (section 7), the clock ownership map (section 8), the reuse boundaries (section 9), the overlap (section 10), the projected/decoded clap separation (section 11), the probes (section 12), the parity criteria (section 13) and the deficits (section 14).
- **To Plan 27/87:** section 13 is the parity acceptance input; section 2 names the two renderer identities not to duplicate.
- **To Plan 85:** sections 8 and 14 - no numbers here; the discriminators to measure are the three structural forks in section 8.
- **To Plan 69/78/125/128:** sections 4 and 9 - the admitted-element identity `{packId, kind, id, revision}` and the element pass are the shared contract; do not add a second element loader.
- **To Plan 145:** section 5 - the 3D scene has its own two clocks and its own renderer identity (`engine="threejs"`), reusing the Remotion capture host and render lock only.

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.12 — the clap positions are V5, not V4.** §11 attributed the clap sample counts to V4. Plan 136 (`evidence/audio.md:170-175`) defines V2 as reversed fixed-time identity, V4 as the linked trim at 24 fps (frames 71/72/131/132 = 95/24/83/black), and V5 as the separate 1.001 s clap-source shift (clap 30 frames behind picture, score fixed). V2/V4/V5 are now separate rows with fixture, projected values, decoded comparison and source SHA; the candidate `test_shot_composition_projection.py:30-54` loads a shared fixture and does not prove later-vector coverage, and bus/installed/performance claims stay at their named gates.
2. **R1.9 (name) — Pinokio repository.** §14.3 now names `banodoco/astrid-pinokio` (not `banodoco/pinokio`) for the refused read.
