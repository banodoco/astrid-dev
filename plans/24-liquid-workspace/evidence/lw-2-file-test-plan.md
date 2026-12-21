# LW-2 — exact file and test plan

**Task:** Plan 24 `LW-2` — "Persistent mounted portal/slot registry with per-player surface ownership, plus the versioned component definition/instance and adaptive size protocol" (route `X`, depends on `LW-1`).
**Scope:** `astrid-app` panel registry, component definition/instance and adaptive size protocol.
**Focused proof:** stable identities and minimum/compact/expanded behaviour; two or more live `<video>` players keep decoders and gestures across moves; `hidden` (live instance kept) vs `removed` (instance destroyed) is the only lifecycle.
**Pinned source:** `banodoco/astrid-app` `857acedc05305576a2d998579e697004e46068ee` (branch `release/19/plan-24`, cut from the `release/19/main` ruling). Every citation below is against that SHA, read from a real clone at that commit (`.git/HEAD` = `ref: refs/heads/release/19/plan-24`, `.git/refs/heads/release/19/plan-24` = `857acedc05305576a2d998579e697004e46068ee`).
**Nature of this document:** read-only static plan. The App was **not** built and **not** run for it: no `node_modules`, no vitest run, no browser. It exists so `LW-2` execution is mechanical; it does not itself satisfy `LW-2`'s proof (see [§9](#9-what-only-a-real-run-can-settle)).

This supersedes nothing in [`plan.md`](../plan.md). Where `plan.md`'s [Owner amendments](../plan.md#owner-amendments-19-dec-2026) differ from the looser box-model wording, the amendments win, and this plan follows them.

## 0. Ground truth LW-2 replaces

| Fact | Evidence |
| --- | --- |
| One hook instance = one `hostNode` + one `slotNode` + one portal | `src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.tsx:108` (`slotNode` state), `:109-116` (`hostNode`, created once, `display:contents`), `:119-121` (single `slotRef`), `:123-135` (append/remove `useLayoutEffect`), `:137-172` (`createPortal` into `hostNode`), `:174-179` (return) |
| The singleton moves between slots by DOM move, not remount | `useVideoEditorPreviewSurface.tsx:144-145` — *"Only a content scope change replaces the player. Moving its host between layout slots retains playback and the player-owned DOM."*; portal key `:146` = `projectId:timelineId:previewSource` |
| The shell consumes the singleton once and hoists the portal out of the layout branches | `src/tools/video-editor/components/TimelineEditorShellCore.tsx:555` (`previewSurface`), `:558` (`previewPanelSurface = {...previewSurface, portal: null}`), `:949` (`previewPortal`), `:1191` (rendered at shell scope), slot at `:1103` |
| One `previewRef` + one `playerContainerRef`, owned by the store singleton | `src/tools/video-editor/hooks/timelineStore.ts:425` (`createInitialPlaybackSlice`), `:428-429` (both refs); adapters `:76-77`; selectors `:797-798`, `:813-814` |
| Timeline view state is one snapshot per provider; canvas unmount publishes a **global** `surfaceMounted:false` | `src/tools/video-editor/lib/timeline-view-store.ts:21-31` (`createEmptyTimelineViewSnapshot`), `:34-40` (`publish`/`dispose`); `src/tools/video-editor/components/TimelineEditor/TimelineCanvas.tsx:478-488` (dispose + publish) |
| **The precedent already exists** for extension panels: one DOM node per panel for its life, moved not recreated, `hidden` = mounted-but-invisible, removal ends the lifetime | `src/tools/video-editor/runtime/ExtensionPanelHost.tsx:24-32` (`placePanelNode`, `moveBefore` else `appendChild`), `:39` (*"Include registered panels even while hidden. Removal ends their lifetime."*) |
| Full Screen today is **two** mechanisms | Element-level native/window fullscreen `src/tools/video-editor/components/PreviewPanel/usePreviewFullscreen.ts:3-11,20-42,44-73`; in-shell frame `src/tools/video-editor/runtime/PanelFullscreenFrame.tsx:88-96`; plus the `TimelineEditorShellToolbar` "Maximize timeline" toggle |
| No `hidden`/`removed` panel lifecycle vocabulary exists yet | `plan.md` amendment 1 defines it; the source has no `panelLifecycle`/`PanelLifecycle` type |
| Previews are Remotion `@remotion/media`, not plain `<video>` | `src/tools/video-editor/compositions/ReadinessVideo.tsx:21-61`, `VisualClip.tsx:311-315`; the container is owned by `RemotionPreview.tsx` |

## 1. Item 1 — a registry of N named slots

### 1.1 New module — the registry (proposed `src/tools/video-editor/runtime/panelSlotRegistry.ts`)

Framework-free factory, same shape as the existing `lib/timeline-view-store.ts:49-92` store (immutable, reference-stable snapshots for `useSyncExternalStore`). It is the **panel-instance identity record**: host node, slot, lifecycle, and the per-panel player handles of §2.

```ts
import type { RefCallback, RefObject } from 'react';

/** The only two panel states (amendment 1). No detached/remounted third state. */
export type PanelLifecycle = 'hidden' | 'removed';

export interface PanelSlotSnapshot {
  readonly panelId: string;
  readonly lifecycle: PanelLifecycle;
  /** Stable for the entry's life; created on first access; never replaced. */
  readonly hostNode: HTMLDivElement | null;
  /** The layout mount point currently holding hostNode, if attached. */
  readonly slotNode: HTMLDivElement | null;
  /** True while hostNode is attached to a slot. */
  readonly mounted: boolean;
}

/** One stackless prior-layout snapshot (amendment 8; consumed by LW-3). */
export interface PanelLayoutSnapshot {
  readonly entries: readonly { panelId: string; lifecycle: PanelLifecycle; order: number }[];
}

export interface PanelSlotRegistryApi {
  register(panelId: string, options?: { role?: string }): void;
  unregister(panelId: string): void;              // teardown only; never a layout move
  panelIds(): readonly string[];
  has(panelId: string): boolean;
  /** Persistent per-panel player handles (replaces the store singleton, §2). */
  previewRef(panelId: string): RefObject<PreviewHandle>;
  playerContainerRef(panelId: string): RefObject<HTMLDivElement>;
  /** The panel's persistent host node (`display:contents`), created on first call. */
  hostNode(panelId: string): HTMLDivElement | null;
  /** React ref callback for the panel's layout slot; re-parents by DOM move. */
  slotRef(panelId: string): RefCallback<HTMLDivElement>;
  lifecycleOf(panelId: string): PanelLifecycle;
  /** `hidden` keeps hostNode attached; `removed` detaches it and drops the entry. */
  setLifecycle(panelId: string, lifecycle: PanelLifecycle): void;
  subscribe(listener: () => void): () => void;
  getSnapshot(): { readonly panels: readonly PanelSlotSnapshot[] };
  capturePriorLayout(): PanelLayoutSnapshot;
  restorePriorLayout(): void;                     // amendment 8: one step, stackless
  dispose(): void;
}

export function createPanelSlotRegistry(): PanelSlotRegistryApi;
/** Moved verbatim from `runtime/ExtensionPanelHost.tsx:24-32` so there is ONE move primitive. */
export function placePanelNode(node: Node, parent: Node): void;
export const PANEL_PREVIEW_MAIN = 'preview:main';
export const PANEL_TIMELINE = 'timeline:main';
```

Invariants the implementation must hold:
- `hostNode(panelId)` mirrors `useVideoEditorPreviewSurface.tsx:114-116` exactly: `document.createElement('div')`, `style.display = 'contents'`, created **once** per panel id.
- `slotRef(panelId)` performs today's append (`:128-129`) through `placePanelNode`. It must never be a React `key`/remount path.
- `setLifecycle(id, 'removed')` detaches (`hostNode.remove()`) and drops the entry; `setLifecycle(id, 'hidden')` keeps the node attached. Those are the only two transitions.
- Snapshot is frozen and reference-stable between changes (mirror `lib/timeline-view-store.ts:63-86`).
- **Layouts stay App-local (Move C):** the registry is created by the shell, not by the runtime assembly that owns `timelineViewStore` — it must not join the provider-owned store.

### 1.2 New React surface (proposed `runtime/PanelRegistryProvider.tsx`)

```tsx
export function PanelRegistryProvider(props: { registry: PanelSlotRegistryApi; children: ReactNode }): ReactNode;
export function usePanelRegistry(): PanelSlotRegistryApi;
export function useOptionalPanelRegistry(): PanelSlotRegistryApi | null;
/** Panel side: its mount point + live lifecycle (re-renders on lifecycle change). */
export function usePanelSlot(panelId: string): {
  slotRef: RefCallback<HTMLDivElement>;
  lifecycle: PanelLifecycle;
  hidden: boolean;                                  // lifecycle === 'hidden'
  removed: boolean;                                 // lifecycle === 'removed'
  previewRef: RefObject<PreviewHandle>;             // per-panel (§2)
  playerContainerRef: RefObject<HTMLDivElement>;    // per-panel (§2)
};
export function usePanelIds(): readonly string[];
```

### 1.3 New shell-scope host (proposed `runtime/PreviewPanelHost.tsx`)

Keeps "shell owns the portal": it renders `surface.portal` and its call site is **outside** every layout branch (today `TimelineEditorShellCore.tsx:1191`).

```tsx
export function PreviewPanelHost(props: { panelId: string; compact?: boolean; touchChrome?: boolean }): ReactNode;
// const surface = useVideoEditorPreviewSurface({ panelId, compact, touchChrome });
// useEffect(() => { if (lifecycle === 'hidden') surface.previewRef.current?.pause(); }, [lifecycle]);  // amendment 7
// return surface.portal;   // null when lifecycle === 'removed' → React unmounts
```

### 1.4 Changed files

| File | Change |
| --- | --- |
| `components/PreviewPanel/useVideoEditorPreviewSurface.tsx` | Add a `panelId` option; the returned surface gains `panelId`, `lifecycle`, `setLifecycle`, `hidden`. **Delete** the local `slotNode` (`:108`), `hostNode` (`:109-116`), local `slotRef` (`:119-121`) and the append/remove effect (`:123-135`); take `slotRef`/`hostNode` from `usePanelSlot(panelId)` and `previewRef`/`playerContainerRef` from the registry (`:98-106`). Keep the portal key (`:146`) and rewrite the contract comment (`:144-145`) to name the registry. Return `portal: null` iff `lifecycle === 'removed'`. |
| `components/PreviewPanel/PreviewPanel.tsx` | `surface` prop (`:15-23`) gains `panelId`; drop the store playback selector (`:73-78`) for `usePanelSlot(panelId)`; the slot wrapper (`:169-174`) gains `hidden={surface.hidden}` + `style={{ display: surface.hidden ? 'none' : undefined }}` + `data-panel-lifecycle={surface.lifecycle}`; `playerContainerRef` handed to `OverlayEditor` (`:181`) becomes the per-panel ref. |
| `components/TimelineEditorShellCore.tsx` | `:555` becomes `createPanelSlotRegistry()` + `<PanelRegistryProvider>`; **delete** `previewPanelSurface` (`:558`); `:949`/`:1191` become `panelIds.map((id) => <PreviewPanelHost key={id} panelId={id} compact={condensed} touchChrome={touchChrome} />)`; pass `panelId={PANEL_PREVIEW_MAIN}` at `:1010`, `:1103`, `:1149`. |
| `runtime/ExtensionPanelHost.tsx` | Delete the local `placePanelNode` (`:24-32`); import it from the registry module. Its `hidden`-keeps-mounted comment (`:39`) becomes the shared citation. |
| `components/useVideoEditorShellSlots.tsx` | **No API change.** Its slots are React-tree positions (`:8-23`); host-node re-parenting through `placePanelNode` is what makes a branch change safe. It consumes no `slotRef`. |

## 2. Item 2 — per-panel player handles

| Symbol | Evidence | Change |
| --- | --- | --- |
| `TimelineMutableAdapters.previewRef` / `.playerContainerRef` | `hooks/timelineStore.ts:76-77` | **Deleted** |
| initial playback slice refs | `hooks/timelineStore.ts:428-429` | **Deleted**; add `focusedPanelId: string \| null` |
| adapter selections | `hooks/timelineStore.ts:797-798`, `:813-814` | Drop both fields |
| `TimelinePlaybackContextValue.previewRef` / `.playerContainerRef` | `hooks/useTimelineState.types.ts:280-285` | **Replaced** by `focusedPanelId: string \| null` |
| `useTimelinePlaybackContextValue` | `hooks/useTimelineState.ts:581-598` | Drop the refs; add `focusedPanelId` |
| `UseTimelinePlaybackResult.previewRef` / `.playerContainerRef` | `hooks/useTimelinePlayback.ts:9-24,32,47-48` | **Deleted**; hook keeps `currentTime`, `setCurrentTime`, `onPreviewTimeUpdate`, `onCursorDrag`, `onClickTimeArea`, `formatTime`, `timelineRef` |
| `useTimelineSync` options | `hooks/useTimelineSync.ts:5-15,46,54` | The preview handle ref is passed **as an argument**, never read from the store |
| Extension render context | `runtime/useVideoEditorRenderContext.ts:36-58` → `runtime/extensionSurface.ts:71` | The `playback` slice no longer carries player refs |

New accessors:

```ts
/** hooks/useFocusedPreviewHandle.ts (NEW) */
export function useFocusedPreviewHandle(): {
  panelId: string | null;
  previewRef: RefObject<PreviewHandle>;
  playerContainerRef: RefObject<HTMLDivElement>;
} | null;

/** runtime/PanelRegistryProvider.tsx */
export function usePanelPlayerHandles(panelId: string): {
  previewRef: RefObject<PreviewHandle>;
  playerContainerRef: RefObject<HTMLDivElement>;
};
```

Playback routing: one timeline playhead is kept (`currentTime` + `onPreviewTimeUpdate` stay on the slice), but its **source** becomes the focused panel. `PreviewPanel`'s `onTimeUpdate`/`onPreviewTimeUpdate` (`useVideoEditorPreviewSurface.tsx:152-153`) is gated on `focusedPanelId === panelId`. Whole-player commands (`TimelineEditorShellCore.tsx:113,411-413`; `browser/hooks.tsx:237-246`) resolve through `useFocusedPreviewHandle()`.

## 3. Item 3 — `hidden` (mounted) vs `removed` (destroyed) is the only lifecycle

| Lifecycle | Where it maps to CSS/attribute | Where unmount happens |
| --- | --- | --- |
| `hidden` | The slot wrapper carrying `ref={slotRef(panelId)}` (today `PreviewPanel.tsx:169-174`, `TimelineEditorShellCore.tsx:1103`) gets `hidden` + `style={{display:'none'}}` + `data-panel-lifecycle="hidden"`. The host node **stays attached** (the registry keeps it) and the portal **stays rendered** — the `removed` gate at `useVideoEditorPreviewSurface.tsx:137-140` must **not** include `hidden`. Auto-pause via the `PreviewPanelHost` effect (amendment 7). | Never. |
| `removed` | — | `setLifecycle(id,'removed')` detaches `hostNode`; `useVideoEditorPreviewSurface` returns `portal: null`, so React unmounts `<RemotionPreview>` and its decoders; `PreviewPanel` renders nothing for that panel. |

No third state: a layout move only re-parents (`placePanelNode`), never unmounts; the portal key (`:146`) still changes **only** on `projectId:timelineId:previewSource`.

## 4. Item 4 — per-surface view state keyed by panel id

| File | Change |
| --- | --- |
| `src/sdk/video/timeline/viewState.ts:30-59` (SDK public contract) | Add `TimelineSurfaceView { panelId; viewport; geometry; surfaceMounted }`; `TimelineViewSnapshot` gains `surfaces: Readonly<Record<string, TimelineSurfaceView>>` and `focusedPanelId: string \| null`. Keep `viewport`/`geometry`/`surfaceMounted` as a **derived projection of the focused surface** (`null`/`false` when none) so existing readers keep compiling. |
| `lib/timeline-view-store.ts` | `createEmptyTimelineViewSnapshot()` (`:21-31`) gains `surfaces: Object.freeze({})` and `focusedPanelId: null`. Add `publishSurface(panelId, patch): void` to `TimelineViewStoreApi` (`:34-40`); `publish` (`:65-86`) recomputes the flat projection. |
| `components/TimelineEditor/TimelineCanvas.tsx` | Add a `panelId` prop (default `PANEL_TIMELINE`). `:478-488` disposal → `publishSurface(panelId, { surfaceMounted: false, viewport: null, geometry: null })`; `:834-838` → `publishSurface(panelId, { viewport, geometry, surfaceMounted: true })`; `:1343-1347` → `publishSurface(panelId, { viewport })`. Selection (`:805-810`) and playhead (`:1127-1130`) stay provider-wide. |
| Panel registry / `PreviewPanel` | A `hidden`/`removed` player must **not** publish a global `surfaceMounted:false`; only its own entry clears. Two live players ⇒ two `surfaces[*]` entries. |

## 5. Migration table (caller → new call)

| Caller | Today | New call |
| --- | --- | --- |
| `useVideoEditorPreviewSurface.tsx:98-106` | store `previewRef`/`playerContainerRef` | `usePanelPlayerHandles(panelId)` |
| `useVideoEditorPreviewSurface.tsx:108-117` | local `hostNode` | `registry.hostNode(panelId)` |
| `useVideoEditorPreviewSurface.tsx:119-121,123-135` | local `slotRef` + append/remove | `registry.slotRef(panelId)` (+ `placePanelNode`) |
| `useVideoEditorPreviewSurface.tsx:142-157` | `createPortal(…, hostNode)` | unchanged call, registry host node; `null` when `removed` |
| `PreviewPanel.tsx:73-78` | store playback selector | `usePanelSlot(panelId)` |
| `PreviewPanel.tsx:170` | `ref={surface.slotRef}` | `ref={slotRef}` + `hidden`/`data-panel-lifecycle` wrapper |
| `PreviewPanel.tsx:181` | store `playerContainerRef` | per-panel `playerContainerRef` |
| `TimelineEditorShellCore.tsx:555` | single surface call | `createPanelSlotRegistry()` + `<PanelRegistryProvider>` |
| `TimelineEditorShellCore.tsx:558` | `previewPanelSurface` | **deleted**; `panelId` passed |
| `TimelineEditorShellCore.tsx:949,1191` | `{previewPortal}` | `panelIds.map(<PreviewPanelHost panelId=… />)` |
| `TimelineEditorShellCore.tsx:1010,1103,1149` | `surface={previewPanelSurface}` / `previewSurface.slotRef` | `panelId={PANEL_PREVIEW_MAIN}` |
| `TimelineEditorShellCore.tsx:102,113,278,411-413` | store `previewRef` (slider + shortcuts) | `useFocusedPreviewHandle()` |
| `TimelineCanvas.tsx:420` | `useTimelineMutableAdapters().previewRef` | `panelId` prop + `usePanelPlayerHandles(panelId)` |
| `TimelineCanvas.tsx:478-488` | `publish({surfaceMounted:false,…})` | `publishSurface(panelId, {…})` |
| `TimelineCanvas.tsx:834-838,1343-1347` | `publish({viewport,…})` | `publishSurface(panelId, {…})` |
| `CompactPreview.tsx:39,84,88,98` | store refs | own refs, or `usePanelPlayerHandles('compact:main')` |
| `AstridTimelineEditor.tsx:132,138` | `useTimelinePlaybackContextSafe()?.previewRef` | `useFocusedPreviewHandle()` |
| `PropertiesPanel/TimelineOutlinePanel.tsx:60,69` | store `previewRef` | `useFocusedPreviewHandle()` |
| `hooks/timelineStore.ts:76-77,428-429,797-798,813-814` | store refs | **deleted** |
| `hooks/useTimelinePlayback.ts:11-12,22-23,32,47-48` | hook-created refs | **deleted** |
| `hooks/useTimelineSync.ts:7,15,46,54` | ref read from store | ref argument |
| `hooks/useTimelineState.ts:584,588-589,596-597` | refs in context value | `focusedPanelId` |
| `hooks/useTimelineState.types.ts:281-282` | `previewRef`,`playerContainerRef` | `focusedPanelId: string \| null` |
| `runtime/useVideoEditorRenderContext.ts:40,44-49` | `playback` slice with refs | refs removed from the render context |
| `browser/hooks.tsx:201,237-246` | store `previewRef` | `useFocusedPreviewHandle()` |
| `lib/timeline-view-store.ts:21-31,65-86` | flat snapshot | `surfaces` + `publishSurface` |

## 6. What gets deleted

- `useVideoEditorPreviewSurface.tsx:108` (slot state), `:109-116` (host state), `:119-121` (slot ref), `:123-135` (append/remove effect).
- `TimelineEditorShellCore.tsx:558` (`previewPanelSurface`).
- `hooks/timelineStore.ts:76-77`, `:428-429`, `:797-798`, `:813-814`.
- `hooks/useTimelinePlayback.ts:11-12,22-23,32,47-48`.
- `hooks/useTimelineState.types.ts:281-282`; `hooks/useTimelineState.ts:588-589,596-597`.
- `runtime/ExtensionPanelHost.tsx:24-32` — moved into the registry module, so there is exactly one move primitive.
- Amendment 7 says **replace, not coexist**: `TimelineEditorShellToolbar.tsx` "Maximize timeline" (`:356-366`, with props `:116-117,135-136`) and `useTimelineShellDividerDrag.ts`'s `isTimelineMaximized`/`setIsTimelineMaximized` (`:43,180-183,235-238`) must not survive beside Full Screen. LW-3 owns the Full Screen operation; LW-2 must land `setLifecycle` so nothing re-derives a second full-screen mode. The `usePreviewFullscreen.ts:3-73` native/window path is retired by LW-3/LW-4, keeping OS-native fullscreen only behind the dedicated theater icon.

## 7. Files outside `src/tools/video-editor/`

| File | Reason |
| --- | --- |
| `src/sdk/video/timeline/viewState.ts:30-59` | SDK **public contract** change for per-surface view state (§4). |
| `src/examples/surface-coverage.ts:419-433` | Snapshot literal must carry the new field. |
| `src/sdk/boundary.test.ts:600-606,2126-2128`, `src/sdk/index.test.ts:1625-1628,1677-1680`, `src/sdk/__tests__/sdk-boundary.test.ts:340-343` | Snapshot-literal / type assertions in the snapshot's compile checks. |
| `src/pages/Home/PublicAstridEditorParts.tsx:63,67,72,109-112` (+ `PublicAstridPlaybackCoordinator.test.tsx:6-9`) | The standalone public preview reads the store refs. |
| `src/app/demo/AstridDemoSurface.tsx:86,114-120` (+ `app/demo/host.test.tsx:13-14`, `app/demo/patch-audit.test.tsx:8-9`) | The demo controller drives `playback.previewRef`. |
| `src/tools/travel-between-images/components/ShotTimelinePreview.tsx:161,308,313` (+ `ShotTimelinePreview.test.ts:162-167`) | The second-domain preview reads the store refs (feeds `LW-4`). |

Nothing else outside `src/tools/video-editor/`. The store/selector API is internal and the registry is App-local (Move C — no Plan 100 envelope, no engine, no Release 20 dependency).

## 8. Test plan

### 8.1 Inventory files — current coverage and LW-2 verdict

Legend: **K** keep · **E** extend · **U** update the assertion's form · **R** restate (it encodes the one-host assumption).

| File | Verdict | Notes |
| --- | --- | --- |
| `PreviewPanel/useVideoEditorPreviewSurface.test.tsx` (229 l.) | **U/R** | `:166` "retains the preview key across config updates and physical slot moves" (`:188` captures the portal key, `:203-204` `slotRef(null)` still returns a non-null portal, `:207-209` key survives a move) is the singleton assumption amendments 3/6 replace: a null slot now means `hidden`, not "floats free". `:212` (remount on project/timeline scope) must stay and must **not** gain layout inputs. |
| `PreviewPanel/PreviewPanel.test.tsx` (72 l.) | **K** | Reading surface only (`:20-30`, `:32-72`). Nothing touches host/portal topology. |
| `PreviewPanel/RemotionPreview.playback.test.tsx` (404 l.) | **U** | `:265-339` window/native fullscreen + `Escape`/`F`; `:155-194`, `:341-359` module-global volume/mute. LW-2 turns `F`/`Esc` into hide-siblings and volume/mute into per-player auto-solo; keep the assertion that a volume change never mutates the timeline config (`:190-193`). |
| `PreviewPanel/RemotionPreview.audioFailure.test.tsx` (59 l.) | **K + E** | `:46-59` failure notice renders outside the Player and retries; add that it is scoped to its own surface. |
| `PreviewPanel/previewPlaybackPreferences.test.ts` (74 l.) | **U** | Module-global (`previewPlaybackPreferences.ts:51-53`) becomes per-player; the *device-remembers-volume/mute, session-only-rate* semantics (`:24-38`) and the storage key/format must stay byte-identical. |
| `PropertiesPanel/VideoEditorRightPanelDock.test.tsx` (458 l.) | **U** | `:299-307` single `fullscreenPanelKey` → hide-siblings plus the recorded set of hidden siblings. `:309`, `:318`, `:327` keep their meaning. |
| `PropertiesPanel/PropertiesPanel.mounted.test.tsx` (423 l.) | **K + E** | `:204-206` "captured editor was closed or replaced" fires **only** on a real unmount (`VideoEditorProvider.tsx:329-331`) — keep byte-identical and add a case proving a move/resize/Full Screen does not trip it. |
| `TimelineEditorShellCore.test.tsx` (2466 l.) | **R** | `:447-453` (`getAllByTestId('preview-portal')` length 1) and `:470-482` become per-surface counts + node identity across the layout switch; the mock at `:244-253` (and the `__playerMount`/`__playerUnmount` counters at `:49-50`) must expose per-surface identity. `:1811-1834` **K byte-identical**. |
| `TimelineEditorShellToolbar.test.tsx` | **U** | `isTimelineMaximized`/`setIsTimelineMaximized` props at `:40-41`, `:62-63`, `:86-87` change with amendment 7. |
| `TimelineEditor/TimelineCanvas.test.tsx` (2666 l.) | **K + E** | `:690` gesture contract **K byte-identical**; add one per-surface `surfaceMounted` case. |
| `lib/timeline-view-store.test.ts` (103 l.) | **K byte-identical** | `:29-34`, `:36-47`, `:49-65`, `:67-82`, `:84-92` are the basis of "never a false global unmount". |
| `lib/timeline-row-layout.test.ts` | **K** | Pure layout math. |
| `runtime/ExtensionPanelHost.fullscreen.test.tsx` (180 l.) | **K + E + R** | `:152-179` `placePanelNode` (`:163-171` `moveBefore`, `:173-178` `appendChild`) **K byte-identical**; `:79`/`:122` **E** (must hold when the re-parent is registry-driven); `:145` **R** (the seam becomes the registry). |
| `runtime/PanelFullscreenFrame.test.tsx` (95 l.) | **U** | `:15-24` `aria-modal`/`fixed inset-0` is true only for the standalone host; the in-shell path (`PanelFullscreenFrame.tsx:88-96`) becomes hide-siblings. `:33`, `:39`, `:51`, `:71` **K byte-identical**. |
| `features/layout/contracts/overlayViewportConstraints.test.ts` (39 l.) | **K + E** | `:5` stays byte-identical; add one case per container class for the adaptive size protocol. |
| `shared/hooks/layout/useElementWidth.test.tsx` (36 l.) | **K byte-identical** | The measurement primitive the adaptive protocol uses. |

### 8.2 New test files

Co-located beside source (picked up by `include: ['src/**/*.test.{ts,tsx}']`), no raw `.skip`/`.only`, at least one passing test per run.

| # | New file | Behaviours |
| --- | --- | --- |
| 1 | `components/PreviewPanel/previewPlayerSurfaceOwnership.test.tsx` | **Two or more live players keep decoders and gestures across moves.** Two surfaces over one provider: two independent hosts/slots; moving A leaves B's node, refs and decoder subtree identical; each surface's mount counter stays 1 / unmount 0 across the move (mirror `TimelineEditorShellCore.test.tsx:1828-1829`); an active gesture survives the re-parent (mirror `TimelineCanvas.test.tsx:690`); only a project/timeline scope change remounts; `hidden` keeps frame/DOM/drafts and calls `pause()`. |
| 2 | `runtime/panelLifecycle.test.tsx` | **`hidden` vs `removed` is the only lifecycle.** Exhaustive two-member type; `hidden` = mount 1 / unmount 0 / same `instanceId` / drafts retained; `removed` = unmount once, node `isConnected === false`, state released; every operation (move, resize, Full Screen, dock↔compact, condensed↔desktop) keeps the same instance; registry entry count equals live-instance count. |
| 3 | `runtime/PanelFullscreenHideSiblings.test.tsx` | **Full Screen restores only the siblings it hid.** Entering hides every sibling and records which ones plus their prior visibility/size/order; exit restores exactly those; a sibling hidden earlier stays hidden; a `removed` sibling is not resurrected; entering on Q while P is full screen restores P first (mirror `ExtensionPanelHost.fullscreen.test.tsx:122-136`); the full-screened panel's node is never unmounted; `Esc` and the header control are one vocabulary. |
| 4 | `lib/layoutSnapshot.test.ts` | **One-step, stackless, App-local restore (amendment 8 + Move C).** `capture()`→`restore()` snaps back in one step; a second arrangement overwrites (exactly one snapshot, never a stack); restore imports nothing from the timeline store and `⌘Z` does not invoke it; no document envelope, no revision, no engine import. |
| 5 | `components/TimelineEditor/perSurfaceTimelineView.test.tsx` | **Per-surface view state never falsely reports a global unmount.** With two surfaces, moving/Full-Screening A leaves B's snapshot identity and `surfaceMounted:true` untouched (mirror `timeline-view-store.test.ts:29-34`); only a genuinely removed surface publishes `surfaceMounted:false` (the `TimelineCanvas.tsx:483-487` path) and disposes its viewport/playhead stores exactly once; a `hidden` surface keeps publishing its layout. |
| 6 | `runtime/panelSlotRegistry.test.tsx` | The registry contract: stable `panelId`/host identity across re-parents; `moveBefore` preferred, `appendChild` fallback (reuse the `placePanelNode` contract, `ExtensionPanelHost.fullscreen.test.tsx:163-178`); a re-parent is a pure DOM move — React topology changes never recreate a node; the registry is decoupled from the React tree that arranges panels. |
| 7 | `components/PreviewPanel/previewFocusedPlayerKeys.test.tsx` | Per-player focus seam: `Space`/`F`/`←/→` route to the **focused** player, auto-solo mutes the others (`previewPlaybackPreferences.ts:51`, `RemotionPreview.tsx:476-492`, `:554-608`); LW-2 lands `focusedPanelId` in `editorContext` (`VideoEditorProvider.tsx:1134-1192`) with a test that the focused key reaches the agent context. LW-4 completes the runtime proof. |

### 8.3 Exact focused commands

```bash
# From the astrid-app checkout at the LW-2 branch (node_modules required; LW-2's own run, not this audit).
# 1. The same guards `test:app` runs first (cheap, read-only, repo-wide):
npm run check:no-smoke-tests \
  && npm run check:known-failures \
  && npm run check:no-raw-skips \
  && npm run check:skip-registry

# 2. The 16 inventory files only (positional path filters; VITEST_LANE unset so the default include applies):
VITEST_LANE= npx vitest run --config config/testing/vitest.config.ts \
  src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.test.tsx \
  src/tools/video-editor/components/PreviewPanel/PreviewPanel.test.tsx \
  src/tools/video-editor/components/PreviewPanel/RemotionPreview.playback.test.tsx \
  src/tools/video-editor/components/PreviewPanel/RemotionPreview.audioFailure.test.tsx \
  src/tools/video-editor/components/PreviewPanel/previewPlaybackPreferences.test.ts \
  src/tools/video-editor/components/PropertiesPanel/VideoEditorRightPanelDock.test.tsx \
  src/tools/video-editor/components/PropertiesPanel/PropertiesPanel.mounted.test.tsx \
  src/tools/video-editor/components/TimelineEditorShellCore.test.tsx \
  src/tools/video-editor/components/TimelineEditorShellToolbar.test.tsx \
  src/tools/video-editor/components/TimelineEditor/TimelineCanvas.test.tsx \
  src/tools/video-editor/lib/timeline-view-store.test.ts \
  src/tools/video-editor/lib/timeline-row-layout.test.ts \
  src/tools/video-editor/runtime/ExtensionPanelHost.fullscreen.test.tsx \
  src/tools/video-editor/runtime/PanelFullscreenFrame.test.tsx \
  src/features/layout/contracts/overlayViewportConstraints.test.ts \
  src/shared/hooks/layout/useElementWidth.test.tsx

# 3. Inventory + LW-2's new files together, still scoped:
VITEST_LANE= npx vitest run --config config/testing/vitest.config.ts \
  src/tools/video-editor/components/PreviewPanel/ \
  src/tools/video-editor/components/PropertiesPanel/VideoEditorRightPanelDock.test.tsx \
  src/tools/video-editor/components/PropertiesPanel/PropertiesPanel.mounted.test.tsx \
  src/tools/video-editor/components/TimelineEditorShellCore.test.tsx \
  src/tools/video-editor/components/TimelineEditorShellToolbar.test.tsx \
  src/tools/video-editor/components/TimelineEditor/TimelineCanvas.test.tsx \
  src/tools/video-editor/lib/timeline-view-store.test.ts \
  src/tools/video-editor/lib/timeline-row-layout.test.ts \
  src/tools/video-editor/lib/layoutSnapshot.test.ts \
  src/tools/video-editor/runtime/ \
  src/features/layout/contracts/overlayViewportConstraints.test.ts \
  src/shared/hooks/layout/useElementWidth.test.tsx
```

Run notes: `allowOnly: false` fails any `.only`; `SkipGuardReporter` fails undeclared skips or a run where nothing passed; the hosted proof path is trailer-based (`Proof: <selector> …` in the head commit). **Never** run `npm run test:app` for LW-2 iteration — that is the whole suite.

### 8.4 Assertions that must keep their meaning byte-identical

`ExtensionPanelHost.fullscreen.test.tsx:92-97,102-106,127-135,163-178` · `ExtensionPanelHost.test.tsx:127-166` · `TimelineEditorShellCore.test.tsx:1827-1829` · `TimelineCanvas.test.tsx:690` · `PanelFullscreenFrame.test.tsx:33-37,39-49,51-57,71-78` · `timeline-view-store.test.ts:29-34,36-47,49-65,67-82,84-92` · `PropertiesPanel.mounted.test.tsx:204-206` · `PreviewPanel.test.tsx:21-72` · `RemotionPreview.audioFailure.test.tsx:47-59` · `useElementWidth.test.tsx:12-34` · `timeline-row-layout.test.ts:10-58`.

## 9. What only a real run can settle

Static reading cannot decide these; they belong in LW-2's proof.

1. **`moveBefore` vs `appendChild` decoder survival.** `placePanelNode` prefers `Element.moveBefore` on a connected parent (`ExtensionPanelHost.tsx:24-32`); the fallback detaches and re-attaches, which reloads frames and restarts media decode. jsdom only exercises the mocked path.
2. **Gesture survival across a re-parent** — whether a captured pointer on the preview overlay (`PreviewPanel.tsx:73-83`) survives the DOM move in a real pointer session.
3. **Auto-pause on `hidden`** (amendment 7). No pause-on-hide path exists today: `RemotionPreviewProps` (`RemotionPreview.tsx:136-155`) has no visibility/paused prop, so the CPU/GPU behaviour must be observed.
4. **Two live players with `Space`/`F`/`←/→`** and auto-solo mixing — no audio graph in jsdom.
5. **OS-native fullscreen vs the window fallback** (`usePreviewFullscreen.ts:49-78`) — real `requestFullscreen`/`fullscreenchange` semantics differ per browser.
6. **Real restore of prior visibility, sizes and order** for Full Screen and the 1-step snapshot — only meaningful against measured boxes.
7. **Command runnability.** `node_modules` is absent in this clone and this record's run was forbidden from installing, so §8.3's commands are verified against the repo's own configuration and scripts, not executed here.

## 10. Notes for LW-2 execution

- §1–§4 are one coherent change; landing the registry without §2 (per-panel handles) leaves two players sharing one `previewRef`, which is exactly the witnessed failure the plan forbids.
- §4 touches the **SDK public contract** (`src/sdk/video/timeline/viewState.ts`) — treat it as the one cross-boundary change, keep the flat `viewport`/`geometry`/`surfaceMounted` projection derived so existing readers compile.
- `LW-2`'s proof is "two or more live `<video>` players keep decoders and gestures across moves" on the real editor. New files 1–6 above are the focused jsdom proof; §9 items 1–6 are the browser/editor proof `LW-2` must record.
- Location choices in §1 (`runtime/panelSlotRegistry.ts`, `runtime/PanelRegistryProvider.tsx`, `runtime/PreviewPanelHost.tsx`) are **proposed**: they keep one move primitive beside its existing home (`runtime/ExtensionPanelHost.tsx`) and keep the registry App-local per Move C. Behaviour, API surface and migrations in §2–§7 are the binding part; only the directory is a preference.
- Hard stops still held: `LW-3`, `LW-4`; Plans 41 and 78.

[INFERENCE] No contradiction found between [`plan.md`](../plan.md) amendment 6's citations (`TimelineEditorShellCore.tsx:557-558,939-949`) and `857acedc`, where portal ownership is `:555-558` and `previewPortal` is `:949,1191` — consistent with the LW-1 audit (`plans/24-liquid-workspace/evidence/lw-1-app-source-audit.md`, PR #5159).
