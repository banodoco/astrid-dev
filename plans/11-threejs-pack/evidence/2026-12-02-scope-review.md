# Plan 11, Three.js as a pack: scope advice

Advisor: a fresh Claude Opus session, read-only, requested by the Release 17 Lead on 2 Dec 2026. Source: `origin/release/16/main` of each repository.

## Summary

1. Most of the plumbing is already there. Astrid already has a pluggable renderer contract, with three renderers declared by packs (`rendering.ffmpeg`, `rendering.remotion`, `rendering.threejs`). It also already installs a pinned default pack (`astrid_motion` from poms_packs).
2. Three.js already sits "in a pack". But that pack is the large first-party `rendering` pack, and Three.js-specific code leaks into the shared Remotion project, into core, and into the App, where it is hard-coded and compiled in.
3. So the job is to pull it out and loosen these ties, not to invent a renderer system. Estimate: about 3 to 5 weeks to a separate pack that is included by default and gives the same output, and more if it must be separately installable from poms_packs.
4. The biggest decision: is Three.js a *renderer* (exports a whole timeline) or a *kind of clip* (3D scenes that any capable renderer can show)? Today it is both, and that is why 3D timelines cannot mix with effects, transitions or video clips.
5. For Release 17: lock the contract, loosen the ties in place, prove the output is unchanged, ship it as a separate default pack. Leave alternative third-party 3D packs and stronger sandboxing for later.

## 1. Where Three.js lives today

It does two things, and both are in astrid-agent's `rendering` pack.

**The `rendering.threejs` export renderer.** It draws a timeline's background and text clips as WebGL planes, plus live-scene clips.
- Manifest: `astrid/packs/rendering/rendering/renderers/threejs/renderer.yaml`. Code: `run.py` (723 lines).
- Rendering happens in Remotion's headless Chrome (ANGLE, set in `remotion/remotion.config.ts`).
- It borrows the Remotion renderer's internal `_execute_remotion` function and its render lock.
- The scene itself is `remotion/src/ThreeTimelineComposition.tsx`, registered in `remotion/src/Root.tsx` and lazy-loaded. It sits in the repo-root `remotion/` project, not in the pack.
- Docs: `docs/reference/threejs-renderer.md`. This doc is stale: it still says "text only", while the manifest now also accepts media and live scenes.

**Live scenes ("worlds", clip type `haus.astrid.liveScene`).** These are self-contained Three.js bundles that expose `initialize`, `render({sourceTime, width, height})` and `dispose`.
- The sample world is `astrid/packs/rendering/worlds/lantern-valley/`, which has its own copy of `three`.
- They run in a sandboxed iframe: no network, no access to the editor page (`ui/threejs-live-editor/SceneSurface.tsx`, `runtime.ts`).
- The same iframe surface is used for editor preview (the extension `haus.astrid.threejs-live-editor` and the World Explorer panel) and for export (`remotion/src/LiveSceneClip.tsx`, which holds each frame until the scene says it is ready). So preview and export already match for worlds.

**Coupling, which is the real work list:**
- **Agent core.** `astrid/core/rendering/service.py:160` hard-lists `rendering.threejs`. Lines ~1221–1245 of the same file have special timing rules for live-scene clips.
- **Agent pack.** `managed_timeline.py:239` validates live scenes. `remotion/package.json` pins `three`, `@remotion/three` and `@react-three/fiber`. `remotion/tsconfig.json` points into the pack's UI folder.
- **App renderer choice.** `src/tools/video-editor/lib/renderRouter.ts:677-712` hard-codes "live-scene clip means `rendering.threejs`" and repeats the renderer's support rules.
- **App live-scene wiring.** Live-scene ids are hard-coded in `timeline-reader.ts:226`, `liveSceneOperationPort.ts:28`, `extensionReleaseControls.ts` and `editorRuntimeAssembly.tsx`.
- **App compiled-in copy.** The pack's editor UI is copied into the App and compiled in statically through `vendor/astrid-browser/astrid/packs/rendering/editor/catalog.ts`. There is also an older, drifted copy in `vendor/astrid-build-inputs/.../editor/live-scenes/`.
- **App packages.** `package.json` has three-related dependencies that only tests and the landing page use.

Other facts:
- **Runtime:** nothing specific to Three.js.
- **The editor's main timeline preview** is the Remotion Player (`RemotionPreview.tsx`), not Three.js. Text drawn by `rendering.threejs` is therefore likely to look different in preview than in export. Not measured.
- **Out of scope:** the website planet (Plan 84) also uses Three.js.

## 2. "Renderer" and "pack" in Astrid today

- **Renderer contract.** `docs/contracts/render-backend-v1.md` is frozen and live. A pack declares renderers, planners and finalizers in manifests; the host runs them as commands with `support` and `render` steps, exchanging JSON request and result files. Manifests declare capabilities, permissions, required programs and timeouts, and every render records where it came from. Renderer ids must start with the owning pack's id, so a separate `threejs` pack cannot keep the id `rendering.threejs` without a compatibility alias.
- **Packs.** Manifests (pack.yaml v3), discovery, trust, verified install (`astrid/core/pack/install.py`), group install with rollback (`transaction.py`), and default pins from the release manifest (`defaults.py`). Precedent: `astrid_motion`, pinned from poms_packs (`astrid/resources/astrid_motion_release_source.json`) and installed by default in Release 16 (`evidence/r16-pack-delivery/`). The App's `extensionLoader.ts` can load installed bundle packages with integrity checks.
- **Unknown to settle first.** The renderer contract says packs found through the environment are "inspectable but not executable" and that there is "no installed-pack overlay". Not confirmed: whether an *installed* pack can contribute a renderer command today. `astrid_motion` contributes elements, not a renderer.
- **Security.** Renderer commands run with the user's full permissions, with no operating-system sandbox. The iframe "is deliberately not a general untrusted-JavaScript sandbox".
- **Other renderers.** ffmpeg, Remotion, the App's in-browser WebCodecs render (`useClientRender`), a WebGL shader preview in the App, and Plan 110's app-demo renderer in poms_packs.

## 3. The target seam

A Three.js pack would contribute three things:
- **A clip type.** Schema and validation, a preview surface (the sandboxed iframe), and a frame-exact `render(sourceTime, size)` followed by "ready", then `dispose`. Its support rules are declared once in the manifest and read by both App and Agent.
- **An export path through a public "capture host" API from the Remotion renderer.** That API supplies the frame clock, the per-frame "ready" wait, the lock, audio muxing and timeouts, so the pack no longer imports another renderer's internals. The composition files move into the pack and are registered the way pack elements already are (`remotion/src/host-registries.ts`).
- **An editor extension, loaded as an installed bundle rather than vendored.**

What does not change: scene packages stay stored objects with recorded revisions; determinism stays as it is (no wall clock, `three` pinned per pack, ANGLE, WebGL contexts disposed per clip); the App picks a renderer by declared capability, never by a hard-coded name.

## 4. Path (rough days; repos in brackets)

| Step | Size | Risk / must not break |
|---|---|---|
| 0. Baseline: freeze goldens, list tests, answer the "can an installed pack run a renderer?" question [agent, app] | 2 | Goldens: Lantern Valley stills (`stills/t00/t30/t54`), the text-plane fixture, Marketing's 728-frame Lantern Valley film (Plan 110). Tests: `tests/packs/rendering/test_threejs_backend.py`, `test_live_scene_composition.py`; App live-scene tests; the e2e "live scene previews… sandboxed iframe" |
| 1. Write the contract: clip-type contribution, capture-host API, routing by capability | 2–3 | Over-designing a general 3D model (Plans 43 and 100 own that) |
| 2a. App: replace hard-coded routing and ids with registration lookups | 3–5 | Existing projects with live scenes must still route correctly |
| 2b. Agent: remove Three.js from core's renderer list, make the live-scene timing rule generic, add the capture-host API | 3–5 | Export determinism; the render lock |
| 2c. Move ThreeTimelineComposition, LiveSceneClip and the npm packages into the pack | 3–5 | Remotion bundling and module resolution, the failure class Plan 87 fought |
| 3. Parity proof: frame and still comparison, render time, editor load (keep lazy loading) | 2–3 | Plan 87's real-render CI check stays green |
| 4. Separate pack, default-included (in repo), with an id alias kept for old projects | 3–4 | Existing renders' records and selectors |
| 5. Optional: move to poms_packs and pin like `astrid_motion`; pack absent means projects open read-only with a clear "needs Three.js pack" message | 4–7 | Install, update and rollback through the existing transaction; no new loader (owner ruling, 27 Nov) |
| 6. Later: a second third-party 3D pack | — | Needs trust and isolation evidence (F-004, Plan 47) |

## 5. Dependencies and overlaps

- **Plan 06 (done):** the loader, trust and transaction foundation. Its "default packs deferred" note has since been overtaken by Release 16's PACK-DELIVERY for `astrid_motion` (Plan 93). Reuse that route, and wait for RN-14, PACK-B and PACK-C to settle.
- **Plan 87:** its real-render CI check is the regression gate.
- **Plan 89:** keep scene packages as references to stored objects so heavy saves don't slow down.
- **Plan 92 (resident host) and Plan 78 (rediscovery on lookup miss):** both must notice a renderer pack being installed or removed.
- **Plans 13 and 83 (execution-host refactor) in Release 17:** they edit the same host and Remotion runtime files. Sequence the work or coordinate.
- **Plans 39 and 91:** suites must stay green.
- **Plan 47 and gap F-004:** the Three.js pack is a natural "UI plus processing" witness for them.
- **Plan 110:** Marketing films must still render.
- **Plan 114 (workspaces lane):** it renames `plans/` to `projects/`, so the record paths for this plan will change.

## 6. Recommendation for Release 17

Owner decisions (decided 2 Dec 2026 as recommended):
1. **Renderer or clip type?** A clip-type pack exported through the Remotion host, with `rendering.threejs` kept as an alias. This also opens the way to mixed timelines later.
2. **Scope:** both live-scene worlds and text-planes in; the website planet out.
3. **Where the pack lives in Release 17:** in-repo; poms_packs later if step 0 shows an installed pack can run a renderer.
4. **Trust:** 3D packs are trusted-only for now.
5. **Where Release 17 stops:** steps 0–4, plus step 5 only if step 0 answers yes.

**Definition of done for Release 17.** All Three.js code, npm packages and docs belong to one pack, whose manifest declares its clip type, editor extension and export path. A text search finds no Three.js or live-scene names in Agent core, the shared Remotion project or App source, apart from compatibility aliases and tests. The App picks the renderer from declared capabilities. The Lantern Valley sample, Marketing's Lantern Valley film and the text-plane fixture match the baseline frame for frame (or within a recorded tolerance) in both preview and export. Render time stays within the baseline, the existing focused tests and Plan 87's real-render check pass, and existing projects open and render unchanged. The pack ships included by default through the existing default-pack route. Disabling it leaves projects openable with a clear message, not broken.
