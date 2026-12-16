# Media short ids, follow-up

**Project:** Media short ids, follow-up

**Goal:** A creator or agent refers to any media by one short id everywhere, finds it by id, filename or name, sees real media apart from run files, and can delete media safely, singly or in batches.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 20–26 engineering days across Runtime, Agent and App, in three phases (raised from 8–11 by the [sense check](evidence/sense-check.md) to 14–17, then to this by D6's hard delete; the Agent write guard left with the first slice). Phase 1, identity, classification and search, 6.5–8: Runtime resolve, contract and clients 1.5–2, derived classification 1, search 1, App 2–3, Agent CLI list and search 1. Phase 2, delete, 12–16 (hard, and 5.5–7 before D6): catalog delete 3–4, history and undo placeholders 3–4, byte removal 3–4, CLI, SDK and editor delete 1.5–2, placeholder display 1.5–2. Phase 3, proof and docs, 1.25–1.75. Risk sits in phase 2: byte removal cannot be undone.

**Waiting on:** The first slice, running outside this plan on astrid-agent `release/17/media-short-ids` (the short-id contract, the one resolver, the `media_type` classifier, short ids wherever a finished task appears and in `timelines show`, and short ids, `run:`, `task:` and `ref:` accepted wherever media is placed); and the owner accepting this scope and its Release 18 placement. D5 to D8 are decided.


**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — every media operation and listing in Agent, Runtime and App uses one referable id, so later projects (Plan 129 Phase A, #1274, #2673) build on one identity instead of the full digest.

## Outcome and scope

One short media id, the shortest unique prefix of the digest (at least 8 hex, no label, never stored), is how media is shown, searched and named in all three products. This plan is the follow-up to the first slice, which is being built outside it on astrid-agent `release/17/media-short-ids` and is not part of it: the contract, the single resolver `resolve_media_ref` (short, full, `run:`, `task:`, `ref:`), the interim `media_type`-based `is_placeable_media` classifier, short ids wherever a finished task appears (`tasks follow`, `show` and `list`, `runs show`, generate and render results) and in `timelines show`, and short ids, `run:`, `task:` and `ref:` accepted wherever media is placed, timeline SDK swap and placement included. That covers the `edits.py` write guard, which this plan no longer carries. Placement of generated media by handle is #3471.

**In:**
- **Runtime.** Project-scoped prefix resolution, with distinct malformed, missing and ambiguous errors (a short id gets 404 today). Search by short id, filename, reference name and type, as opt-in filters on the existing objects route; its default listing is unchanged. A classification of every object as real media or run file, derived from the roles the Runtime already stores for run outputs (no schema change, as D8 ruled), with a dry-run listing of what it cannot decide. In one real project 1,170 of 1,832 rows were run files.
- **App (editor).** A shared short-id helper; the short id and a copy action in the asset panel, gallery, inspectors and generations pane; search by short id and filename; pasting a short id resolves; run files hidden by default; the `downloadMedia.ts:55` file-name fix.
- **Agent.** `media list` shows the short id and takes the search flags, hides run files by default and adds them with `--run-files`; `media show` and `media_open.py` use the resolve route; the CLI and SDK print the delete placeholder.
- **Delete,** which exists nowhere today (no CLI, SDK or Runtime route), as D5 to D7 ruled: single and batch; refused while the current head uses the media unless forced; confirmation when only history uses it; the file removed once no project uses it; history, undo and restore return a placeholder showing the short id.
- **Proof and docs.** One table-driven test of every id form against every operation across the repos; the docs teach the short form and `docs/guides/cli-journeys.md` loses its `M_01ABC` shape.

**Out:** the first slice above (including the `edits.py` write guard and timeline SDK swap and placement, which it covers); timeline placement of generated media (#3471); `media list` pagination (#2673); cross-project assets (#1274); Plan 129's identity inventory (this consumes it if it lands first); any change to how digests are computed or stored.

## Existing work and decision

Build on the contract and resolver being delivered in the first slice and on Runtime's content-addressed object catalog; derive the classification from stored roles and add a resolve step rather than a second id scheme. The owner chose this split (first slice now, the rest as a follow-up project), the delete rules (D4 to D7) and the derived classification (D8); see [inputs.md](inputs.md#planning-evidence). Evidence is the audit in [#3588](https://github.com/banodoco/astrid-dev/issues/3588), the sense check, and the planner's delete code check against Runtime `def73d7c`; the delete cards have not had a second reader.

## Sequence and readiness

Runtime first: MS-1 (resolve and errors) and MS-2 (classification and backfill) in parallel, then MS-3 (search), which needs both. After a review stop on that Runtime contract (RS1, recommended), MS-4 (App) and MS-10 (Agent CLI and SDK list, search and show) start, and so does the delete chain, in Runtime: MS-5 (catalog delete, D5 check, batch), MS-11 (history, undo and restore tolerate deleted media, the D7 placeholder; ships in the same release as MS-5) and MS-12 (byte removal, D6). A second review stop, RS2, reads that chain before any client can call delete. Then MS-6 (delete in CLI, SDK and editor) and MS-13 (placeholder display in App and CLI). MS-7 (cross-repo table test, after MS-4, MS-6, MS-10 and MS-13) and MS-8 (docs) close it.

**Phases.** 1: identity, classification, search (MS-1 to MS-4, MS-10, RS1), 6.5–8 days, valuable alone. 2: delete (MS-5, MS-11, MS-12, RS2, MS-6, MS-13), 12–16 days; MS-5 and MS-11 ship together, and MS-6 waits for RS2. 3: proof and docs (MS-7, MS-8, R), 1.25–1.75 days. Phase 1 can ship without phase 2.

**Risks.** (1) Byte removal is irreversible: a wrong re-check deletes a file another project, an in-flight import or a generation still needs. Its proof (MS-12) must show that shared bytes survive and that a concurrent import of the same digest is not lost, in both orders, and RS2 reviews it before any user-facing delete. (2) Removing a catalog row alone breaks restore at 19 ownership checks, so MS-5 never ships without MS-11. (3) Delete needs a Runtime schema bump to 34, with migration, backup and contract work, and `objects` rows must stay because five tables point at them. (4) A backup taken before a deletion brings the media back when restored; this is documented, not prevented. (5) The cut with a placeholder cannot be rendered; render refuses and names the short ids, which is the planner's reading of D5. **Coordination.** Plan 80 IP-1 reserves `media_add.py:_selection`; Plan 79 LM-3 touches handles; Plan 121 CC-3 owns `commit.py` and `native_media_admission.py`; Plan 63 owns the App gallery (MS-4, MS-6 and MS-13 order after it or rebase on it); Plan 126 TS-20 consumes media ids and should take the `short_id` contract from MS-1. No card here edits another plan's reserved files.

## Interfaces and handoff

**Consumes:** the first slice's resolver and short-id contract, by exact Agent commit once released; Runtime object catalog and run results at the pinned revisions in [inputs.md](inputs.md#source-identities).

**Produces:** a Runtime `GET /v1/projects/{p}/objects/resolve?ref=` route (422 malformed or too short, 404 missing, 409 ambiguous with up to 10 matches), a `short_id` on every object row (a contract change: schema, OpenAPI, generated clients),  shared JSON test vectors used by Agent, Runtime and App, and thin clients over the route; a classification of each object and a dry-run listing of the undecidable ones; opt-in list filters (the default listing stays complete, which the existing callers need); Runtime media delete (single and batch, with `force`, `confirm_history`, dry-run), a per-project deletion tombstone, a deleted-media placeholder in history and head reads (a contract change), byte removal and the Doctor and backup rules for it (schema 34); the same operations and the placeholder in CLI, SDK and the editor. Product PRs land in each repository's own release flow. Target: Release 18 (Release 17 is capped and its core freeze is close); that is the coordinator's instruction, not yet an owner ruling or a row on the release page.

## Completion

On a generated fixture project holding real media and run files (logs, receipts, zips, code):
- the table-driven test passes for every id form (short, full, `run:`, `task:`, `ref:`) against list, show, open, crop, trim, mask, references, shots add, timelines add, swap, place within a shot, shot-plan inputs, generate refs (`--image-ref` and `--video-ref` as the recorded path-only limit where the first slice left them) and delete; the placement rows prove the first slice's work and a failing one goes back to it;
- a short id gives 422 when malformed or too short, 404 when missing and a 409 listing matches when ambiguous, over the shared vectors in all three repos;
- a default CLI or editor media list shows only real media, `--run-files` adds run files, the Runtime's own default listing is unchanged, and the classification gives each fixture row the class its stored output roles say, listing the undecidable ones;
- the editor shows and copies the short id, finds media by id and filename, and resolves a pasted short id;
- delete refuses or confirms exactly as D5 to D7 decide: a head use is refused naming it and deletes under `--force` leaving a placeholder, a batch delete of all run files works, history-only references need the explicit confirmation, and undo and restore bring back a placeholder with the short id;
- byte removal: a file shared by two projects survives the first project's delete and goes with the second's, a concurrent import of the same digest is not lost, and Doctor and backup pass after a removal.

Limits: proof is on a generated fixture, not a real project; the fixture is built from the same roles the rule reads, so it shows consistency, and accuracy on real data rests on one owner-run dry-run count; byte removal is proved on a temporary store, not a real one, and a backup taken before a deletion restores the media. Short ids are unique per project, so a later cross-project library (#1274) would need its own rule. The 1,170 of 1,832 figure is one project's shape, recorded as a fixture requirement, not used as a proof input. Cross-repo installed-build behaviour is left to a release qualification row.
