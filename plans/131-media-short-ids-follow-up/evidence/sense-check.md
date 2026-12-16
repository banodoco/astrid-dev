# Sense check — Media short ids, follow-up

Kind: scope and card check of the plan pack as drafted (astrid-dev branch `plan/media-short-ids-follow-up`, base `origin/main` `d323c2bc`). Reviewer: a fresh `plan_judgment` session that wrote none of the pack, 8 Dec 2026. Method: every claim read against source with `git show` / `git grep`, no worktrees. Sources: Runtime `origin/release/17/main` `def73d7c`, Agent `cbf0d3244`, App `bf30631f0`; first slice `origin/release/17/media-short-ids` `109cd01a8`.

**Verdict: HOLD.** Three findings block (F1, F3, F5) and two more are strongly recommended before dispatch (F2, F4). All are fixable in the pack; none reverses the owner's split or D1 to D4. The planner applied the clear-cut fixes in this same commit; the table at the end records each finding's outcome. Owner decisions D5 to D7 are untouched.

Line numbers are on the sources named above. Runtime paths are under `runtime_protocol/` unless stated.

## First slice state

`origin/release/17/media-short-ids` holds one commit, `109cd01a8`, which changes only `docs/reference/media-ids.md` and the `astrid/sdk/media_ids.py` docstring. The module's `__all__` and definitions are unchanged from `main`: `resolve_project_media`, `resolve_media_id`, `canonical_digest`, `media_id_text` (`media_ids.py:50-58, 76-160`). The names the plan builds on, `resolve_media_ref`, `short_media_ids`, `short_media_id`, `require_canonical_digest`, `is_placeable_media`, `MediaIdError.kind`, are in the docstring only. Today the error carries `.code`, and an ambiguous prefix is `validation_error` (`media_ids.py:120-135`), not a distinct kind. The contract lists four refusals (ambiguous, miss, malformed, too short); the plan's MS-1 lists five (adds `empty`).

## Findings

### F1 (blocking) — Hiding run files by default on the existing objects route would break eight known callers

MS-3 hides run files by default on `GET /v1/projects/{p}/objects` with an include switch. That route is the "list everything" read for code that needs to know whether an object exists:
- Agent: `sdk/media_open.py:84`, `sdk/remote.py:1969`, `sdk/timeline/media_swap.py:48`, `sdk/timeline_filmstrip.py:1290, 1323`, `sdk/timeline_import.py:176`, `core/execution/thumbnail_backfill.py:900, 1016`, `packs/rendering/actions/timeline_visualize/run.py:185`.
- App: `tools/video-editor/lib/timeline-transfer.ts:410-418` pages the whole list to decide which media an imported archive must upload. Hidden run files (thumbnails, manifests) would look missing and be uploaded again.

Existing unfiltered cursors must also stay valid (`contract/openapi/workspace-v1.yaml:164-176`; `_page_rows` scope is `objects:{project}`, `service.py:6660-6691`). A changed default changes what a held cursor continues into.

Change: the route default stays "all rows". Add an opt-in `class=media|run_file` query parameter. The CLI list and the editor pass `class=media` by default; `--all` is not the flag (see F9). Put every new filter (`class`, `q`, `media_type`, prefix) into the `filters` dict that `list_project_objects` hashes into the cursor scope (`service.py:6667-6684`), so cursors do not cross filter sets.

### F2 (strongly recommended) — MS-3's "reject unknown parameters" changes a live route

`server.py:1242-1250` reads only `kind`, `model`, `target`, `tag` and ignores anything else. Rejecting unknown parameters is a behaviour change on a route with many callers, and it is not needed for the outcome. Change: drop it; keep blank-value rejection as today. Name the type filter `media_type`, since `kind` already means the generation's `metadata.gen.kind`.

### F3 (blocking) — MS-2 builds a new stored classification and a backfill that the Runtime already has the inputs for

Question asked: which existing column or table should MS-2 reuse?

- `project_objects.relation` is part of the primary key `(project_id, digest, relation)` (`canonical_schema.py:74-78`) and carries `managed` or `promoted` (`store.py:6420`). It is an ownership relation, and 15 or more readers filter `relation='managed'` (for example `timeline_commit_inputs.py:187, 345`, `timeline_commit_baseline.py:90`, `timeline_commit_port.py:854, 1121, 1175`, `timeline_commit_store.py:1893`, `service.py:2106, 4323, 5404, 6632`). Storing a classification as a new `relation` value would add rows those readers ignore and the list would duplicate. Do not reuse it.
- `objects` is shared across projects (content-addressed, `canonical_schema.py:70-73`), and the same bytes can be a log in one project and an input in another. A classification belongs per project, if stored at all: on `project_objects`.
- The role is already stored: `managed_output_associations.role`, `durability`, `generation_id`, `filename`, `media_type` per output (`canonical_schema.py:341-363`), written by `_associate_managed_outputs` (`store.py:6138-6320`). The roles in use are `log`, `manifest`, `thumbnail`, `result`, `output`, `auxiliary`, `derived_input`, `recoverable_snapshot` (Agent `astrid/core/execution/generic_host.py:9750, 10152`, Runtime `service.py:7285, 7909`). Thumbnails are also referenced by `generation_variants.thumbnail_object_id` (`canonical_schema.py:192-199`). Generic outputs have `generation_id` NULL by design (`store.py:6179-6182`).
- The role is **not** in run results alone. It is in that table; historical results were already backfilled into it by the offline migration at `upgrade.py:1895-2030`, which reads `tasks.result_json` outputs. The classification backfill should read the table, not parse run results a second time.
- Plain imports (`ingest_project_object_stream`, `remote.py:1840, 1893`) have no association row at all, so "no run-output row" means a user's own media.
- `role` alone cannot separate a transcript (`result`, JSON, real input) from an export plan (`result`, JSON, run file), for example Agent `timeline_export_plan/run.py:44`. That is the genuinely undecidable set. The plan already says to list it, which stands.
- A physical column is not cheap: Runtime is at schema 33 (`store.py:50`), each bump runs through `upgrade.py` migrations, `REQUIRED_SCHEMA_COLUMNS` (`store.py:491, 520`), backup and restore (`backup.py:955-967`), the contract manifest and tests. The 1 to 1.5 day estimate does not cover it (2 to 3 days).

Change: MS-2 derives the class from the existing signals, read-only, with no schema change or write-time hook: real media unless the object has an association with a run-file role, or is a variant thumbnail, or is a non-media type produced as a generic output with no generation. Fixture covers the four cases the card lists plus a plain import. A stored per-project column on `project_objects` stays as the alternative if the owner reads D4's "stored" literally; the planner records it as new decision D8, default derived. Backfill becomes a dry-run listing of undecidable rows, in the style of `migrate-generation-tags` (`docs/generation-tag-backfill.md`).

### F4 (strongly recommended) — Route naming and status codes do not match existing Runtime conventions

- `GET /v1/projects/{p}/media/resolve` introduces a `media/` namespace. Neighbours are flat hyphenated nouns (`media-imports`, `media-relations`, `media-selection`; `workspace-v1.yaml:207, 368, 657`) and the identity is the object (`/objects`, `/objects/{object_id}/location`, `server.py:1242, 1258`). Change: `GET /v1/projects/{p}/objects/resolve?ref=`.
- 400 for malformed: Runtime's `ValidationError` is 422 and is already what a non-canonical object id gets (`errors.py:41`, `service.py:6626-6628`; conformance `validation_error_422.json`). 400 is `InvalidRequestError` with code `invalid_request`. Change: keep 422 `validation_error`, 404 `not_found`, 409 `conflict` for ambiguous, with the kind in `details.kind` and `matches`, `total` in details. Drop `empty` to match the contract's four kinds.
- Adding `short_id` to a row is a contract change: `ManagedObject` has `additionalProperties: false` (`contract/schemas/managed-object.json`), OpenAPI, the generated Python and TypeScript clients (`packages/python/.../generated.py:287`, `packages/typescript/src/generated.ts:22`), conformance fixtures, and the digest-pinned contract manifest that Agent and App vendor. MS-1 lists none. Estimate 1.5 to 2 days, not 0.5 to 1.
- Prefix acceptance "on the other media routes, if cheap" duplicates the resolve route; clients resolve once, then send the full digest. Removed from MS-1.
- "Reject non-canonical ids on every write route": several columns are unconstrained text (`timeline_references.object_id` `canonical_schema.py:164-166`, `shot_items.media_id` `:258-260`, `media_references.media_id` `:272-274`). The card must start with an audit listing the write routes that accept a non-canonical id today, not assume every one needs a new check.

### F5 (blocking) — `short_id` on every row: uniqueness set and pagination

`short_id` fits the keyset: the cursor key is `(created_at, digest)` (`service.py:6688-6690`) and `short_id` is not a key. Three conditions, none in MS-1:
1. The set the id is unique within must be all distinct digests of the project, not the page and not the filtered subset. The filtered path (`service.py:6672-6684`) returns a subset; computed over it the id would be too short.
2. It must include run files. The contract says "unique among the project's media digests", but resolve accepts any object's prefix, so a hidden run file can collide with a displayed id.
3. Count distinct digests, not rows. The unfiltered store query (`store.py:2088-2093`) joins `project_objects` with no `GROUP BY`, so an object that is both `managed` and `promoted` appears twice, although the OpenAPI text says relations collapse (`workspace-v1.yaml:166-168`). Counting rows would make such a digest collide with itself. MS-1 includes a fixture with both relations.

The list already loads the whole project into Python before slicing (`store.py:2088`, `_page_rows`), so computing the set is cheap; the cost is per request, O(n log n). Say so rather than describe a "per-project index".

### F6 (non-blocking, needs owner ruling) — Delete: what the code allows

Facts for D5 to D7; the planner decides none of them.
- No byte deletion exists. `cas.py` unlinks only staging files (`cas.py:40, 89`). The only reclaim is the managed-output lifecycle, `expired` to `reclaimed` (`store.py:6363-6412`), which changes a state and does not remove bytes.
- Removing a `project_objects` row would make every history reader that checks ownership refuse that media (the 15+ `relation='managed'` sites in F3), including restoring a timeline composition revision, the thing D4 wants not to be blocked. History holds media in `composition_revision_dependencies(dependency_id, content_digest)` (`canonical_schema.py:432-444`, indexed on `content_digest`), `timeline_revisions.references_json`, `timeline_references.object_id`, `shot_items.media_id`, `media_references.media_id`, `media_relations`, `generation_variants.object_id` and thumbnails, and `timeline_commit_history` (checked by `integrity_errors`, `store.py:7849-7866`). A reference check must cover all of them; the content-digest index makes the history check a query, not a JSON scan.
- Doctor reports `reachable_cas` when a catalogued object's bytes are missing (`store.py:7881`). Deleting bytes of any object still in `objects` fails the doctor.
- Existing archive pattern to copy: `archived_at` plus an optimistic `version`, idempotency key and event, for timelines, shots and references (`service.py:4792, 5792-5800`; `canonical_schema.py:155-158, 209-216`). It has a recover twin. A project-level archive of media (a nullable `archived_at` on `project_objects`, with ownership checks that ignore it) keeps history valid and costs a schema bump; hard delete does not exist yet.
- Bytes are shared across projects, so byte removal needs a global "no project row left" test. That is a separate collection step.
- Defaults in inputs.md disagree with the recommendations next to them (D6: default "hide the catalog row only", recommendation "remove the row now"; D7: default "skip to nearest", recommendation "placeholder"). Owner to align when ruling.
- MS-5's 2 to 3 days is low once the schema bump, the reference check over the tables above, batch and dry-run are counted: 4 to 5 days. This is the plan's risk. It can split into MS-5a (archive, reference check, dry-run; not dependent on D6/D7 except where it sets the default) and MS-5b (hard delete and byte collection); left to the planner and owner.

### F7 (non-blocking) — Missing card: Agent CLI and SDK list, search, default hiding

Nothing owns `astrid media list` search flags, the default class filter, the short-id column, or switching `RemoteMedia.show` from client-side matching to the resolve route. Today `show` pages the whole project at 50 rows (`remote.py:1969`: 37 requests for 1,832 rows; `PAGE_MAX_LIMIT` is 200, so 10 with no Runtime change, and the route makes it 1). MS-9 covers thin clients but waits on #3471, which these do not need. Change: add MS-10, starting after RS1, with MS-9 limited to the `edits.py` guard and its clients' remaining wrappers. MS-4 already owns the App resolve client; remove the duplicate from MS-9's scope.

### F8 (non-blocking) — Wrong or loose locations

- `docs/guides/cli-journeys.md` with `M_01ABC` (lines 154 to 180) is in astrid-agent (`origin/release/17/main`), not astrid-dev. MS-8 scope and its grep proof name astrid-dev. Fixed.
- `downloadMedia.ts:55` is `:62` (`const shortId = ... substring(0, 8)`); its callers pass `media.id` from the lightbox (`lightboxDownload.ts:61`, `useInlineEditState.ts:258`), which may be a generation id, not a digest. The `sha256:` claim is unproven; the card checks the id type first.
- The App asset panel lists registry entries by asset key and shows the file name (`AssetPanel.tsx:347-378`); `assetMetadataUIHelpers.ts:49` is the host-searchable key set and `matchMetadataText` (`:170`) searches only that metadata. A registry entry holds the digest but not a Runtime `short_id`, so MS-4 needs a project media read (cached) to display and search by short id. Added to the card.
- The editor gallery delete is `useMediaGalleryActions.ts:99-160`, which calls a prop `onDelete(imageId)` with a generation id; MS-6's wiring has to map generation to object. Added to the card.
- `AstridStatusSection.tsx:37-38` `shortDigest` (8+6) confirmed.
- MS-7 says it "replaces the hand-matched digest sites"; a proof card should not change code. Removed; the sites belong to MS-9 and MS-10 or to the first slice.

### F9 (non-blocking) — Overlaps with other plans and issues

- #2673 (open): wants `media list --cursor/--all` for pagination and `media show` to resolve keys used by a timeline. MS-3/MS-10 use `--all` to include run files: a flag clash. Change: the flag here is `--run-files`; pagination stays #2673's, but MS-10's list change must not make that work harder (a shared cursor flag).
- #1274 (open): cross-project assets. Short ids are unique per project; a later shared library breaks "same short id, same media" across projects. Out of scope here; recorded as a limit.
- Plan 80 (queued): IP-1 reserves `media_add.py:_selection` and returns placeable ids from import (via `media-imports`, which creates a generation and a variant); any MS card touching `media_add.py` is ordered after IP-1 or rebased on it. Imports through `media-imports` classify as real by variant, which the F3 derivation covers.
- Plan 128 (active): rendered "copy" outputs are new objects; their output role must classify as real media. Not verified against 128's cards; MS-2's fixture should include one.
- Plan 129 (queued): Phase A inventory is at `plan.md:25` and only inventories; no overlap. Plan 87: none.

### F10 (non-blocking) — Estimates and proof

- Total 8 to 11 days is low. With F3 to F7 corrected: MS-1 1.5 to 2, MS-2 1 (derived), MS-3 1, MS-4 2 to 3, MS-5 4 to 5, MS-6 1.5 to 2, MS-7 1 to 1.5, MS-8 0.25, MS-9 1, MS-10 1, plus RS1 and R: about 14 to 17 days.
- Completion says "the backfill classifies the fixture's rows as the run results say": the fixture is written from the same assumptions as the rule, so it proves consistency, not accuracy on real data. Real accuracy is the main risk and the plan lists a real project as unproven. Proportionate: one owner-run dry-run count against a copy of the film realm using the offline-migration pattern, recorded as evidence and not as a test.
- MS-7 and Completion disagree: Completion requires every form against "generate refs", MS-7 records `--image-ref`/`--video-ref` as path-only limits. Aligned in the plan text.
- Reuse for MS-7: Agent `astrid/core/dev/reference_realm.py` and Runtime `tests/http_helpers.py` already build fixture realms; name them instead of "shared fixture builder".
- Reviews: RS1 after MS-3 and R, one round each, are proportionate. RS1 now also protects MS-10.

## Outcomes

| Finding | Outcome |
| --- | --- |
| F1 | Adopted: MS-3 and the plan use an opt-in `class` filter; default unchanged. |
| F2 | Adopted: unknown-parameter rejection dropped; `media_type` named. |
| F3 | Adopted for derivation, new decision D8 (stored or derived) left to the owner, default derived. |
| F4 | Adopted: route `/objects/resolve`, 422/404/409, contract artifacts listed, estimate raised. |
| F5 | Adopted into MS-1 scope and proof. |
| F6 | Facts recorded on MS-5; D5 to D7 untouched; split into MS-5a/b left to planner and owner. |
| F7 | Adopted: MS-10 added; MS-9 narrowed. |
| F8 | Adopted. |
| F9 | Adopted: flag renamed; ordering after Plan 80 IP-1 recorded; #2673, #1274 stay out of scope. |
| F10 | Estimates and Completion updated; owner dry-run left to the owner. |
