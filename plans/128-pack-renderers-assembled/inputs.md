# Inputs — Pack renderers, assembled by FFmpeg

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner set the direction on 7 Dec 2026 in a Claude Code session: "packs that contribute different renderers and then for them to be assembled in whatever way actually makes sense", "as simple as possible". For things the browser cannot draw, the editor says to render the clip, captures the render and shows it, and automatic preview renders follow in a second project. The end state and decisions D1–D4 are not yet accepted. Next: the owner reviews this draft, the sense check and the decisions.

**Prior art:**
- **How a render chooses its engine** (astrid-agent release/17/main 84602b4d):
  - Routing picks one whole-film engine, `rendering.remotion` or `rendering.ffmpeg` (`astrid/core/rendering/routing.py:46-59`).
  - The FFmpeg element pass renders Remotion and Python element windows to cached ProRes 4444 and overlays them (astrid-agent#741, #745; `ffmpeg/elements.py:58-161`).
  - Window adapters are a closed allowlist in core (`elements.py:36-37, 513-516`).
  - liveScene clips are excluded (`ffmpeg/support.py:146-149`).
- **Engine ids are hard-coded** in routing, `generic_host.py:1859-1868`, `host_render_support.py:127-131`, the render task adapter (which ignores the task's selector) and `storage.py:632`.
- **Segment planners were removed** on purpose: 026ffe18, 31 Aug, and the owner decision of 21 Oct in `docs/development/testing-plan.md:380`.
- **Audio** in the FFmpeg path is sequential. Overlaps, fades, muted clips and speed are refused (`ffmpeg/support.py:593-605`, `command.py:386-431`).
- **Window cache:** it sits in a machine-wide temp folder with no eviction, and its key has no output size.
- **App:** a single Remotion Player. Pack clip types can preview live without app code (`extension.tsx:126-131`). Python elements are blocked from preview. Proxy entries (`derivedAssetRegistry.ts:72`) and material statuses exist but are not wired into the Player.
- **Spike** (7 Dec): a three.js world rendered as an element window with +43 lines, matched `rendering.threejs` at PSNR 43–44 dB, and was reused from cache. The window costs about 12.4 MB/s.

  Details: [findings](evidence/2026-12-07-00-findings-so-far.md), [app preview](evidence/2026-12-07-h1-app-preview.md), [prior plans](evidence/2026-12-07-h2-plans-prior-art.md), [audio](evidence/2026-12-07-h3-audio.md), [pack execution](evidence/2026-12-07-h4-pack-execution.md), [cache](evidence/2026-12-07-h5-cache-intermediates.md), [spike](evidence/2026-12-07-spike-threejs-element-window.md).

**Approach:** Generalise the element pass's adapter seam into a pack-declared window-renderer contract, and make FFmpeg assembly the default render. Alternatives considered:
- **Pack whole-film renderers.** Rejected: they cannot mix engines in one film.
- **Restoring a segment planner (banodoco/astrid-dev#2294).** Rejected for now: it joins spans end to end but cannot stack layers from different engines at the same moment. The owner removed planners on 21 Oct. Its stream-copy and segment-cache ideas remain a later optimisation.
- **A shared MP4 output contract (banodoco/astrid-dev#3278).** Rejected: windows are internal intermediates, so this plan writes the intermediate contract instead.
- **Widening Plan 125 in place.** See D1.
- **Doing nothing.** Rejected: three.js stays outside assembly, Plan 125's stage 4 adds a third closed id, and Plan 11 and Plan 125 keep answering the same question separately (Plan 125 sense-check finding 10).

**Challenge:** Pending — A sense check is required: the plan changes a cross-repository contract and a user-visible flow, and exceeds five days. Next: an independent Codex (Astra) sense check of this draft and [Plan 129](../129-preview-every-renderer/plan.md), with its report in `evidence/`.

**Proof and limits:**
- The fixture film in [Completion](plan.md#completion) renders with no backend named, then re-renders after an audio-only change with every window reused.
- The editor shows the placeholder, then the captured copy, then the out-of-date state.
- Negative cases: an unowned clip type falls back to whole-film Remotion; a wrong frame count fails, naming the renderer; an ineligible pack origin is refused.
- Limits: trusted local packs only; Linux and macOS workers; software GL timing; no GPU.

**Review rounds:** Pending — The recommendation is 2 rounds in total. RS1 (at most 1) follows the contract cards PR-1 to PR-3: every later card and every future pack builds on the manifest fields, the window request and the intermediate format, so a late finding would redo PR-4 to PR-12. R (at most 1) is at the end. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: placement in a release and the owner's go.

## Owner decisions

- **D1 — Relation to Plan 125.**
  - Options:
    - (a) This plan absorbs Plan 125's EA-4 (pack adapters), and [Plan 129](../129-preview-every-renderer/plan.md) absorbs its EA-2 and EA-3 (preview proxies, transparency in browsers). Plan 125 closes after stage 1 and its reviews.
    - (b) Widen Plan 125 in place.
    - (c) Keep both and coordinate.
  - Recommendation: (a). Plan 125's goal is element adapters, and this outcome is wider: any clip type, the default render, audio and the editor. Two scoped plans read more simply than one widened one.
  - Default if not decided by Release 18 planning: (c), recorded on both plans.
- **D2 — Route for three.js.**
  - Options:
    - (a) three.js worlds are a window renderer on this contract (PR-4), and Plan 11 narrows to packaging three.js as its own pack (editor bundle, public capture host, the move out of the rendering pack) on this contract.
    - (b) Keep Plan 11's whole-film Remotion host.
  - Recommendation: (a). The spike shows the window route works with a small change. Plan 11's own scope review says the clip-type choice "opens the way to mixed timelines later".
  - Default: (a) for this plan's PR-4 only. Plan 11's text is left to its planner.
- **D3 — Content that cannot be windowed,** such as a transition or effect spanning clips owned by different renderers.
  - Options:
    - (a) Fall back to whole-film Remotion, and say why in the render result.
    - (b) Refuse, naming the clips.
  - Recommendation: (a). Nothing that renders today stops rendering.
  - Default: (a).
- **D4 — Placement.** Recommendation: Release 18, with Plan 11 and Plan 125's later stages. The default is unplaced until the owner or the Lead places it.

## Source identities

- astrid-dev main 8369f0c8c (planning base).
- astrid-agent release/17/main 84602b4d (code read).
- astrid-runtime release/17/main def73d7.
- astrid-app 8187f39.
- The spike branch `spike/threejs-element-window` (local only, not pushed), with its diff in [evidence](evidence/2026-12-07-spike-threejs-element-window.diff).

Before code work: record the release branch and this plan's branch per repository (astrid-agent, astrid-app; astrid-runtime only if PR-11 raises a flag).

## References

- Related plans:
  - [Plan 125 — Element runtime adapters](../125-element-runtime-adapters/plan.md)
  - [Plan 11 — Three.js as a pack](../11-threejs-pack/plan.md)
  - [Plan 87 — The renderer works end to end](../87-render-works/plan.md)
  - [Plan 129 — Every renderer visible in the editor](../129-preview-every-renderer/plan.md)
- Issues:
  - banodoco/astrid-dev#2294 (films assembled with FFmpeg; idea)
  - banodoco/astrid-dev#3278 (shared output contract; idea)
  - banodoco/astrid-dev#3271 (FFmpeg accepts Astrid's own output)
  - banodoco/astrid-dev#3004 (element pass)
