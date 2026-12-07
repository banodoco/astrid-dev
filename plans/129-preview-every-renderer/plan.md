# Every renderer visible in the editor

**Project:** Every renderer visible in the editor

**Goal:** Every clip shows in the editor while you work: live where the browser can draw it, and otherwise as a preview that renders itself in the background after each change.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 8–11 engineering days.

**Waiting on:** [Plan 128](../128-pack-renderers-assembled/plan.md) PR-11 and PR-12 (captured copies and the editor placeholder); owner decisions in [inputs](inputs.md#owner-decisions).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary), [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md).

## Outcome and scope

After Plan 128, a clip the browser cannot draw (a three.js world, a Python element, a future Blender clip) shows "Render to see this clip" until someone renders the film. After this plan, the editor keeps every clip visible without a manual render:

- **Live first.** A pack whose clip type can be drawn in the browser keeps registering a live preview, as pack clip types and Remotion elements do today (`extension.tsx:126-131`). The author guide says to prefer this.
- **Otherwise, a preview renders itself.** A clip without a live preview gets a background render a short moment after each change (debounced):
  - It is rendered at preview quality (reduced size, fast settings) by the same window renderer the final render uses.
  - It is captured with Plan 128's path, as a playable copy keyed by the clip's fingerprint and the preview quality.
  - A newer change cancels an older preview render of the same clip.
- **The clip shows what is happening:**
  - "Rendering preview" with progress while a preview renders.
  - The preview once ready.
  - "Out of date" with the last preview while a newer one renders.
  - The renderer's error if it fails.
- **Transparency in browsers.** Alpha previews play in Chrome (WebM VP9 alpha) and Safari (HEVC with alpha), so an overlay element previews over the video under it.

Included:
- the preview quality setting in the window request
- the background preview action
- the trigger after commits
- the clip states in the editor
- alpha playback
- the author guidance

Deferred:
- Rendering only the visible range or near the playhead. The first version previews the whole changed clip.
- Sharing preview frames with the final render. They are different qualities by design.
- Previews on hosted (remote) workers.

## Existing work and decision

This takes over Plan 125's EA-2 (preview proxies) and EA-3 (transparency in browsers) under [Plan 128](../128-pack-renderers-assembled/inputs.md#owner-decisions) D1, and keeps Plan 125's D2: "preview equals export", the same renderer and frames at a different quality.

It reuses:
- Plan 128's window contract, cache key and capture path.
- The app's existing material states, pending and stale placeholders, and the `proxy` role in `derivedFrom` (`VisualClip.tsx:202-212`, `types/index.ts:617`, `derivedAssetRegistry.ts:72`). These exist today but are not wired into the Player.
- The Runtime's task queue (`admitTask`, progress through heartbeats), to run preview renders like any other task.

Alternatives and evidence: [inputs](inputs.md#planning-evidence).

## Sequence and readiness

1. Preview quality in the window request (PV-1).
2. The preview action and its trigger (PV-2, PV-3).
3. The clip states in the editor (PV-4), then alpha playback (PV-5).
4. The author guidance and wording (PV-6), then the fixture proof (PV-7).

Cards are in [tasks.md](tasks.md). This plan starts after Plan 128 PR-12 lands. Planning authorizes no run.

## Interfaces and handoff

**Consumes:**
- Plan 128's `window-renderer` contract.
- Its captured-copy relation (`derived_from`, role `proxy`, with the clip fingerprint).
- Its editor placeholder.

**Produces:**
- A `quality: preview` window request.
- A `rendering` pack action that renders preview windows for a timeline revision.
- An app trigger after commits.
- The clip states in the Player.
- Alpha preview formats per browser.

## Completion

On the fixture timeline from Plan 128, with no manual render:
- **After a change to the world's parameters,** the world clip shows "Rendering preview" with progress, then plays the new preview within the preview-quality render time.
- **During two quick successive edits,** only the second preview completes, because the first is cancelled.
- **A Python alpha element** previews over the video beneath it in Chrome and in Safari.
- **A clip type with a live preview** never starts a background render.

Negative case: a failing preview shows the renderer's error on the clip and leaves the last good preview marked out of date.

Limits: local workers only; the preview's speed depends on the engine (software GL is slow).
