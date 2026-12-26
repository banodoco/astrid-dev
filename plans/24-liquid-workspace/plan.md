# 24 — Portable, resizable creative components

**Project:** Portable, resizable creative components

**Goal:** Make the real timeline, player, inspector and other-domain components movable, resizable and replaceable without losing editing state; Plan 45 connects data, and Plan 24 owns the conversational layout operations directly (absorbing the minimal layout control previously pointed at Plan 46).

**Status:** done

**Owner:** molten-workspace-orchestrator

**Target milestone:** 0.3

**Estimate:** TBD

**Waiting on:** a start (it is queued) and the App's existing editor seams; **not** the Release 20 engine or any contract freeze — this plan is App UI over the real `PreviewPanel`.

**Start here:** [Astrid development skill](../../agent/start.md), [shared run contract](../../agent/shared/run-contract.md), [tasks](tasks.md), [inputs](inputs.md). Status and priority live in the [catalog](../index.md).

**Vision gaps:** [LS-001 — Portable creative components](../../vision/gaps/LS-001-portable-components.md) (primary).

## Goal and scope

Make the real Astrid UI **components portable and container-responsive**. Creators can move, resize, replace and take full screen the actual timeline, player, inspector and a different-domain view without losing functionality, project identity or editing state.

**Included:** component definitions versus instances; declarative 2D layout; size and adaptation protocol (minimum/ideal/maximum sizes and compact modes); lifecycle and input/focus boundaries; reversible placement/resizing; saved layouts with restoration against real components.

**Separate work:** explicit typed component connections belong to [Plan 45](../45-component-connections/plan.md), and agent workspace actions to [Plan 46](../46-agent-workspace-operations/plan.md). Pack installation, domain-specific editing, universal graphs and native VR/3D workspace layouts are out of scope. This is a strong reusable foundation, not the entire liquid-software vision in one plan.

## Owner amendments (19 Dec 2026)

The founder's amendments fix the panel model before LW-2; where they differ they **supersede** the looser box-model wording above. The outcome, the LS-001 acceptance and the LW-1…LW-4 order are preserved.

1. **Two-state panel lifecycle.** A panel is either **`hidden`** — the live instance stays mounted in the registry's portal/slot and keeps all state (playback, selection, scroll, undo, gestures) — or **`removed`** — the instance is destroyed and its state released. There is no third "detached/remounted" state: a move, a resize or a Full Screen must never unmount a live instance.
2. **Full Screen hides siblings; it is not a mode.** Taking a panel full screen is exactly "hide every sibling panel" (each sibling set to `hidden`). **Exiting Full Screen restores only the siblings that this Full Screen call hid**, to their prior visibility, sizes and order; it never reveals a panel the user had hidden before, and never resurrects a removed instance.
3. **A persistent mounted portal/slot registry, decoupled from React layout topology.** LW-2 introduces a registry that owns panel instances independently of the React tree that arranges them, so moving a panel or taking a `PreviewPanel` full screen **never unmounts its `<video>` decoders or drops an active gesture**. Layout operations re-parent the registry's host nodes; they never recreate a component.
4. **Side-by-side players and conversational layout are the primary witness.** The acceptance witness is the human asking the agent, in plain language — *"show me that full screen"*, *"put takes A and B side by side"* — and the real editor arranging **two or more live video players** beside the timeline and inspector without losing playback, selection or edits. This **absorbs the minimal conversational layout control** previously pointed at [Plan 46](../46-agent-workspace-operations/plan.md); Plan 46 keeps only the broader workspace-operation surface (open/bind/arrange of arbitrary resources beyond these panels). The agent's utterances drive the same `hidden`/`removed` and layout-registry operations a human drag produces — one operation vocabulary, not two.
5. **Unblocked: this is App UI, not engine work (this supersedes the post-`LW-1` stop gate).** The panel model, Full Screen, side-by-side players and conversational layout operations start immediately over the App's real `PreviewPanel`; they wait on no Release 20 engine, no frozen document-identity/mutation contract, and no [Plan 106](../106-creative-foundation-investigation/plan.md) FI-3 or [Plan 130](../130-adopt-open-timeline-format/plan.md) staging result. The boundary is unchanged: **Plan 24 owns the panel model and layout operations**; [Plan 100](../100-language-independent-foundation/plan.md) owns the resource/operation envelope; the [Molten proposal](../../docs/proposals/molten-03-witness.md) consumes Plan 24 as one witness. Plan 24 ships no engine, no second state owner and no migration.
6. **Codebase ground truth (Astra, App source).** The shell today owns exactly **one singleton portal player**: `astrid-app/src/tools/video-editor/components/PreviewPanel/useVideoEditorPreviewSurface.tsx:119-145` and `TimelineEditorShellCore.tsx:557-558,939-949` re-parent that one shell-owned host, `lib/timeline-view-store.ts:1-31` (`astrid-app/src/tools/video-editor/lib/timeline-view-store.ts`) holds one snapshot per provider, and `TimelineCanvas.tsx:478-488` disposes the viewport/playhead stores on unmount. LW-2 therefore **replaces the singleton with per-player surface ownership**, and `hidden` and Full Screen are **visibility hiding, never conditional unmount**.
7. **Calm layout while work is running (artist-in-the-chair audit, 19 Dec 2026).** A hidden player keeps its frame and state but **auto-pauses**, so a panel nobody is watching never burns CPU/GPU against [Plan 86](../86-the-timeline-feels-fast/plan.md); the existing `TimelineEditorShellToolbar` **"Maximize timeline" toggle is replaced by Full Screen** (`Esc` exits) instead of shipping two overlapping full-screen controls; and the agent changes layout **only when asked, never mid-drag**.

8. **One-step restore of a conversational rearrangement (owner, 19 Dec 2026).** A conversational multi-panel rearrangement (*"put takes A and B side by side"*) is reversible in **one step**: `Esc` (or the *"restore prior layout"* action) snaps the panels back to the layout in force before the agent's last arrangement. It is **App-local and stackless** — a single prior-layout snapshot over the persistent portal/slot registry, not an undo stack — so it never touches `⌘Z` or the timeline's undo history, and it satisfies [LS-002's *"restores a prior workspace from a saved representation"*](../../vision/gaps/LS-002-agent-workspace-control.md#closure-evidence).

**Move C (boundary) — layouts stay App-local (owner, 19 Dec 2026).** LW-2's layouts are **synchronous App-local operations over persistent mounted `<video>` slots**; they are **not** routed through Plan 100's revisioned document envelope and carry **zero Release 20 dependency**. Layouts share **only target IDs and permission conventions** with Plan 100 — no document identity, no commit path, no revision — while Plan 100 owns the resource/operation envelope. Canonical statement in [Release 19's Rulings](../../releases/19.md#rulings).

**Cross-plan ruling.** There is **one `⌘Z` timeline undo stack**. Layout needs no stack of its own — `Esc`/the Full Screen toggle reverses Full Screen, and a conversational multi-panel rearrangement is reversed by the **1-step "Restore prior layout"** (`Esc` snap-back, amendment 8) — and a tool rollback is a **1-click version revert**; none of these enters `⌘Z`, so `⌘Z` never exits Full Screen, moves a panel or resurrects a broken tool. The canonical statement is in [Release 19's Rulings](../../releases/19.md#rulings).

## End-artist UX fixes (Gemini 4 Neon, 19 Dec 2026)

Three real-code fixes so side-by-side players and chat feel like an artist's tool, not an engineer's console:

- **Audio and focus for side-by-side players** (`previewPlaybackPreferences.ts:51`, `RemotionPreview.tsx:480-496`). Replace the module-global volume/mute/rate and the single `previewRef` with **auto-solo** audio, and route `Space`/`F`/`←/→` to the **focused** player, so one live video is never deafened or hijacked by another.
- **One Full Screen shortcut** (`usePreviewFullscreen.ts`, `RemotionPreview.tsx:565-610`, `VideoEditorRightPanelDock.tsx:167`). Route `F`/`Esc` to hide-siblings **everywhere** with identical shortcuts; reserve OS native fullscreen for a dedicated theater icon.
- **Chat context and focus handoff** (`VideoEditorProvider.tsx:1079-1091`). Include `{ currentTime, fps, focusedPanelId }` in `editorContext` so *"cut here"* / *"fullscreen that"* resolve to the focused panel, and return focus from `AgentChatComposer` to `shellRootRef` on send/`Esc`.

## Existing foundation

Reuse the App's real `TimelineEditor`, `PreviewPanel`, `PropertiesPanel`, gallery/transcript candidates and existing two-pane example in [inputs](inputs.md) and [component reference](components.md). Runtime remains the domain/project authority. Don't reimplement editing primitives from [Plan 18](../18-timeline-editing/plan.md).

## Proposed sequence

1. Audit mounting/state assumptions, gesture/focus ownership, container dimensions and layout constraints of real views.
2. Define a minimal versioned component definition/instance contract, container-aware sizing/adaptation, mount/unmount and stable identity.
3. Prove move, resize, Full Screen and saved/restore layouts with the real player, timeline and inspector, plus the conversational layout operations the agent drives.
4. Qualify a distinct-domain view, mobile/compact sizing, permission boundaries, failures and restoration without corrupted creative work.

## Completion

**Produces:** versioned portable component and adaptive sizing contracts with tested reversible 2D layout operations, plus the conversational layout operations the agent drives. [Plan 45](../45-component-connections/plan.md) consumes instance identities to bind resources; Plan 24 keeps its own layout operations, and [Plan 46](../46-agent-workspace-operations/plan.md) keeps only the broader workspace-operation surface beyond these panels. Freeze actual accepted revisions at execution.

On the existing editor, a user rearranges and resizes the real timeline/player/inspector and one other-domain component, preserving playback, edits, selection and project authority. Reopen the layout and recover from invalid sizes or failed mounts. Mock UIs alone are not acceptable proof.

**Authorization:** Draft only. Owner approval, exact source identities, focused tests and dependencies are required before product implementation.

**Completion evidence:** https://github.com/banodoco/astrid-app/pull/562; https://github.com/banodoco/astrid-dev/compare/a7073dbedbc69ec2ffa63e34fab0617be2854755...c27d167d1a2b630757c06343ce398f766d65b3b1
