# Sense check sixth re-check — Plan 128

**HOLD**

Commits read — astrid-dev `2f039645a` on `claude/nifty-lamport-1fbr9h`, compared with the fifth re-check at `dd49453e2`. Code checked at astrid-agent `84602b4d`, astrid-app `8187f39`, and astrid-runtime `def73d7`. Read-only source review. Plan paths below are relative to `plans/128-pack-renderers-assembled/`.

## Fifth re-check findings

| Finding | Status | Check |
|---|---|---|
| N1 — Audio speed on the alias | Compatibility fix specified, sequencing incomplete | The old route accepts ordinary audio at positive non-unit speeds. CR-8 now specifies pitch-preserving playback and CR-9 gates cutover on a world film with non-unit audio speed. CR-9 still lacks the dependency on CR-8. `threejs/run.py:200`, `astrid/core/rendering/service.py:1254`, `tasks.md:36`, `tasks.md:37` |
| N2 — Statement qualifiers | Mostly fixed | The eligibility, placeholder, staleness, output and audio qualifiers now match the cards. Statement 4 still generalizes the owner-approval rule beyond the cases CR-9 explicitly puts under it. `evidence/2026-12-07-ten-statements.md:8`, `tasks.md:37` |
| N3 — D2 title-grid reference | Fixed | D2 now points to CR-9, which owns the title grid and its acceptance. `inputs.md:122`, `tasks.md:37` |

## Ten statements

| # | True as written? | Check |
|---|---|---|
| 1 | Yes | CR-1 turns the two hard-coded FFmpeg window adapters into registrations and admits bundled and trusted local source packs. `ffmpeg/elements.py:511`, `tasks.md:28` |
| 2 | Yes, within assembly | FFmpeg draws native media and titles and assembles registered windows. Whole-film Remotion remains available when it supports the entire timeline. `tasks.md:28`, `tasks.md:31`, `tasks.md:37` |
| 3 | Yes | CR-7 proves the named mixed film without a backend selector. CR-3 requires early, clip-specific refusal when no backend supports the film. `tasks.md:31`, `tasks.md:35`, `plan.md:54` |
| 4 | Partial | The alias, FFmpeg titles and named compatibility cases are covered. The blanket approval claim exceeds the rule for existing tests rewritten with a recorded reason. `tasks.md:37` |
| 5 | Yes | Live previews stay live. Eligible clips without one get manual rendering, while disabled, blocked and unknown clips retain their placeholders. `tasks.md:33`, `TimelineRenderer.tsx:1519`, `plan.md:38` |
| 6 | Yes | The button and CLI admit the same request. It produces the playable copy and contact sheet, with the editor playing the copy. Native clips keep the existing inspection commands. `tasks.md:29`, `tasks.md:32`, `tasks.md:33` |
| 7 | Yes | The app uses the resolved render identity and marks an older copy out of date when that identity changes. Automatic rendering stays with Plan 125. `tasks.md:29`, `tasks.md:33`, `plan.md:38` |
| 8 | Yes | The core owns frame validation, intermediates, cache reuse and process cleanup. Reuse requires a matching identity and an available copy. Tool-version invalidation uses the reported token. `tasks.md:28`, `tasks.md:29`, `tasks.md:32` |
| 9 | Yes | A trusted local Blender pack fits the contribution contract. Store-installed execution remains with Plans 15 and 47. `tasks.md:28`, `plan.md:51` |
| 10 | Yes, within the stated audio scope | CR-8 covers overlap, trims, offsets, gain, mute, fades, speed and picture-set duration, with comparison to Remotion. Window renderers supply picture only. `tasks.md:36`, `plan.md:53` |

## New findings

### N1. The alias cutover gate needs CR-8

**What is wrong.** `tasks.md:37` lists only CR-3 as a dependency, and `tasks.md:9` leaves CR-8 independent until CR-7. CR-9’s new alias fixture needs the non-unit audio speed support delivered by CR-8. Baseline FFmpeg rejects that speed at `ffmpeg/support.py:276`.

**Impact.** CR-9 can reach its production cutover gate before the required audio support lands. CR-7’s later dependency cannot enforce the order at cutover.

**Smallest fix.** Add CR-8 to CR-9’s dependencies and update the sequence in `tasks.md:9`. CR-9 implementation can proceed in parallel, with its cutover proof run after CR-8 is integrated.

**Blocking: yes**

### N2. Statement 4 overstates the owner-approval rule

**What is wrong.** `evidence/2026-12-07-ten-statements.md:8` requires owner approval for differences in every tested case. `tasks.md:37` applies that rule to the enumerated compatibility fixtures and separately allows existing Three.js tests to be rewritten with a recorded reason.

**Impact.** The owner-facing summary promises an approval step that the card does not require for all rewritten tests.

**Smallest fix.** Scope statement 4’s approval clause to the named compatibility fixtures and retain the separate title-grid acceptance.

**Blocking: no**