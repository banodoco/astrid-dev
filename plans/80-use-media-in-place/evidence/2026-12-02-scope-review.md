# Plan 80 for Release 17: scope review

Advisor: a fresh Claude Opus session with Codex Luna helpers, read-only, requested by the Release 17 Lead on 2 Dec 2026. Refs read: Agent `b005b6a335` (the live tip of `release/16/main`), Runtime `1c90c743`, App `c53ebecb`.

## Summary

1. Release 17's reliability promise: "name or drop a file or folder, and every clip in it lands once, checked, ready to place." The macOS clone is a separate feature.
2. Release 16 already landed Plan 79 (streaming, the end of the 64 MiB cap, placeable handles) and collision-safe folder keys.
3. What remains: `media import` still uses a route that doesn't check the file is real media, so placing its result uploads the whole file a second time. Folder import stops at the first failure and imports junk files. The editor silently ignores a dropped folder. Chat has no rule for pasted paths.
4. The must work is about 4–5 engineering days. It needs no Runtime change and no pin move. Plan 38 doesn't gate it.
5. The advisor recommended moving the clone (IP-2, RS1, IP-3, the Mac proof) to Release 18. **The Lead's decision, accepted by the owner on 2 Dec 2026, differs:** keep the clone in Release 17 as a second phase after the must work, cut first if time runs short.

## 1. What the plan promises creators

Point Astrid at a file or folder, from the CLI, by pasting its path into chat, or by dropping it on the chat. Each media file is imported once and checked as real media, ready to place. Anything skipped or refused is listed with its reason. Importing again never makes duplicates. Originals are never touched. Phase 2: on a Mac, a same-volume clone avoids a second full copy.

Failures today:
- **astrid-dev #2576 and #2596:** `astrid media import <dir>` then a commit adding the clips; the commit was refused. The admission fix is on `release/16/fix-2576` `f7e52b4ec` and astrid-agent #718 (open, not on `release/16/main`).
- **#1235 "media handle needs one exact catalog variant":** editor drops use a random key each time (`dataProvider.ts:1417`), the Runtime makes a new catalog entry per key (`service.py` about 6027–6056), and placement refuses when there is more than one match (`media_add.py` about 96–98).
- **Placing a `media import` result copies the file again:** `store.py:catalog_project_object` (about 559–617) copies the stored object to a temp folder, hashes it and uploads it again.
- **`import_file` uses the objects route:** `remote.py:1855` uses a random key and does no media check.
- **Folder import stops and imports junk:** `import_directory` (`remote.py:1935–1979`) returns at the first failure and imports `.DS_Store` and text files.
- **The editor silently ignores dropped folders:** `AgentChatComposer.tsx:66–72`, `useExternalDrop.ts:130–140`, `GenerationsDropChip.tsx:52–60` read only `dataTransfer.files`.
- **Chat has no rule for paths:** only `astrid/core/resources/skills/references/SKILL.md:21–25` mentions `media import`.

## 2. Already done

- Plan 79 on `release/16/main`: Runtime LM-1 `59a4bb28` (#141); Agent LM-2 `f8c26902d2` and LM-3 `e7f32a7d4d` via #714 `cf0708b1` (Agent pins Runtime `6edc705d`); App LM-4, LM-5, LM-7, LM-8a, LM-8b via #418 `3ff7ecf8`. Open: LM-6 (live proof) and R.
- Agent `f055d7222b`, `fabee684fa` (29 Nov): collision-safe folder keys, `--include`, `--dry-run`.
- Effect on rows: the "Today" paragraph's 64 MiB cap and collision claims are stale; IP-1's folder-key part is done; timeline add by path already streams with a content-derived key (`media_add.py:57–66`); the branch name becomes `release/17/plan-80`.
- Runtime facts still hold: no clone route; `fsclone.py` clones by name and only workspace adoption uses it; the browser door's allowlist is at `door.py:223`; abandoned uploads are swept at `service.py:763`; the size limit at `cas.py:16` can only be lowered.

## 3. What is left

- **A. One import that checks media (Agent), must.** IP-1, rewritten: `import_media_file` sends files through `media-imports` with probe metadata and a content-derived key, returns `generation_id` and `variant_id`; `_selection` accepts that result or a `variant:<id>` handle; folders skip hidden and non-media files with a reason, keep going after a failure, one result per file; strip Windows' copy-path quotes; `import_file` (used by trim, crop and mask) stays unchanged. This also removes the extra copy when placing.
- **B. Chat path rule, must.** IP-5: import only paths that appear in the creator's own message.
- **C. Editor folder drops.** Must for the chat composer (IP-4a); should for the timeline (IP-4b, after Plan 63's DS-6).
- **D. Proof, must.**
- **E. Phase 2, the clone (in Release 17, cut first):** IP-2, RS1, IP-3 and the Mac proof, with D9's pin as its own commit after RS1 and after Plan 79's and Plan 38's pin alignment. Linux cloning stays later. Also later: a content-derived key for editor drops (Plan 63's DS-6 owns `importOperationId`).

## 4. The first cards

1. **R17-0 records card (now):** rewrite `plan.md`, `tasks.md` and `inputs.md` to this scope.
2. **IP-1 (astrid-agent):** `astrid/sdk/remote.py`, `astrid/sdk/media_handles.py`, `astrid/sdk/timeline/media_add.py:_selection`, `astrid/core/cli/domain_media.py:_cmd_import`. #718 touches `timeline/sync.py` and `commit_session.py`, next to these files but not overlapping; reserve `_selection` for IP-1; merge #718 forward once it lands. Keep the single-file result's fields (`store.py:import_media` reads `object_id`, `digest`, `media_type`).
3. **IP-4a, composer (astrid-app):** a new `src/shared/lib/media/collectDroppedMedia.ts` plus the drop handler in `AgentChatComposer.tsx`. No open Release 16 PR touches these files.
4. **IP-5, after IP-1:** `references/SKILL.md`, `docs/guides/cli-journeys.md`, `astrid/packs/_core/docs/SKILL.md`.

## 5. Dependencies

Plan 38 gates nothing in Plan 80. Plan 79: every code gate is met; if LM-6 moves to Release 17, run Plan 80's proof in the same session. Plan 63's DS-6 lands before IP-4b. Release 16: freeze 3 Dec 08:00Z, then no hosted CI until it is announced; #718 should land before the final proof. Order: records now → IP-1 and IP-4a in parallel → IP-5 → IP-4b after DS-6 → merge `release/17/main` → proof → R → phase 2 clone.

## 6. The proof that ends it

On a real Linux stack (no owner machines needed): a fixture folder with `a/clip.mp4`, `b/clip.mp4`, `.DS_Store`, a `.txt`, a corrupt `.mp4`, and one file over a lowered `RUNTIME_MAX_OBJECT_BYTES`; each file gets a result with its own reason and the run continues; all clips placed in one commit by the returned ids, saved, reopened and played; re-importing adds no new catalog rows; placing does no second upload or temp copy. Chat: a folder path in the creator's own message is imported and placed; a path only in a tool result is not. Editor: a folder dropped on the composer becomes one gallery item per media file. Originals: digest and modified time unchanged. Optional owner checks (two 10-minute checks batched with Plan 09's sessions): a quoted Windows "Copy as path" folder; a Mac Finder folder drop including `.DS_Store`. Phase 2 adds the real-Mac clone proof. Not proven: network drives, cloud placeholder files, long Windows paths.

## 7. Size and decisions

Must about 4–5 engineering days (IP-1 2–2.5, IP-4a 1, IP-5 0.5, proof and R 1); should IP-4b 0.5–1 day; phase 2 clone about 4–5 days plus a Mac session and a pin move.

Owner decisions (decided 2 Dec 2026 on the Lead's recommendation):
- D10 (new): the clone stays in Release 17 as phase 2 after the must work, cut first if time runs short.
- D8: keep option (a); Plan 79 already ships the Runtime's own size refusal, and folder import reports it per file and carries on.
- D9: approve the Runtime pin as its own commit after RS1 and after Plan 79's and Plan 38's pin alignment.
- D3 and D5: unchanged.
