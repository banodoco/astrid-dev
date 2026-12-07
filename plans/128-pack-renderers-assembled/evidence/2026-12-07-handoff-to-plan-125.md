# Handoff to Plan 125 EA-2 and EA-3 — automatic previews

Written 7 Dec 2026 while planning [Plan 128](../plan.md). The owner accepted D1 (a) on 7 Dec 2026: Plan 125 keeps EA-2 (preview proxies) and EA-3 (transparency in browsers), and they build on Plan 128's single-clip render (CR-4) and its copy contract (CR-2). A separate draft plan, "Every renderer visible in the editor" (129), was written and then withdrawn in favour of this handoff. This note keeps what that draft and the [sense check](2026-12-07-sense-check.md) learned, for EA-2's manager to weigh.

## The owner's direction

"Ideally we should try to get stuff to actually just show natively in the browser, like Remotion can. For stuff that can't ... we just render a version of that in preview mode ... every time it's changed." Until then, Plan 128 shows "Render to see this clip" and plays the rendered copy.

## What EA-2 can reuse from Plan 128

- The clip render: `astrid timelines render --clip <id>`, one clip alone through its owning renderer, returning an existing copy when the render identity matches.
- The copy contract from CR-2: how a copy is stored and found by timeline, clip id and render identity, and how the app learns the current identity.
- The editor states from CR-5: live, current copy, out of date, never rendered, in progress, failed.

EA-2 then mostly adds a trigger, preview quality and limits. Its planned move of the window cache to the runtime data root with eviction stays in EA-2.

## Findings for EA-2 and EA-3 to weigh

From the sense check, run on the withdrawn draft (numbers refer to the report):

- **13 — Eviction can race with assembly.** An LRU must not delete a window FFmpeg is reading: pin windows per attempt, validate cache hits, make concurrent misses safe, and check the cache override through the real launcher (the spike saw it missing in the child process). Bound preview copies separately from scratch windows.
- **16 — One task unit.** Pick one task per clip and render identity, using existing admission and cancellation. Accept a result as current only if its identity still matches the clip; cancellation can arrive too late. Heartbeat progress has `phase`, `percent`, `current` and `total` but no clip id (astrid-runtime `service.py:10704`).
- **17 — What triggers a preview.** Not only app commits: opening a timeline with missing previews, undo and redo, another client moving the head, and asset, theme, renderer or canvas changes. Scope timers and tasks to the open project and timeline; say what happens on project switch, reconnect and worker restart.
- **18 — Consent and resources.** A commit authorizes an edit, not running pack code. Consider an editor setting to enable automatic previews, the existing local capability and storage admission, bounded concurrency, coalescing to the latest edit, and a preview budget, with the manual render always available.
- **19 — Preview quality and browsers.** A smaller canvas can change layout, line breaks and 3D framing; keep the render geometry and scale the output. Prove alpha decode and compositing in each claimed browser, and name the Safari HEVC-alpha encoder and its qualification owner before promising Safari.

## Choices the withdrawn draft recommended

- The app triggers previews after a commit, debounced (2 s), rather than the Runtime or the agent's host, so the Runtime need not learn about renderers.
- Preview the whole changed clip first; rendering only near the playhead can come later.
- Never start a background render for a clip type that has a live browser preview.
