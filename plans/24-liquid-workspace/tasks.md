# Tasks — Portable, resizable creative components

[Plan](plan.md) · [Inputs](inputs.md). Draft only; freeze source and proof before dispatch.

| ID | Outcome | Depends on | Focused evidence |
| --- | --- | --- | --- |
| LW-1 | Inspect actual layout, state, gesture and mounting constraints of the real editor views | None | Pinned App source and real reproduction notes |
| LW-2 | Persistent mounted portal/slot registry with per-player surface ownership, plus the versioned component definition/instance and adaptive size protocol | LW-1 | Stable identities and minimum/compact/expanded behavior; two or more live `<video>` players keep decoders and gestures across moves; `hidden` (live instance kept) vs `removed` (instance destroyed) is the only lifecycle |
| LW-3 | Reversible move, resize, Full Screen (hide every sibling; restore only the siblings it hid), saved layout, and conversational agent layout operations driving the same operation vocabulary | LW-2 | Real timeline, player and inspector retain playback, selection and edits across moves and Full Screen; *"show me that full screen"* / *"put takes A and B side by side"* produce the same operations a human drag does |
| LW-4 | Second creative domain, side-by-side player audio/focus, mobile and recovery proof | LW-3 | Real browser/editor tests: auto-solo audio with `Space`/`F`/`←/→` routed to the focused player, invalid sizes, failed mounts and restoration |

Semantic resource connections belong to [Plan 45](../45-component-connections/plan.md); the broader workspace-operation surface beyond these panels stays with [Plan 46](../46-agent-workspace-operations/plan.md). Do not substitute a static mock or duplicate domain state.
