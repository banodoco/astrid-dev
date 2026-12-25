# Inputs — Pack renderers, assembled by FFmpeg

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the final scope at astrid-dev `8ae12faa0` (the scope PR, [#3325](https://github.com/banodoco/astrid-dev/pull/3325)), including the [ten statements](evidence/2026-12-07-ten-statements.md). Shown the final plan, the owner replied (7 Dec 2026, [planning session](https://claude.ai/code/session_011EzfW1hoyugEJJmsaqt2Ur)): "Yeah, let's do that, please, and then let's ask the lead to place it… we want to get it working as part of this release, but we might move it to the next release." The Lead placed it with the owner's go ([#3330](https://github.com/banodoco/astrid-dev/pull/3330)). How it got there: the owner set the direction on 7 Dec 2026 in a Claude Code session: "packs that contribute different renderers and then for them to be assembled in whatever way actually makes sense", "as simple as possible", aiming at an end state where anyone can contribute a renderer. For clips the browser cannot draw, the editor says to render the clip, keeps the render and shows it; automatic previews follow. The owner also asked for a way for the agent to render one clip to see what it looks like. On 7 Dec the owner accepted the direction and decided D2 (worlds are a renderer, always assembled), D3 (the audio mix is in this plan), D4 (Release 17) and two review rounds, and asked that anything making a renderer like Blender hard to add be removed. The owner then accepted D1 and D5 as recommended. The sense check accepted the plan on its seventh round.

**Prior art:**
- **How a render chooses its engine** (astrid-agent release/17/main `84602b4d3dc2978f15691ace1acf5449fbe2b5d9`):
  - `choose_renderer` already picks FFmpeg whenever the timeline is structurally supported, element pass included, and Remotion otherwise (`astrid/core/rendering/routing.py:46-59`).
  - The FFmpeg element pass renders Remotion and Python element windows to cached ProRes 4444 and overlays them (astrid-agent#741, #745; `ffmpeg/elements.py:58-161`).
  - The window adapters are a closed check in core (`elements.py:511-516`), and element-ness is decided by a fixed exclusion list (`ffmpeg/support.py:146-160`).
  - Worlds have a dedicated renderer, `rendering.threejs`, with a working window path (`threejs/run.py:231-241`), but are absent from FFmpeg's element pass. That renderer also has the review overlay, which FFmpeg refuses (`ffmpeg/run.py:137`), and alpha `.mov` output, which FFmpeg's profile checks and opaque base do not allow (`ffmpeg/support.py:988-1040`, `ffmpeg/command.py:296-324`); the app names that renderer for world timelines and refuses mixed ones before admission (astrid-app `renderRouter.ts:684-700`).
- **Every entry point has its own selector rules:** the CLI passes `--backend` as a selector (`timeline/cli.py:2405`); the generic host refines a host-chosen selection (`host_render_support.py:46`); the render export task owns its selection and refuses a caller backend (`actions/render/task_adapter.py:361`).
- **Segment planners were removed** in 026ffe18 (31 Aug). The owner's 21 Oct entry (`docs/development/testing-plan.md:380`) kept host renderer selection and said per-segment mixing would need a new planner.
- **Audio:** the FFmpeg path applies clip volume, track volume and track mute, and refuses overlapping audio, clip mute, speed and audio fades with named recoveries (`ffmpeg/support.py:272-330, 593-605`). Whole-film Remotion and `rendering.threejs` (through the Remotion capture host) mix overlapping audio today.
- **Window cache:** the default cache root is a machine-wide temp folder (overridable with `ASTRID_TIMELINE_FRAME_CACHE`) with no eviction. Its key covers the sub-timeline (canvas included), referenced asset digests, element sources, theme and renderer.
- **Rendering one clip today:** `timelines render --range START END` renders a time window of the whole film to MP4; `timelines show --clip` and `timelines visualize` capture exact frames. Nothing renders one clip on its own, or keeps a copy the editor can show.
- **App:** one Remotion Player (`RemotionPreview.tsx:737`). The reviewed three.js live editor draws worlds live (`vendor/astrid-browser/.../threejs-live-editor/extension.tsx:125-133`, admitted by `extensionReleaseControls.ts:4-8`). `VisualClip` chooses placeholders from material states, but no producer feeds them preview status. `buildDerivedProxyAssetEntry` has only test callers. `TimelineRenderer` has separate branches for missing sources, worker-only elements, inactive extensions and unknown types (`TimelineRenderer.tsx:1507`).
- **Runtime:** a media relation links two distinct stored objects in the project (`service.py:6693-6720`); worlds and procedural elements have no single source object.
- **Spike** (7 Dec): a three.js world rendered as an element window with +43 lines. The world region matched `rendering.threejs` at PSNR 43.5 dB (the full frame differs at the text card, 25.1 dB, because the two engines draw text differently). The window was reused from cache. Cold 64 s against cached 31 s on a three-second fixture; about 0.36 s a frame on software GL; 12.4 MB/s of ProRes, which decoded as `yuva444p12le` for the world window (the Python adapter requests `yuva444p10le`).

  Details: [findings](evidence/2026-12-07-00-findings-so-far.md), [app preview](evidence/2026-12-07-h1-app-preview.md), [prior plans](evidence/2026-12-07-h2-plans-prior-art.md), [audio](evidence/2026-12-07-h3-audio.md) (its absence claims cover the FFmpeg timeline mix only; `delivery_audio.py` uses `loudnorm`), [pack execution](evidence/2026-12-07-h4-pack-execution.md), [cache](evidence/2026-12-07-h5-cache-intermediates.md), [spike](evidence/2026-12-07-spike-threejs-element-window.md).

**Approach:** Turn the element pass's closed adapter check into a pack renderer contract that is easy to write (one clip in, frames out, the core does the rest), let the existing FFmpeg routing count those clips as supported, move worlds onto the same assembly so there is one render path, and add a single-clip render whose copy the editor shows. Alternatives considered:
- **A new default-backend mechanism.** Rejected: FFmpeg is already the default for supported timelines (sense-check finding 1).
- **Pack whole-film renderers.** Rejected: they cannot mix engines in one film.
- **Restoring a segment planner (banodoco/astrid-dev#2294).** Rejected for now: a planner joins spans end to end and cannot by itself stack layers from different engines at the same moment. Its stream-copy and segment-cache ideas remain a later optimisation.
- **A shared MP4 output contract (banodoco/astrid-dev#3278).** Not the fix for mixing, since windows are internal intermediates. #3271 and #3278 stay open as final-output compatibility issues.
- **Widening Plan 125 in place, or a separate preview plan.** See D1.
- **Capturing a copy from every export window.** Rejected: a window can hold several composited clips and cannot be split back into one copy per clip (finding 6). A single-clip render gives one copy per clip, and the agent and the editor's button use the same command.
- **Doing nothing.** Rejected: mixed films with a world cannot render, Python elements never show in the editor, and Plan 125 EA-4 would add a third closed id.

**Challenge:** Reviewed — a Codex sense check over seven rounds on 7 Dec 2026, ending in **ACCEPT** at `4cde63864`; every finding's outcome is recorded in [sense-check outcomes](./evidence/2026-12-07-sense-check-outcomes.md), with each round's report beside it. Then one [elegance review](evidence/2026-12-07-elegance-review.md) by a fresh Opus session, at the owner's request, which made the plan smaller:
- Pack renderers claim element runtimes only, so a new renderer arrives as elements with the editor entry, settings and placeholder elements already have; only built-ins (three.js worlds, Remotion) claim clip types. *Adopted.*
- A renderer's job is one clip, as the Python adapter already does; the core groups, composites overlaps and makes windows. *Adopted.*
- One lookup, `renderer_for`; built-ins stay core functions, and the subprocess machinery is the Python adapter made general for pack entries. *Adopted.*
- Pack renderers draw a clip untransformed; the core refuses transform, opacity and effects on their clips instead of dropping them silently. *Adopted.*
- The throwaway clip-copy proof card merges into the real `--clip` card, before RS1. *Adopted.*
- No interim world-only routing: the base-canvas work moves into the world card, the app's three.js selector is deleted, and until the review and alpha card lands, those two requests on a world film are refused with the recovery `--backend rendering.threejs`. *Adopted.*
- One copy format (WebM VP9 with alpha); Safari shows the contact sheet's middle still until Plan 125 EA-3. *Adopted.*
- Show a copy only while current, dropping the out-of-date view. *Declined:* the owner asked for rendered clips to show; losing them on every small edit until automatic previews arrive costs creators more than the lookup costs the plan.
- An author example in the plan, three nouns (renderer, assembler, copy), image sequences named as accepted output, `check` returning a version or raising, a per-renderer timeout, progress for file output, and shorter cards. *Adopted.*

**Proof and limits:**
- The fixture film in [Completion](plan.md#completion) renders with no backend named, then re-renders after a text-only change with no clip re-rendered.
- `--clip` on a Python element produces a copy the editor plays after reopening, marked out of date after an edit.
- Overlapping narration and music are mixed, matching Remotion's mix.
- Negative cases: an unowned clip in an unsupported film is refused; a wrong frame count fails naming the renderer; an ineligible origin is refused; a failed clip render keeps the last good copy.
- Limits: trusted local packs only; Linux and macOS workers; software GL timing; no GPU.

**Review rounds:** 2 rounds in total, agreed by the owner on 7 Dec 2026. RS1 (at most 1) follows CR-1 to CR-3: every renderer pack and both editor paths build on the renderer contract and the clip render, so a late finding would redo CR-4 to CR-6 and Plan 125 EA-2. R (at most 1) is at the end.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits. Transferred for Release 19 execution custody from Release 16's [dependable](../../releases/16/briefs/dependable.md) lane under `R19-PG-PLAN128-HOLDER-TRANSFER` (Lead, 25 Dec 2026, [#5140/8067610627](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8067610627); owner zero-R18-write custody [#5140/7994334463](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7994334463)).

**Readiness:** 2026-12-07 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:f1cb7fc4699ad4777837ba5ab70b0ad14f2de60160970e9c6af5f33656d089e6
## Owner decisions

- **D1 — Relation to Plan 125.** *Decided by the owner on 7 Dec 2026:* this plan takes over Plan 125's EA-4 (pack-contributed adapters), as CR-1 and CR-2. EA-2 (preview proxies) and EA-3 (transparency in browsers) stay in Plan 125 and build on CR-3, with the [handoff note](evidence/2026-12-07-handoff-to-plan-125.md). Plan 125 keeps its RS1 and final review. Recorded on Plan 125's task table.
- **D2 — Route for three.js.** *Decided by the owner on 7 Dec 2026:* worlds are a built-in renderer and are always assembled, whether a film holds only worlds or mixes them (CR-4). `rendering.threejs` becomes an alias for assembly once the assembler has the review overlay and alpha output (CR-8). Titles in world films are drawn by FFmpeg, and the owner accepts their look from CR-8's frame grid.
- **D3 — Overlapping audio.** *Decided by the owner on 7 Dec 2026:* the FFmpeg audio mix is part of this plan (CR-7), so mixed films can have music under narration.
- **D4 — Placement.** *Decided by the owner on 7 Dec 2026:* Release 17, aiming to land it there and accepting a carry to Release 18. The Lead placed it in the dependable lane, non-gating, with rows not done at the freeze carrying to Release 18 ([#3330](https://github.com/banodoco/astrid-dev/pull/3330); ruling on [#2696](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7486785579)).

- **D5 — Plan 11 (Three.js as a pack).** *Decided by the owner on 7 Dec 2026:* Plan 11 is cancelled as superseded: this plan replaces its export route and app routing. Moving the three.js code into its own pack is filed as banodoco/astrid-dev#3319, tied to Plans 15 and 47, since shipping three.js from the pack store needs installed packs to run code. The Lead updates the Release 18 scope.

- **D6 — One internal runner interface.** On 11 Dec 2026 the owner revised the original Release 18 placement in the planning chat and requested “Bring the cleanup forward to Release 17 and flag the editor test dependency” ([planning PR](https://github.com/banodoco/astrid-dev/pull/4049)). CR-10 is a Release 17 task. It stays blocked on CR-9, which remains in Release 18 with RS1.3a. The Lead and dependable orchestrator must reconcile the order before dispatch. D2, D5, the limit on Remotion fix attempts and pack execution permissions still apply. The existing final review covers CR-10.

## Source identities

- astrid-dev main 8369f0c8c (planning base).
- astrid-agent release/17/main 84602b4d (code read).
- CR-10 inspection at [astrid-agent `d7fce4e3`](https://github.com/banodoco/astrid-agent/tree/d7fce4e35ece5bbc618c51fbf279a8f984b1157a) on `release/17/plan-128`. [Support](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/support.py#L1271-L1316) infers a pack from punctuation in an adapter id. [Window execution](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py#L518-L594) selects the runner separately for identity, preparation and rendering. Independent code review on 11 Dec recommended binding the existing claim once, keeping capability checks free of renderer execution and preserving source verification even on cache hits. Moving the built-ins into installable packs would add a dependency on Plans 15 and 47 without resolving this duplication.
- astrid-runtime release/17/main def73d7.
- astrid-app 8187f39.
- The spike branch `spike/threejs-element-window` (local only, not pushed), with its diff in [evidence](evidence/2026-12-07-spike-threejs-element-window.diff).

Before code work: record the release branch and this plan's branch per repository (astrid-agent, astrid-app; astrid-runtime only if CR-3 needs a change).

## References

- Related plans:
  - [Plan 125 — Element runtime adapters](../125-element-runtime-adapters/plan.md)
  - [Plan 11 — Three.js as a pack](../11-threejs-pack/plan.md)
  - [Plan 87 — The renderer works end to end](../87-render-works/plan.md)
- Issues:
  - banodoco/astrid-dev#2294 (films assembled with FFmpeg; idea)
  - banodoco/astrid-dev#3278 (shared output contract; idea)
  - banodoco/astrid-dev#3271 (FFmpeg accepts Astrid's own output)
  - banodoco/astrid-dev#3004 (element pass)
