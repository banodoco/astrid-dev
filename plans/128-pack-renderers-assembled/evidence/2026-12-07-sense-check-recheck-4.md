# Sense check fourth re-check — Plan 128

**HOLD**

Line references point at astrid-dev commit `6207b6080`.

Reviewed astrid-dev `6207b6080` against `4d19bd617`, with the earlier reports covering `8a02d7444`, `775d08dd7`, and `874e9c74a`. Code reviewed at astrid-agent `84602b4d3` (`release/17/main`), astrid-app `8187f39`, and astrid-runtime `def73d7`. This was a read-only source review. Tests and renders were outside the review.

The remaining blocker is the Three.js cutover. CR-9 now specifies review and alpha compatibility, but its gate can still pass while the alias loses existing canvas behavior. The renderer contribution path remains small enough for a trusted local Blender pack. The fix belongs in the assembler and its cutover proof.

Plan-local references below are relative to `plans/128-pack-renderers-assembled/`.

## Original findings

| # | Status | Re-check |
|---|---|---|
| 1 | resolved | CR-3 extends the existing FFmpeg chooser and structural checks. `tasks.md:31` |
| 2 | resolved | Fallback requires whole-timeline support, with an early refusal otherwise. D2 settles world routing. The alias compatibility gap is under N1. `tasks.md:31`, `tasks.md:37` |
| 3 | resolved | CLI, host, export worker, and editor admission have named responsibilities. Host and export preflight follow the selected renderers. `tasks.md:31` |
| 4 | resolved | D3 supersedes the deferral. CR-8 defines and tests trim, offsets, gains, mute, fades, summation, and duration against Remotion. `tasks.md:36` |
| 5 | resolved | CR-2 proves a managed write and read before RS1. Runtime relations are conditional on having valid stored-object endpoints. `tasks.md:29` |
| 6 | resolved | The preview comes from an isolated clip render. Its trim, baked transforms, and full-canvas placement are specified. `tasks.md:29`, `tasks.md:32` |
| 7 | resolved | One Agent-computed identity includes the optional tool token and is used for export windows and clip copies. The proof changes the token and checks both caches. `tasks.md:28`, `tasks.md:29` |
| 8 | resolved | The simplified path has distinct clip publication, fenced settlement, stale-result rejection, missing-byte recovery, and last-good-copy preservation. `tasks.md:29`, `tasks.md:32` |
| 9 | resolved | Python exercises the rendered-copy path. The world exercises live playback. `tasks.md:35` |
| 10 | resolved | Per-clip dispatch uses registry eligibility and preserves the disabled, blocked, and unknown states. `tasks.md:29`, `tasks.md:33` |
| 11 | resolved | Bundled and trusted local source are the eligible origins. Launch checks cover the actual code, including the element pack behind the Python adapter. `tasks.md:28` |
| 12 | resolved | Registration is narrow, output is validated, and cross-owner same-track overlap is refused while cross-track overlays are supported. `tasks.md:28` |
| 13 | resolved | Eviction is deferred. The Plan 125 handoff retains window lifetime, concurrent misses, and copy retention. `plan.md:50`, `evidence/2026-12-07-handoff-to-plan-125.md:21` |
| 14 | resolved | The spike distinguishes the world crop from the full frame. The cards carry forward sampled parity, title review, and cold and cached measurements. `inputs.md:22`, `tasks.md:31`, `tasks.md:35`, `tasks.md:37` |
| 15 | resolved | The shared manual action has failure feedback, reopen, stale display, and button retry in the proof. `tasks.md:32`, `tasks.md:33`, `tasks.md:35` |
| 16 | resolved | The automatic task unit and late-result rule are handed over. `evidence/2026-12-07-handoff-to-plan-125.md:22` |
| 17 | resolved | Automatic triggers and lifecycle reconciliation are handed over. `evidence/2026-12-07-handoff-to-plan-125.md:23` |
| 18 | resolved | Automatic preview consent and resource limits are handed over. `evidence/2026-12-07-handoff-to-plan-125.md:24` |
| 19 | resolved | The manual path names a real Safari fallback artifact and requires pixel checks with real copies in all three browser engines. Automatic quality and Safari alpha stay with Plan 125. `tasks.md:32`, `tasks.md:33` |
| 20 | non-blocking remainder | EA-4 has moved to CR-1, and Plan 11 is marked cancelled. Release 18 still lists Plan 11, and the historical Plan 125 handoff still phrases D1 conditionally. The ownership decisions are clear. See N4. |
| 21 | resolved | The mixed export and manual preview milestone closes independently. Plan 125 reuses the same clip-render contract. `plan.md:38`, `plan.md:103` |
| 22 | resolved | The contracts precede RS1, the joined proof waits for audio and cutover, and both reviews have one-round caps. `tasks.md:9`, `tasks.md:30`, `tasks.md:35`, `tasks.md:38` |
| 23 | resolved | The real harness covers app export, clip playback and retry, and explicit alias routing. The ordinary-pack proof is a closing condition. `tasks.md:34`, `tasks.md:35`, `tasks.md:37` |
| 24 | resolved | The planner date, limits of joining, final-output compatibility issues, and timeline audio claim remain correctly scoped. `inputs.md:16`, `inputs.md:24`, `inputs.md:29`, `inputs.md:30` |
| 25 | non-blocking remainder | Review agreement and run authority are distinct. Exact commands, source pins, the macOS qualification row, and Lead placement remain readiness work. `inputs.md:104`, `inputs.md:106`, `inputs.md:113`, `tasks.md:35` |

No original finding remains blocking on its recorded disposition. N1 is a narrower compatibility gap in the revised cutover gate.

## Fourth-round fixes and source checks

- **Previous N1, alpha.** CR-9 now covers support, transparent composition, profile, MOV naming, publication, and the MP4-only boundary. The cited FFmpeg constraints, service naming, Three.js remapping, and MP4 validation are accurate. The old alpha profile also pins `yuva444p12le` and PCM. `tasks.md:37`, `ffmpeg/support.py:988`, `ffmpeg/command.py:296`, `astrid/core/rendering/service.py:1407`, `threejs/run.py:502`, `astrid/packs/rendering/shared/rendering_backend/__init__.py:344`, `astrid/packs/rendering/actions/render/task_adapter.py:436`
- **Previous N2, review.** The cutover now gates on review dimensions, shot labels, pinned caption timing, and review with alpha. The source confirms automatic review scaling when no profile is supplied. The shared helper citation identifies profile and scale code. `tasks.md:31`, `tasks.md:37`, `threejs/run.py:531`, `astrid/packs/rendering/shared/rendering_backend/__init__.py:405`
- **Previous N3, tool versions.** The optional token reaches both identities before RS1, with a stand-in proving reuse and invalidation. This extends the existing window key without making self-contained packs supply a version. `tasks.md:28`, `tasks.md:29`, `ffmpeg/elements.py:142`
- **Previous N4, process cleanup.** The runner owns descendant cleanup on cancellation and timeout. The new child-process proof covers cancellation on both worker platforms. Timeout still needs the same assertion. `tasks.md:28`, `ffmpeg/python_adapter.py:279`
- **Previous N5, wording.** The plan identifies the existing Three.js window helper, separates the FFmpeg review refusal from its alpha constraints, and labels D2 and D3 as superseding earlier outcomes. The Runtime references identify output staging and fenced successful settlement. The export selector citation needs the small correction under N4. `plan.md:21`, `inputs.md:14`, `inputs.md:37`, `inputs.md:39`, `threejs/run.py:231`, `ffmpeg/run.py:137`, `runtime_protocol/service.py:9475`, `runtime_protocol/service.py:9513`

## Ten statements

| # | True as written? | Check |
|---|---|---|
| 1 | Partial | The closed list is the pair of window adapters. Whole-film renderers already have pack declarations. The new contract removes the need for core to hard-code each contributor’s renderer. `ffmpeg/elements.py:511`, `astrid/core/pack/schemas/v3/pack.json:600`, `tasks.md:28` |
| 2 | Partial | Per-window dispatch applies inside FFmpeg assembly. Native clips still use FFmpeg directly, and CR-3 retains whole-film Remotion fallback. `tasks.md:28`, `tasks.md:31` |
| 3 | Yes | The mixed fixture is required, with early refusal when no backend supports the whole timeline. Cross-renderer transitions are outside scope. `plan.md:54`, `plan.md:105`, `tasks.md:31`, `tasks.md:35` |
| 4 | Partial | The alias and title changes are planned. The claim that titles are the only visible change exceeds the cutover gate. See N1. `tasks.md:37` |
| 5 | Partial | The render button is for an eligible clip with a window renderer and no live renderer. Disabled, blocked, and unknown clips keep their own placeholders. `tasks.md:33` |
| 6 | Yes | Both entry points share the clip-render request. The CLI prints the playable copy and contact sheet. Native media and text keep their existing inspection tools. `tasks.md:29`, `tasks.md:32`, `tasks.md:33` |
| 7 | Partial | A stale copy can still play with an **Out of date** label. Currency depends on resolved render inputs, and this plan adds no automatic preview trigger. `plan.md:35`, `tasks.md:29`, `tasks.md:33` |
| 8 | Partial | Reuse requires a matching identity and an available artifact. Missing bytes trigger recovery, tool invalidation depends on the supplied token, and file output must pass validation. `tasks.md:28`, `tasks.md:29`, `tasks.md:32` |
| 9 | Yes | The trusted-local path is in scope. Store-installed renderer execution remains with Plans 15 and 47. `plan.md:51`, `tasks.md:28` |
| 10 | Yes within CR-8’s supported audio scope | The assembler mixes supported audio with Remotion parity. Window renderers return picture, and FFmpeg continues to refuse audio speeds other than 1. `plan.md:53`, `tasks.md:36` |

## New findings

### N1. The Three.js cutover can drop existing canvas behavior

**What is wrong.** `tasks.md:37` gates on a world fixture for review and alpha, and allows existing tests to be rewritten with a recorded reason. The old route has a public-service test for a one-frame empty render and a separate test for the opaque theme background. Existing FFmpeg support requires visual media or an element window, its picture graph starts from black, and it can refuse titles extending past visual coverage. `tests/packs/rendering/test_threejs_backend.py:518`, `tests/packs/rendering/test_threejs_backend.py:887`, `remotion/src/ThreeTimelineComposition.tsx:121`, `ffmpeg/support.py:587`, `ffmpeg/support.py:606`, `ffmpeg/command.py:296`

**Impact.** The gate can pass while an existing explicit `rendering.threejs` request starts failing, or while gaps and uncovered canvas pixels in an opaque world film change colour. The world-crop and title-grid proofs can both miss this.

**Smallest fix.** Add the existing empty and text-only alias cases and an opaque world with a gap over a non-black theme to CR-9’s cutover gate. Preserve their supported canvas behavior or record a specific owner-approved compatibility change before cutover. Keep D2 and the existing review budget.

**Blocking: yes.**

### N2. Several owner-facing statements exceed the card commitments

**What is wrong.** `evidence/2026-12-07-ten-statements.md:5`, `evidence/2026-12-07-ten-statements.md:6`, and `evidence/2026-12-07-ten-statements.md:8` through `evidence/2026-12-07-ten-statements.md:14` contain the scope mismatches listed above. The follow-on at `evidence/2026-12-07-ten-statements.md:19` also promises alpha in every browser, while Plan 125 owns compatibility work for its supported targets.

**Impact.** The owner could accept broader routing, availability, cache, and playback guarantees than the delivery cards define.

**Smallest fix.** Qualify statements 1, 2, 4, 5, 7, 8, and 10 using the scope in the table. Describe follow-on alpha in terms of Plan 125’s supported targets.

**Blocking: no.**

### N3. The subprocess proof exercises cancellation only

**What is wrong.** `tasks.md:28` promises descendant cleanup for both timeout and cancellation, but only requires the child-process fixture to exercise cancellation. The baseline adapter’s timer targets its tracked processes. `ffmpeg/python_adapter.py:279`

**Impact.** A hung Blender subprocess could survive the timeout even if the cancellation proof passes.

**Smallest fix.** Run the existing stand-in fixture once through each termination path and assert that the child exits in both cases.

**Blocking: no.**

### N4. A few references still reflect the prior state

**What is wrong.** `inputs.md:15` points to export spec decoding at `astrid/packs/rendering/actions/render/task_adapter.py:335` for rejection of caller-owned parameters. The rejection is at `astrid/packs/rendering/actions/render/task_adapter.py:361`. `tasks.md:37` labels the shared review size/profile helper as the overlay. `inputs.md:52` still says Plan 11 keeps packaging, `inputs.md:111` credits CR-3 with the title grid now owned by CR-9, and `releases/18.md:35` and `releases/18.md:108` still list cancelled Plan 11. The handoff’s D1 conditional remains at `evidence/2026-12-07-handoff-to-plan-125.md:3`.

**Impact.** Workers can follow stale references or mistake an old release listing for current ownership.

**Smallest fix.** Correct the two code references, mark the historical ownership text superseded, point the title grid to CR-9, and reconcile the release listing with D5 during Lead placement.

**Blocking: no.**

## Blender contribution

For trusted local source, the planned author path is small. A contributor declares ownership in a pack, supplies a Python entry that can invoke Blender and return a video, and can use the optional `check` to report availability and the selected Blender version. Astrid owns normalization, intermediates, cache identity, cleanup, and editor playback. CR-6’s ordinary-pack proof remains load-bearing because it tests discovery, canonical save, mixed export, and the editor button without app, core, or test-only registration. The settled deferrals preserve that contribution path.