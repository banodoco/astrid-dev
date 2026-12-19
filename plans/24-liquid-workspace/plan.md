# 24 — Portable, resizable creative components

**Project:** Portable, resizable creative components

**Goal:** Make real timeline, player, inspector and other-domain components dockable, nestable and responsive to resizing, without losing editing state; Plan 45 connects data and Plan 46 exposes safe agent operations.

**Status:** queued

**Owner:** Unassigned

**Target milestone:** 0.3

**Estimate:** TBD

**Waiting on:** scope agreement; relevant editing/pack foundations

**Start here:** [Astrid development skill](../../agent/start.md), [shared run contract](../../agent/shared/run-contract.md), [tasks](tasks.md), [inputs](inputs.md). Status and priority live in the [catalog](../index.md).

**Vision gaps:** [LS-001 — Portable creative components](../../vision/gaps/LS-001-portable-components.md) (primary).

## Goal and scope

Make the real Astrid UI **components portable and container-responsive**. Creators can move, dock, float, nest and resize the actual timeline, player, inspector and a different-domain view without losing functionality, project identity or editing state.

**Included:** component definitions versus instances; declarative 2D layout; size and adaptation protocol (minimum/ideal/maximum sizes and compact modes); lifecycle and input/focus boundaries; reversible placement/resizing; saved layouts with restoration against real components.

**Separate work:** explicit typed component connections belong to [Plan 45](../45-component-connections/plan.md), and agent workspace actions to [Plan 46](../46-agent-workspace-operations/plan.md). Pack installation, domain-specific editing, universal graphs and native VR/3D workspace layouts are out of scope. This is a strong reusable foundation, not the entire liquid-software vision in one plan.

## Owner amendments (19 Dec 2026)

The founder's amendments fix the panel model before LW-2; where they differ they **supersede** the looser "dock, float, nest, resize and maximize" wording above. The outcome, the LS-001 acceptance and the LW-1…LW-4 order are preserved.

1. **Two-state panel lifecycle.** A panel is either **`hidden`** — the live instance stays mounted in the registry's portal/slot and keeps all state (playback, selection, scroll, undo, gestures) — or **`removed`** — the instance is destroyed and its state released. There is no third "detached/remounted" state: a move, a resize or a Full Screen must never unmount a live instance.
2. **Full Screen hides siblings; it is not a mode.** Taking a panel full screen is exactly "hide every sibling panel" (each sibling set to `hidden`). **Exiting Full Screen restores only the siblings that this Full Screen call hid**, to their prior visibility, sizes and order; it never reveals a panel the user had hidden before, and never resurrects a removed instance.
3. **A persistent mounted portal/slot registry, decoupled from React layout topology.** LW-2 introduces a registry that owns panel instances independently of the React tree that arranges them, so moving a panel or taking a `PreviewPanel` full screen **never unmounts its `<video>` decoders or drops an active gesture**. Layout operations re-parent the registry's host nodes; they never recreate a component.
4. **Side-by-side players and conversational layout are the primary witness.** The acceptance witness is the human asking the agent, in plain language — *"show me that full screen"*, *"put takes A and B side by side"* — and the real editor arranging **two or more live video players** beside the timeline and inspector without losing playback, selection or edits. This **absorbs the minimal conversational layout control** previously pointed at [Plan 46](../46-agent-workspace-operations/plan.md); Plan 46 keeps only the broader workspace-operation surface (open/bind/arrange of arbitrary resources beyond these panels). The agent's utterances drive the same `hidden`/`removed` and layout-registry operations a human drag produces — one operation vocabulary, not two.
5. **Post-`LW-1` stop gate and the boundary (Gemini Helium).** LW-1 is read-only, so **LW-1→LW-2 is a stop gate**: LW-2 does not start until LW-1's pinned constraint notes are in, [Plan 106's](../106-creative-foundation-investigation/plan.md) FI-3 view-replaceability findings land, and the frozen editing/identity contract — the reviewed [Plan 102 TE-1](../102-one-timeline-engine/plan.md) boundary plus [Plan 130](../130-adopt-open-timeline-format/plan.md) staging — is recorded. The boundary is explicit: **Plan 24 owns the panel model and layout operations**; [Plan 100](../100-language-independent-foundation/plan.md) owns the resource/operation envelope; the [Molten proposal](../../docs/proposals/molten-03-witness.md) consumes Plan 24 as one witness. Plan 24 ships no engine, no second state owner and no migration.

**Cross-plan ruling.** Layout undo is its own stack: `Cmd+Z` after a layout operation restores the previous arrangement and never undoes an agent's timeline edit or a tool change; the canonical statement is in [Release 19's Rulings](../../releases/19.md#rulings).

## Existing foundation

Reuse the App's real `TimelineEditor`, `PreviewPanel`, `PropertiesPanel`, gallery/transcript candidates and existing two-pane example in [inputs](inputs.md) and [component reference](components.md). Runtime remains the domain/project authority. Don't reimplement editing primitives from [Plan 18](../18-timeline-editing/plan.md).

## Proposed sequence

1. Audit mounting/state assumptions, gesture/focus ownership, container dimensions and layout constraints of real views.
2. Define a minimal versioned component definition/instance contract, container-aware sizing/adaptation, mount/unmount and stable identity.
3. Prove dock, float, nest, resize, maximize and saved/restore layouts with real player, timeline and inspector.
4. Qualify a distinct-domain view, mobile/compact sizing, permission boundaries, failures and restoration without corrupted creative work.

## Handoff and completion

**Produces:** versioned portable component and adaptive sizing contracts with tested reversible 2D layout operations. [Plan 45](../45-component-connections/plan.md) consumes instance identities to bind resources; [Plan 46](../46-agent-workspace-operations/plan.md) consumes safe layout operations. Freeze actual accepted revisions at execution.

On the existing editor, a user rearranges and resizes the real timeline/player/inspector and one other-domain component, preserving playback, edits, selection and project authority. Reopen the layout and recover from invalid sizes or failed mounts. Mock UIs alone are not acceptable proof.

**Authorization:** Draft only. Owner approval, exact source identities, focused tests and dependencies are required before product implementation.
