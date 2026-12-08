# Inputs — Media short ids, follow-up

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner has decided the split and the delete rules (recorded under Owner decisions, D1 to D4, owner session [session_011EzfW4BJ221kXBNRB4xQcG](https://claude.ai/code/session_011EzfW4BJ221kXBNRB4xQcG), 8 Dec 2026), not the plan as written here. The challenge has run (below). Next: the owner accepts this scope and answers D5 to D8. A scope PR or no objection is not approval.

**Prior art:** Audit of `release/17/main` in all three repositories, 8 Dec 2026, in #3588 (Agent `cbf0d3244`, Runtime `def73d7c`, App `bf30631f0`). The sense check re-read the claims below from source; its corrections are applied to the cards, and every fact on a card is still re-checked at dispatch.
- `astrid/sdk/media_ids.py` and `media_handles.py` already accept full digest, bare hex, prefix of 8 or more, `run:`, `task:` and `ref:`; the first slice makes one resolver of them.
- Runtime `GET /v1/projects/{p}/objects` filters only on generation metadata; every media route takes the full digest only, and a short id gets 404.
- Real data, one film project, 1,832 catalog rows: 662 are pictures, video or audio and 1,170 are JSON receipts, zips, logs and code; a 6-hex prefix was already unique across all rows.
- Source read by the sense check: Runtime already stores each run output's `role`, `durability` and `generation_id` in `managed_output_associations` (`canonical_schema.py:341-363`), so run files are derivable; `project_objects.relation` is an ownership key, not a classification; no byte deletion exists; Runtime is at schema 33; eight Agent sites and the App's archive import page the whole objects list; `media show` pages the project at 50 rows (`remote.py:1969`).
- No media delete, archive or GC in the CLI, SDK `RemoteMedia` or Runtime. The editor gallery delete sends a raw id to a different store.
- Docs: only `timeline/visualize-advanced` says a short id works; `docs/guides/cli-journeys.md` shows `M_01ABC`, which the system never produces. `downloadMedia.ts:55` names files `media_<first 8 chars>` with the `sha256:` label left in.
- Related: #3471 (generated media refused by handle; timeline placement, outside this plan), #2673 (`media list` pagination), #1274 (cross-project assets), [Plan 129](../129-open-creative-documents/plan.md) Phase A (media identity inventory, `plan.md:25`; this plan does not wait for it).
- Contract review of astrid-agent `release/17/media-short-ids` (`docs/reference/media-ids.md`, still being refined; coordinator, 8 Dec 2026): the Runtime owns uniqueness through a resolve route and a `short_id` on every row; `listed_by_default` is an interim client rule that the Runtime classification replaces; thumbnails are images but run artefacts, and JSON scene assets and transcripts are real inputs; `astrid/sdk/timeline/edits.py` (about 781 to 787) stores dict-form `media_id` and `content_sha256` raw. Recorded as design input, not as an owner decision.
- Negative finding: nothing in [strategy.md](../../strategy.md) or a vision gap names media identity, so the plan is recorded as a foundational enabler rather than closing a gap.

**Approach:** Extend what exists: one classification (derived from stored output roles) and one resolve step in Runtime, then thin uses in App and CLI. Rejected: a second, project-local alias scheme (a second id to learn); storing the short form (it changes as the catalog grows, so it is computed); hiding run files only in clients (every client would repeat the filter, and the owner asked for one classification); a new classification column and backfill as the first step (the Runtime already stores the roles it needs; kept as the alternative if D8 says so); doing delete as soft-hide only (open decision D6). Doing less (display only, no delete) was offered by the first-slice split and is what runs now.

**Challenge:** Reviewed — [sense check](evidence/sense-check.md) of 8 Dec 2026 (a fresh reviewer, claims checked against Runtime `def73d7c`, Agent `cbf0d3244`, App `bf30631f0` and the first slice `109cd01a8`): verdict HOLD on the pack as drafted, ten findings, all adopted or recorded in its outcomes table and the [card check](evidence/card-check.md). Adopted: opt-in class filter with the default listing unchanged (eight callers need the full list), classification derived from stored output roles instead of a new column and backfill, route `/objects/resolve` with Runtime's 422/404/409, contract and generated-client work in MS-1, `short_id` over all distinct digests, a new Agent card MS-10, wrong locations fixed, estimate raised to 14 to 17 days. Left to the owner: D5 to D7 with the code facts on MS-5, and new D8. A fresh session re-checks the edited pack before `plan ready`.

**Proof and limits:** Generated fixtures only; one table-driven cross-repo test (MS-7). Not shown here: installed builds, other operating systems, a real project, byte-level garbage collection across projects.

**Review rounds:** Recommended, pending the owner's agreement: RS1 after MS-3 at most 1 round (it protects MS-4 to MS-7, which build on the Runtime route shapes, error codes and classification field), and R at most 1 round, 2 in total. A route label adds no review.

**Run start:** Pending — No run is authorized. Next: the owner's go, then the fields from the template.

**Release placement and priority:** none made. Recommendation only: not before the first slice lands; the owner or the Lead decides the release, and a line in [priority.md](../priority.md) is theirs to add.

## Eight statements to react to

Optional ([ten vivid statements](../../agent/shared/workstreams/plan.md#ten-vivid-statements)). Each is true of the plan as written; say "no, not that" to any. Reactions go below as decisions.

1. **S1.** People see an 8-character id, like a git short hash, in every list and panel; the 64-character digest appears only in `--json`, receipts and the Runtime.
2. **S2.** The id is never stored: it is the shortest unique prefix now, so a long-lived note holding one can become ambiguous, and then it is refused with the matches listed, never guessed.
3. **S3.** A wrong id says what is wrong: malformed, missing or ambiguous, instead of "not found" for all three.
4. **S4.** Run files (logs, receipts, zips, code) are hidden by default everywhere and one switch shows them; the line between real media and run files comes from one Runtime classification, not guessed by each screen.
5. **S5.** Existing objects get that line from the roles the Runtime already stored for run outputs; where those cannot tell (a transcript and an export plan are both a JSON `result`), it lists the object instead of guessing.
6. **S6.** Search finds media by short id, filename, reference name or type, and pasting a short id into the editor opens that media.
7. **S7.** Media can finally be deleted, one at a time or in a batch (for example every run file), and media used only by undo history is deleted after one explicit confirmation, not blocked.
8. **S8.** Not decided here, and the likeliest to be controversial: whether media in use by a timeline's current head can be deleted at all, whether bytes are really removed, and what undo does afterwards.

## Owner decisions

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)); this plan adds the rulings below. Source for each: the owner, in this Claude session, [session_011EzfW4BJ221kXBNRB4xQcG](https://claude.ai/code/session_011EzfW4BJ221kXBNRB4xQcG), 8 Dec 2026.

- **D1 — Discovery everywhere.** Short ids are shown and searchable wherever media is listed or shown, and the long digest is mostly hidden: "we need for media IDs, we need to think through discovery, so like that everywhere you list the media items or show them that there you can find them. Like we don't even have to show the longer ones ... the 64 one ... I probably could more or less hide that" (owner, 8 Dec 2026).
- **D2 — Every operation takes it.** "all the different operations that work on it, for example, like deleting media, placing something on a shot, placing within a shot ... work with the short one, and then everywhere you search it, you find that." (owner, 8 Dec 2026).
- **D3 — Split and follow-up.** "Could we just do ... 0, 1, and 2 now? And then put the rest on like a follow-up project." Tasks 0 to 2 of #3588 run now, outside this plan, on astrid-agent `release/17/media-short-ids`; the owner also said "And 3 makes sense." for the Runtime task (owner, 8 Dec 2026).
- **D4 — Delete rules and real media versus run files.** "in use, undo should, basically not block it. We should have like confirm to delete if it's in the history. But we should have a batch way to do that." and "And we obviously need a way to delineate real media from just run files and such." Planner's reading, for the owner to correct: media referenced only by undo history or older revisions does not block deletion but needs an explicit confirmation; batch delete is required (many items, or all items matching a filter such as all run files); the stored real-media versus run-file classification is MS-2 (owner, 8 Dec 2026).

### Open, not decided

D5 to D7 block MS-5 only; D8 blocks MS-2's shape. Default if undecided: refuse (D5), hide the catalog row only (D6), undo skips to the nearest revision whose media exists and says so (D7), derived classification (D8). Needed before MS-5 and MS-2 are dispatched. The defaults for D6 and D7 differ from the recommendations below them; the owner aligns them when ruling. Code facts for D5 to D7 are on the MS-5 card and in [sense check F6](evidence/sense-check.md): removing a catalog row breaks history restore at 15 or more ownership checks, and no byte removal exists.

- **D8 — Stored or derived classification.** Raised by the sense check; the planner's reading of D4 said "stored". Options: derive real media versus run file from the roles the Runtime already stores (no schema change, about 1 day); or add a per-project column on `project_objects` (schema 34, migration, backup and contract work, 2 to 3 days). Recommendation and default: derived, with a stored column only if a screen needs an override a role cannot give.
- **D5 — Media used by the current head** of a timeline, shot plan or reference. Options: refuse; or confirm-and-break (the use then shows as missing). Recommendation: refuse by default, with a forced confirm-and-break only on explicit flag, since history-only use is already the owner's confirm case.
- **D6 — Hard delete or hide.** Content-addressed bytes can be shared across projects, so a project-level delete may remove only the project's catalog row, with bytes collected when no project uses them. Options: remove the row and collect unreferenced bytes later; remove bytes at once when unshared; hide only. Recommendation: remove the row now, collect bytes when no project uses them.
- **D7 — Undo or redo reaching a revision whose media was deleted.** Options: refuse that step; skip to the nearest revision with its media; restore with a placeholder showing the missing short id. Recommendation: placeholder showing the short id, so history stays navigable.

## Source identities

Planning base: astrid-dev `origin/main` at `d323c2bc`. Audit read (by #3588, not by this planner): Agent `cbf0d3244`, Runtime `def73d7c`, App `bf30631f0` on `release/17/main`. First slice: astrid-agent branch `release/17/media-short-ids`, running, not yet landed; its commit is recorded before MS-1 is dispatched. Before code work, each task records the actual repository, ref and SHA and its integration destination ([branches](../../agent/shared/pipeline.md#branches-and-pull-requests)); none is guessed here, and no release is assigned.

## References

- [#3588](https://github.com/banodoco/astrid-dev/issues/3588) (the audit and proposal), [#3471](https://github.com/banodoco/astrid-dev/issues/3471), [#2673](https://github.com/banodoco/astrid-dev/issues/2673), [#1274](https://github.com/banodoco/astrid-dev/issues/1274); [Plan 129](../129-open-creative-documents/plan.md).
- Owner session: https://claude.ai/code/session_011EzfW4BJ221kXBNRB4xQcG
