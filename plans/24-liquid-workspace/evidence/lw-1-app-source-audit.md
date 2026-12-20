# LW-1 — Real editor mounting, layout, state and gesture constraints

**Task:** Plan 24 `LW-1` — "Inspect actual layout, state, gesture and mounting constraints of the real editor views" (route `N`, depends on nothing).
**Scope:** `astrid-app` `src/tools/video-editor/` real editor views.
**Focused proof:** pinned App source and real reproduction notes.
**Pinned source:** `banodoco/astrid-app` @ `857acedc05305576a2d998579e697004e46068ee` (the `release/19/main` cut named in the lane ruling). Every line reference below is against that SHA; the App repo was **not** cloned on this host, files were read read-only via the GitHub contents API at that ref (`gh api repos/banodoco/astrid-app/contents/<path>?ref=857acedc... -H "Accept: application/vnd.github.raw"`). This is a static audit: no build, no browser run, no render.

This note grounds LW-2 (the persistent mounted portal/slot registry and the versioned component definition/instance contract) and the two End-artist UX fixes in `plan.md`. It records what the shell does **today**, so LW-2 replaces it rather than guessing.

## 1. The shell owns exactly one portal host and one slot — one preview player per shell

`src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.tsx`:

- `:108-117` — one `hostNode` is created **once** per hook instance via the `useState` initializer (`document.createElement('div')`, `style.display = 'contents'`). It is stable for the life of the shell; it is not re-created per render.
- `:119-121` — `slotRef` is a `RefCallback<HTMLDivElement>` writing a **single** `slotNode`. One hook, one slot.
- `:123-135` — a `useLayoutEffect` appends `hostNode` into `slotNode` if it is not already a child, and removes it on cleanup. Re-parenting happens by DOM move, not by unmount.
- `:137-172` — `createPortal(<RemotionPreview/>, hostNode)`, keyed `${projectId}:${timelineId}:${previewSource}`. The inline comment (`:144-145`) states the contract explicitly: *"Only a content scope change replaces the player. Moving its host between layout slots retains playback and the player-owned DOM."*
- `:174-179` — returns `{ slotRef, portal, hasConfig, placementFindings }`.

The shell consumes this exactly once and keeps the portal outside the layout branches — `src/tools/video-editor/components/TimelineEditorShellCore.tsx`:

- `:555` — `const previewSurface = useVideoEditorPreviewSurface({ compact: condensed, touchChrome });`
- `:556-558` — *"The shell owns the portal outside the changing layout branches. Panels only provide slots, so moving the host preserves the mounted player."* → `previewPanelSurface = { ...previewSurface, portal: null }` (the panel-facing surface carries only `slotRef`).
- `:949` — `const previewPortal = previewSurface.portal;` (rendered once at shell scope).
- `:1103` — the panel's single mount point: `<div ref={previewSurface.slotRef} data-testid="video-editor-preview-surface" .../>`.

**Constraint for LW-2.** The current shape is *one host node + one slot + one portal*. Side-by-side players and per-panel Full Screen need exactly this mechanism generalised to **N named slots**, each owning a stable host node that is never unmounted on a layout move (owner amendment 3). The existing "shell owns the portal, panel provides the slot" split (`:556-558`) is the precedent to keep, not a thing to redesign.

## 2. One player handle and one container per timeline store

`src/tools/video-editor/hooks/timelineStore.ts`:

- `:427-429` — store initial state has `currentTime: 0`, `previewRef: createNullableRef<PreviewHandle>()`, `playerContainerRef: createNullableRef<HTMLDivElement>()`. These are **single refs owned by the store**, one preview handle and one container for the whole store.
- `:76-77, :797-798, :813-814` — `previewRef`/`playerContainerRef` are re-exported through the playback selector.

`useVideoEditorPreviewSurface.tsx:96-106` reads `currentTime`, `previewRef`, `playerContainerRef`, `onPreviewTimeUpdate` from `useTimelinePlaybackSelector(...)` and feeds them into the single `<RemotionPreview/>`.

**Constraint for LW-2.** Per-player surface ownership (owner amendment 6) must move `previewRef`/`playerContainerRef` (and playback time routing) off the store singleton onto **per-panel handles**. Until that changes, two `<video>` players cannot each own a decoder and an active gesture.

## 3. Timeline view state is one snapshot per provider and is disposed on canvas unmount

`src/tools/video-editor/lib/timeline-view-store.ts`:

- `:1-12` — header states the contract: *"The runtime assembly owns ONE store per provider mount and injects it as `ctx.creative.timelineView`."* The write surface (`publish`) is host-only and never appears on the SDK type, so extensions cannot mutate view state.
- `:21-32` — `createEmptyTimelineViewSnapshot()` → `{ playhead, selection, viewport: null, geometry: null, surfaceMounted: false }`.
- `:49-92` — `createTimelineViewStore()`: immutable, reference-stable snapshots; `publish(next)` merges a partial snapshot and replaces it with a fresh frozen object; `dispose()` clears listeners and resets.

`src/tools/video-editor/components/TimelineEditor/TimelineCanvas.tsx`:

- `:479-488` — on unmount the canvas disposes `overlayStores.viewport` and `overlayStores.playhead` and calls `timelineViewStore.publish({ surfaceMounted: false, viewport: null, geometry: null })`. The comment: *"The timeline surface is gone: extensions reading the provider-owned store must observe surfaceMounted=false instead of stale layout."*

**Constraint for LW-2.** `viewport`/`geometry`/`surfaceMounted` are **one-per-provider**. Two live players (or a moved timeline) need per-surface entries — or at minimum a keyspace keyed by panel id — otherwise a move or a Full Screen falsely reports the whole surface unmounted (the exact "loses layout state on move" failure the plan forbids).

## 4. Full Screen today is a single-element native/window mode, not hide-siblings

`src/tools/video-editor/components/PreviewPanel/usePreviewFullscreen.ts`:

- `:3-11` — `PreviewFullscreenMode = 'off' | 'native' | 'window'`; `PREVIEW_FULLSCREEN_ATTRIBUTE = 'data-preview-fullscreen'` marks the fullscreen preview and *"editor shortcuts stand aside while it is there"*.
- `:20-42` — resolves the fullscreen element and `isPreviewFullscreenActive()` queries `[data-preview-fullscreen]`.
- `:44-73` — `usePreviewFullscreen(containerRef)` operates on **one** `containerRef`; `enter`/`exit`/`toggle` drive the browser Fullscreen API (or a window cover where the API is unavailable).

**Constraint for LW-3 (and the End-artist fix).** "Take a panel full screen" today is native/window fullscreen of a single element. Owner amendment 2/7 requires it to become *"hide every sibling panel"* with `Esc` restore-only-what-it-hid, and requires the `TimelineEditorShellToolbar` **"Maximize timeline" toggle to be replaced** rather than shipped beside it (`plan.md` §End-artist UX fix 2, `usePreviewFullscreen.ts`, `VideoEditorRightPanelDock.tsx:167`). Two overlapping full-screen controls is the concrete thing to collapse into one.

## 5. Agent editor context carries no panel focus or time

`src/tools/video-editor/contexts/VideoEditorProvider.tsx:1078-1091` — the registered `editorContext` is `{ tool, projectId, projectSlug, timelineId, timelineName, timelineSummary, elementContext, elementOperationAdapter, liveSceneOperationPort, deepLink }`. There is **no `currentTime`, `fps` or `focusedPanelId`**.

**Constraint for the End-artist fix 3.** *"cut here"* / *"fullscreen that"* cannot yet resolve to the focused panel because focus is not in the context. This is a real, unstarted gap, not a wiring detail.

## 6. Layout topology and mounting constraints (where slots come from)

`src/tools/video-editor/components/TimelineEditorShellCore.tsx:952-960` — the shell root is a flex column (`relative flex h-full w-full min-h-0 min-w-0 max-w-full flex-col overflow-hidden`), with `mobileSinglePane` padding branches (`:959-960`) and an instance-scope activation wrapper (`data-video-editor-instance`, `onFocusCapture={activateInstance}`, `onPointerDownCapture` focus routing at `:952-958`). Layout collapses to a single pane on small viewports (`condensed`, `:555`) and can switch branches without remounting the shell.

`src/tools/video-editor/components/useVideoEditorShellSlots.tsx` — every hostable extension slot (`headerSlot`, `toolbarSlot`, `inspectorPanelSlot`, `leftPanelSlot`, `rightPanelSlot`, `stagePanelSlot`, `timelineFooterSlot`, `statusBarSlot`, `codePanelSlot`, `writingPanelSlot`, `dialogsSlot`) is resolved here, and each registered renderer is wrapped in `HostContributionErrorBoundary` keyed to the owning extension (`:8-23`).

**Constraint for LW-2/LW-4.** Slots are React-tree positions resolved per render; a host node moved between them must survive a branch change (condensed/expanded, single-pane/multi-pane). The error-boundary-per-contribution wrapper (`:8-23`) is the existing containment mechanism LW-4's "failed mounts and restoration" proof should reuse rather than invent a second one.

## 7. What LW-2 must therefore change (derived, not implemented here)

1. **N named slots**: replace the single `hostNode`/`slotRef` (`useVideoEditorPreviewSurface.tsx:108-121`) with a registry of named slots each owning a persistent host node; expose `slotRef(name)` and `portalFor(name)`.
2. **Per-panel player handles**: move `previewRef`/`playerContainerRef` off the store singleton (`timelineStore.ts:427-429`) to per-panel handles so two or more `<video>` decoders and gestures coexist.
3. **`hidden` vs `removed` as the only lifecycle**: `hidden` = keep the host node mounted, hide and **auto-pause** (plan amendment 7); `removed` = unmount and release. No third detached/remounted state.
4. **Per-surface view state**: key `viewport`/`geometry`/`surfaceMounted` (`timeline-view-store.ts:21-32,65-86`) by panel so a move/Full Screen never publishes a global `surfaceMounted:false` (`TimelineCanvas.tsx:479-488`).
5. **One Full Screen**: retire the element-level native/window path and the toolbar "Maximize timeline" toggle in favour of a single hide-siblings operation returning restore-only-what-it-hid (`usePreviewFullscreen.ts:3-73`).
6. **Focus/time in context**: add `focusedPanelId`, `currentTime`, `fps` to `editorContext` (`VideoEditorProvider.tsx:1078-1091`) so conversational layout resolves to the focused panel.

## Verification notes / limits

- **Read-only static audit.** No App checkout, build or browser run on this host; findings are line-cited against App `857acedc`. LW-2's proof ("two or more live `<video>` players keep decoders and gestures across moves") still requires a real browser/editor run — this note does not substitute for it.
- **Line drift.** `plan.md` amendment 6 cites `TimelineEditorShellCore.tsx:557-558,939-949`; at `857acedc` the portal ownership is `:555-558` and `previewPortal` is `:949`, consistent with that amendment. No contradiction found between amendment 6 and the pinned source.
