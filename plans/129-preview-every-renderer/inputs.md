# Inputs — Every renderer visible in the editor

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner set the direction on 7 Dec 2026 in a Claude Code session:
- Show things natively in the browser where possible, as Remotion does.
- For things that can't be shown natively, render a preview version every time they change.
- Until then, Plan 128 tells the user to render the clip and shows the captured render.

The end state and the decisions below are not yet accepted. Next: the owner reviews this draft and the sense check.

**Prior art:**
- **The editor is a single Remotion Player** (`RemotionPreview.tsx:737`) that draws every clip live.
- **Pack clip types preview live without app code** (`extension.tsx:126-131`, gated by `extensionReleaseControls.ts`).
- **Python elements are catalog-blocked for preview** (astrid-agent `astrid/core/element/catalog.py:278-285`, whose comment says "a rendered proxy is the later stage").
- **Pieces exist in the app but are not wired into the Player:**
  - material states with pending and stale placeholders (`VisualClip.tsx:202-212`)
  - the `proxy` role in `derivedFrom` (`types/index.ts:617`)
  - `buildDerivedProxyAssetEntry`, which has no caller (`derivedAssetRegistry.ts:72`)
- **The Runtime serves single-frame source thumbnails as derived media relations, but no proxy route** (astrid-runtime `server.py:1354-1375`).
- **Plan 125's EA-2 and EA-3 planned this for Python elements** (quality: preview, runtime cache, cancel superseded, Chrome and Safari alpha). They are not started.

  Details: [Plan 128 evidence](../128-pack-renderers-assembled/evidence/).

**Approach:** Use Plan 128's window contract and capture path at preview quality, triggered after commits, and reuse the app's material states. Alternatives considered:
- **Draw everything live in the browser.** Rejected: Python, Blender and GPU engines cannot run there.
- **Render previews on demand when the playhead reaches the clip.** Rejected for the first version: there is a visible wait at play time.
- **Share frames with the final render.** Rejected: the qualities differ, and the keys are kept apart on purpose.

**Challenge:** Pending — A sense check is required: this is a user-visible flow across repositories. Next: the same Codex (Astra) sense check as Plan 128, with its report in `evidence/`.

**Proof and limits:**
- The fixture flow in [Completion](plan.md#completion), on Linux with headless Chromium.
- Safari alpha belongs to the release's macOS qualification row.
- Limits: local workers only; preview latency depends on the engine.

**Review rounds:** Pending — The recommendation is 1 round at the end. No review stop: the load-bearing contract is Plan 128's, which already has RS1. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: placement and the owner's go.

## Owner decisions

- **D1 — Who triggers preview renders.**
  - Options:
    - (a) The app, after a commit, admits a preview task.
    - (b) The Runtime admits it on every accepted commit.
    - (c) The agent's host watches for commits.
  - Recommendation: (a). The Runtime does not have to learn about renderers, and other clients (CLI scripts) do not start previews they will not show.
  - Default: (a).
- **D2 — How much to preview.**
  - Options:
    - (a) The whole changed clip.
    - (b) Only the window near the playhead.
  - Recommendation: (a) first. It is simpler and needs no seek logic.
  - Default: (a).
- **D3 — Placement.** Recommendation: Release 18, after Plan 128's phase 3. The default is unplaced until the owner or the Lead places it.

## Source identities

- astrid-dev main 8369f0c8c.
- astrid-app 8187f39.
- astrid-agent release/17/main 84602b4d.
- astrid-runtime release/17/main def73d7.

Before code work: record the release branch and this plan's branch per repository.

## References

- [Plan 128 — Pack renderers, assembled by FFmpeg](../128-pack-renderers-assembled/plan.md)
- [Plan 125 — Element runtime adapters](../125-element-runtime-adapters/plan.md), EA-2 and EA-3
- [Plan 69 — Project elements](../69-project-elements/plan.md)
- [Plan 78 — Live custom element editing](../78-live-custom-element-editing/plan.md)
