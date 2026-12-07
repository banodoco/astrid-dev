# Sense check fifth re-check — Plan 128

**HOLD**

Commits read: astrid-dev `dd49453e2` on `claude/nifty-lamport-1fbr9h`, with fourth-round baseline `6207b6080`. Code checked at astrid-agent `84602b4d`, astrid-app `8187f39`, and astrid-runtime `def73d7`. This was a read-only source review. Plan-local paths are relative to `plans/128-pack-renderers-assembled/`.

The fourth-round canvas gap is closed. The revised CR-9 also promises to render the timelines the old Three.js route accepts, which conflicts with CR-8’s explicit refusal of audio speed changes. The alias can still cut over without an owner decision on that regression.

## Fourth-round findings

| Finding | Status | Check |
|---|---|---|
| N1 | Fixed for the reported canvas cases | CR-9 gates the production alias on empty output, the existing theme-background fixture, and a world gap over a non-black theme. The theme-background fixture uses a text-only timeline, so it also exercises title-only admission. The baseline asserts a one-frame empty video and an opaque theme-coloured corner. `tasks.md:37`, `tests/packs/rendering/test_threejs_backend.py:518`, `tests/packs/rendering/test_threejs_backend.py:887` |
| N2 | Partly fixed | The revised statements narrow several claims, and the alpha follow-on now refers to Plan 125’s browser targets. The remaining overstatements are listed below. `evidence/2026-12-07-ten-statements.md:5`, `evidence/2026-12-07-ten-statements.md:19` |
| N3 | Fixed | CR-1 requires the child-process fixture to prove descendant exit on timeout and cancellation on Linux and macOS. The baseline timer kills tracked processes directly. `tasks.md:28`, `ffmpeg/python_adapter.py:284` |
| N4 | Mostly fixed | The selector and review-helper references, ownership history, and D1 handoff are corrected. Release 18 cleanup is assigned to the Lead. D2 still points to CR-3’s title grid, while CR-9 owns it. `inputs.md:15`, `inputs.md:52`, `inputs.md:90`, `inputs.md:99`, `inputs.md:117`, `tasks.md:37`, `actions/render/task_adapter.py:361`, `rendering_backend/__init__.py:405` |

## Ten statements

| # | True as written? | Check |
|---|---|---|
| 1 | Partial | The two-entry limit applies to FFmpeg window adapters. The proposed registration is available to bundled and trusted local source packs. “Any pack” is broader than CR-1, even with the eligibility rule stated later in statement 9. `ffmpeg/elements.py:511`, `tasks.md:28` |
| 2 | Yes, within assembly | CR-3 and CR-9 put supported world films through FFmpeg with registered window dispatch and native picture paths. Whole-film Remotion fallback requires support for the entire timeline. `tasks.md:28`, `tasks.md:31`, `tasks.md:37` |
| 3 | Yes | CR-7 requires that exact mixed fixture with no backend named. CR-3 requires an early, clip-specific refusal when no backend supports the whole timeline. Cross-renderer transitions are outside scope. `plan.md:54`, `plan.md:105`, `tasks.md:31`, `tasks.md:35` |
| 4 | Partial | The alias, FFmpeg titles, and named canvas checks are in CR-9. The owner-approval clause in the proof applies to the listed canvas cases, leaving the compatibility gap under new N1. `tasks.md:37` |
| 5 | Partial | An eligible clip without a live renderer gets the manual path. Blocked clips keep their placeholder alongside disabled and unknown clips. `tasks.md:33`, `TimelineRenderer.tsx:1519` |
| 6 | Yes | The CLI and button admit the same clip-render request. The CLI prints the playable copy and contact sheet, and the editor plays the copy. Native media and text keep `show --clip` and `render --range`. `tasks.md:29`, `tasks.md:32`, `tasks.md:33` |
| 7 | Partial | Staleness follows a changed resolved render identity. An edit that leaves that identity unchanged keeps the copy current. Automatic preview triggers remain with Plan 125. `tasks.md:29`, `tasks.md:33`, `plan.md:38` |
| 8 | Partial | The core owns validation, intermediates, cache handling, and process cleanup. File output must be readable by FFmpeg and pass frame checks. Reuse requires matching resolved inputs and available bytes, with external tool invalidation based on the optional reported token. `tasks.md:28`, `tasks.md:29`, `tasks.md:32` |
| 9 | Yes | The trusted-local Blender contribution fits CR-1. Store-installed execution remains with Plans 15 and 47. `tasks.md:28`, `plan.md:51` |
| 10 | Partial | CR-8 specifies parity for supported audio. “Everything except speed changes” exceeds that scope. The cards set duration by picture, and source checks include whether an audio asset has an audio stream. `tasks.md:36`, `ffmpeg/support.py:1309` |

## Findings

### N1. The revised alias compatibility promise conflicts with the audio-speed limit

**What is wrong.** `tasks.md:37` now says the assembler renders the timelines the old Three.js route accepts. The old route admits ordinary audio with positive non-unit speed through `threejs/run.py:200` and `astrid/core/rendering/service.py:1254`, and passes the audio tracks to the shared composition at `remotion/src/ThreeTimelineComposition.tsx:437`. `tasks.md:36` explicitly keeps FFmpeg’s non-unit-speed refusal at `ffmpeg/support.py:276`. CR-9 can pass its named fixtures without exercising that difference.

**Impact.** An existing explicit `rendering.threejs` request with sped-up or slowed-down audio can start failing after cutover while the gate passes and the owner has approved no exception for that case.

**Smallest fix.** Add a valid old-route fixture with non-unit audio speed to CR-9’s alias gate. Keep CR-8’s settled limit and require a specific owner-approved compatibility exception before cutover, with the new refusal asserted in the fixture.

**Blocking: yes**

### N2. The owner-facing statements still overstate some guarantees

**What is wrong.** `evidence/2026-12-07-ten-statements.md:5`, `:8`, `:9`, and `:11` through `:14` retain the eligibility, approval, identity, output-format, and audio-scope gaps shown in the table.

**Impact.** The owner can read the summary as committing to broader coverage than the cards specify.

**Smallest fix.** Apply the table’s qualifiers to statements 1, 4, 5, 7, 8, and 10, with statement 4 reflecting the final CR-9 gate.

**Blocking: no**

### N3. D2 still names the wrong title-grid card

**What is wrong.** `inputs.md:117` directs the owner to CR-3’s frame grid. The deliverable is in CR-9 at `tasks.md:37`.

**Impact.** The decision record sends the owner to the wrong card for title acceptance.

**Smallest fix.** Change the title-grid reference in D2 from CR-3 to CR-9.

**Blocking: no**