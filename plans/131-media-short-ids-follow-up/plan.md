# Media short ids, follow-up

**Project:** Media short ids, follow-up

**Goal:** A creator or agent refers to any media by one short id everywhere, finds it by id, filename or name, sees real media apart from run files, and can delete media safely, singly or in batches.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 8–11 engineering days across Runtime, Agent and App: Runtime resolve, classification and search 2–3 (medium), App about 2 (easy to medium), delete 3–5 (hard), cross-repo proof and docs about 1; the open delete decisions drive the spread.

**Waiting on:** Tasks 0–2 of [#3588](https://github.com/banodoco/astrid-dev/issues/3588) (the short-id contract, the one resolver, the `media_type` classifier and the CLI display and input paths), running outside this plan on astrid-agent `release/17/media-short-ids`; and the owner's decisions D5 to D7 before MS-5 starts.


**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — every media operation and listing in Agent, Runtime and App uses one referable id, so later projects (Plan 129 Phase A, #1274, #2673) build on one identity instead of the full digest.

## Outcome and scope

One short media id, the shortest unique prefix of the digest (at least 8 hex, no label, never stored), is how media is shown, searched and named in all three products. This plan is the follow-up to the first slice, which is already running and is not part of it: the contract, the single resolver `resolve_media_ref` (short, full, `run:`, `task:`, `ref:`), the `media_type`-based `is_placeable_media` classifier, and the CLI display and input paths. Placement on a timeline is #3471.

**In:**
- **Runtime.** Project-scoped prefix resolution, with distinct malformed, missing and ambiguous errors (a short id gets 404 today). Search by short id, filename, reference name and type. A stored classification of every object as real media or run file, with a backfill from run results. In one real project 1,170 of 1,832 rows were run files.
- **App (editor).** A shared short-id helper; the short id and a copy action in the asset panel, gallery, inspectors and generations pane; search by short id and filename; pasting a short id resolves; run files hidden by default; the `downloadMedia.ts:55` file-name fix.
- **Delete,** which exists nowhere today (no CLI, SDK or Runtime route): single and batch, with confirmation when only history uses the media.
- **Proof and docs.** One table-driven test of every id form against every operation across the repos; the docs teach the short form and `docs/guides/cli-journeys.md` loses its `M_01ABC` shape.

**Out:** the first slice above; timeline placement (#3471); `media list` pagination (#2673); cross-project assets (#1274); Plan 129's identity inventory (this consumes it if it lands first); any change to how digests are computed or stored.

## Existing work and decision

Build on the contract and resolver being delivered in the first slice and on Runtime's content-addressed object catalog; add a classification field and a resolve step rather than a second id scheme. The owner chose this split (first slice now, the rest as a follow-up project) and the delete rules; see [inputs.md](inputs.md#planning-evidence). Evidence is the audit in [#3588](https://github.com/banodoco/astrid-dev/issues/3588), not yet re-checked against source by a second reader.

## Sequence and readiness

Runtime first: MS-1 (resolve and errors) and MS-2 (classification and backfill) in parallel, then MS-3 (search), which needs both. After a review stop on that Runtime contract (RS1, recommended), MS-4 (App), MS-5 (Runtime delete) and MS-9 (Agent clients and write guard, after #3471) start, then MS-6 (delete in CLI, SDK and editor) after MS-5. MS-7 (cross-repo table test) and MS-8 (docs) close it. MS-5 cannot start until the owner settles D5 to D7. See [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the first slice's resolver and short-id contract, by exact Agent commit once released; Runtime object catalog and run results at the pinned revisions in [inputs.md](inputs.md#source-identities).

**Produces:** a Runtime `GET /v1/projects/{p}/media/resolve?ref=` route (400 malformed or too short, 404 missing, 409 ambiguous with up to 10 matches), a `short_id` on every media row, shared JSON test vectors used by Agent, Runtime and App, and thin clients over the route; a recorded classification on each object and its backfill; list filters; Runtime media delete (single and batch); the same operations in CLI, SDK and the editor. Product PRs land in each repository's own release flow; no release placement is made here.

## Completion

On a generated fixture project holding real media and run files (logs, receipts, zips, code):
- the table-driven test passes for every id form (short, full, `run:`, `task:`, `ref:`) against list, show, open, crop, trim, mask, references, shots add, timelines add, swap, place within a shot, shot-plan inputs, generate refs and delete;
- a short id gives 400 when malformed or too short, 404 when missing and a 409 listing matches when ambiguous, over the shared vectors in all three repos;
- a default media list shows only real media, `--all` adds run files, and the backfill classifies the fixture's existing rows as run results say;
- the editor shows and copies the short id, finds media by id and filename, and resolves a pasted short id;
- delete refuses or confirms exactly as D5 to D7 decide, a batch delete of all run files works, and history-only references need the explicit confirmation.

Limits: proof is on a generated fixture, not a real project. The 1,170 of 1,832 figure is one project's shape, recorded as a fixture requirement, not used as a proof input. Cross-repo installed-build behaviour is left to a release qualification row.
