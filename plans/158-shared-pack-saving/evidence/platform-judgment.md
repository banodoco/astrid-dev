**HOLD.** Share the machinery that prevents lost edits, not a new database language. Keep the Recorder on checked project documents, retain its two separate buttons, and make Plan 57’s Runtime-managed SQLite namespaces the destination for packs that actually need relational storage.

I reviewed `local://pack-platform-proposal.md` against Agent `b6a126a3`, App `bbbb8fee`, Runtime `63bd750a`, development plans at `49fa0b22`, and the Plan 156 checkout at `6b617ab4`. This is a source review, not an execution or qualification report. Estimates and proposed designs below are **[INFERENCE]**.

## Findings

1. **Blocking — The proposal reopens a storage decision that was already made and substantially understates its cost.** Plan 57’s headline still says 20–40 days, but `inputs.md:64–69` records the later decisions: pack-chosen scopes, capability-first mediated SQL, separate Runtime-managed namespace files, reversible lifecycle rules, Ideas as the migration witness, and **58–75 engineering days**, approximately 42–56 working days on the critical path. The milestone is 0.3 for local and isolated headless, 0.4 for full hosted qualification. `tasks.md:11–21` requires sixteen probes and an independent review before implementation. Plan 106 is now done, not queued (`106-creative-foundation-investigation/plan.md:7`).

   **Clear:** Correct the baseline, refresh Plan 57’s evidence against the current Runtime, add Recorder as a mixed-storage witness, and retain the recorded decisions unless new evidence overturns them. The work is neither authorized nor demonstrated by the proposal.

2. **Blocking — Declared collections as proposed are a second storage product, not a stepping stone.** The owner explicitly allowed packs to define and evolve their own tables and use mediated SQL. A new manifest language for indexed fields, references, filtering, batches and change cursors would duplicate Plan 57’s migration, introspection, query and access contracts without delivering that freedom. Plan 57 already specifies structured queries and versioned batches alongside SQL (`design.md:103–149`).

   **Clear:** Either remove collections, or make them strictly an authoring convenience that produces ordinary Plan 57 migrations and typed clients, using the same namespace, rows, versions, receipts, references and backup path. No new durable representation, intermediate import, or separate query DSL. I recommend removing them for now.

3. **Blocking — “Replace the inside later” needs an explicit concurrency contract.** The Recorder doesn’t just edit independent rows. `records.ts:247–293,433–465,535–676` compares the item’s value, position and parent, preserves edits made during an in-flight write, and binds conflict resolution to both a stored version and a local sequence. `typed.ts:73–151` also preserves text not yet converted into a valid edit. Notes uses whole-note conflicts instead (`starter_ui/ui/editor/notes.ts:100–257`). Ideas serializes a reservation by updating the parent and inserting an attempt together (`139-ideas-pack/design.md:192–208,225–228,347–354`).

   A row-per-line implementation could let a line edit succeed after its card moved, or let two attempts reserve the same idea. A generic last-writer-wins merge would silently change product behavior.

   **Clear:** Keep the aggregate revision and explicit ordering; make conflict/rebase policy pack-owned. Prove concurrent moves, removal, new typing during a save, stale conflict decisions and double reservation against both backends. Also reconcile Ideas’ contradictory “everything through `records.py`” and direct extension writes (`design.md:204,219,450`), and its short import names at `:225` versus Plan 57’s required full kinds at `design.md:309`.

4. **Blocking — A combined operation is possible for documents today, but is the wrong platform commitment.** The Runtime has a real transaction boundary for cataloguing a generation and variant, but the bytes have already been ingested. Plan 57 deliberately puts relational pack data outside that transaction. The proposal would build a new API whose main guarantee disappears on migration, and there is no second established consumer of that exact guarantee.

   **Clear:** Drop this from the immediate sequence. Keep the recoverable publication protocol below. Reconsider only if a real use requires that *no observer may ever see the catalogue entry without the pack record*, rather than eventual recovery to one matching pair. Such a requirement would reopen Plan 57 D3.

5. **Blocking — A separate-file destination must account for old writers, not merely old readers.** Plan 57’s registry fences absorbed kinds and leaves the documents readable (`design.md:215–222,309–320`). An older Runtime ignores that registry. **[INFERENCE]** Downgrade, edit the old document with the old pack, then upgrade: the tables and the document diverge, and neither the old backup nor the new table reader necessarily preserves the other branch. The current backup explicitly copies one realm DB and CAS, and restore does likewise (`backup.py:897–951,1079–1087`).

   **Clear:** Add an old-build **write → backup → restore → forward-upgrade** witness to PD-2/PD-6, not just “opens and leaves files untouched.” Refuse incompatible writable downgrade or detect and preserve divergent work before selecting a backend. Test registry, namespace and realm recovery at every publication boundary. A pack-era backup cannot be advertised as complete until that works.

6. **Non-blocking — The import replay defect is accounted for, pending the fix reported by Main.** At the reviewed App pin, `dataProvider.ts:1790–1819,1836–1861` can accept a previous completed import by name, length and size when the expected digest is absent; the panel does not supply one (`VideoEditorAssetPanelSurface.tsx:70–76`). The existing fixture changes byte count, not equal-size content (`mediaImport.test.ts:254–270`). A lost second POST could otherwise associate the wrong bytes and lead to deletion of the local recording.

   **Clear:** Main reports a same-key POST replay is being implemented, and RP-18 will re-read the live take. That is the right correction. Verify different bytes of equal size, lost reply after commit, an intervening record edit and recovery from two tabs. I have not independently verified that later branch. **This does not justify replacing RP-18.**

7. **Non-blocking — Runtime staging is not durable unfinished-recording storage.** The existing staging directory is request-scoped; startup removes abandoned `.upload` files (`service.py:779–789`), and binary routes use a staging context manager (`server.py:1476–1492`). The Recorder already commits pieces and checkpoints together, holds cross-tab locks and recovers interrupted takes (`localTakes.ts:336–356,478–522,544–577`; `captureLocks.ts:1–63`; `engine.ts:1399–1452`). Card times are expressly **not** recovered after a tab dies (`engine.ts:67–74`). Runtime restart can be independent of recording, provided it does not dispose the mounted extension (`extension.tsx:51–72`; `engine.ts:688–700,1148–1157`).

   **Clear:** Keep browser custody until explicit Add, including hosted use. Qualify browser termination, denied persistence, quota exhaustion, Runtime restart while recording, reconnect to a different person/project, and a recording long enough to expose memory pressure. State the actual guarantee: recovery of committed pieces, not the last uncommitted second, perfect marks, or protection against browser-data deletion.

8. **Non-blocking — The proposal misses operational contracts that matter more than another storage API.** The App’s document notification is local to that surface; it is not an agent/tab change feed (`sdk/context.ts:120–128`; `dataProvider.ts:416–445`). Documents have no revision history or general undo. Archive selection currently understands transcripts, not arbitrary Recorder documents (`astrid/sdk/timeline_export.py:319–324,484–529`). App extensions share the App’s privileges (`docs/extensions/trust-and-security.md:52–62`). Conversely, current Runtime already has actor-owned private document kinds and revocation replay on restore (`service.py:5713–5743`; `backup.py:1088–1095`), which the older Plan 57 evidence predates.

   **Clear:** Include the following in the platform boundary:
   - **Now:** checked CLI/MCP and panel access, stable identities, scope verification, conflict-preserving drafts, explicit save status, refresh on focus and before write.
   - **Plan 139:** subject lookup, agent command access and archive selection with Plan 137; reconcile background tasks from durable task state rather than a new job daemon (`139/design.md:86–94,347–378`).
   - **Plan 57:** indexed filtering/counts/search, transaction-coupled change cursors with snapshot recovery, migration receipts and rollback, backup/clone/export, access to declared projections, quotas and cancellation. Archive and restore must rewrite typed references, including clip → take → script and child IDs.
   - **Not generic:** creative undo for arbitrary database changes. Timeline placement uses the editor’s guarded inverse; records support explicit restorative actions where meaningful.

9. **Non-blocking — The headline growth does not demonstrate removable complexity.** I counted **12,960 lines in 39 Recorder TypeScript/TSX files** at the Agent pin. The proposal’s five measured groups add to 7,139, leaving 5,821 lines outside them. The individual group totals check out. I cannot verify the 3.5× ratio without the exact prototype and equivalent counting boundaries. The reviewed App SDK exposes `importMedia` but not yet `placeMedia` (`src/sdk/ui.ts:99–125`); the reviewed Agent pin has no `addToAstrid.ts`. Both should be described as in progress, not established proof.

   **Clear:** Measure deleted pack code **and** added shared code, plus the complexity an independent author avoids. Do not equate lines moved to a framework with lines eliminated.

## What should be shared?

Estimates below are **[INFERENCE]**, gross Recorder lines removed or replaced, including comments, not net reductions across Astrid.

| Proposal item | Judgment | Actual other consumers | Recorder reduction |
|---|---|---|---:|
| 1. Editable records | **Share now, narrowly**, as a separately authorized follow-on | Notes starter; World Explorer’s library already retries CAS (`rendering/ui/threejs-live-editor/explorer/library.ts:29–55`). Transcript host already has draft/conflict/undo state (`project-transcript-host.ts:39–83`). Ideas and `review_notes` are planned consumers. | **350–600** of 1,835; possibly another 50–100 from take storage helpers. Keep domain validation, conflict wording, field semantics and recording readiness. |
| 2. Add media with a record | **Delete the need for a new combined API.** Reuse exact replay and a recoverable intent. | World Explorer ingests a package then updates a library (`WorldExplorerPanel.tsx:1013–1041`); Ideas reserves and associates task results. Neither requires an atomic gallery/document pair. Core references already have their own guarded association (`service.py:4288–4322`). **No exact second or third consumer.** | **0 proven**; perhaps 40–100 orchestration lines later, not the 755-line take model or device cleanup. |
| 3. Unfinished files | **Leave in Recorder; share later** if another durable byte-stream consumer appears | Timeline drafts and private stroke/join drafts are analogous recovery use cases, not stream consumers. Chat voice buffers a short recording in memory (`shared/hooks/useVoiceRecording.ts:19–30,104–150`). **No second or third durable recording consumer.** | **0 now**; a later generic chunk/checkpoint/lease store might move 250–400 lines. |
| 4. Keyboard/focus | **Share now by fixing host routing**, not a new keyboard framework | World Explorer viewer and Transcript panel/lane (`WorldExplorerPanel.tsx:911–945`; `TranscriptPanel.tsx:610–619`; `TranscriptLane.tsx:297–303`). | **15–40**. Host already respects prevented events, editable controls and fullscreen (`useKeyboardShortcuts.ts:220–236`). |
| 5. Capture engine | **Leave in pack** | Chat voice and live webcam already use device acquisition; they do not need long-take capture, timing, recovery or WAV assembly. `livePermissions.ts:354–387` acquires/tracks streams but returns permission information, not this engine. **No second or third equivalent engine consumer.** | **0** of 2,317. |

For item 4, suppress editor commands in the focused panel’s opted-in interaction region. Preserve browser shortcuts, accessibility, Tab, host Stop and Escape policy. Do not give a hidden or unmounted panel a global keyboard lock. `readingKeys.ts:21–37` and `LiveStage.tsx:56–73` show the small duplication this removes.

For item 3, **do not claim a thousand lines disappear** by moving bytes to Runtime. `webmLength.ts` and `ebml.ts` total 1,034, but local review, repaired downloads and interrupted recovery need that work before consent. `clock.ts`’s 493 lines map human interactions to media clocks; native probing cannot infer when cards were shown. Runtime already probes and decodes a bounded sample *after* upload (`service.py:6539–6579`), not a substitute for either task.

## Storage comparison

**[INFERENCE]** These are competing physical/API choices, not five stages to build.

| Option | Author/agent burden, concurrency and queries | Atomicity with media/timeline | Evolution, portability, isolation and cost |
|---|---|---|---|
| **Whole documents today** | Learn JSON Schema, stable IDs and expected version. One aggregate conflicts; client can safely reapply edits. Exact kind, then client filtering. | One document per existing API call. Core can compose same-file transactions internally; no public mixed batch. Timeline remains a distinct guarded commit. | Already in realm backup; format changes and portable archive mappings need pack work. Project-scoped shared kinds, not isolation. Existing local/hosted routes. **Lowest cost.** |
| **Document item operations** | Add operation vocabulary, ordering, parent/move/deletion preconditions and replay rules. Fewer false conflicts if correct; no intrinsic query improvement. | Can atomically change items in one document; no new mixed guarantee. | Same backup and hosting as documents, plus durable compatibility with every operation form and schema revision. **Moderate ongoing cost**, particularly for nested lists. |
| **Declared collections, one row/item** | Learn a new schema/query/index/reference language. Per-item CAS; aggregate invariants still need parent checks and batches. Good declared filters/counts, limited arbitrary joins. | Atomic within whichever file contains the rows. A new core table requires a realm format change; separate files lose core atomicity. | Still needs migrations for type changes, indexes, IDs, exports, rollback, clients and feeds. Runtime-controlled queries help isolation. **High cost** if standalone, largely duplicating Plan 57. |
| **Pack SQL tables in canonical realm** | Full relational expressiveness; typed clients can hide SQL. SQL authors must manage schema, constraints and guarded updates. | Strongest single-file row atomicity, including catalogue rows if Runtime exposes a coordinated command. Not atomic with external bytes; never bypass timeline admission. | Existing backup copies rows, but admission, upgrade, fingerprinting, downgrade and selective export all change. Shared failure, space and locking risk; harder scope enforcement. Same authority can host it. **Very high compatibility and isolation cost.** |
| **Runtime-managed file per pack/project or actor namespace** | Same SQL power and typed API. Atomic batches within a namespace; parent guards where needed. Declared cross-scope reads, no unrestricted core joins. | **No crash-atomic mixed commit across WAL files.** Use durable intent, idempotent core action and reconciliation. | Independent migrations, quotas, detach/reinstall and fault containment. Requires coherent multi-file backup, restore, export/clone and downgrade controls. Same SDK on local and isolated hosted authority, never network-mounted SQLite. **High but already planned cost.** |

The hard constraints are current, not theoretical: Agent refuses database contributions (`core/pack/canonical.py:893–899`); Runtime rejects extra tables and columns and verifies its U33 fingerprint (`store.py:7599–7623`; `v33_manifest.py:128–142`); upgrade explicitly refuses unknown tables (`upgrade.py:1148–1150,1171–1173`). The realm requires WAL (`store.py:1842–1844`). Documents already occupy one SQL row each (`canonical_schema.py:168–178`). Current listing filters kind in SQL but fetches **all matching rows before paging**, not every project row for every kind (`service.py:5764–5784,5837–5851`).

**Destination:** Plan 57’s separate Runtime-managed SQLite namespaces, with existing documents retained for small tools. I agree with the owner’s capability-first direction. I reject making every beginner learn SQL, and reject making an inferior collections language the price of getting SQL later.

**First slice:** a small checked, versioned **aggregate editor over existing documents**, not a storage migration. One script, one note, one take, one idea per document. Move to tables only for demonstrated queries, multi-record invariants, subscriptions or schema evolution.

**What would change my mind:** a real requirement for simultaneous visibility of core and pack rows that cannot tolerate reconciliation; failed namespace isolation or coherent restore probes; or measured contention preventing acceptable editor saves on populated datasets. Those reopen the physical layout. Measured search/count latency alone supports indexes and tables, not a new storage language.

## Can media and a document commit together?

**Yes, with a new Runtime operation for existing project documents. No, not through the calls currently exposed, and not across Plan 57’s separate files.**

The actual path is:

1. `server.py:1476–1492` stages the binary upload and passes the authenticated actor and operation key.
2. `service.py:6580–6609` validates the file, calls ingest, verifies CAS identity, then settles the catalogue. Ingestion already publishes bytes and commits `objects`, `project_objects` and an `object.ingest` receipt (`:6254–6283`).
3. `_settle_media_import_catalog` is a durable mutation (`:6420–6536`). It creates and settles a host-owned task, records the generation/variant, and writes the import receipt (`store.py:6120–6156`).
4. Document creation is another durable mutation (`service.py:5786–5835`). The decorator acquires the store mutex and transaction (`:539–563`); nested operations use savepoints under one outer `BEGIN IMMEDIATE` (`store.py:1440–1485`).

**[INFERENCE]** Runtime could compose the catalogue settlement and a validated document insert into one outer transaction, binding the record ID, canonical content, media digest, actor, project and operation key into the replay identity. It would have to fill the resulting generation/variant IDs before storing the document, enforce ordinary admission and reject mismatches. It would **not** undo the earlier object ingest. It also needs a new request contract: today the endpoint accepts binary bytes and metadata headers, not an arbitrary record body. Hosted door routing must match (`door.py:225–233,373–374`).

Existing replay is better than the proposal suggests:

- Operation ID is the caller’s key, scoped by project; separate derived keys cover object, task and settlement (`service.py:6287–6302,6352–6375,6477–6510`).
- Lookup distinguishes completed and pending ingestion (`:6610–6638`). Same key/different request hash conflicts. **`media.import` and `object.ingest` are exempt from the usual 24-hour result expiry** (`:2845–2855`; `store.py:545–552`).
- Ordinary document receipts expire after 24 hours without re-execution (`idempotency.py:17–23,60–67`). Identical creates can resolve by ID/content; update replay precedes CAS (`service.py:5820–5835,5895–5900`). A replayed success is not proof of the document’s current content.
- App creates use a stable ID-derived key, but updates generate a fresh UUID (`dataProvider.ts:424–437`). The Recorder’s retry reads and compares current content (`records.ts:270–293`); `createTake` reads back only on conflict (`takes.ts:481–501`), so RP-18’s separate live verification matters.

One additional cheap precaution: validate the serialized record’s size before starting an irreversible import. The browser door accepts 1 MiB JSON (`door.py:79,625`), while the direct server accepts 64 MiB (`server.py:315,392–394`). A take’s nested maxima permit a larger payload (`schemas/take.v1.json:88–122`). A valid-but-oversized record should not strand a needless gallery item.

## Recommended target design — one page

**[INFERENCE]** Keep three authorities and one temporary custody boundary: Runtime for durable resources, pack for semantics, editor for timeline operations, browser for unsubmitted capture. Do not make the browser a second authoritative pack database.

| Interface | Contract |
|---|---|
| `Record<T> = {id, kind, revision, value:T}` | Stable identity scoped by verified workspace/project and admitted pack; version of the data distinct from schema, pack and creative revision. |
| `get(id) → Record<T>` / `list(filter,cursor?) → Page<Record<T>>` | Existing documents initially; bounded subject filtering where needed. No SQL or array positions in the UI contract. |
| `create(id,value,key)` / `put(id,expected,value,key)` | Validate before writing. Return saved record, typed conflict, refusal or uncertain outcome. Same key means the exact same request. |
| `openEditor(record,{validate,apply,rebase})` | Shared queue, edit sequence, stale-read rejection, draft preservation, refresh, flush and conflict decisions. Default rebase refuses overlap; packs supply item semantics and UI. |
| `batch(operations,key)` / `query(name,args)` / `changes(cursor)` | **Plan 57 only.** Typed clients over actual namespace tables. Compare parent versions as well as affected children when aggregate invariants require it. Snapshot and cursor together on reconnect. |
| `publish(intent) → outcome` | A **pattern**, not a universal endpoint: store exact intent and IDs, perform idempotent core action, record outcome, verify live state, then release local custody. |
| `placeMedia(selection,placement,appRef)` | One verified, undoable editor command, independent of publication. |

The storage module owns backend translation. Preserve full kinds, stable child IDs and explicit order, typed references, parent revisions, archive state and schema markers. Do not make every pack implement backend detection: Runtime advertises which store is writable; migration fences old writers, copies and verifies once, then publishes. Freeze the old representation for controlled recovery, never dual-write. Keep generated Python/TypeScript access and CLI/MCP behavior aligned. Recorder and notes need never migrate merely because tables exist.

## Recommended order

Effort below is rough **engineering days [INFERENCE]**, not release commitments.

1. **Finish the two existing actions; no architecture detour.** Roughly 1–3 days of remaining integration and focused fault proof, depending on in-progress branches. RP-18 persists the exact request and IDs before upload, holds the take lock, retries the same bytes and key, verifies the live document and scope, and clears only a demonstrated match. RP-21 consumes already-added media and creates the placement and any required track in one undoable step. Test stale media, wrong project, intervening edits and undo. **Do not stop either for Plan 57 or a combined endpoint.** Plan 156’s recorded authority covers only the first release (`inputs.md:32–44,55`); the later go is not evidenced in the supplied plan and must be established separately from this technical recommendation.
2. **Small host keyboard boundary**, 0.5–1.5 days, independently of storage. Prove docked/fullscreen, hidden panel, text entry, browser keys, Stop and focus restoration with Recorder and World Explorer.
3. **Extract the save coordinator**, 3–6 days after the existing behavior is pinned. Start with notes and Recorder, check World Explorer as an unrelated client, and retain pack policy. Reject the extraction if the starter cannot become noticeably simpler without learning a framework. Plan 156 explicitly excludes a shared data SDK (`plan.md:26–28`); authorize this separately.
4. **Use Plan 139 IP-2 for the next real need**, roughly 2–5 days for the narrow subject/record adapter, excluding the Ideas product and archive implementation. Measure hundreds of documents, concurrent agent updates and subject scans. Coordinate archive closure with Plan 137; no new background worker or universal undo service.
5. **Run Plan 57 PD-1/PD-2 and RS1 before committing to a storage implementation**, roughly 5–10 days within the existing estimate. This evidence work need not wait for Recorder or Ideas product delivery. Include rollback divergence, destructive updates that preserve row counts, child writes through SQL, restore during pending publication and contention against timeline acceptance. Then deliver the namespace/migration/batch path through the planned independent relational tool and Ideas migration. Do not expose writable production namespaces ahead of recovery, scope and backup proof.

Refuse a standalone collections store, a generic document patch language, a common capture engine, speculative streaming to Runtime, a cross-database transaction manager, a second backup system, a new pack-job daemon and a framework-wide undo stack.

## Owner decisions

1. **Authorize a narrow follow-on to share saving and keyboard routing?** Recommend yes, independently of Plan 57 and without widening the current Recorder release.
2. **Must “Add to Astrid” prohibit even temporary gallery-only visibility after a crash?** Recommend no. Require recoverable completion without loss or duplication; retain the local original until verified. A stronger promise materially changes the storage design.
3. **Authorize Plan 57’s evidence and independent review work now?** Recommend yes if relational authoring is a near-term priority, but do not authorize the full implementation on the strength of the old estimate.

## Five sentences for the owner

Astrid should solve saving safely once, but it does not need another database system to do that.  
The Recorder can finish its two buttons without waiting for the larger storage work.  
Keep recordings on the person’s device until they choose to add them, even when Astrid runs in the cloud.  
For larger tools, follow the existing plan that lets each pack own real SQLite tables while Astrid protects, backs up and restores them.  
The biggest immediate saving is making the next pack simpler to write, not trying to remove most of the Recorder’s camera and recording code.