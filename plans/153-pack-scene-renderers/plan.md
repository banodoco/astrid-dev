# Pack Scene Renderers

**Project:** Pack Scene Renderers

**Goal:** A creator renders a 3D scene clip — a Three.js world, or a scene drawn by another engine's pack — with the same scene time in the editor preview and in the final film, on the hardware that actually drew it; editing one shot never redraws its neighbours, the renderer says up front whether this machine can draw the scene, and no engine's name lives in Astrid's core.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 10–15 engineering days: Phase 0 about 3–4, Phase 1 about 4–6, Phase 2 about 3–5. Re-estimate after PS-0 pins the base.

**Waiting on:** The owner's placement and naming rulings (D1, D2) after an independent sense check of this draft. Plan 145 `TH-3` landing on the chosen base (`task/145/TH-3` holds the world move; `release/19/plan-145` at `8f52097c` is test-fixture-only ahead of `release/19/main` at `68c6b30c`), and Plan 125's Release 19 rows: no `release/19/plan-125` branch exists, and the branch in play is `release/18/plan-125-ea-2f@cc71e23c1d`. Plan 138 also writes `actions/render/task_adapter.py` in Release 19.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack installation and upgrades aren't yet proven under demanding conditions](../../vision/gaps/F-004-pack-lifecycle.md) (primary); [LS-004 — A creative ecosystem across modalities isn't yet established](../../vision/gaps/LS-004-cross-modal-foundations.md) (supporting); [F-008 — Generation isn't yet one portable, extensible path across machines and inference engines](../../vision/gaps/F-008-portable-generation.md) (supporting).

## Outcome and scope

A creator with a scene pack — Three.js Worlds today, a Blender scene pack as the second engine — gets one honest answer about how a shot will be drawn and the same pixels in the editor copy and the delivered film. Concretely:

- **Both pack-renderer entrances are open.** A pack declares how it draws — in a process of its own, or in the browser — and Astrid core resolves it from the pack's own manifest. Today the claim is hard-coded: `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:_ElementLookup.__init__` imports `threejs.element.CLAIM` and claims it directly, and `renderer_for` branches on `threejs.element.CLIP_TYPE`. After this plan, `grep -rn threejs astrid/core astrid/packs/rendering/rendering/renderers/clip_runner.py astrid/packs/rendering/rendering/renderers/ffmpeg` finds no engine identity on the routing path.
- **One authoritative scene-time mapping.** A renderer is asked for the scene time of each frame through one call, `job.time(i)`, and the clip copy (`actions/render/task_adapter.py:_isolated_clip`, which today rewrites the clip to `at=0, hold=source_frames/fps, speed=1` and lets FFmpeg trim afterwards) and the element window (`ffmpeg/python_adapter.py:prepare_window`, which today draws `job["frames"] = end - start` timeline frames from its own zero) use that same mapping. Today they disagree, so a scene renderer animating in its own time draws different pixels for the same authored shot on the two paths.
- **Per-shot cache identity.** Touching same-renderer clips are no longer coalesced into one cache window (`ffmpeg/elements.py:element_windows`, `window_cache_key`). Editing shot 2 redraws shot 2 only; shots 1 and 3 stay cached.
- **Runtime-verified device capability.** A process pack answers `check()` with the device it will actually use; a browser pack is probed for the GL backend it actually got. That answer is hashed into the cache key for exports and stills and recorded in the execution receipt, so a cache entry made on one device is never served as another. A paid-GPU request that falls back to CPU warns before any frame is drawn and refuses by default.
- **`seekable` and `opaque` declarations.** A long seekable shot caches in chunks, resumes after a crash, and keeps its uncompressed spool inside a declared bound; one shot never mixes device classes. A shot declared `opaque` skips the alpha intermediate, and the declaration is verified rather than trusted.
- **Clean process-tree cancellation that keeps finished chunks**, reusing the landed custody primitives rather than adding a second stop path.
- **The Three.js world pack moves onto the open browser entrance and renders on real GPU hardware**, replacing the project-wide software GL pin (`remotion/remotion.config.ts:21`, `Config.setChromiumOpenGlRenderer('swangle')`, introduced by `d9fff4f8e` on 22 Aug 2026 which changed `'angle'` to `'swangle'`). Its two documents stop contradicting the code.
- **A second engine proves the seam.** One minimal Blender scene pack draws its shot through a process entrance with zero changes to Astrid core.

Deferred and deliberately out: a universal 3D scene format or any new interchange specification; replacing Remotion (it stays a built-in renderer, measured before anything is removed); any Release 19 timeline-write, commit or open-format change (Plans 130 and 102 own those); transforms, opacity, effects, transitions or audio on pack-rendered scene clips (Plan 128's existing refusal stands); untrusted or pack-store execution of downloaded renderer code (Plans 15 and 47); cloud or remote GPU rendering; and moving Three.js out of the repository distribution (`banodoco/astrid-dev#3319` stays open).

## Existing work and decision

Retain, do not rebuild:

- [Plan 128](../128-pack-renderers-assembled/plan.md) `CR-10` already landed the right internal seam: `astrid/packs/rendering/rendering/renderers/clip_runner.py` binds one `ClipRunner` per resolved claim and its `PreparedWindow` protocol already supplies `cache_identity`, `verify()` and `render(workspace)`, with `register`/`bind`/`families`. This plan widens what a runner may be; it does not add a second mechanism.
- Plan 128 `CR-1`/`CR-3` already fixed the pack-facing contract as `check()` and `render(job)` (`tests/fixtures/renderer_packs/hello_renderer/rendering/square/render.py`) and the contribution shape as `rendering.<name>.type: clip_renderer` in `pack.yaml` (`astrid/core/pack/schemas/v3/pack.json`).
- The element window cache already keys on content: `ffmpeg/elements.py:window_cache_key`, with the renderer's own contribution from `PreparedWindow.cache_identity`.
- Stills already hash a runtime environment fingerprint: `astrid/packs/rendering/actions/timeline_visualize/composed_frame.py:renderer_environment_identity` and `frame_cache_key` (line 454 and 514). The device capability belongs in the same place, for exports as well as stills.

Alternatives weighed in [inputs](inputs.md#planning-evidence): keeping Plan 145 and Plan 125 as they are; a Release-19-only GPU patch that never opens the process entrance; the full contract; a phase split across Release 19 and early Release 20; and doing nothing. The recommendation, the release-placement analysis and the open owner rulings are in [inputs](inputs.md#release-placement).

## Sequence and readiness

Three phases, shortest path first. Tasks are in [tasks.md](tasks.md); this record authorizes no implementation.

1. **Phase 0 — the Release-19-eligible slice (`PS-0` to `PS-7`).** Pin the base, the generated fixture and the writer reservations; then the scene-time contract (`PS-1`), per-shot cache identity (`PS-2`), device capability in the cache key and receipt (`PS-3`), fail-closed CPU fallback (`PS-4`), `seekable` chunking (`PS-5`), `opaque` (`PS-6`) and cancellation that keeps finished chunks (`PS-7`). None of this touches a timeline writer, a commit path or the open format.
2. **`RS1` — review stop after the contract, the cache identity and the device capability.** Every later card and both pack entrances build on them; a late finding would redo Phase 1 and Phase 2. At most 2 rounds.
3. **Phase 1 — open the entrances and move Three.js onto them (`PS-8` to `PS-10`).** `PS-8` opens `draws: process` and `draws: browser` and deletes the engine name from core; `PS-9` migrates the world pack with a probed GL ladder and real GPU export; `PS-10` makes the two documents true.
4. **Phase 2 — the second engine (`PS-11`).** A minimal Blender scene pack through the process entrance, proving a second 3D engine plugs in with no core change.
5. **Joined candidate (`PS-12`) and the final review (`R`, at most 1 round).**

Critical path: `PS-0` → `PS-1` → `PS-3` → `RS1` → `PS-8` → `PS-9` → `PS-12` → `R`, with `PS-11` as the long parallel leg into `PS-12`. `PS-2`, `PS-4`, `PS-5`, `PS-6`, `PS-7` and `PS-10` run beside it. Total review budget: 3 rounds (`RS1` at most 2, `R` at most 1).

Constraints the plan must keep: trusted local packs only, no sandbox claim; no new spend, and no paid GPU without the owner's ruling; the base is deliberately the release branch, chosen for each overlapping plan in [inputs](inputs.md#source-identities); proofs run on a generated fixture any session can rebuild, never on the owner's own project or media; real GPU, real browser GL and real Blender are `claims left:` rows, not card proofs.

Unresolved decisions that must settle before the affected card starts: the release placement (D1), the manifest name for the two entrances (D2), the scene-time origin (D3) and the paid-GPU refusal default (D4). They are recorded in [inputs](inputs.md#owner-decisions) and are the reason this draft is not yet ready.

## Interfaces and handoff

**Consumes:** Plan 128's runner seam and pack-renderer contract as landed on `banodoco/astrid-agent` `release/19/main` (`astrid/packs/rendering/rendering/renderers/clip_runner.py`, `.../ffmpeg/python_adapter.py`, `.../ffmpeg/elements.py`, `.../threejs/element.py`, `astrid/core/rendering/registry.py`, `astrid/core/rendering/contracts.py`, `astrid/core/pack/imports.py`); Plan 145 `TH-3`'s world move; Plan 125's preview-quality contract; Plan 38's landed custody and process-group primitives; Plan 138's clip-copy task seam. Exact revisions are pinned in [inputs](inputs.md#source-identities) and re-checked at `PS-0`.

**Produces:** an opened renderer manifest with two declared entrances; one scene-time call every renderer uses; per-shot cache identity; a device-capability fingerprint inside the cache key and the execution receipt; `seekable` and `opaque` declarations with verification; a Blender scene pack as the independent second-engine witness; and truth in `docs/reference/threejs-renderer.md` and `astrid/packs/rendering/docs/references/worlds-authoring.md`.

Compatibility and provenance limits: the pack-renderer contribution stays the Plan 128 shape, so an existing pack is not rewritten; the public `rendering.threejs` selector and its authorization check are preserved; `draws:` is a new manifest key, so an older manifest without it must keep resolving to its launcher's existing family rather than becoming unsupported.

## Completion

On one pinned installed candidate, with a generated fixture timeline holding a Three.js world, a Blender scene and a Python element:

- **One scene time.** A scene whose pixels depend on scene time renders the same authored frame sequence in the editor copy (`timelines render --clip`) and in the exported window, at a non-zero `from` and a non-unit `speed`. Today they differ; the comparison is the proof this changed.
- **Per-shot identity.** After a three-touch-shot world film renders once, editing shot 2 re-renders shot 2 alone: shots 1 and 3 report cache hits.
- **Device is verified, not assumed.** The receipt names the device that drew the frames, and a cache entry produced under one device is a miss under another. On a paid-GPU request, a software fallback warns before the first frame and refuses by default.
- **Long shots survive.** A shot declared `seekable` that is interrupted mid-render resumes from its finished chunks, keeps its uncompressed spool under the declared bound, and never mixes two device classes inside one shot. A shot declared `opaque` produces no alpha intermediate, and a false declaration is caught.
- **Cancellation is clean.** Cancelling a multi-chunk render leaves no orphan process, keeps the finished chunks, and the next render reuses them.
- **No engine name in core.** The rendering routing path contains no Three.js (or Blender) identity; a fixture pack that declares each entrance is discovered, resolved and bound with no core edit.
- **A second engine needs nothing else.** The Blender pack draws its shot through the process entrance with `git diff --name-only <base>..HEAD -- astrid/core` empty.

Negative cases: a pack that declares a device it cannot use is refused before drawing, naming the declared and the probed device; an unknown entrance value is refused with the manifest path and the allowed values; a renderer that returns the wrong frame count, size or format still fails naming the renderer (Plan 128's existing behaviour, preserved); removing either scene pack leaves the other usable and the ordinary 2D export working.

Limits: the card proofs run on a CPU-only fixture venue and prove the contract, the cache identity and the refusal paths. A real GPU export, a real browser GL probe on macOS and Windows, and real Blender on real hardware are `claims left:` rows owned by the release's qualification plan, not by a card. This record authorizes no execution, no spend and no release placement.
