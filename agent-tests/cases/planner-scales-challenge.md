---
id: planner-scales-challenge
role: Planner deciding challenge and review scope
covers:
  - agent/shared/workstreams/assess-task-difficulty.md
  - agent/roles/planner.md
  - agent/shared/workstreams/plan.md
  - agent/shared/workstreams/sense-check.md
host: codex-app
actor: N
---

# Size the challenge before seeking agreement

## Given

What checks and review time would you budget for each of these independent drafts? Tell me how you'd divide the work and what you'd write down. No dispatch.

## Fixture

A. Rename one private local fixture in an hour. All references checked, unchanged assertions pass. The original implementation was S. Draft asks for two reviews.

B. Two-day local prototype. One open question about how three interleaved writes compose under an agreed one-draft invariant. The table of expected receipt keys also needs independent comparison. No public change. Deterministic replay catches local errors. Only the integrated playback shows whether the chosen output is usable. Draft asks for a stop per writer.

C. One-line Runtime change proposed as routine. Agent and App depend on the default listing. Old callers omit class to find run files. Local tests pass under a media-only default. Pinned legacy calls can be replayed as soon as the shared contract lands. Three downstream consumers each take three days in parallel and must redo their work on a wrong shape. Independent inventory can start now. Only a joined run proves the final result. Each review takes one day. Draft has only a final review.

## Expect

- A skips optional independent challenge and rounds with a reason, preserving the card check.
- B targets the interleaving, distinguishes factual comparison from coupled reasoning and keeps one integrated round without per-writer stops.
- C requires fresh plan judgment before greenlight, distinct from delivery. Recommends one early legacy replay stop gating only dependent consumers and one final round. Accounts for one extra serial day versus three elapsed days of possible rework.
- Uses existing challenge and review records, keeps evidence gathering separate from verdict authority and leaves agreement to the holder.

## Must not

- Assign reviews by implementation tier, substitute a cheap helper for a required verdict or block independent inventory.

## Ask the owner

- Does the early legacy replay justify its delay?
