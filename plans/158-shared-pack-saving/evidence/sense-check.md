# Independent check of Plan 158

31 December 2026, of the draft at astrid-dev `382621e3`, by a fresh high-judgment reviewer that wrote none of it. Every finding is applied in the current plan.

**HOLD.** Extract the save coordinator, not a second storage framework. The proposal is useful, but its interface cannot yet preserve all three consumers’ behavior, and its row proof tests a different guarantee from the Recorder’s.

Reviewed astrid-dev `382621e3` against `49fa0b22`, Agent `a6d8607c1`, App `31220844b`, and unlanded Release 19 branch deltas. Source review only.

1. **Blocking — Opening a record has no initial value.** `design.md:23–51` makes `openRecord` synchronous with only an ID, yet `value()` immediately returns `T`. Recorder opens an already-read record; notes open list results (`records.ts:531–545`, `notes.ts:212–239`). Accept an admitted `Stored<T>` as the seed, expose the stored snapshot and writing/error state, and define the result unions. Preserve document metadata where consumed, including `updatedAt` (`takes.ts:745–749`). Keep listing pack-owned.

2. **Blocking — Rebase needs two distinct bases.** `design.md:37–41,61–66` omits what the user saw versus what actually landed. Save line A, agent changes B, user types B during the save: rebasing later edits against the acknowledged record alone silently overwrites B. Preserve `seen`, stored base and sequence; recheck later edits against the witnessed prefix (`records.ts:566–588`; `test_records.test.ts:714–743`). Serialize saves and both decisions, recheck after awaits, override once only, and return ordinary conflict on a raced override. Preserve combined-schema failure as a clash, not a generic refusal (`test_records.test.ts:688–712,778–810`).

3. **Blocking — Equal content proves convergence, not authorship.** `design.md:63–68` conflates the two. Two tabs increment 0 to 1; one gets 409 and sees 1. Counting both successful loses an increment. Retry a **definite** stale change against current state; never blindly repeat a non-idempotent change after uncertain transport. Distinguish satisfied value, confirmed write, conflict, refusal and uncertain outcome. App updates mint fresh keys; creates reuse ID-derived keys (`dataProvider.ts:424–437`). Preserve explicit retry after transport failure (`test_records.test.ts:342–362`, `test_add_to_astrid.test.ts:318–335`). A 409 also means authority mismatch: never retry that (`client.document-authority.test.ts:125–135`).

4. **Blocking — Lifecycle and starter semantics are missing.** `design.md:43–51,70` says close but offers no close. Bind operations to the original surface/project/kind/ID and open generation; invalidate retries and late results on disposal. Use request generations, not ordering opaque revisions. Test two handles, project switch mid-write, stale decisions during reread, deletion and unreadable replacement. Notes also needs an explicit drain after joined saves, list invalidation after create, and vanished-draft retention (`test_starter_panel.test.tsx:173–195,240–285`). Keep these behaviors without a second queue.

5. **Blocking — Create and change need pack-specific outcomes.** Keep both helpers. Script creation supports a changed retry over its exact earlier payload (`records.ts:193–204`); take creation needs `already` and the conflicting value for field differences (`takes.ts:501–512`). Preserve Add’s independent live verification. Archive must start from the caller’s version and return conflict if another archive wins (`test_takes.test.ts:504–525`). Allow seeded changes and an explicit conflict/no-op result. World Explorer requires **four** attempts, non-409 propagation and normalized no-op comparison (`test_world_explorer_library.test.ts:75–110`); make the bound configurable and leave normalization pack-owned.

6. **Blocking — SV-2’s claimed conflict is incorrect.** Moving a card does not change its line’s parent ID or within-card index (`script.ts:269–279`, `records.ts:451–464`). The aggregate CAS should fail first; Recorder can then merge. Moving the **line** must clash. Plan 57 permits parent bumps but requires per-row expected versions and allows direct SQL (`57/design.md:142–149`). Require atomic parent-plus-affected-row checks, coherent reads and every writer participating; otherwise explicitly limit compatibility. Remove the one-line migration claim: listing and integer `script_version` also matter (`take.v1.json:23–26`). Keep a small transactional contract witness; SQLite itself can wait for Plan 57.

7. **Blocking — Base and ownership are wrong.** `inputs.md:43–47` proposes stacking, forbidden by `agent/shared/workstreams/plan.md` under “A deliberate base.” The published Agent Plan 156 head `b05c2da45` lacks the starter and takes. Wait for landed inputs or split prerequisites through release main. Active Plan 145 TH-3 already renames the library to `packs/threejs_worlds/...` (`b09982f70`); coordinate that writer and vendor refresh. Plan 139 IP-2 is Python/CLI, not competing SDK ownership (`139/tasks.md:20`).

8. **Non-blocking — Measure avoided complexity, not file relocation.** `tasks.md:15–19`, `plan.md:57–65`: **[INFERENCE]** 5–8 days is optimistic with compatibility and three migrations. Keep the starter stop, but count panel glue and added SDK code alongside deleted lines; treat 150/300 as targets, not incentives to compress. Move the fresh-author experiment before Recorder migration. One final review is proportionate with the corrected contract fixtures.

### Card check

SV-1 | FIX Define seeded snapshots, outcomes, disposal and concurrency fixtures; retain X; wait for landed SDK prerequisites and owner go.

SV-2 | FIX Distinguish stale parent CAS from semantic conflict; prove atomic child guards and both move cases; retain N after SV-1.

SV-3 | FIX Replace nonexistent `test_panel_rules.py` with `test_editor_entry_rules.py`; scope `cli_basic.py`, `editor_entry.py`, App shared-module compatibility and import-map proof (`editor_entry.py:124–129`, `extensionImportMap.ts:37–44`); wait on SV-1.

SV-4 | FIX Preserve two-base and typed-field fixtures, changed create retry and numeric recording revision; retain X; wait on measured starter gate.

SV-5 | FIX Pin `test_takes.test.ts`, `test_add_to_astrid.test.ts`, `test_panel_add.test.tsx`; include old take fixture and archive conflict; wait on starter gate.

SV-6 | FIX Resolve TH-3 successor path; name `tests/packs/rendering/test_world_explorer_library.test.ts` and add a checkout wrapper/registration (`lanes.ts:8–28`); wait on starter gate and agreed writer.

SV-7 | FIX Include both pack-builder guides, generated fixture, venue and observable conflict-resolution outcome; start after SV-3, not SV-4.

R | WAITING on all retained cards, joined candidate and owner agreement to at most one round.
