# Sense check third re-check — Plan 128

**HOLD**

**Line references** point at astrid-dev commit `4d19bd617`.

**Commits read.** `astrid-dev` `4d19bd617` on `claude/nifty-lamport-1fbr9h`, compared with `874e9c74a`, with earlier reports covering `775d08dd7` and `8a02d7444`. Code baselines were `astrid-agent` `84602b4d3` on `release/17/main`, `astrid-app` `8187f39`, and `astrid-runtime` `def73d7`. This was a read-only source review. No files were edited and no tests or renders were run.

The revised plan still serves the owner’s end state. A trusted local Blender pack can supply a Python entry, optionally check for Blender, and return a video file. Astrid owns the intermediate, assembly, and editor copy. CR-6 now makes real pack discovery, canonical timeline save, mixed export, and playback from the editor button a closing condition. Deferring native-clip isolation, automatic scheduling, and Safari alpha preserves that path. D1 and D5 remain owner decisions and do not drive this verdict.

The remaining blockers are CR-9’s output and review compatibility and CR-1’s render identity for external tools. Both can be fixed within the current cards and two agreed reviews.

## Original findings

References to `plan.md`, `tasks.md`, `inputs.md`, and `evidence/` are relative to `plans/128-pack-renderers-assembled/`.

| # | Status | Re-check |
|---|---|---|
| 1 | resolved | `tasks.md:31` extends the existing structural chooser and retains its other checks. |
| 2 | resolved | `tasks.md:31` requires positive support for the whole timeline before fallback and a refusal otherwise. D2 supersedes the historical world-only exception. CR-9’s cutover still has the separate gaps below. |
| 3 | resolved | `tasks.md:31,35` cover CLI, host, export task, and App admission, with distinct selector rules and renderer-specific preflight. |
| 4 | resolved | D3 supersedes the original deferral. `tasks.md:36` specifies offsets, trims, duration, gains, mute, fades, and unnormalized summation, with decoded comparisons over the same picture. |
| 5 | resolved | `tasks.md:29` proves a real managed write and read before RS1. Runtime relations are conditional on valid object endpoints. |
| 6 | resolved | `tasks.md:29,32` separate clip copies from export windows and specify baked transforms, trim, and full-canvas placement. |
| 7 | still blocking | `tasks.md:28–29` give the Agent sole ownership of identity, but the listed inputs omit external renderer dependencies that can change the pixels. See N3. |
| 8 | resolved | `tasks.md:29,32` cover fenced settlement, stale results, missing-byte retry, and preservation of the last good copy. Export and clip artifacts have distinct identities. |
| 9 | resolved | `tasks.md:35` uses a Python element for copy playback and keeps the world live. |
| 10 | resolved | `tasks.md:33–34` put playback at the per-clip dispatch and preserve disabled, blocked, and unknown states. |
| 11 | resolved | `tasks.md:28` checks the actual code at launch, including the element pack behind the Python adapter, and tests changed code after admission. |
| 12 | resolved | `tasks.md:28` keeps registration narrow, validates outputs, and distinguishes cross-owner same-track overlap from supported cross-track layering. The external-tool lifecycle proof has a non-blocking gap under N4. |
| 13 | resolved | `plan.md:50` defers eviction. `evidence/2026-12-07-handoff-to-plan-125.md:21` records cache lifetime, concurrent misses, and copy retention. |
| 14 | resolved | `inputs.md:22` distinguishes the world crop from the full frame. `tasks.md:31,35` require cut and frame parity, a separate title comparison, and cold and cached measurements. |
| 15 | resolved | `tasks.md:32–35` specify the shared manual action, error state, reopen, invalidation, and re-render from the button. |
| 16 | resolved | The task unit and late-result rule are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:22`. |
| 17 | resolved | Trigger and lifecycle cases are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:23`. |
| 18 | resolved | Consent and resource limits are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:24`. |
| 19 | resolved | `tasks.md:32–33` name the actual H.264 checkerboard artifact and require pixel checks with real copies in Chromium, Firefox, and WebKit. Preview quality and true Safari alpha are handed over. |
| 20 | non-blocking remainder | `plan.md:80–81` and `inputs.md:103–119` make the EA-4 transfer conditional and distinguish Plan 128’s alias from the open Plan 11 code move. Record the owner’s decisions in the affected plans when made. |
| 21 | resolved | Manual capture and mixed export can close together. The automatic follow-on has a shared clip-render contract and an explicit handoff. |
| 22 | resolved | `tasks.md:9,28–38` put both contracts before RS1, gate the joined proof on CR-8 and CR-9, and cap both reviews at one round. |
| 23 | resolved | `tasks.md:34–35` require the ordinary-pack creator flow and the joined product proof. Exact commands, source pins, and the macOS qualification row remain dispatch inputs. |
| 24 | resolved | `inputs.md:16,24,29–30` correct the planner date and narrow the claims about joining, final-output compatibility, and timeline audio. |
| 25 | non-blocking remainder | `inputs.md:97–99` distinguish agreed review caps from run authorization. Exact proof commands and source pins remain to be recorded before dispatch. |

The earlier re-check fixes for managed settlement, task ordering, native-clip scope, browser playback, and production pack discovery are present. The Runtime success citations at `runtime_protocol/service.py:9475,9513` and the Agent MP4 validation starting at `astrid/packs/rendering/actions/render/task_adapter.py:436` are accurate. The existing Three.js window helper is at `astrid/packs/rendering/rendering/renderers/threejs/run.py:231`. The FFmpeg review refusal is at `astrid/packs/rendering/rendering/renderers/ffmpeg/run.py:137`. The CR-8 audio references and named test inventory match the pinned trees.

## New findings

### N1. CR-9 leaves the alpha output boundary unspecified

**What is wrong.** `tasks.md:37` names the FFmpeg command and alias, but current FFmpeg support validates an explicit profile against MP4, H.264, `yuv420p`, and AAC. Its layered graph also starts from an opaque black canvas and converts the picture to `yuv420p`. Three.js instead remaps the service’s `.mp4` segment name to `.mov` and reports the corresponding artifact and profile. The managed export adapter separately enforces the requested MP4 path, and the App asks for MP4. See `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:988–1040`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:296–324`, `astrid-agent/astrid/core/rendering/service.py:1407`, `astrid-agent/astrid/packs/rendering/rendering/renderers/threejs/run.py:502–508,525–543`, `astrid-agent/astrid/packs/rendering/actions/render/task_adapter.py:436–445,541–551`, and `astrid-app/src/tools/video-editor/lib/renderRouter.ts:974–985`.

**Impact.** A direct encoder test can pass while an alias render fails support or publication, or produces a MOV with already-flattened pixels. The plan leaves unclear which existing entry points should publish MOV.

**Smallest fix.** Have CR-9 carry the alpha stamp through support, compositing, profile declaration, naming, and publication. State which entry points accept alpha MOV and give a clear refusal at any MP4-only boundary. Prove a stamped world via the production service and alias, checking the published path, stream profile, and transparent pixels. Include review plus alpha in that proof if `plan.md:108` intends the combined mode.

**Blocking: yes.**

### N2. CR-9’s review proof omits an observable part of the existing output

**What is wrong.** `tasks.md:37` checks overlay layout. The old route also derives a scaled review profile when no explicit profile is supplied and passes emitted dimensions to the overlay. Its documented behavior covers pinned captions, gaps, and overlapping shot names. See `astrid-agent/astrid/packs/rendering/rendering/renderers/threejs/run.py:531–555`, `astrid-agent/astrid/packs/rendering/shared/rendering_backend/__init__.py:405–418`, and `astrid-agent/astrid/packs/rendering/docs/references/render-inspect-transfer.md:492`.

**Impact.** The alias can pass a layout comparison while producing a different-sized review artifact or losing captions or shot labels at cuts. CR-3 currently changes default routing before CR-9 supplies those behaviors.

**Smallest fix.** Pin review dimensions and overlay timing in CR-9 and test them through the alias on a fixture with pinned captions and a shot boundary. Make CR-9’s proof the cutover gate for removing the former registration and shipping the default route change.

**Blocking: yes.**

### N3. External renderer changes can leave cached export and preview pixels current indefinitely

**What is wrong.** `tasks.md:28–29` add a pack source digest and make `check` return readiness or a reason. The existing key hashes timeline inputs, asset and source digests, theme, and renderer identity. It has no input for the version of an external executable selected by a generic pack. CR-3 explicitly adds the Three.js source digest, while a Blender pack can invoke a different Blender build without any pack or timeline edit. See `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:142–161,518–527`.

**Impact.** After a Blender upgrade, assembly can reuse old frames and the editor can label the old copy current. CR-4 can return that same copy when the creator presses Render. An author would have to modify tracked pack files or clear caches to recover.

**Smallest fix.** Before RS1, define one optional renderer dependency identity for external tools, such as a version token returned with readiness. Fold it into the Agent-issued identity used by both export and clip copies. Keep it optional for self-contained renderers. Use a stand-in executable to prove that an unchanged version hits the cache and a changed version invalidates both uses.

**Blocking: yes.**

### N4. The author proof does not exercise cancellation of an external process

**What is wrong.** `tasks.md:28` promises timeout and cancellation, but its raw-frame and file-return proofs can both run entirely in Python. The existing Python adapter kills the direct processes it tracks. It supplies no proof that stopping a wrapper also stops a Blender child. See `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py:279–306`.

**Impact.** A contributor may have to implement process cleanup independently, or a cancelled render may leave Blender using resources and writing scratch files.

**Smallest fix.** Add a small child-process fixture to CR-1’s existing timeout and cancellation proof. Require the core runner to stop the renderer’s process tree on both supported worker platforms. The fixture can use a stand-in executable without adding a Blender installation to the test environment.

**Blocking: no.**

### N5. Two baseline descriptions still overstate the evidence

**What is wrong.** `plan.md:21` and `inputs.md:14` can still read as though Three.js only accepts whole-film requests. The backend has a working window-materialization path and uses it during rendering. `inputs.md:14` also associates both review and alpha refusal with `ffmpeg/run.py:137`, which specifically refuses review. The alpha incompatibility comes from the profile checks and output graph described in N1. See `astrid-agent/astrid/packs/rendering/rendering/renderers/threejs/run.py:231–241,467`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/run.py:136–138`, and `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:988–1040`.

**Impact.** The wording obscures the reusable window implementation and sends the CR-9 worker to the wrong check for alpha support.

**Smallest fix.** Say that worlds have a dedicated renderer with window support and are absent from FFmpeg’s element pass. Cite the review refusal and alpha constraints separately. In the Challenge history, label the old world-only exception and audio deferral as superseded by D2 and D3.

**Blocking: no.**