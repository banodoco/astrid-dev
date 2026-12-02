# Use media in place

**Project:** Use media in place

**Goal:** A creator names or drops a file or folder and each clip lands once, checked and ready to place; a later phase adds a Mac clone.

**Status:** queued

**Owner:** Unassigned

**Estimate:** Must work about 4–5 engineering days; timeline folder drops add 0.5–1 day; phase 2 clone about 4–5 days plus a Mac session and pin move.

**Waiting on:** Plan 63 DS-6 for timeline folder drops; Agent #720 merged #718 at `ee2d63f6`; use an R16 base containing it. Phase 2 pin follows RS1 and Plan 79 and Plan 38 pin alignment. The must work can start now.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary): a creator's footage is usable from where it already lives. [F-002 — User control and recovery aren't fully proven](../../vision/gaps/F-002-safe-user-control.md) (supporting): Astrid reads only what the creator names or drops.

## Outcome and scope

Point Astrid at a file or folder through the CLI, a path in the creator’s chat message, or a chat drop: each media file imports once, is checked as real media, and is ready to place. Report skipped or refused files and reasons, continue after failures, prevent duplicates and leave originals untouched. Plan 79 already provides streaming, placeable handles and collision-safe folder keys; see the [scope review](evidence/2026-12-02-scope-review.md).

**Must:** IP-1 validates and imports media with content-derived keys, returns placeable ids, skips hidden and non-media files with reasons, continues after failures and strips Windows copy-path quotes; preserve `import_file` and single-file result fields. IP-5 imports paths only from the creator’s own message. IP-4a handles folder drops in the chat composer. Prove the outcome on a real Linux stack. No Runtime change or pin move is required for must work.

**Should:** IP-4b handles folder drops on the timeline after Plan 63 DS-6.

**Phase 2 in Release 17, cut first if time runs short:** IP-2 clone route, RS1, IP-3 clone-first Agent and real Mac proof. The Agent Runtime pin is a separate commit after RS1 and Plan 79 and Plan 38 pin alignment. Same-volume macOS clones avoid a second full copy; typed refusals fall back to streaming. The Runtime retains its size limit and per-file refusals are reported. Linux cloning, desktop-shell dropped paths, true links and content-derived editor drop keys are later work; Plan 63 DS-6 owns the latter. D3 and D5 remain: only creator-named or dropped paths, no Runtime-served file browser.

## Sequence and proof

The manager rewrites cards first (R17-0), then IP-1 and IP-4a in parallel, IP-5 after IP-1, IP-4b after DS-6, merge `release/17/main`, prove and review; clone phase follows must work. Reserve `media_add.py:_selection` for IP-1 and use an R16 base containing Agent `ee2d63f6`. No Plan 38 gate applies to must work. Preserve Plan 63 import outcomes and replay, Plan 75 commit timing and Plan 77 parked-drop retry.

On a real Linux stack, import a folder with same-named clips in two subfolders, hidden and text files, corrupt media and a file over a lowered Runtime limit. Each receives its own result or reason and processing continues. Place returned clips in one commit, save, reopen and play; reimport adds no catalog rows and placement causes no second upload or temporary copy. A creator-message folder path imports and places; a path only in a tool result does not. A composer folder drop gives one gallery item per media file. Source digests and modified times remain unchanged. Optional owner checks cover Windows quoted paths and a Mac Finder folder including `.DS_Store`. Phase 2 adds the real Mac clone proof and boundary cases in the existing cards. Network drives, cloud placeholders and long Windows paths remain unproven.

See [inputs](inputs.md) for decisions and [tasks](tasks.md) for existing cards to be rewritten.
