# Sense check second re-check — Plan 128

**HOLD**

**Line references** point at astrid-dev commit `874e9c74a`.

**Commits read.** astrid-dev `874e9c74a` on `claude/nifty-lamport-1fbr9h`, with the first-round report for `8a02d7444` and the re-check for `775d08dd7`. Code baselines were astrid-agent `84602b4d3` on `release/17/main`, astrid-app `8187f39`, and astrid-runtime `def73d7`. I read the spike evidence and checked the cited source. I ran no renders or tests and edited no files.

The revised scope still serves the owner’s end state. One pack registration, FFmpeg assembly, and a shared manual clip-render path are sufficient for the first milestone. The load-bearing proof is a newly authored clip from an ordinary eligible pack going through real discovery, export, standalone rendering, and editor playback. The current split tests can pass without proving that path. D1 remains the owner’s decision and is outside the basis for this HOLD.

## Original findings

Plan-local references are relative to `plans/128-pack-renderers-assembled/`.

| # | Status | Re-check |
|---|---|---|
| 1 | resolved | `plan.md:25,56` and `tasks.md:30` extend FFmpeg’s existing structural routing. The pinned chooser confirms the baseline. The new precedence conflict is under N1. |
| 2 | still blocking | CR-3 now requires complete-timeline support and explicit refusal. Its FFmpeg-first rule still conflicts with the settled world-only route once CR-3 makes worlds FFmpeg-supported. See N1. |
| 3 | resolved | `tasks.md:30,34` cover the CLI, generic host, export adapter, and App gate. Host and export preflight both follow the selected renderer’s dependencies, with Python-only and mixed-film coverage. |
| 4 | still blocking | The original “moved out” outcome in `inputs.md:39` is historical and is superseded by D3 at `inputs.md:98`. CR-8 reflects the owner’s choice. Its parity contract and proof are incomplete. See N2. |
| 5 | resolved | `tasks.md:28` proves real managed write and read before RS1, with relations conditional on legitimate endpoints. Runtime validates those endpoints at `runtime_protocol/service.py:6693`. |
| 6 | resolved | `tasks.md:28` defines trimmed duration, baked transforms and opacity, full-canvas placement, and transparency. The trim and scale proof exercises the double-application risk. The native path has a separate gap under N3. |
| 7 | resolved | `tasks.md:27–28` put the resolved render identity on the Agent side and require an App lookup contract. The existing window key includes the sub-timeline, assets, element sources, theme, and renderer. |
| 8 | resolved | `tasks.md:28,31` require fenced settlement, readback, rejection of stale results, a missing-byte retry, and preservation of the last good copy. The Runtime citation points to the wrong terminal path. See N6. |
| 9 | resolved | `plan.md:104–105` and `tasks.md:34` use Python for the rendered-copy proof and keep the reviewed world preview live. |
| 10 | resolved | `inputs.md:20` and `tasks.md:32` reflect the App’s per-clip dispatch and preserve unavailable states. The real eligibility and playback path for an ordinary pack still needs the proof in N5. |
| 11 | resolved | `tasks.md:27` limits origins, checks the admitted source at launch, includes its digest in the cache key, and tests a nested ineligible Python element and changed code. |
| 12 | resolved | `tasks.md:27` keeps the registration narrow, validates the intermediate, and tests same-track cross-owner refusal and cross-track overlay. |
| 13 | resolved | `plan.md:47` defers eviction, and the handoff preserves cache-lifetime and concurrency concerns at `evidence/2026-12-07-handoff-to-plan-125.md:21`. |
| 14 | resolved | `inputs.md:22` distinguishes the world crop from the full frame. `tasks.md:30,34` require a pre-dispatch parity bar covering cuts, text, alpha, colour, and audio sync, plus cold and cached measurements. |
| 15 | resolved | `tasks.md:31–34` specify the shared manual action, errors, reopen, invalidation, and re-render from the button. |
| 16 | resolved | The automatic task unit and late-result rule are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:22`. |
| 17 | resolved | Reconciliation triggers and lifecycle cases are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:23`. |
| 18 | resolved | Automatic execution consent and resource limits are handed over at `evidence/2026-12-07-handoff-to-plan-125.md:24`. |
| 19 | still blocking | `tasks.md:32` now names the browsers and a Safari fallback. The proofs still omit Firefox and the Safari fallback. See N4. |
| 20 | non-blocking remainder | `inputs.md:67,90–97` leaves D1 to the owner and preserves Plan 11’s settled ownership. `plan.md:76` should describe the EA-4 transfer as conditional until the decision is reflected on both plans. |
| 21 | resolved | Manual capture and mixed export can close together. Plan 125’s automatic preview work has a named handoff and a reusable clip-render contract. |
| 22 | resolved | `tasks.md:9,28–29,34,36` sequence the managed proof after registration, put both contracts before RS1, and gate CR-7 on routing, editor playback, and audio. The two agreed reviews each have a one-round maximum. |
| 23 | resolved | `tasks.md:34` adds real App export, the editor button retry, and explicit-selector regression. The exact invocation, source tuple, and macOS qualification row remain to be pinned before dispatch. |
| 24 | resolved | `inputs.md:16,24,29–30` retain the corrected planner dates, narrower joining claim, final-output compatibility issues, and timeline-specific audio wording. |
| 25 | non-blocking remainder | `inputs.md:84–86,99,109` distinguish the agreed review budget and Release 17 decision from Lead placement, source pins, and run authorization. |

## New and carried-forward findings

### N1. The omitted-selector rules disagree on world-only films

**What is wrong.** `tasks.md:30` makes registered worlds structurally supported in FFmpeg, then puts FFmpeg first for omitted selectors. The same row expects world-only films to keep `rendering.threejs`. The current shared chooser has no Three.js branch. App has a separate admissible world subset that includes supported titles and ordinary audio. `astrid-agent/astrid/core/rendering/routing.py:47`, `astrid-app/src/tools/video-editor/lib/renderRouter.ts:684`, `astrid-agent/astrid/packs/rendering/rendering/renderers/threejs/run.py:165`.

**Impact.** A world-led film can keep its route in App and silently change routes through the CLI or host. The explicit-selector check in CR-7 can pass in that situation.

**Smallest fix.** Put the settled world-only compatibility rule ahead of the general FFmpeg choice for omitted selectors. Define its supported title and audio subset once, and prove both the preserved route and mixed-world FFmpeg routing through the production entry points. Update `plan.md:25,56` to match.

**Blocking: yes.**

### N2. CR-8 does not yet define or prove mix parity

**What is wrong.** The source ranges in `tasks.md:35` point to the right areas. The current FFmpeg graph serializes audio with `concat`, and its support rules reject overlaps and require visual coverage. An audio-only timeline therefore cannot exercise the proposed FFmpeg film path as written. Disabling `amix` normalization preserves summation, but the card leaves clip placement, picture duration, peak handling, and supported fade envelopes unspecified. Remotion computes fades with curve and frame-offset inputs, and its gain path can accept values above FFmpeg’s current unity limit. `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:386,419`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:90,272,323,587`, `astrid-app/src/tools/video-editor/compositions/AudioTrack.tsx:248,300`, `astrid-app/src/tools/video-editor/lib/clip-volume.ts:47`.

**Impact.** A simple overlap can sound right while staggered or trimmed narration drifts, fade curves differ, or summed peaks clip. Aggregate loudness alone can miss those errors.

**Smallest fix.** Use the same neutral picture bed for both backend renders. Specify timeline offsets, trim and silence handling, supported gain and fade semantics, and peak policy. Check decoded gain through the overlap, both fade directions, mute, sync, and final duration. Keep recovery explicit for audio cases outside the supported subset.

**Blocking: yes.**

### N3. The standalone text and inspection paths need an executable contract

**What is wrong.** `tasks.md:31` adds native media and text and a printed frame-inspection command, addressing the intent of the previous N1. A text-only snapshot still fails the FFmpeg visual-media requirement. The existing final-video command also produces opaque H.264, while CR-2 requires transparency outside the clip. The cited `timelines show` entry reads a timeline revision or bundle. CR-4 names no way for it to inspect the returned copy. `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:587,607`, `astrid-agent/astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:359,551`, `astrid-agent/astrid/packs/timeline/cli.py:1047,1268`.

**Impact.** The promised text test cannot pass through the unchanged native path. A printed command that inspects the source timeline can show different pixels from the stored clip.

**Smallest fix.** Specify a transparent, exact-duration canvas for isolated native text and the alpha-preserving output path. Print a working command that reads frames from the returned artifact. Prove native text and media through that command, and state which standalone clip semantics receive a refusal.

**Blocking: yes.**

### N4. The browser proof is narrower than the manual playback promise

**What is wrong.** `tasks.md:31–32` promise Chrome and Firefox alpha playback and a Safari checkerboard state. They require headless Chromium decode and App state tests with a fake client. Neither proves Firefox compositing or specifies how an alpha copy becomes viewable over a checkerboard in Safari.

**Impact.** The editor can show a current-copy state while displaying opaque or blank pixels. A checkerboard behind a video does not produce a fallback image when the video cannot render as intended.

**Smallest fix.** Name and test the Safari fallback using the actual artifact, or give Safari a clear unavailable state for manual alpha copies. Exercise real alpha compositing in each browser the milestone claims.

**Blocking: yes.**

### N5. The example pack can pass its tests without proving the contribution path

**What is wrong.** `tasks.md:27,32–34` provide discovery and editor eligibility in principle. CR-6 permits separate renderer and App tests, while CR-7 exercises the built-in Python adapter and Three.js. The current v3 pack schema and validator enumerate rendering contribution kinds, and the App’s existing dispatch uses a browser-side registry. A fixture injected into each test can bypass both boundaries. `astrid-agent/astrid/core/pack/schemas/v3/pack.json:608`, `astrid-agent/astrid/core/pack/validate.py:81`, `astrid-app/src/tools/video-editor/compositions/TimelineRenderer.tsx:1519`.

**Impact.** The milestone can pass while a contributor still needs a core registration change, a browser extension, or test-only wiring to get a newly authored clip through the editor.

**Smallest fix.** Put the production manifest schema and validator in CR-1 scope. Run the CR-6 example once through ordinary trusted-local pack discovery, author or save the clip in a canonical timeline, export it in a mixed film, and use the real editor action to render and play its copy. Make that proof a closure condition.

**Blocking: yes.**

### N6. A settlement citation and two baseline descriptions need correction

**What is wrong.** `tasks.md:28` cites Runtime `service.py:10785`, which belongs to attempt failure. Successful staged publication with the attempt fence is at `astrid-runtime/runtime_protocol/service.py:9475,9513`. The MP4 restriction cited near `tasks.md:31` is specifically at `astrid-agent/astrid/packs/rendering/actions/render/task_adapter.py:436`. `plan.md:21` says worlds can only render as whole films, although the pinned Three.js implementation has a render-window helper at `astrid-agent/astrid/packs/rendering/rendering/renderers/threejs/run.py:231`. The missing baseline feature is registration of worlds in FFmpeg’s element pass.

**Impact.** The citations can send the CR-2 worker to the wrong settlement code and obscure which part of Three.js capture is reusable.

**Smallest fix.** Point CR-2 at successful settlement, cite the exact output validation, and describe the current Three.js limitation in terms of mixed assembly. The earlier N3’s substantive fix is present in `tasks.md:28,31`, and the earlier N4 and N5 changes are reflected in task ordering and the corrected cache, format, and selector references.

**Blocking: no.**