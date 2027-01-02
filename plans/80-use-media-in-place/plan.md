# Use media in place

**Project:** Use media in place

**Goal:** A creator names or drops a file or folder and each clip lands once, checked and ready to place; a later phase adds a Mac clone.

**Status:** active

**Owner:** generation-speed-orchestrator

**Estimate:** Must work about 4–5 engineering days; timeline folder drops add 0.5–1 day; phase 2 clone about 4–5 days plus a Mac session and pin move.

**Waiting on:** nothing owner-gated — owner D5 GO granted the `$0` Mac + Linux ext4 boxes for `IP-6` ([#5142/8201574644](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8201574644)); the Linux ext4 fallback half is proven ([`evidence/2026-12-29-ip6-linux-ext4/`](evidence/2026-12-29-ip6-linux-ext4/README.md)) and the macOS clone half is `$0` on a GitHub `macos-latest` runner at the pinned Plan 80 SHAs. `R` round 1 returned **HOLD** (2026-12-30) with two blocking findings; **R1.1** (astrid-agent relative-path clone import, `release/19/plan-80` `9dccfcd51 → 3c5759c4b`) and **R1.2** (astrid-app single-file/audio drops, `release/19/plan-80` `5c7c14d30 → 991578a30`) are integrated as bounded follow-ups; independent **R round 2 = ACCEPT** ([#5202/8224489598](https://github.com/banodoco/astrid-dev/issues/5202#issuecomment-8224489598)). Plan PRs open: astrid-agent#1153, astrid-app#600 (landing is the Lead's; astrid-runtime already landed 30 Dec 2026 at `5b6dbea4bc`). `IP-1`–`IP-5` and `RS1` (incl. `RS1.1`–`RS1.4`) have landed on `release/19/plan-80`; the R16 base and Plan 63 `DS-6` no longer gate it (`IP-4`'s card dependency is Plan 79 `LM-4`/`LM-8a`/`LM-8b`, checked by hand 20 Dec 2026). `R` runs at the end.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary): a creator's footage is usable from where it already lives. [F-002 — User control and recovery aren't fully proven](../../vision/gaps/F-002-safe-user-control.md) (supporting): Astrid reads only what the creator names or drops.

## Outcome and scope

Point Astrid at a file or folder through the CLI, a path in the creator’s chat message, or a chat drop: each media file imports once, is checked as real media, and is ready to place. Report skipped or refused files and reasons, continue after failures, prevent duplicates and leave originals untouched. Plan 79 already provides streaming, placeable handles and collision-safe folder keys; see the [scope review](evidence/2026-12-02-scope-review.md).

**Must:** IP-1 validates and imports media with an identity-derived default idempotency key (`dev`, `ino`, `size`, `mtime_ns`, `path`; the Runtime carries the content digest as `expected_digest`), returns placeable ids, skips hidden and non-media files with reasons, continues after failures and strips Windows copy-path quotes; preserve `import_file` and single-file result fields. IP-5 imports paths only from the creator’s own message. IP-4a handles folder drops in the chat composer. Prove the outcome on a real Linux stack. No Runtime change or pin move is required for must work.

**Should:** IP-4b handles folder drops on the timeline — landed inside `IP-4` on `release/19/plan-80` (`astrid-app#544`, 23 Dec 2026), no longer gated by Plan 63 `DS-6`.

**Phase 2 (carried from Release 17 into Release 19, cut first if time runs short):** IP-2 clone route, RS1, IP-3 clone-first Agent and real Mac proof — all landed on `release/19/plan-80`. The Agent Runtime pin is a separate commit after RS1 and Plan 79 and Plan 38 pin alignment. Same-volume macOS clones avoid a second full copy; typed refusals fall back to streaming. The Runtime retains its size limit and per-file refusals are reported. Linux cloning, desktop-shell dropped paths, true links and content-derived editor drop keys are later work; Plan 63 DS-6 owns the latter. D3 and D5 remain: only creator-named or dropped paths, no Runtime-served file browser.

## Sequence and proof

The manager rewrites cards first (R17-0), then IP-1 and IP-4a in parallel, IP-5 after IP-1, IP-4b after DS-6, merge `release/17/main`, prove and review; clone phase follows must work. Reserve `media_add.py:_selection` for IP-1 and use an R16 base containing Agent `ee2d63f6`. No Plan 38 gate applies to must work. Preserve Plan 63 import outcomes and replay, Plan 75 commit timing and Plan 77 parked-drop retry.

On a real Linux stack, import a folder with same-named clips in two subfolders, hidden and text files, corrupt media and a file over a lowered Runtime limit. Each receives its own result or reason and processing continues. Place returned clips in one commit, save, reopen and play; reimport adds no catalog rows and placement causes no second upload or temporary copy. A creator-message folder path imports and places; a path only in a tool result does not. A composer folder drop gives one gallery item per media file. Source digests and modified times remain unchanged. Optional owner checks cover Windows quoted paths and a Mac Finder folder including `.DS_Store`. Phase 2 adds the real Mac clone proof and boundary cases in the existing cards. Network drives, cloud placeholders and long Windows paths remain unproven.

## Completion

Completion is Plan 79's streaming and placement path plus this plan's in-place import, proved on a real stack (IP-6) with every source file left untouched:

- A folder with same-named clips in two subfolders, hidden and non-media files, corrupt media and a file over a lowered Runtime limit imports in one pass: each file gets its own result or refusal with its reason, and processing continues after a failure.
- The returned id, or a `variant:<id>` handle, places directly in one commit; save, reopen and play show the placed clips, and a reimport adds no catalog rows.
- Placement causes no second upload or temporary copy, and the source files' digests and modified times are unchanged after import and placement.
- A path in the creator's own chat message or a CLI path imports and places; a path that appears only in a tool result, a web page or a file does not.
- A composer folder drop gives one gallery item per media file, with hidden and non-media files counted and skipped before any import.
- `import_file` and the single-file result fields keep their existing behavior; trim, crop, mask and generation callers are unaffected.
- Windows copy-path quotes are stripped; the optional owner checks cover a Mac Finder folder including `.DS_Store`.
- Phase 2 adds the real Mac clone proof and its boundary cases in the existing cards. Network drives, cloud placeholder files (iCloud, OneDrive) and long Windows paths stay explicitly unproven. Two Completion cases are proved only indirectly on this head (IP-6): the creator-message-vs-tool-result path (case 4) is covered by the IP-5 docs-alignment tests, and a live composer folder drop (case 5) by the App unit drop tests.

See [inputs](inputs.md) for decisions and [tasks](tasks.md) for existing cards to be rewritten.
