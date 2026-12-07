# Inputs — Pack renderers, assembled by FFmpeg

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner set the direction on 7 Dec 2026 in a Claude Code session: "packs that contribute different renderers and then for them to be assembled in whatever way actually makes sense", "as simple as possible", aiming at an end state where anyone can contribute a renderer. For clips the browser cannot draw, the editor says to render the clip, keeps the render and shows it; automatic previews follow. The owner also asked for a way for the agent to render one clip to see what it looks like. The end state and decisions D1–D4 are not yet accepted. Next: the owner reviews this draft, the sense check and the decisions.

**Prior art:**
- **How a render chooses its engine** (astrid-agent release/17/main 84602b4d):
  - `choose_renderer` already picks FFmpeg whenever the timeline is structurally supported, element pass included, and Remotion otherwise (`astrid/core/rendering/routing.py:46-59`).
  - The FFmpeg element pass renders Remotion and Python element windows to cached ProRes 4444 and overlays them (astrid-agent#741, #745; `ffmpeg/elements.py:58-161`).
  - The window adapters are a closed check in core (`elements.py:511-516`), and element-ness is decided by a fixed exclusion list (`ffmpeg/support.py:146-160`).
  - A world can only be rendered whole, by `rendering.threejs`; the app names that renderer for world timelines and refuses mixed ones before admission (astrid-app `renderRouter.ts:684-700`).
- **Every entry point has its own selector rules:** the CLI passes `--backend` as a selector (`timeline/cli.py:2398`); the generic host refines a host-chosen selection (`host_render_support.py:46`); the render export task owns its selection and refuses a caller backend (`actions/render/task_adapter.py:335`).
- **Segment planners were removed** in 026ffe18 (31 Aug). The owner's 21 Oct entry (`docs/development/testing-plan.md:380`) kept host renderer selection and said per-segment mixing would need a new planner.
- **Audio:** the FFmpeg path applies clip volume, track volume and track mute, and refuses overlapping audio, clip mute, speed and audio fades with named recoveries (`ffmpeg/support.py:272-330, 593-605`).
- **Window cache:** a machine-wide temp folder with no eviction. Its key covers the sub-timeline (canvas included), element sources, theme and renderer.
- **Rendering one clip today:** `timelines render --range START END` renders a time window of the whole film to MP4; `timelines show --clip` and `timelines visualize` capture exact frames. Nothing renders one clip on its own, or keeps a copy the editor can show.
- **App:** one Remotion Player (`RemotionPreview.tsx:737`). The reviewed three.js live editor draws worlds live (`vendor/astrid-browser/.../threejs-live-editor/extension.tsx:125-133`, admitted by `extensionReleaseControls.ts:4-8`). `VisualClip` chooses placeholders from material states, but no producer feeds them preview status. `buildDerivedProxyAssetEntry` has only test callers. `TimelineRenderer` has separate branches for missing sources, worker-only elements, inactive extensions and unknown types (`TimelineRenderer.tsx:1507`).
- **Runtime:** a media relation links two distinct stored objects in the project (`service.py:6693-6720`); worlds and procedural elements have no single source object.
- **Spike** (7 Dec): a three.js world rendered as an element window with +43 lines. The world region matched `rendering.threejs` at PSNR 43.5 dB (the full frame differs at the text card, 25.1 dB, because the two engines draw text differently). The window was reused from cache. Cold 64 s against cached 31 s on a three-second fixture; about 0.36 s a frame on software GL; 12.4 MB/s of ProRes (`yuva444p12le`).

  Details: [findings](evidence/2026-12-07-00-findings-so-far.md), [app preview](evidence/2026-12-07-h1-app-preview.md), [prior plans](evidence/2026-12-07-h2-plans-prior-art.md), [audio](evidence/2026-12-07-h3-audio.md) (its absence claims cover the FFmpeg timeline mix only; `delivery_audio.py` uses `loudnorm`), [pack execution](evidence/2026-12-07-h4-pack-execution.md), [cache](evidence/2026-12-07-h5-cache-intermediates.md), [spike](evidence/2026-12-07-spike-threejs-element-window.md).

**Approach:** Turn the element pass's closed adapter check into a pack-declared window-renderer registration, count owned clip types as supported in the existing routing, and add a single-clip render whose copy the editor shows. Alternatives considered:
- **A new default-backend mechanism.** Rejected: FFmpeg is already the default for supported timelines (sense-check finding 1).
- **Pack whole-film renderers.** Rejected: they cannot mix engines in one film.
- **Restoring a segment planner (banodoco/astrid-dev#2294).** Rejected for now: a planner joins spans end to end and cannot by itself stack layers from different engines at the same moment. Its stream-copy and segment-cache ideas remain a later optimisation.
- **A shared MP4 output contract (banodoco/astrid-dev#3278).** Not the fix for mixing, since windows are internal intermediates. #3271 and #3278 stay open as final-output compatibility issues.
- **Widening Plan 125 in place, or a separate preview plan.** See D1.
- **Capturing a copy from every export window.** Rejected: a window can hold several composited clips and cannot be split back into one copy per clip (finding 6). A single-clip render gives one copy per clip, and the agent and the editor's button use the same command.
- **Doing nothing.** Rejected: mixed films with a world cannot render, Python elements never show in the editor, and Plan 125 EA-4 would add a third closed id.

**Challenge:** [Sense check](evidence/2026-12-07-sense-check.md) by Codex on 7 Dec 2026: **HOLD**, 25 findings, run on the earlier, larger draft. Each finding was checked against the source and weighed; outcomes:
1. Default routing already exists. *Adopted:* routing keeps `choose_renderer`; owned clip types count as supported (CR-3).
2. Fallback needs positive support. *Adopted:* a timeline no backend fully supports is refused, naming the clip, renderer and recovery; world-only keeps its route (CR-3).
3. Entry points differ. *Adopted:* CR-3 names the CLI, host, export task and app gate, each keeping its own selector rules.
4. Audio mix is optional. *Adopted:* moved out; see D3.
5. A relation cannot point at a clip. *Adopted:* CR-2 proves storage and lookup before RS1, with relations used only if they fit.
6. Window and clip disagree. *Adopted:* copies come from single-clip renders only (CR-4).
7. Key underspecified. *Adopted:* the agent computes one render identity from the resolved snapshot; CR-2 records how the app learns it.
8. No atomicity or recovery. *Simplified:* exports no longer write copies; the clip render keeps the last good copy on failure and returns an existing copy on a match (CR-4). Retention of old copies moves with EA-2.
9. The world is the wrong fixture. *Adopted:* the world stays live; the Python element is the rendered clip.
10. App prior art narrower. *Adopted:* prior art corrected; CR-5 works at the per-clip dispatch and leaves disabled and unknown clips alone.
11. Pack trust at launch. *Adopted, simplified:* eligible origins only, and the pack's source digest in the cache key (CR-1). Untrusted packs stay with Plans 15 and 47.
12. Interface wide and vague. *Adopted:* registration is owner, claims and entry; duplicate and native claims are errors; returned windows are validated; formats are written as measured (CR-1). Stems and mode fields dropped.
13. Eviction races. *Declined here, owned elsewhere:* this plan adds no eviction; the cache's move with eviction is in Plan 125 EA-2, which receives the finding.
14. Spike parity overstated. *Adopted:* wording corrected; CR-3's parity bar is set before dispatch; CR-7 records cold and cached cost.
15. Manual recovery incomplete. *Adopted:* the render command and the editor's button are one action; states include failed; CR-7 proves reopen.
16–19. Automatic preview task unit, trigger, consent and quality. *Handed over:* these concern Plan 125 EA-2 and EA-3; recorded in the [handoff note](evidence/2026-12-07-handoff-to-plan-125.md).
20. Ownership must move once. *Adopted:* D1 moves only EA-4; Plan 11 keeps packaging (D2); Plan 125's stage 1 merge and its RS1 are stated separately.
21. Split right if independent. *Adopted:* no separate preview plan; the follow-on is Plan 125 EA-2 and EA-3.
22. Critical path gaps. *Adopted:* CR-2 sits before RS1; the graph was recomputed.
23. Completion proof narrow. *Adopted:* CR-7 uses Plan 87's real harness; its command is pinned before dispatch.
24. Evidence wording. *Adopted:* the planner date, #2294, #3278 and the H3 claim are corrected.
25. Draft state. *Adopted:* review caps marked proposed; exact proofs pinned before dispatch.

Next: a fresh session re-checks these fixes without reopening settled questions, and its report is added to `evidence/`.

**Proof and limits:**
- The fixture film in [Completion](plan.md#completion) renders with no backend named, then re-renders after a text-only change with every window reused.
- `--clip` on a Python element produces a copy the editor plays after reopening, marked out of date after an edit.
- Negative cases: an unowned clip in an unsupported film is refused; a wrong frame count fails naming the renderer; an ineligible origin is refused; a failed clip render keeps the last good copy.
- Limits: trusted local packs only; Linux and macOS workers; software GL timing; no GPU.

**Review rounds:** Pending — The recommendation is 2 rounds in total. RS1 (at most 1) follows CR-1 and CR-2: every renderer pack and both editor paths build on the registration and the clip copy contract, so a late finding would redo CR-3 to CR-5 and Plan 125 EA-2. R (at most 1) is at the end. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: placement in a release and the owner's go.

## Owner decisions

- **D1 — Relation to Plan 125.**
  - Options:
    - (a) This plan takes over Plan 125's EA-4 (pack-contributed adapters). EA-2 (preview proxies) and EA-3 (transparency in browsers) stay in Plan 125 and build on CR-4's clip render and copy. Plan 125 keeps its RS1 and final review.
    - (b) Widen Plan 125 in place to cover all of this.
    - (c) Keep both plans as they are and coordinate.
  - Recommendation: (a). EA-4 is the same seam this plan generalises, and moving it once avoids two registrations. Automatic previews stay where they were already planned, so only one card changes owner.
  - Default if not decided by Release 18 planning: (c), recorded on both plans.
- **D2 — Route for three.js.**
  - Options:
    - (a) Worlds are a window renderer on this contract (CR-3), and a world-only timeline keeps `rendering.threejs`. Plan 11 keeps the pack move, public capture host and alias.
    - (b) Keep worlds outside assembly.
  - Recommendation: (a). The spike shows the window route works with a small change, and Plan 11's own scope review says the clip-type choice "opens the way to mixed timelines later".
  - Default: (a) for CR-3 only. Plan 11's text is left to its planner.
- **D3 — Overlapping audio in assembled films.** Today FFmpeg refuses overlapping audio (music under narration). A mixed film with overlapping audio is refused, because no single backend can draw it.
  - Options:
    - (a) Keep this plan picture-only and file the FFmpeg audio mix as its own issue, placed in the same release. It also helps plain FFmpeg films.
    - (b) Add the mix to this plan (about 3 days).
  - Recommendation: (a). The mix is independent of renderers and has its own gain, headroom and sync decisions. Real films need it, so it should be placed alongside this plan, not later.
  - Default: (a).
- **D4 — Placement.** Recommendation: Release 18, with Plan 11 and Plan 125's later stages. The default is unplaced until the owner or the Lead places it.

## Source identities

- astrid-dev main 8369f0c8c (planning base).
- astrid-agent release/17/main 84602b4d (code read).
- astrid-runtime release/17/main def73d7.
- astrid-app 8187f39.
- The spike branch `spike/threejs-element-window` (local only, not pushed), with its diff in [evidence](evidence/2026-12-07-spike-threejs-element-window.diff).

Before code work: record the release branch and this plan's branch per repository (astrid-agent, astrid-app; astrid-runtime only if CR-2 needs a change).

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
