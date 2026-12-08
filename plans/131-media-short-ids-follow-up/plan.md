# Media short ids, follow-up

**Project:** Media short ids, follow-up

**Goal:** A creator or agent refers to any media by one short id everywhere, finds it by id, filename or name, sees real media apart from run files, and can delete media safely, singly or in batches.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 14–17 engineering days across Runtime, Agent and App (raised from 8–11 by the [sense check](evidence/sense-check.md)): Runtime resolve, contract and clients 1.5–2, classification 1 (2–3 if stored), search 1, App 2–3, Agent CLI and write guard 2, delete 4–5 and its CLI and editor 1.5–2 (hard), cross-repo proof and docs about 1.5; the open delete decisions drive the spread.

**Waiting on:** Tasks 0–2 of [#3588](https://github.com/banodoco/astrid-dev/issues/3588) (the short-id contract, the one resolver, the `media_type` classifier and the CLI display and input paths), running outside this plan on astrid-agent `release/17/media-short-ids`; and the owner's decisions D5 to D7 before MS-5 starts and D8 before MS-2.


**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — every media operation and listing in Agent, Runtime and App uses one referable id, so later projects (Plan 129 Phase A, #1274, #2673) build on one identity instead of the full digest.

## Outcome and scope

One short media id, the shortest unique prefix of the digest (at least 8 hex, no label, never stored), is how media is shown, searched and named in all three products. This plan is the follow-up to the first slice, which is already running and is not part of it: the contract, the single resolver `resolve_media_ref` (short, full, `run:`, `task:`, `ref:`), the interim `media_type`-based `is_placeable_media` classifier, and the CLI display and input paths. Placement on a timeline is #3471.

**In:**
- **Runtime.** Project-scoped prefix resolution, with distinct malformed, missing and ambiguous errors (a short id gets 404 today). Search by short id, filename, reference name and type, as opt-in filters on the existing objects route; its default listing is unchanged. A classification of every object as real media or run file, derived from the roles the Runtime already stores for run outputs (stored per project only if the owner rules so, D8), with a dry-run listing of what it cannot decide. In one real project 1,170 of 1,832 rows were run files.
- **App (editor).** A shared short-id helper; the short id and a copy action in the asset panel, gallery, inspectors and generations pane; search by short id and filename; pasting a short id resolves; run files hidden by default; the `downloadMedia.ts:55` file-name fix.
- **Agent.** `media list` and `show` use the new filters and route; the `edits.py` write guard.
- **Delete,** which exists nowhere today (no CLI, SDK or Runtime route): single and batch, with confirmation when only history uses the media.
- **Proof and docs.** One table-driven test of every id form against every operation across the repos; the docs teach the short form and `docs/guides/cli-journeys.md` loses its `M_01ABC` shape.

**Out:** the first slice above; timeline placement (#3471); `media list` pagination (#2673); cross-project assets (#1274); Plan 129's identity inventory (this consumes it if it lands first); any change to how digests are computed or stored.

## Existing work and decision

Build on the contract and resolver being delivered in the first slice and on Runtime's content-addressed object catalog; add a classification field and a resolve step rather than a second id scheme. The owner chose this split (first slice now, the rest as a follow-up project) and the delete rules; see [inputs.md](inputs.md#planning-evidence). Evidence is the audit in [#3588](https://github.com/banodoco/astrid-dev/issues/3588), not yet re-checked against source by a second reader.

## Sequence and readiness

Runtime first: MS-1 (resolve and errors) and MS-2 (classification and backfill) in parallel, then MS-3 (search), which needs both. After a review stop on that Runtime contract (RS1, recommended), MS-4 (App), MS-5 (Runtime delete), MS-10 (Agent CLI and SDK list, search and show) and MS-9 (Agent write guard, after #3471) start, then MS-6 (delete in CLI, SDK and editor) after MS-5. MS-7 (cross-repo table test, after MS-4, MS-6, MS-9 and MS-10) and MS-8 (docs) close it. MS-5 cannot start until the owner settles D5 to D7. See [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the first slice's resolver and short-id contract, by exact Agent commit once released; Runtime object catalog and run results at the pinned revisions in [inputs.md](inputs.md#source-identities).

**Produces:** a Runtime `GET /v1/projects/{p}/objects/resolve?ref=` route (422 malformed or too short, 404 missing, 409 ambiguous with up to 10 matches), a `short_id` on every object row (a contract change: schema, OpenAPI, generated clients),  shared JSON test vectors used by Agent, Runtime and App, and thin clients over the route; a classification of each object and a dry-run listing of the undecidable ones; opt-in list filters (the default listing stays complete, which the existing callers need); Runtime media delete (single and batch); the same operations in CLI, SDK and the editor. Product PRs land in each repository's own release flow; no release placement is made here.

## Completion

On a generated fixture project holding real media and run files (logs, receipts, zips, code):
- the table-driven test passes for every id form (short, full, `run:`, `task:`, `ref:`) against list, show, open, crop, trim, mask, references, shots add, timelines add, swap, place within a shot, shot-plan inputs, generate refs (`--image-ref` and `--video-ref` as the recorded path-only limit where the first slice left them) and delete;
- a short id gives 422 when malformed or too short, 404 when missing and a 409 listing matches when ambiguous, over the shared vectors in all three repos;
- a default CLI or editor media list shows only real media, `--run-files` adds run files, the Runtime's own default listing is unchanged, and the classification gives each fixture row the class its stored output roles say, listing the undecidable ones;
- the editor shows and copies the short id, finds media by id and filename, and resolves a pasted short id;
- delete refuses or confirms exactly as D5 to D7 decide, a batch delete of all run files works, and history-only references need the explicit confirmation.

Limits: proof is on a generated fixture, not a real project; the fixture is built from the same roles the rule reads, so it shows consistency, and accuracy on real data rests on one owner-run dry-run count. Short ids are unique per project, so a later cross-project library (#1274) would need its own rule. The 1,170 of 1,832 figure is one project's shape, recorded as a fixture requirement, not used as a proof input. Cross-repo installed-build behaviour is left to a release qualification row.
