# Tasks — One safe way for packs to save their data

[Plan](plan.md) · [Inputs](inputs.md) · [Design](design.md)

**Task ids:** `SV-n`. **Critical path:** SV-1, SV-3, SV-4, SV-7, R. SV-2, SV-5 and SV-6 can run beside it.

**Test inventory:** astrid-agent `tests/packs/recorder/test_records.test.ts`, `test_panel_keeps_words.test.tsx`, `test_panel_interleaving.test.tsx`, `test_takes.test.ts`, the add-to-Astrid tests, `documentsFake.ts`, and `tests/packs/starter/test_starter_panel.test.tsx`; World Explorer's library tests; astrid-app `src/sdk/index.test.ts`, `src/sdk/boundary.test.ts` and `config/vite/extensionImportMap.test.ts`.

**Commands.** `APP`, `PACK` and `AG` mean what [Plan 156's tasks](../156-recorder-and-pack-kit/tasks.md) say. Run `PACK` whole; it covers the Recorder and the starter.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| SV-1 The shared part: open record, one-step change and safe create over project documents, with contract tests that take a store as input | X: typing, a save in flight, a lost reply, a late read and an agent's save can interleave, and a wrong order still passes simple tests | Plan 156 branches with RP-18 and RP-21 | astrid-app new `src/sdk/records.ts`, `src/sdk/records.contract.ts` (tests only), `src/sdk/index.ts`, `config/governance/sdk-public-api-approvals.json`, `config/testing/lanes.ts` | `APP src/sdk/records.test.ts src/sdk/index.test.ts src/sdk/boundary.test.ts` (first new): each guarantee in design.md section 3 in both orders, with and without pack rules; removing the lost-reply check or the late-read check fails a test | [ ] waiting on Plan 156 |
| SV-2 Run the same tests on a test-only store that keeps cards and lines as rows | N | SV-1 | astrid-app new `src/sdk/records.rows.test.ts` and its test-only store on Node's or the repository's existing SQLite; nothing shipped | `APP src/sdk/records.rows.test.ts`: the whole contract passes; a line edited while its card moves is a clash; leaving out the parent revision check fails that test | [ ] waiting on SV-1 |
| SV-3 Move the pack starter's notes onto it, then measure | N | SV-1 | astrid-agent `astrid/core/pack/starter_ui/ui/editor/notes.ts`, `NotesPanel.tsx`, `tests/packs/starter/`; the pack's needed Astrid version, and its refusal on an older one, in the existing pack validation | PACK, and `AG tests/core/pack/test_panel_rules.py`: existing notes tests pass; a lost reply no longer leaves a note unsaved; an older Astrid refuses the pack with the reason. Record lines before and after: `notes.ts` must fall from 270 to 150 or fewer, or the project stops here | [ ] waiting on SV-1 |
| SV-4 Move Recorder scripts onto it | X: the Recorder has drafts in each field as well as in the script, and a choice made on one must not drop the other | SV-3 | astrid-agent `astrid/packs/recorder/ui/recorder/records.ts`, `session.ts`, `ConflictBox.tsx`; `typed.ts` and the script format do not change | PACK: every existing lost, late and clashing edit case passes with its expected result unchanged; a script saved by the earlier version opens and saves with the same content; the lines removed are recorded | [ ] waiting on SV-3 |
| SV-5 Move Recorder takes onto the safe create and one-step change | N | SV-3 | astrid-agent `astrid/packs/recorder/ui/recorder/takes.ts:createTake`, `setArchived`; the order of steps in `addToAstrid.ts` does not change | PACK: the take and add-to-Astrid tests pass unchanged, including every stop and retry | [ ] waiting on SV-3 |
| SV-6 Move World Explorer's list saving onto the one-step change | N | SV-3 | astrid-agent `astrid/packs/rendering/ui/threejs-live-editor/explorer/library.ts:updateLibrary` | The existing library tests, found and named at dispatch: two viewers adding different worlds keep both; a load that changes nothing writes nothing | [ ] waiting on SV-3 |
| SV-7 Guide, and a fresh agent makes a new pack with it | N | SV-3, SV-4 | astrid-agent `astrid/core/resources/skills/pack-builder/SKILL.md`, `docs/packs/data-storage.md`; astrid-app `docs/video-editor/extension-author-contract.md`; evidence in `plans/158-shared-pack-saving/evidence/new-pack.md` | A fresh, uncoached agent makes a pack with two kinds of data on an isolated setup, writes no save or retry code, and keeps both edits when the panel and an agent change one record; stumbles are recorded | [ ] waiting on SV-3 and SV-4 |
| R Review rounds (at most 1) | S | all other tasks | read-only | The [review workstream](../../agent/roles/manager/review.md): lost or overwritten edits, false "saved" reports, the public interface, and whether rows still fit; findings become rows `R1.<n>` | rounds used: 0 of 1 |

Total review budget: 1 round, once the owner confirms it.

**No saved data moves.** Every card keeps document ids, kinds, formats and contents. If one cannot, stop and flag it.

**Left for release qualification:** the joined App and Agent in a real browser, with the Recorder open while an agent edits the same script.
