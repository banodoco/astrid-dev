# Design — Packs extend the database

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

This is the recommended design behind PD-1 and PD-2. It is a planning document: nothing here has run, and every probe named below is a specification for the run, not a result. Source evidence is cited as `path:line` at these commits:

- **Runtime r18:** astrid-runtime `release/18/main` 889a4159.
- **Agent r18:** astrid-agent `release/18/main` c4253d8d.
- **App r18:** astrid-app `release/18/main` ddea1744.

"Pending" marks something reading the source could not settle. Each Pending item names the task that settles it.

## 1. Summary

- **Capability first** (owner direction, 13 Dec 2026). Packs may do as much as possible, and a limit stays only when it is strictly necessary. Section 6 lists every refusal with the specific failure it prevents; a refusal that cannot name one is a defect in this design. Where a capability needs proof before it is safe, the design allows it and a probe in section 10 decides it. If that probe fails, RS1 removes that one capability, not the feature.
- **Who owns what.** Every supported client (CLI, Python SDK, App extension, remote worker) reaches pack data only through the Runtime, which owns the files, transactions, identity, grants, backups and receipts. A pack owns the meaning and schema of its data. Local pack code with filesystem access could still open a file directly; that is the separate trust case `plan.md:58` names, and nothing here claims to stop it (section 6).
- **Layout (recommended, for RS1 to confirm).** Each pack gets one Runtime-managed SQLite file per project (its *namespace*), in a `packs/` directory beside `realm.sqlite3`, plus one Runtime-owned registry file there. `realm.sqlite3` does not change at all: no pack tables, no registry, no schema version bump. Section 4 compares this with two alternatives. The recommendation rests on reading the source; PD-2's run performs the probes in section 10 before RS1, and L1 is the named fallback if they fail.
- **Why that layout.** The realm's integrity contract refuses any unexpected table, and every Runtime upgrade and backup verifier relies on that (section 2.2). No witness needs one atomic commit across core and pack data (section 2.6). Separate files keep pack schema changes, corruption, quotas and purges away from the creator's core data.
- **Scope is the pack's choice.** A pack declares whether its data is per project, per person inside a project, or user-wide across projects, and may use more than one (section 3.1).
- **What a pack may run.** Almost any SQL that stays inside its own data. Migrations may create tables, indexes, views, triggers, full-text (FTS5) and spatial (R*Tree) indexes, generated columns and cascading foreign keys. Named queries, and SQL that clients send through the Runtime, may read and write the pack's own tables, and may join its user-wide and project data or another pack's exports. Typed batch and query APIs remain for clients that want them. The Runtime refuses only what would reach outside the pack's data, break the Runtime's bookkeeping, or exhaust the machine (section 6).
- **References to core.** A pack row refers to a shot, clip, media, task or other core resource by a declared, typed reference column. These are never SQL foreign keys into core. A reference whose target disappears is kept and reported as missing; core deletes never cascade into pack data, and a pack can never block a core delete (section 3.4).
- **Moving from documents.** A pack that started on Runtime project documents ships an import migration. The Runtime fences the pack's document kinds, copies them into tables in one transaction on the pack's file, and keeps the documents as a frozen read-only copy until the creator purges them (section 8).

## 2. Evidence: how the Runtime stores data today (PD-1)

### 2.1 One file, one writer

- The canonical database is `<realm root>/realm.sqlite3`, beside `cas/sha256` and `staging/` (Runtime r18 `runtime_protocol/store.py:1090-1096`).
- `RealmStore` is "the sole durable writer for one realm" (`store.py:839-845`). It holds one connection with `isolation_level=None` and `check_same_thread=False` (`store.py:1666-1674`). Ordinary HTTP routes, reads included, run under one `threading.RLock` (`store.py:1099`; `server.py:1721-1729,1781-1786`); a few routes (update, task settlement, worker, health, isolated history reads, `/v1/replace`) bypass it (`server.py:1745-1780`). A daemon holds `owner.lock` for its lifetime (`store.py:1330-1345`).
- Settings: WAL is required, or the realm is refused (`store.py:1677-1679`); then `foreign_keys=ON` and `busy_timeout=10000` (`store.py:1686-1687`). No `trusted_schema`, defensive mode, `ATTACH` or `load_extension` appears anywhere in the Runtime.
- Separate read-only snapshot connections with `query_only=ON` exist for the routes that bypass the lock (`store.py:1236-1253`); ordinary HTTP reads use the writer connection under the lock.
- A mutation is `BEGIN IMMEDIATE` … commit, and a nested mutation becomes a savepoint inside the outer transaction (`store.py:1280-1330`). So one request already commits a document (`service.py:5457`) and its idempotency receipt (`service.py:2794-2840`; `store.py:4032-4086`) atomically, through the `_durable_mutation` wrapper (`service.py:531-545`).
- The Runtime already uses a SQLite authorizer twice: to observe read snapshots (`store.py:8155-8185`) and to deny writes to history tables during boot verification (`history_verification.py:127-148`). Only the integrity report and the upgrade path set a progress-handler deadline (`store.py:7227-7260`; `upgrade.py:462-466`); there is no general per-statement deadline to reuse.

### 2.2 The integrity contract refuses unexpected tables

- Opening never upgrades; a realm must already match the declared format (`canonical_schema.py:1-6`).
- The integrity report lists every table in `sqlite_master` and fails `schema_ok` on any table outside the required set, any extra column, or any version other than 33 (`store.py:7279-7311`). It then requires the exact pinned structural fingerprint `U33` (`store.py:7318`; `v33_manifest.py:18-38`), which also refuses virtual tables, triggers and views it does not know (`v33_manifest.py:140-172`).
- Every upgrade path refuses unknown tables: `upgrade refuses unknown source tables` (`upgrade.py:1116-1120`), plus fingerprint classification before and after each step (`upgrade.py:982-1108`).
- One precedent for an additive layer exists: history guard layer 1, three triggers "separately versioned from pinned canonical U33" (`history_guards.py:1-16`). Backups strip it from the image, because previous Runtime builds reject additional schema objects (`backup.py:716-723`).

So pack DDL in `realm.sqlite3` would fail admission, upgrade and backup verification today. Allowing it means changing all three and teaching every older Runtime build to ignore, or strip, pack tables.

### 2.3 Backup, restore and export

- A backup holds the realm mutex, copies SQLite with the online backup API, copies every CAS object it lists, and writes an HMAC-authenticated manifest of file digests (`backup.py:1-8,678-779`). Restore never replaces a realm; it verifies a new directory and renames it into place (`backup.py:823-900`).
- `structured_export` writes projects, objects, documents, runs, tasks, events, generations, shots and text bindings as JSON (`backup.py:930-967`).
- The `.astrid` timeline archive is the Agent's, not the Runtime's. It already carries one document kind, transcripts, and re-ids them on import (Agent r18 `astrid/sdk/timeline_export.py:237-246,345-376`; `astrid/sdk/timeline_import_prepare.py:156-190`).

Backups already take the writer lock, so any extra file the Runtime writes only under that lock is captured at the same cut.

### 2.4 Documents, idempotency and events

- `project_documents` is `{id, project_id, kind, content_json, version, created_at, updated_at}` (`canonical_schema.py:168-173`). There is no index on `kind`.
- Create is idempotent and update is compare-and-swap on `expected_version` (`service.py:5433-5524`). An update overwrites `content_json` in place (`service.py:5522`). There is no history table and no delete route (`server.py:1258-1283`).
- No content limit applies to ordinary kinds. Only special kinds have one: transcripts 1 MiB (`service.py:143,5399-5400`) and app state 16 KiB (`service.py:5035,5079-5080`). The general ceiling is the 64 MiB HTTP JSON body (`server.py:267,337-345`).
- Listing reads every matching row of the project, then pages in Python (`service.py:5461-5472`).
- Document writes need only the `projects:write` scope (`server.py:1259`), so any client with that scope can write any kind. The App's `ctx.creative.documents` likewise offers every kind to every extension (App r18 `src/sdk/context.ts:102-111`; `src/integrations/runtime/dataProvider.ts:414-441`).
- Idempotency keys and request hashes are kept forever; response bodies are compacted to a digest after 24 hours, by a lazy sweep (`idempotency.py:1-27`; `store.py:4038-4071`). A replay after that window gets 409 `idempotency_window_expired`, and "the command was not executed again" (`idempotency.py:60-67`).
- `GET /v1/events` is a global, append-only feed of run and task events only: `events.run_id` is `NOT NULL` (`canonical_schema.py:97-101`; `service.py:10819-10860`). Documents emit no events. The App's `onChange` fires only after writes made through the same surface (App r18 `src/sdk/context.ts:108-109`).

### 2.5 Packs, grants and trust today

- The Agent refuses `database` in a pack manifest: "database contributions are forbidden; the neutral workspace runtime owns persistence" (Agent r18 `astrid/core/pack/canonical.py:892-895`). The manifest already has a `documents` section that nothing consumes (`astrid/core/pack/schemas/v3/pack.json:630-672`).
- Packs are installed as whole-collection transactions with tombstones and one-generation rollback (Agent r18 `astrid/core/pack/transaction.py:1386-1416,1852-1858`). Installation never executes pack code, and there is no pack-run migration hook (`astrid/core/pack/install.py:518,526-527`).
- The Runtime reads one committed installer snapshot of admitted packs, `{packId, digest, enabled, …}`; "No RPC writes this data" (Runtime r18 `store.py:289-330`). It covers only packs with a built App artifact: it reads `.build/admission.json`, requires the entry `index.js`, and skips disabled packs and ordinary Python packs (`store.py:205-212,245-252,108-112,318-324`). So the Runtime cannot learn a pack's storage files from it today. Grants live in one ledger in app state under `grants.*`, for kinds `pack`, `model` and `node`, with approve, revoke and reapprove (`service.py:5036,5114-5152,5183-5222`); ordinary app-state writes cannot touch `grants.*` (`service.py:5071-5072`). Nothing yet replays a revocation after a restore; that journal is Plan 35's open work (`plans/35-one-home-for-user-state/tasks.md:59`).
- App extensions run in the App's own realm and origin with no sandbox (App r18 `docs/extensions/trust-and-security.md:12,58`). The browser never holds the Runtime token: the local proxy injects it (App r18 `scripts/dev-local-workspace.mjs:690-695`). So the Runtime cannot tell which App extension made a call.

### 2.6 Real cases, and which need cross-store atomicity

| Case | Core write | Pack write | Needs one atomic commit? |
| --- | --- | --- | --- |
| Ideas: run an idea ([Plan 139](../139-ideas-pack/design.md#submission-with-no-duplicate-submit)) | Task admission with an idempotency key | Reserve and record the attempt | No. The four-step reserve, admit, record protocol recovers from a crash at any point. Runs are `UNIQUE(project_id, idempotency_key)` (`canonical_schema.py:83-87`), so a key can never admit twice. Within 24 hours a replay returns the stored response; after that it returns 409 `idempotency_window_expired` (`idempotency.py:60-67`) and the pack finds the task by its key instead (Plan 139 § 5) |
| Ideas: "use this one" | One guarded timeline commit | The `chosen` hint | No. The timeline is the truth; the hint is repaired on read |
| References: link an output after generation | None (generation done) | `used_as_input` association | No. It is already a separate idempotent call after the task (Agent r18 `astrid/sdk/media_handles.py:466-492`) |
| Independent character or scene tool | None | Rows across related tables | Only within the pack: one transaction in its own file |
| Documents-to-tables import | Fence the pack's document kinds | Insert every row | No. Section 8 gives a recoverable fence, copy, publish protocol |

No witness needs a single commit spanning core and pack data. The design therefore does not offer one (section 5).

### 2.7 References inventory (the owner's default-pack candidate)

- **Storage:** three core tables, `project_references`, `media_references` and `reference_links`, with fixed vocabularies and `ON DELETE CASCADE` (Runtime r18 `canonical_schema.py:264-289`, indexes `:459-461`).
- **API:** Runtime operations such as `create_project_reference` and `associate_reference` (Agent r18 `astrid/sdk/workspace_client.py:282-288,759-791`), the `RemoteReferences` SDK family (`astrid/sdk/remote.py:2495-2588`), and `astrid media references <verb>` with nine verbs (`astrid/core/cli/domain_references.py:19-40`). The CLI holds no SQL (`:42-44`).
- **Consumers:** `ref:` media handles resolve a reference's primary image (`astrid/sdk/media_handles.py:12-16,137-158`), and generation links outputs back with `used_as_input` and `depicts` (`:466-492`). Tests: `tests/v10/test_domain_cli_media_references.py`, `tests/sdk/test_media_handles.py`.
- **Not the same thing:** a shot plan's `inputs.references` is a list of media digests in timeline metadata (`astrid/sdk/shot_plan.py:26-28,48,153-155`).

Moving references to a pack replaces Runtime operations, an SDK family, a CLI mount and three core tables with live data. That is a larger and riskier witness than the Ideas pack, which starts on documents with table-ready rules. Decision D5.

## 3. The logical contract (PD-2)

### 3.1 Namespace and scope

- A namespace is `(pack_id, scope)`. **The pack decides its scopes** (owner direction, 13 Dec 2026, D1). It declares any of the three below and may use several, each a separate namespace with its own migrations. A pack needs no creator grant to use its own namespaces; the install preview and `astrid packs show` list them, as they list a pack's other contributions. The scopes match Plan 35's custody homes (`plans/35-one-home-for-user-state/plan.md:25-37`):
  - `project`: shared by everyone who can open the project, like project documents. It travels with the project in backup, export and, when it exists, duplication.
  - `project_actor`: one actor's private rows inside a project.
  - `user`: one actor's data across all their projects, such as a personal library, presets or a history the pack keeps. It travels with the actor, not with a project export, unless the pack offers rows to Plan 137's writer (section 7). App preferences that the App owns stay in app state (Plan 35); a pack's own user-wide data does not have to.
- One query may join a pack's `user` and `project` namespaces, so a library and a project's use of it can be read together. The Runtime attaches the second file itself, read-only; a pack never attaches files (section 6).
- **Identity.** The route names the namespace; the Runtime decides whether the caller may use it. It checks that the pack is admitted and enabled in a new storage admission record (section 3.2), because today's snapshot covers only App artifacts (2.5), takes the actor from the authenticated session as every route does today, and takes access to another pack's `granted` exports (3.7) from the existing grant ledger (kinds `pack`, `model`, `node` at `service.py:5036`; approve and revoke at `service.py:5183-5222`), extended with a `pack_data` kind. It never trusts a table prefix or a file path. Locally, every client holds the same workspace token (2.5), so a caller can address any enabled pack's namespace: the check catches mistakes, not malice, until pack-scoped tokens exist ([Plan 15](../15-openshell-safe-execution/plan.md), [Plan 105](../105-one-local-cloud-runtime/plan.md)).
- **Grants and revocation** use that one ledger; Plan 57 adds no second grant model ([Plan 106](../106-creative-foundation-investigation/plan.md) lane E). Revocation surviving a restore is Plan 35's revocation-journal work (`plans/35-one-home-for-user-state/tasks.md:59`), which Runtime r18 does not have yet; PD-6 proves it once that lands, and until then the limit is recorded.
- The namespace outlives a pack version and a machine. Uninstalling detaches it; reinstalling a compatible version reattaches it.

### 3.2 The manifest declaration

One new optional `storage` section in the existing pack manifest (Agent r18 `astrid/core/pack/schemas/v3/pack.json`), replacing the blanket refusal at `canonical.py:892-895` with validation of this section. A top-level `database` key stays refused.

```yaml
storage:
  format_version: 1
  scopes:                             # the pack's choice: any of project, project_actor, user
    project:
      migrations: storage/project/migrations   # 0001_init.sql, …; immutable once released
    # user: {migrations: storage/user/migrations}   # a pack with a user-wide library adds this
  queries: storage/queries            # named, parameterized SQL statements: reads and writes
  # dynamic_tables: {scope: project, prefix: sheet_}   # tables created at run time (3.3)
  # limits: {batch_ops: 5000, query_rows: 10000, quota_mib: 4096}   # raises within Runtime ceilings (6)
  references:                         # typed reference columns
    idea.subject_id: {kind_from: subject_kind, policy: follow}
    idea_attempt.task_id: {kind: task}
    idea_result.media: {kind: media}  # content-addressed, so always pinned
  exports:                            # what other packs may read, or write through named writes
    - {name: ideas_by_subject, query: by_subject, version: 1, access: open}   # or: granted
  archive:
    roots: [idea, brief]              # offered to Plan 137's writer when their subject is exported
  import_documents: [ideas.idea, ideas.brief]   # full kind names this namespace may absorb
```

Each migration file carries a small header: its number and the oldest schema head whose readers stay compatible. The admitted pack digest covers the files, so a released migration cannot change silently. Whether a migration is destructive is not the pack's word: the Runtime decides it at dry-run (section 3.6).

**Storage admission.** The Agent validates the `storage` section's shape at install, as it validates every manifest section today; installing still never runs pack code (`install.py:518,526-527`). Inside the same install transaction it writes a storage admission record beside the existing one (`.build/storage-admission.json`: pack id, version, enabled, and the digest of every migration and query file, with the files copied under `.build/storage/`). The Runtime reads it with the same no-follow, descriptor-pinned discipline it uses for `admission.json` (`store.py:245-252`) and verifies every digest. No such channel exists today (2.5), so both repositories change in PD-3.

**Who checks what, and when.** The Runtime compiles every migration and named query on a disposable empty namespace the first time it sees a new storage admission. If any fails, that pack version is marked `incompatible` with the error and no project namespace migrates to it; the previous version keeps working. `astrid packs validate` (Agent r18 `astrid/core/pack/cli_parser.py:88-92`) gains the same check through the Runtime, so an author sees the error before installing.

**Typed clients.** The contract's generated Python and TypeScript clients are generic (`query`, `batch`, `changes`). PD-5 adds `astrid packs storage types <pack>`, which writes typed row interfaces, reference types and named-query signatures for one pack from its introspected schema, so an author does not hand-write column names in two languages (`plan.md:45`).

### 3.3 Operations

All through the Runtime's HTTP contract, as a versioned extension of workspace v1 (a new `contract/extensions/pack-storage-v1.yaml`), with generated Python and TypeScript clients:

- **Introspect:** the namespace's tables, columns, indexes, typed references, schema head and pack version.
- **Query:** a structured read of one table: equality and range filters on columns, order, limit, cursor, `count`, and `group_by` with counts. Or a named query with bound parameters, or client SQL (below). All run on a read connection that refuses writes (section 6). Results are paged and capped. In version 1 pack reads take the realm lock like every ordinary read (2.1), bounded by their deadline; an isolated read path like the snapshot routes is a later optimisation once PD-4 has measured the cost.
- **Batch:** an ordered list of `insert`, `update` and `delete` by primary key, each update and delete with an `expected_version`, committed in one transaction in the namespace file, with an `Idempotency-Key`. The Runtime generates the SQL and never uses `OR REPLACE`, which would silently delete conflicting rows. A stale version fails the whole batch with 409, as documents do. A batch may include an `update` of a parent row that changes nothing but its version: that is how a pack serializes work per record (Plan 139's reserve step updates the idea row and inserts the attempt in one batch).
- **SQL:** a client (CLI, SDK, App extension or agent) may send its own SQL for the pack's namespaces: one statement, or a list the Runtime runs in one transaction that it opens and commits. Reads run on a read connection and writes on a write connection, both under the section 6 authorizer, so they reach only the pack's own tables and the files the Runtime attached read-only for that request. The Runtime's capture triggers keep `version` and the change feed right whatever the SQL does (3.5), and typed references written by SQL are checked before the transaction commits (3.4). An optional `Idempotency-Key` gives SQL writes the same receipts as batches. A pack's named write statements run the same way, so another pack can call them through an export (3.7).
- **Replay.** The key, the request hash and the result live in the namespace's own `_astrid_receipts` table, written in the batch's transaction, so a batch and its receipt commit or vanish together. As in core (2.4), the key and hash are kept for the namespace's lifetime and the stored result for 24 hours; a later replay returns 409 `idempotency_window_expired` and never runs the batch again.
- **Changes:** a cursor feed of committed row changes (section 3.5).
- **Migrate:** dry-run a candidate migration on a disposable copy of the project's namespace, apply, or report status.
- **Export and import rows:** primitives for Plan 137's archive writer and for project copy (section 7).

Every table must have a primary key and an integer `version` column; the Runtime increments `version` on each batch update. That is what makes expected revisions, idempotent replay and the change feed uniform. Clients treat `version` as opaque, so it can become a Plan 100 revision without a client change.

**Changing the schema while working** (`plan.md:33,46`). Three routes, all recorded under D2:

- **Developing a pack.** A pack installed from a local source checkout in dev mode (Plan 41's authoring flow) accepts DDL over the API. The Runtime runs each change as a migration: dry-run on a copy, schema audit, apply. It writes the generated SQL as the next migration file in the pack's source (`astrid packs storage migrations pull`). So an agent can create and reshape tables live and finish with an ordinary migration to release.
- **Released pack versions** change schema only through migration files. An agent writes the next migration, dry-runs it against a disposable copy of the real project's namespace (`astrid packs storage migrate --dry-run`), sees the diff and any data loss, and installs the new version with `astrid packs update` (Agent r18 `astrid/core/pack/cli_parser.py:64-70`). The Runtime applies it on next use; the App reloads the changed extension as it does today. This is the one place DDL over the API is refused, and only for this reason: every project on one pack version must have the same schema, or the next released migration cannot apply.
- **Tables the pack's users define.** A pack whose users make their own tables (a spreadsheet, a custom tracker) declares a `dynamic_tables` prefix. DDL on tables with that prefix is allowed over the API in any install. It is audited like a migration and logged in the namespace's schema log, so backup, export and the change feed cover it. Released migrations may not touch tables under the prefix, so the two never collide.

No route needs a native rebuild or a core change. A change the dry-run finds destructive stops for consent.

### 3.4 Typed references to core resources

- **Kinds:** `project`, `timeline`, `shot` (optionally with an occurrence), `clip`, `media` (a CAS digest), `generation` (with its `variant`), `task`, `run`, `document`, and `projection_row` of another pack (section 3.7). Rows of the same pack use ordinary SQL foreign keys inside the file; a part of a row (Plan 139's `#r1`) is a foreign key to the child row's composite key, `(idea_id, result_id)`.
- **Value shape.** Every reference is stored as `{kind, id}` plus optional `occurrence_id` and `revision`; the Runtime checks the shape for its kind on write (a `media` value must be a `sha256:` digest, a `generation` must name an existing variant pair). If Plan 100 accepts a shared resource envelope at PD-2, this value is that envelope; otherwise RS1 records the difference.
- **Pinned or follow.** Each declared column has a policy. `follow` (the default for `shot`, `clip` and `timeline`) resolves to the current target. `pinned` also stores the timeline revision at write time and resolves there. `media`, `generation`, `task` and `run` are immutable ids, so they are always pinned.
- **On write,** whether by a batch or by client SQL, the Runtime checks that the target exists in the same project, before the transaction commits. An occurrence is checked against the timeline's current head, or its pinned revision. A live write naming a missing target is refused. Imports (sections 7 and 8) are the one exception: a missing target is kept, reported as `missing`, and listed in the import's receipt.
- **On delete or archive of the target,** nothing happens to the pack row. Reads report the reference as `missing`, `archived`, or `unavailable` when its pack is uninstalled (a tombstone). There is no `restrict`, because a pack must never block a core delete, and no automatic `set null`, because that loses work silently. A pack may clear a reference itself in its own reconcile.
- **Why not SQL foreign keys to core,** in any layout: they would make pack DDL depend on private core tables, so core could not change its schema, and `ON DELETE` rules would let a pack change what a core delete does.

### 3.5 Change events

- Each namespace file has a Runtime-owned `_astrid_changes(seq, table, key, op, version, txn_id, at)` table. Runtime-installed capture triggers on every pack table write it in the same transaction as the rows, so writes from batches, client SQL, a pack's own triggers and cascading foreign keys all appear (section 6). An import, or a migration that changes data, writes one `reload` entry instead of one per row. The Runtime keeps the last 30 days or 100,000 entries, whichever is more; an older cursor gets 410 `cursor_expired` and the client takes a fresh snapshot.
- `GET …/packs/{pack}/changes?cursor=…&wait_ms=…` pages it. With `wait_ms` (at most 25 seconds) the Runtime holds the request until a change commits or the wait ends, so the App keeps one open request per project instead of a timer loop (`plan.md:49`). `/v1/events` has no such wait today (`service.py:10819-10836`); whether the server's request threads can hold one per open project is a PD-5 check.
- The App gains `ctx.packData` with `query`, `batch` and `subscribe(query, listener)`. One host component per project holds the wait, shared by every extension, and re-runs subscribed queries whose tables changed. Reconnect reads a fresh snapshot and the current `seq` in one read transaction, so no change falls between them. A notification is a hint; the `seq` and row `version` are the proof.
- Task completion still arrives through task events. A pack that keeps a task's state in its rows (Plan 139's `last_state`) updates them when the host sees the task event, and on read; a count by that state is as fresh as the last such update and says so with its `seq`.

### 3.6 Lifecycle and versions

Four versions stay distinct: pack version (installer), schema head (namespace), row `version`, and Runtime realm schema.

- **Install or upgrade:** a namespace whose pack now declares a newer head migrates on first use in each project, before that use runs. The migration runs under the realm lock, in one transaction on the file, so concurrent batches and queries simply wait and then run on the new schema. It has its own deadline (30 seconds by default); whether longer migrations run as a Runtime task is Pending (PD-3). The registry marks the namespace `migrating` first, so a crash leaves a visible fence: until recovery completes on the namespace's next use, its routes return a retryable 409 `namespace_migrating`. Recovery never runs while the realm opens.
- **How a migration runs.** Never through `executescript`, which commits any open transaction first. The Runtime splits the file into statements and runs each on a connection with `isolation_level=None` inside its own `BEGIN IMMEDIATE`, as the realm does (`store.py:1666-1674`). If a migration's statements write data, the Runtime, which sees each written table through the authorizer, increments `version` on every row of those tables in the same transaction and writes one `reload` change. So an expected version held from before the migration fails rather than overwriting migrated data.
- **Destructive changes.** At dry-run the Runtime compares the schema and row counts before and after on the disposable copy. Any dropped table or column, or any lost row, makes the migration destructive, whatever the pack says. A destructive migration never runs lazily: the creator consents through `astrid packs storage migrate`, and the receipt records the consenting actor.
- **Supported upgrades.** Each pack version declares the oldest head it can migrate from. PD-3's fixture suite migrates a populated namespace from every released head the current version supports.
- **Failed or interrupted migration:** SQLite rolls the file back and the namespace keeps its last head. The Runtime cannot run older pack code, so the new pack version's storage routes refuse with `namespace_incompatible` and the reason; `astrid packs rollback` (Agent r18 `astrid/core/pack/cli_parser.py:77`) returns to the previous pack version, which still matches the head.
- **Rollback or downgrade of a pack:** allowed if the older pack can read the current head (its declared compatibility); columns it does not know are kept untouched, because writes name columns. Otherwise the namespace opens read-only with a clear reason. The pre-migration image is kept until the next successful migration; restoring it discards newer writes, so it needs consent and is offered only after an export of the current rows.
- **Disable:** the pack's routes refuse with `pack_disabled`; the file stays, is backed up and exported, and no changes accrue. **Uninstall:** the namespace is `detached`, the same otherwise. A compatible reinstall reattaches it. Nothing expires: **purge** is a separate explicit command. Runtime r18 has no project deletion or duplication (`service.py:1645-1683`); when those arrive they must carry namespaces, and until then purge is the only delete.
- **Undo and redo.** A batch is not a creative undo operation (`plan.md:49`). In version 1 pack batches never enter the editor's undo stack, and a pack offers its own inverse commands where it needs them (Plan 139's archive and restore). Each namespace reports `undo: none` in introspection, which is the declared behaviour Completion asks for (`plan.md:80`). Joining Plan 100's operation contract for undo is later work, recorded as a limit.

### 3.7 Cross-pack access

A pack reaches another pack's data through that pack's `exports`: named, versioned projections (a named query or a view) and named writes. Each export says who may use it: `open`, meaning any installed pack, with no grant (the default), or `granted`, meaning the creator grants it once through the grant ledger. The consumer declares `requires: {pack, projection, version}`. A read may join an export with the consumer's own tables: the Runtime attaches the exporter's file read-only to that request's read connection and lets the query see only the exported projection (section 6). A named write runs in the exporter's file, under the exporter's rules and constraints, so another pack can change that data in the ways its owner allows. No other cross-pack write exists, because a pack's constraints are what keep its data consistent. A `projection_row` reference names the exporter, projection and key, and reads as `unavailable` when the exporter is gone or the grant is revoked (`plan.md:41`).

## 4. Physical layouts compared

| Concern | L1. Pack tables inside `realm.sqlite3` | **L2. One Runtime-managed file per pack and project (recommended)** | L3. Documents with declared indexes |
| --- | --- | --- | --- |
| Atomic commit with core rows | Yes: one WAL, one transaction | No. Section 5 publication protocol; no witness needs it (2.6) | Yes, but documents only |
| Atomic multi-row pack commit | Yes | Yes, within the file | Needs a new multi-document batch route |
| Core integrity contract | Must change admission, upgrade fingerprints and backup verification, and old Runtime builds refuse the realm (2.2) | Unchanged: `realm.sqlite3` stays v33; the registry is its own file | One core table, so schema v34, which older builds refuse |
| Isolation | Authorizer on a connection that can see every core table; a mistake exposes core | Core tables are not in the file. The authorizer still refuses `ATTACH`, so they cannot be reached | No pack SQL at all |
| Corruption or runaway growth | Takes the realm down; quick check grows with pack data | Confined to one namespace; realm opens; minimal recovery per namespace | Bloats `project_documents`; listing already loads all rows (2.4) |
| Quotas | Shared file; hard to bound per pack | `max_page_count` per file | Per-kind byte counts |
| Migrations | Shares the realm's upgrade lock and fingerprint | Independent, per file, transactional DDL, pre-migration image | JSON reshaping in pack code |
| Backup and restore | Free | Same writer lock gives one cut; manifest lists each file (section 7) | Free |
| `.astrid` archive and project copy | Rows must be selected from shared tables | Rows selected from one file per project | As documents today |
| Purge | `DROP TABLE` in the realm | Delete the file | Archive or new delete route |
| Relational power (joins, constraints, indexes) | Full | Full | None |
| Owner's direction ("add tables and add rows") | Met | Met | Not met |

**Recommendation: L2, subject to probes 2, 6, 8 and 10 in section 10 passing at PD-2's run.** It keeps pack tables out of the protected realm by construction, leaves the strict integrity contract and every older Runtime's recovery path intact, and confines corruption, quotas and purges. Its one loss, atomic commit with core rows, is something no witness needs. L1 is the fallback only if RS1 finds a witness that genuinely needs one transaction across core and pack rows; then the history-guard precedent (a separately versioned, fingerprinted layer) is the pattern to extend. L3 stays available for small tools as plain documents; it is not the pack storage contract.

**File layout:** `<realm root>/packs/ns/<namespace id>.sqlite3`, where the namespace id is an opaque id the registry allocates, so no pack id, project id or actor name ever becomes a path (pack ids may contain dots, `store.py:58`, and actor names could collide on case-folding file systems). Files are owner-only, in WAL mode, and opened through a pinned directory descriptor with no-follow checks, as the Runtime opens admission files (`store.py:245-252`), on every path: open, backup, verify, restore and image copy. A pre-migration image sits beside each file until the next successful migration; it is a local recovery aid and is not backed up.

**Creating a namespace:** the Runtime creates and initialises the file first, then commits its registry row. A crash in between leaves an orphan file, which the startup scan of `packs/ns/` reports and never deletes; a registry row never points at a missing file.

**Registry, outside the realm.** `<realm root>/packs/registry.sqlite3` is Runtime-owned, separately versioned (like the history-guard layer, 2.2), and written only under the realm writer lock. It holds:

- `pack_namespaces(project_id, pack_id, scope, actor, state, schema_head, schema_digest, pack_digest, absorbed_kinds_json, version, created_at, updated_at)`, where `state` is `active`, `migrating`, `importing`, `read_only`, `disabled`, `detached`, `incompatible` or `purged`;
- `pack_migration_receipts(project_id, pack_id, n, digest, pack_digest, destructive, consented_by, started_at, finished_at, outcome)`.

Keeping it out of `realm.sqlite3` means no realm schema version, so an older Runtime build still opens, verifies, backs up and restores the realm exactly as today. It ignores `packs/`, so pack data is left untouched but unavailable. Its backups list only `realm.sqlite3` and the CAS manifest (`backup.py:756`), and its restore copies only `realm.sqlite3` and `cas` (`backup.py:877-878`), so neither carries pack data; the restore verifier does not reject extra entries (`backup.py:313-320`). So after a Runtime rollback, pack data sits outside that build's backups until the creator moves forward again; PD-6 puts this in the rollback guidance. A newer build restores a pack-era backup in full. PD-6 proves both (probe 9).

The pack file's own `_astrid_migrations` table is the truth for its schema head and digest; the registry is the truth for states, fences and absorbed kinds. Whenever a namespace opens, the Runtime compares the two: if the head disagrees after a crash, the file wins and the repair is logged. A file whose schema fingerprint (section 6) or `quick_check` fails opens `read_only` with its error, and the realm itself still opens. While the realm is being upgraded offline, pack files are not touched; they are rechecked on next open.

**Storage accounting.** The Runtime's storage report gains each namespace's bytes, rows per table and pre-migration image, and the export manifest lists them (`plan.md:50`).

## 5. Writes that touch core and pack data

There is no API that writes core resources and pack rows together, and none is added: the pack batch API accepts only the namespace's own rows. Work that needs both follows a **recoverable publication protocol**, a pattern the pack implements with three Runtime guarantees:

1. **Intent.** Write an intent in the pack's rows, holding the idempotency key and the exact request and its hash (for the Ideas pack: reserve the attempt). Retrying must resend these exact bytes, because the Runtime refuses a known key with a different request (`service.py:2753-2754`).
2. **Core operation** with that key (admit the task). The core operation must keep its key unique for good, as runs do (`canonical_schema.py:83-87`), so a replay returns the stored result within 24 hours, or 409 `idempotency_window_expired` after, and never a second effect (2.4). After the window the pack finds the result by the key (for a task, in the project's task list, as Plan 139 § 5 does), not by replaying; if PD-4 finds that too slow, it adds a lookup by key.
3. **Outcome.** Record the result in the pack's rows. A crash anywhere is repaired by re-running from the stored intent.

PD-4 demonstrates this on the Ideas pack's run step with a crash injected after each step, including a recovery more than 24 hours later (Completion, `plan.md:80`).

Writes to pack files take the realm lock (`store.py:1099`), as ordinary routes do (2.1), so there is one writer at a time and backup gets one coherent cut (section 7). The realm's transaction helper works only on the realm connection (`store.py:1280-1326`), so PD-4 adds the same helper for namespace connections. Each open namespace keeps one connection per mode (section 6), opened on first use and closed after five idle minutes. Measured contention is a PD-4 proof.

## 6. Security mediation

SQLite has no users or row permissions, so the Runtime confines a pack by controlling what it opens, what it compiles and what each compiled statement may touch.

**Connections.** The Runtime opens a namespace with `sqlite_file_uri(path, mode="rw")` (`sqlite_uri.py:6-10`). A pack never attaches a file. For a read that joins a pack's `user` and `project` namespaces, or an export, the Runtime itself attaches the other file read-only (`mode=ro`) before installing the authorizer, and the authorizer allows reads from exactly those schema names. A read-only attach does not raise probe 1's cross-file commit problem, because nothing writes it. Write and migrate connections attach nothing. Before the first statement on each connection the Runtime installs the authorizer and sets:

- `trusted_schema=OFF`, `foreign_keys=ON`, `recursive_triggers=ON` (so a `REPLACE` that deletes a row fires the capture triggers), `journal_mode=WAL`, `cell_size_check=ON`, `legacy_alter_table=OFF`, `temp_store=MEMORY` and a fixed `cache_size`;
- defensive mode (`SQLITE_DBCONFIG_DEFENSIVE`), which blocks writes to `sqlite_master` and other schema corruption routes. This is a hard gate: no defensive mode, no pack storage (Pending below);
- extension loading is never enabled;
- `setlimit` for value length (1 MiB), SQL length, expression depth, compound selects, attached databases (0 on write and migrate connections, and only the Runtime's own read-only attaches on read connections), function arguments, bound variables, trigger depth and `LIKE` pattern length;
- `max_page_count` for the namespace quota, and a Runtime-wide total across all namespaces and pre-migration images, checked against the free-disk floor (`storage.py:8-15`);
- a progress handler for deadlines and cancellation, the pattern the integrity report uses (`store.py:7227-7260`).

**Four modes, four connections.** The authorizer cannot tell who wrote a statement from its text, so the mode is fixed per connection and never switched on a shared one (the realm switches its authorizer only under the lock, `history_verification.py:140-148`):

- *read:* `SELECT` and `READ` of the pack's tables and views, and of what the Runtime attached read-only for this request; read-only introspection pragmas; `TEMP` tables and views for the length of one request (the connection is reset after each). Structured queries, named reads and client read SQL run here.
- *write:* also `INSERT`, `UPDATE` and `DELETE` on the pack's tables, and `SAVEPOINT`, `RELEASE` and `ROLLBACK TO` inside the Runtime's transaction. Batches, named writes and client write SQL run here. The pack's own triggers fire here and are authorized as part of the statement that fires them.
- *migrate:* also `CREATE`, `ALTER` and `DROP` of tables, indexes, views, triggers and FTS5 or R*Tree virtual tables; `ANALYZE` and `REINDEX`; `READ` of `_astrid_import` during an import. Dev-mode and dynamic-table DDL (3.3) runs here, the latter only on its declared prefix.
- *internal:* the Runtime's own introspection and `_astrid_*` bookkeeping, including the capture triggers. No pack SQL ever runs here.

**What is refused, and why.** The mechanism stays deny by default: an action code not on a mode's list is refused, so a code a future SQLite adds is refused until someone reviews it and adds it. Refusals return `SQLITE_DENY`, never `SQLITE_IGNORE`, which would silently null a read or drop a write. Names are compared case-insensitively, and `ALTER TABLE … RENAME` is checked on both names. The lists are as wide as this table allows; every refusal names its row:

| Refused | The failure it prevents |
| --- | --- |
| A pack attaching or detaching a file | Reaching core's or another pack's file around the export rules; a write across two WAL files that can half-commit on a crash (probe 1) |
| Reading or writing core tables | Core's schema is private and must stay free to change; core writes go through core routes, which enforce grants, revisions and receipts. Packs reach core through typed references (3.4) and the API. A read-only core projection that pack SQL can join is a candidate later task (section 12) |
| Writing `_astrid_*` or `sqlite_*` objects, or reading `_astrid_*`, outside *internal* and the Runtime's own capture triggers | Forging receipts, change entries or versions, or corrupting the schema. The authorizer's fourth argument names the running trigger, which is how the Runtime's `_astrid_` triggers are told apart from a pack's. Reading `sqlite_master` and `sqlite_schema` is allowed |
| `BEGIN`, `COMMIT` and `ROLLBACK` of the whole transaction (savepoints are allowed) | The receipt, the change entries and the reference check must commit with the rows, so the Runtime owns the transaction |
| PRAGMAs that change the connection or the file, such as `writable_schema`, `journal_mode`, `synchronous`, `trusted_schema`, `foreign_keys`, `recursive_triggers`, `query_only`, `locking_mode`, `mmap_size`, `max_page_count`, `secure_delete`, `auto_vacuum`, `schema_version`, `user_version`, `application_id` | Lifting quotas, turning off the safety settings above, or breaking crash recovery. Allowed: `table_info`, `table_xinfo`, `table_list`, `index_list`, `index_info`, `index_xinfo`, `foreign_key_list`, `foreign_key_check`, `quick_check` and `defer_foreign_keys`, as statements and as table-valued functions. This one is an allow-list, because an unknown pragma can change state |
| Virtual-table modules other than FTS5 and R*Tree | Other modules can run native code or reach files. Loadable extensions are never enabled. Defensive mode keeps FTS5 and R*Tree shadow tables read-only to direct SQL (probe 15) |
| `load_extension`, `fts3_tokenizer`, and any later function the Runtime marks unsafe on review | Running native code or reading files. Every other built-in function is allowed, including math functions, `printf` and `format`, `json_each`, `json_tree`, `random`, `randomblob` and `zeroblob` (bounded by the value limit). In stored SQL (`CHECK`, `DEFAULT`, index expressions, generated columns, views and triggers), `trusted_schema=OFF` makes SQLite itself refuse functions that are not innocuous, which is the right line there |
| `TEMP` triggers | A trigger a request leaves behind would run on the Runtime's own writes on a reused connection |
| A write on a read connection; DDL on a write connection | The receipts, the change feed and the migration audit rely on the mode boundary |
| `VACUUM` and `VACUUM INTO` | A whole-file rewrite under the realm lock, or a copy written outside the namespace. `astrid packs storage compact` does the same job under the Runtime |
| DDL over the API on a released install, outside a dynamic-table prefix | Projects on one pack version drifting to different schemas, so the next released migration cannot apply (3.3) |
| Work over the limits below | One pack exhausting memory, disk or the realm lock that core writes wait on |

**Change capture.** Packs may define triggers and cascading foreign keys, and clients may send SQL, so the Runtime no longer relies on writing every row itself. After each migration it installs, on every pack table, its own `_astrid_`-named `AFTER INSERT`, `UPDATE` and `DELETE` triggers that bump `version` and append to `_astrid_changes`. Cascades, `REPLACE` deletes (with `recursive_triggers=ON`) and pack triggers fire them too (probe 11). So any write leaves the same trail as a batch.

**Schema audit after every migration.** Some SQL is stored and runs later: `CHECK` and `DEFAULT` expressions, index expressions, partial-index conditions and foreign-key actions. So after each migration, on the dry-run copy and again before commit, the Runtime audits the whole schema and refuses the migration unless:

- every table has a primary key, which may be the rowid. The Runtime adds `version INTEGER NOT NULL DEFAULT 1` and the capture triggers itself if the migration did not. `STRICT` tables are recommended, and needed where the batch API type-checks a column, but not required. Generated columns, views, triggers and cascading foreign keys are allowed;
- collations are built-in (`BINARY`, `NOCASE`, `RTRIM`), because a file using a collation only one build defines cannot be opened, verified or restored by another;
- every stored expression, view and trigger compiles under the mode rules: the Runtime prepares one insert, update and select per table, one query per index and view, and fires each trigger once on the copy. A view or trigger that reads or writes outside what the authorizer allows is refused here, because the authorizer sees through views and triggers when they compile (probe 12).

It then stores the schema's fingerprint (a digest of `sqlite_master`, the pattern of `v33_manifest.py:140-172`) in the registry, and verifies it every time the file opens, including after a restore, before serving anything.

**Compiled statements.** Pack SQL arrives through the storage admission (migrations, named reads and named writes) and through client SQL requests. Named statements are prepared on a disposable copy in their mode with placeholder bindings when a new admission appears, and re-prepared against the current head after every migration. Client SQL is prepared at request time on the mode's connection, one statement per `execute` (Python's `sqlite3` refuses more), with values bound. The structured query and batch APIs take table and column names that the Runtime checks against the introspected schema and quotes itself; they bind every value and check its type against the column.

**Limits.** Defaults: batches and SQL write transactions up to 500 operations and 2 seconds; queries up to 1,000 rows or 4 MiB per page and 2 seconds; migrations and imports 30 seconds; 1 GiB per namespace. A pack may declare higher limits in its manifest, up to Runtime ceilings (50,000 operations, 100,000 rows or 64 MiB per page, and a quota bounded only by the free-disk floor), and the install preview shows them. The creator can lower any limit. Time is the one ceiling a pack cannot raise: anything holding the realm lock stays within 2 seconds, because core writes wait behind it. Longer work runs as a Runtime task in chunks, or on a per-namespace lock once PD-4 has measured it (section 12). Exceeding a limit returns a typed refusal, never a partial write.

**What this does and does not prove.** It confines pack SQL, client SQL and every pack data operation made through the Runtime to the pack's own files, whoever calls it. It does not stop local pack code that opens the file itself, which bypasses the authorizer, quotas, the change feed and grants; Completion's planted-operation proof (`plan.md:81`) therefore covers mediated clients only, and states that limit. It is not a sandbox for pack code. On a local machine, a pack's Python and its App extension are trusted code: the extension shares the App's realm and the browser's Runtime access (2.5), so namespace checks on App calls guard against mistakes, not malice. A genuinely untrusted pack needs Plan 15's sandbox and pack-scoped tokens (hosted first). PD-4 tests both the confinement and this stated limit.

**Pending (PD-3):** `setconfig` for defensive mode needs Python 3.12; the Runtime declares `requires-python >=3.11` (Runtime r18 `pyproject.toml:9`). `STRICT` tables need SQLite 3.37. PD-3 confirms the shipped interpreter and SQLite library or raises the floor; pack storage stays off on any build without both.

## 7. Backup, restore, export, archives

- **Backup:** under the realm lock the Runtime already holds (`backup.py:698`), read the registry, then copy `realm.sqlite3`, the registry and every namespace it lists, `detached` and `disabled` ones included, with the online backup API, and list each in the authenticated manifest. Every pack write takes the same lock (section 5), so this is one cut. Today every step has a fixed file set, so PD-6 extends each one: the manifest's `files` (`backup.py:751-760`), source and candidate verification (`backup.py:313-345,546-556`), the restore copy (`backup.py:877-878`), the activation handoff (`backup.py:889-893`) and the rejection of `-wal` and `-shm` side files (`backup.py:416-431`). Hashing pack files inside the lock makes the lock last longer as pack data grows; PD-6 measures it.
- **Restore** keeps today's contract: it builds a new directory, verifies it and renames it into place, or fails and leaves nothing (`backup.py:823-919`). Each namespace file must pass `quick_check`, `foreign_key_check` and its schema fingerprint, or the whole restore fails, as it does today for the realm. The creator may choose to restore without one pack's data; that choice is explicit and recorded in the handoff.
- **Older Runtime builds** see no change to `realm.sqlite3`, so the existing backup and rollback contract holds for the realm itself; section 4 states what they do not cover. Pack files carry their own format version.
- **Structured export** adds one JSON section per namespace, each read in one read transaction: schema head, migration digests and rows.
- **`.astrid` archives.** [Plan 137](../137-predictable-timeline-archives/plan.md) owns the one writer, the preview, what is selected and disclosed, what blocks an export, and what an import does on a collision or a missing pack. Plan 57 supplies only primitives:
  - *export rows:* for a set of subjects, the rows of each declared archive root whose typed subject is in that set, their child rows by foreign key, the schema head, migration digests and the namespace `seq` they were read at, so the writer can bind them to its preview;
  - *import rows:* insert rows, rewriting declared reference columns and in-pack foreign keys through an id map the writer supplies, in one batch with the same type, limit and version checks as any batch, refusing on a newer head than the target's. A reference whose target is not in the map is kept as it was and reads as `missing`.
  The writer's choices (include orphan rows whose subject was deleted, mint new ids or refuse on a collision, block or stage when the target lacks the pack) are decided in PD-6 with Plan 137. Until then ask 4 is answered only in part.
- **Project duplication and account transfer** do not exist in Runtime r18 (section 3.6). When they arrive, they copy a namespace with the online backup API under the lock, revalidate its references against the new project, and move `project_actor` and `user` files only with their actor's consent. Credentials and other projects' data never travel.

## 8. Documents to tables

A pack that started on documents moves without losing ids, versions or references:

1. **Declare.** The new pack version adds `storage`, with `import_documents: [ideas.idea, ideas.brief]` and a migration (say `0002_import_documents.sql`) that reads `_astrid_import(document_id, kind, version, content_json, created_at, updated_at)` and inserts rows with `json_extract`, using `json_each` to turn a JSON list into child rows. Kinds are named in full and must start with `<pack_id>.`; the registry refuses a kind another namespace has already absorbed, which matters because pack ids may contain dots (`store.py:58`). `_astrid_import` has its own format version, and the migration names the one it reads.
2. **Fence (registry commit).** The namespace becomes `importing` and its kinds are recorded as absorbed. From this commit every write of `project_documents` with an absorbed kind returns 409 `namespace_migrating`. The check sits in one place that every writer passes: document create, document update (checking the old and the new kind, since an update may change the kind, `service.py:5505`), and the other writers of that table, such as timeline import (`service.py:2143-2147`). PD-9 lists them all from the source.
3. **Copy (pack file commit).** In one transaction on the pack file, the Runtime creates `_astrid_import` as an ordinary table, fills it from `project_documents`, runs the migration in *migrate* mode (which may read `_astrid_import` and, for imports only, call `json_each`, with the value limit raised to the largest document), drops `_astrid_import`, and checks every declared reference column. It then verifies that every imported document has its row with the same id and version, writes an `_astrid_migrations` row with the digest of the imported `(document_id, version)` set and the list of references whose targets are missing (kept, as section 3.4 allows for imports), and writes one `reload` entry to `_astrid_changes`.
4. **Publish (registry commit).** The namespace becomes `active` with the new head. Document reads of absorbed kinds still work, read-only.

Steps 2 to 4 run in one stretch under the realm lock, as three commits, so nothing interleaves and the 409 of step 2 is seen only after a crash.

5. **Recover.** A crash after step 2 leaves the kinds fenced. On the namespace's next use (never while the realm opens), the Runtime looks for step 3's `_astrid_migrations` row: if it is there, it finishes step 4; if not, it repeats step 3. Nothing is half-copied, because step 3 is one transaction.
6. **Fail.** If step 3 fails on real data, not by a crash, its transaction rolls back, the fence is lifted, the namespace stays in documents mode and the error is recorded for the creator. A failing import can never leave a project fenced.
7. **Roll back.** While step 3's `reload` entry is still the newest in `_astrid_changes`, the creator can return to documents: the tables are dropped in the pack file, then the fence is lifted in the registry. The pack's record module follows the registry state only, so it reads documents again from that commit. After the first table write, version 1 offers no automatic way back; the rows stay exportable through structured export. Purging the frozen documents also ends the rollback window.

**Ids and history:** each row keeps its `document_id` as its key and its document `version` as its row `version`, so expected revisions continue unbroken. Documents keep no older versions (2.4), so nothing older exists to lose. Child lists become child tables keyed by their stable ids. A legacy child entry with no id gets one minted by the import migration, once, from its position, and keeps it from then on. References keep their typed values.

**How long the fence holds.** The copy runs under the realm lock, so core writes wait for it. PD-9 measures it on the Plan 139 fixture and on a project scaled to 10,000 records; if the larger case exceeds the 30-second migration deadline, the copy runs as a Runtime task with progress instead (Pending, PD-3).

**The pack's read fallback:** its single record module reads the namespace state from the registry: documents before step 4, tables after. Nothing else in the pack touches storage.

## 9. Answers to Plan 139's asks

[Plan 139 design § 3](../139-ideas-pack/design.md#asks-of-plan-57-from-this-pack) lists six asks.

| Ask | Answer |
| --- | --- |
| References from pack rows to protected core resources, and delete behaviour | Typed reference columns of kind `shot` (with optional occurrence), `clip`, `media`, `task`, `run`, `generation` with its variant, `project`, `timeline`, `document`, or another pack's exported projection, each `follow` or `pinned`, checked on write (3.4). On delete or archive the pack row is kept and the reference reads as `missing` or `archived`. No restrict, no automatic null, no cascade into pack data. A part of a record (`#r1`) becomes a foreign key to the child row. |
| Indexed queries with counts by subject and by state | Indexes declared in the pack's migrations; structured query with filters, `count` and `group_by` (3.3). Task state is stored on the attempt row as `last_state`, updated when the host sees the task event and on read, so it is indexable and its counts are as fresh as that update. State that depends on the timeline (`chosen`, `on timeline`) is computed from the timeline snapshot the editor already holds. Pack SQL never joins core tables, in any layout. |
| Row change events for App extensions | `_astrid_changes` per namespace, a cursor feed with a held wait, and `ctx.packData.subscribe` (3.5). Run completion still arrives as a task event. |
| Archive carriage with id rewrite | Row export and import primitives with id-map rewriting of declared columns (7). Selection, disclosure, collisions and missing packs are Plan 137's writer's, settled in PD-6. |
| A documents-to-tables step a pack can ship | Section 8: declare, fence, copy in one transaction, publish, recover, with rollback until the first table write. |
| Writes from an App extension to its own rows | `ctx.packData.batch` scoped to the extension's own admitted pack, with expected versions and an idempotency key (3.3). Another pack's data is read through its exports and written through its exported named writes (3.7). Such writes skip the pack's Python validation, so a pack that allows them puts its rules in table constraints or triggers too. On a local machine this is a correctness guard, not a security boundary, until Plan 15 (6). Plan 139's D3 decides whether its extension writes at all. |

## 10. Probes PD-2's run must perform

None has run. Each runs in a fresh temporary directory with Python's `sqlite3`, never against real data, and its script and output go to `evidence/pd2-probes/`:

1. **ATTACH and WAL.** Two WAL files attached to one connection, a transaction writing both, the process killed between the two files' commits; record whether either file shows a partial commit. Expected, per SQLite's documentation: no cross-file atomicity. This confirms why L2 forbids attaching.
2. **Authorizer coverage, both ways.** With the section 6 authorizer in each mode, each of these must be refused: a pack's `ATTACH`; `PRAGMA writable_schema` and a writable `pragma_*` call; `load_extension()` and `fts3_tokenizer()`; a virtual table other than FTS5 or R*Tree; a `TEMP` trigger; `BEGIN` or `COMMIT`; `VACUUM INTO`; a CTE or subquery reading an `_astrid_` table, in any letter case; a write on a read connection and DDL on a write connection; DDL over the API outside a dynamic-table prefix on a released install. Each must be a `DENY`, never a silent `IGNORE`. Each of these must be allowed: `CREATE VIEW`, `CREATE TRIGGER`, FTS5 and R*Tree tables, `ANALYZE` in *migrate*; `SAVEPOINT` in *write*; `pragma_table_info('x')`; `json_each`; reading `sqlite_master`; a `TEMP` table in *read*. The probe records `sqlite3.sqlite_version`.
3. **Defensive mode.** Writes to `sqlite_master` with and without `SQLITE_DBCONFIG_DEFENSIVE`, on the Python and SQLite versions in use.
4. **Deadlines and allocation.** A recursive CTE, a doubling recursive CTE, a cross join and a large `group_concat` are each stopped by the progress handler or the value limit, and the connection stays usable.
5. **Quota.** `max_page_count` stops an insert loop with `SQLITE_FULL`, and the transaction rolls back cleanly.
6. **Migration under concurrent writes.** One thread applying a migration and another issuing batches under the shared lock: batches wait, then run on the new schema; none commits against a half-migrated one. With a crash injected after the registry marks `migrating`, a batch gets 409 until recovery, then succeeds.
7. **Import crash.** Killing the process between each pair of steps 2, 3 and 4 of section 8, then reopening, ends in either documents mode or tables mode, never both and never neither. A migration that fails on real data leaves documents mode with no fence.
8. **Backup cut and recovery.** A backup taken while batches and publication protocols run on realm and pack files restores to a state from which every intent recovers by kill-and-retry, including after the 24-hour window. (An intent may name a task that the realm image does not yet hold; that is by design, and recovery handles it.)
9. **Older build.** A Runtime r18 build opens, verifies, backs up and restores a realm whose root also holds `packs/`, and leaves `packs/` untouched.
10. **Stored SQL.** A migration with a stored expression using a function that is not innocuous, or an unknown collation, is refused by the schema audit; one with a cascading foreign key, a generated column, a view, a trigger or a non-`STRICT` table is admitted. A pack file edited outside the Runtime fails its fingerprint on open.
11. **Change capture.** Writes by a batch, client SQL, a pack trigger, an `ON DELETE CASCADE`, an FTS5 content table, an upsert and `INSERT OR REPLACE` each bump `version` and leave a `_astrid_changes` entry in the same transaction; a rolled-back savepoint leaves none.
12. **Views and triggers see through.** A view or trigger that reads `_astrid_receipts`, or writes any `_astrid_` table, is refused when it is created and when it is used; a view over the pack's own tables works on a read connection.
13. **Read-only joins.** With the `user` namespace and an exporter's file attached read-only by the Runtime, a join works; an insert into either attached schema is refused; a read of an exporter table outside its export is refused; killing the process during a write to the main file leaves both attached files untouched.
14. **References written by SQL.** An SQL `UPDATE` that writes an invalid typed reference fails the whole transaction before commit, with nothing written.
15. **FTS5 and R*Tree under defensive mode.** Direct writes to their shadow tables are refused; inserts through the virtual tables work, and the schema audit and fingerprint accept them.
16. **Dynamic tables and dev-mode DDL.** DDL under a declared prefix is allowed and logged; outside it is refused; a released migration touching the prefix is refused at admission; dev-mode DDL produces a migration file that, applied to a fresh namespace, yields the same fingerprint.

Probes 2, 6, 8, 10 and 11 decide the layout and the mediation: if any fails in a way section 6 cannot fix, RS1 takes the L1 fallback. Probes 12 to 16 each decide one capability: if one fails, RS1 removes that capability alone, records why, and names what would let it return.

## 11. Local and hosted

The contract is identical, and so is the pack artifact: one admitted digest.

- **Authority.** Pack files live with whichever Runtime is the workspace authority; one daemon per realm holds `owner.lock` (`store.py:1330-1345`), so the in-process writer lock is enough there too. There is no network-mounted SQLite.
- **Remote workers** ([Plan 105](../105-one-local-cloud-runtime/plan.md)). A worker in local-first mode gets scoped inputs and returns results; it never opens a pack file and never calls the pack API. The pack's code on the authority side writes the rows when the result returns. If a later design lets a worker write rows, it needs Plan 105's scoped, expiring worker credential, and revocation applies to pack batches as to any route.
- **Hosted.** PD-7 qualifies an isolated headless Runtime with persistent local storage and the same layout under its realm root. Tenant layout, retention, account deletion and hosted backup remain [Plan 26](../26-fully-hosted-v2/plan.md)'s; nothing here pre-empts them.
- **Conformance corpus.** PD-4 and PD-5 write their positive and negative cases as data (requests, expected responses and refusals) so [Plan 103](../103-native-workspace-runtime/plan.md)'s native Runtime can run the same corpus. The authorizer itself is SQLite's, so it carries over to any SQLite binding.

## 12. Pending

- Defensive mode and `STRICT` tables on the shipped Python and SQLite (PD-3, section 6).
- Whether long migrations and imports run as Runtime tasks with progress instead of under the request (PD-3, PD-9).
- Whether finding a task by its key after the 24-hour window needs a lookup route rather than the task list (PD-4).
- The full list of writers of `project_documents` that the import fence must cover (PD-9).
- Whether the server can hold one change-feed wait per open project (PD-5).
- Measured lock contention between pack batches and core writes on a populated realm (PD-4).
- Whether an older build opens a realm with `packs/` beside it without complaint; reading shows no check, and probe 9 confirms it (PD-6).
- The `.astrid` choices that belong to Plan 137's writer (PD-6).
- Grant revocation surviving restore, which waits on Plan 35's revocation journal (PD-6).
- Whether Plan 100 accepts a shared resource envelope that reference values adopt (RS1).
- Whether references move to a pack at all, and when (D5).
- Whether long pack work moves off the realm lock onto a per-namespace lock, which would let the 2-second time ceiling rise (PD-4).
- A read-only core projection that pack SQL can join (shots, clips, media, tasks), versioned as a public contract so core keeps the freedom to change its tables. Not in version 1; candidate later task (D2).
- Whether hosted installs default exports to `granted` once pack-scoped tokens exist (PD-7, Plan 26).
