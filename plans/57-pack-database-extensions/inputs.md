# Inputs — Packs extend the database

[Plan](plan.md) · [Tasks](tasks.md) · [Design](design.md)

## Planning evidence

**Scope decision:** Pending — The owner's original direction on 15 November 2026 is preserved in [plan.md](plan.md#outcome-and-scope). On 26 November she asked for this refinement after discussing a protected SQLite core, independent logical pack data, local and cloud parity, and schema evolution. On 13 December 2026 she confirmed to the Release 18 Lead that packs will be allowed their own tables, with core tables and rows protected: packs may add and update their own tables and rows, and anything outside what core needs for projects. The same day the Ideas pack ([Plan 139](../139-ideas-pack/plan.md)) was proposed as the first consumer, and the design was populated so the plan can run. Later on 13 December the owner directed that each pack decides whether its data is per project or user-wide, and that storage features are limited only where strictly necessary, threading this unconventional path as ambitiously as possible (D1 decided; D2 direction). Next: the owner rules on D2 to D6 at RS1.

**Prior art:** Read on 13 Dec 2026 at the commits in [Source identities](#source-identities). The full evidence, each item cited `path:line`, is [design.md § 2](design.md#2-evidence-how-the-runtime-stores-data-today-pd-1). The load-bearing findings:

- **One file, one writer.** The Runtime keeps all durable state in `realm.sqlite3` behind one connection and one process lock, in WAL mode, with savepoint-composed `BEGIN IMMEDIATE` transactions (Runtime `runtime_protocol/store.py:839-845,1099,1280-1330,1666-1687`).
- **Strict schema.** Admission, every upgrade path and backup verification refuse any unexpected table or column, and pin an exact structural fingerprint (`store.py:7279-7318`; `upgrade.py:1116-1120`; `v33_manifest.py:18-38`). A separately versioned additive layer has one precedent, the history guards, which backups strip for older builds (`history_guards.py:1-16`; `backup.py:716-723`).
- **Backups** hold the writer lock and use SQLite's online backup API plus a digest manifest (`backup.py:1-8,678-760`).
- **Documents** are versioned JSON with compare-and-swap, overwritten in place, with no history, no delete, no events, no content limit for ordinary kinds beyond the 64 MiB request body, and listing that loads every row of the project (`service.py:5433-5524`; `server.py:267`).
- **Idempotency** keys and request hashes are kept for good, and runs are unique per project and key; replay bodies expire after 24 hours, after which a replay gets 409 and is not executed again (`idempotency.py:1-27,60-67`; `canonical_schema.py:83-87`).
- **Grants** have one ledger in app state, with approve, revoke and reapprove for kinds `pack`, `model` and `node` (`service.py:5036,5183-5222`); a revocation journal replayed on restore is still Plan 35's open work.
- **Events** are run and task events only (`canonical_schema.py:97-101`).
- **Packs.** The Agent refuses any `database` contribution (Agent `astrid/core/pack/canonical.py:892-895`); pack installation is a whole-collection transaction that never executes pack code (`astrid/core/pack/transaction.py:1386-1416`; `install.py:518`). The Runtime reads the committed installer snapshot of admitted packs (`store.py:289-330`).
- **App extensions** run unsandboxed in the App's realm (App `docs/extensions/trust-and-security.md:12,58`), and `ctx.creative.documents` lets any extension read and write any kind (`src/sdk/context.ts:102-111`).
- **References** are a core feature today: three canonical tables, Runtime operations, an SDK family and a nested CLI (Runtime `canonical_schema.py:264-289`; Agent `astrid/sdk/remote.py:2495-2588`; `astrid/core/cli/domain_references.py:19-44`).

**Plan 106 coverage:** Plan 106 is queued and has not run. PD-1 does not wait for it; the design reads the current Runtime storage directly.

- **Covered here, for storage only:**
  - from FI-2 (Lane A): the Runtime document schema, the canonical SQLite schema, the upgrade and backup paths, and multi-resource atomicity (design.md § 2.1–2.4, 2.6);
  - from FI-5 (Lane D): Runtime documents, app state and grants as stores of pack data (§ 2.4–2.5);
  - from FI-6 (Lane E): the extension trust facts that bound what SQL mediation can claim (§ 2.5, § 6);
  - from FI-8 (Lane G): the authority-versus-worker split as it applies to pack files (§ 11);
  - from FI-1: exact current pins for these files.
- **Not covered; still Plan 106's:**
  - Lane A's full state and operation authority table for timeline commits and App operation hosts;
  - Lane D's App side stores (extension IndexedDB, settings services, the commit outbox) and its session-targeting and reconnect cases;
  - Lanes B, C (beyond a storage declaration), F, the FI-9 witnesses and the FI-10 decision pack.

When Plan 106 hands off, PD-1 re-checks its Lane A and Lane D findings against design.md § 2 and records any difference.

**Approach:** Recommended, pending RS1 and the owner. The full design is [design.md](design.md).

- One Runtime-managed SQLite file per pack and project in `packs/` beside the realm, and a Runtime-owned registry file there. `realm.sqlite3` does not change, so older Runtime builds keep working on it.
- Capability first: the pack chooses its scopes (project, per person in a project, user-wide); migrations may use tables, indexes, views, triggers, FTS5 and R*Tree, generated columns and cascading foreign keys; named statements and client SQL may read and write the pack's own tables and join its user-wide data and other packs' exports. Each remaining refusal is listed with the failure it prevents ([design.md § 6](design.md#6-security-mediation)).
- Pack SQL reaches the Runtime through a new storage admission record the Agent writes at install, or as client SQL through the Runtime. It is confined by a deny-by-default authorizer on separate read, write, migrate and internal connections, defensive settings, Runtime capture triggers that keep versions and the change feed whatever writes, a schema audit and fingerprint after every migration, and limits a pack may raise within Runtime ceilings. A structured batch API with expected versions and idempotency receipts remains for typed clients.
- Typed references to core resources, `follow` or `pinned`, checked on every write and kept and reported as missing when their target goes; no SQL foreign keys into core. Other packs' data through their exports: projections and named writes, `open` by default or `granted` from the existing ledger.
- Schema changes: DDL over the API while developing a pack in dev mode, captured as migration files; migration files for released versions, with a short dry-run loop; DDL over the API at any time under a declared dynamic-table prefix. The Runtime, not the pack, decides what is destructive.
- Pack batches are not creative undo operations in version 1; each namespace declares `undo: none`.
- A per-namespace change feed with a held wait, so the App keeps one open request per project rather than a polling loop.
- A recoverable publication protocol for work that touches core and pack data; no cross-file transaction.
- Backups, restore and structured export include namespaces at one cut; for `.astrid` archives Plan 57 supplies row primitives and Plan 137's writer decides selection, disclosure and collisions.
- A documents-to-tables import that a pack ships, with fence, copy, publish, recovery and rollback.

Alternatives, compared in [design.md § 4](design.md#4-physical-layouts-compared): pack tables inside `realm.sqlite3` (atomic with core rows, but it breaks the strict integrity contract and older builds' recovery, and shares failure and quota); documents with declared indexes (no pack SQL, but no relational model, and it does not meet the owner's direction). [SQLite ATTACH](https://www.sqlite.org/lang_attach.html) gives no cross-file crash atomicity in WAL mode, so attaching pack files to the realm connection is refused. [Appropriate uses](https://www.sqlite.org/whentouse.html), [security guidance](https://www.sqlite.org/security.html) and the [authorizer](https://www.sqlite.org/c3ref/set_authorizer.html) are inputs to the mediation design, not proof of isolation.

**Challenge:** Pending — Two read-only critiques of the draft design were run by helpers inside this session, and their findings were checked against source and folded in ([References](#references)). They are not an independent advisor. Next: RS1, an independent source-backed review of the core and pack boundary, authorizer bypass paths, the trust limits of App extensions and local pack code, cross-file crash and backup cuts, the documents-to-tables protocol, and downgrade without losing work.

**Proof and limits:** [Completion](plan.md#completion) defines the positive and negative journeys; each task row in [tasks.md](tasks.md) names its focused proof command. Nothing has run: no probe, test, benchmark, migration, hosted load or security qualification. PD-2's ten probes ([design.md § 10](design.md#10-probes-pd-2s-run-must-perform)) make the layout and mediation claims demonstrable before RS1. Limits: confinement of pack SQL is provable; confinement of pack code is not, and on a local machine pack code and App extensions are trusted (design.md § 6). Hosted tenancy, provider choice and hosted backup are Plan 26's.

**Review rounds:** Pending — The recommendation is RS1 after PD-2 (at most 1 round), because every implementation task builds on the layout, mediation and migration semantics, and R after PD-7 to PD-9 (at most 1 round), because the plan writes creators' data and changes the Runtime schema. Next: the owner confirms.

**Run start:** Pending — no run authorized. Record accepted scope, exact repositories/branches, accountable session, source and dependency pins, test environments, cost limits, destructive-case disposable roots and review authority before work.

## Owner decisions

Each decision applies its default if it is not decided by its date.

- **D1: Core and pack namespace.** **Decided by the owner on 13 Dec 2026:** the pack decides. The Runtime is the only database authority; each pack declares which scopes it uses (`project`, `project_actor`, `user`), may use several, and needs no extra creator grant for its own namespaces, which the install preview lists. The Runtime resolves the pack from its admitted installer record and the route. Rejected: an App-owned extension database, which would be a second authority. What follows from user-wide data travelling with the actor rather than the project is in [design.md § 3.1](design.md#31-namespace-and-scope) and § 7.
- **D2: Which storage features are public.** **Owner direction, 13 Dec 2026:** allow as much as possible and limit only when strictly necessary; balance security against capability, but thread this unconventional path as ambitiously as possible. Options: (a) capability first ([design.md § 3.3 and § 6](design.md#6-security-mediation)): tables, indexes, views, triggers, FTS5 and R*Tree, generated columns and cascading foreign keys in migrations; named reads and writes; client read and write SQL on the pack's own namespaces; read-only joins across its own scopes and other packs' exports; exports `open` by default; DDL over the API in dev mode (captured as migrations) and under a declared dynamic-table prefix; limits a pack may raise within Runtime ceilings; typed batch and query APIs kept; refused only what the § 6 table lists, each with the failure it prevents; documents stay for small tools; (b) the earlier narrow set: pack SQL only in migrations and named reads, no views, triggers, virtual tables, client SQL or DDL over the API; (c) documents with declared indexes only. Recommendation: (a), as directed. If a capability's probe (§ 10, probes 12 to 16) fails, RS1 removes that capability alone and records what would bring it back. Two smaller choices remain open: exports `open` by default (recommended) or `granted`; and a read-only core projection that pack SQL can join (recommended as a later task, not version 1, because core's tables must stay free to change). Default by 15 Jan 2027: (a).
- **D3: Physical layout and atomicity.** Options: (a) one Runtime-managed file per pack and project with a Runtime-owned registry file beside the realm, and a recoverable publication protocol for mixed work; (b) pack tables inside `realm.sqlite3` as a separately versioned layer, atomic with core rows; (c) documents with declared indexes. Recommendation: (a), because no witness needs a commit across core and pack rows ([design.md § 2.6](design.md#26-real-cases-and-which-need-cross-store-atomicity)), and it keeps the realm's strict integrity contract and older builds' recovery intact. It holds only if PD-2's probes 2, 6, 8 and 10 pass; choose (b) if they fail or RS1 finds such a witness. Default by 15 Jan 2027: (a).
- **D4: Evolution, retention, rollback and permission.** Options: (a) immutable, digested migrations; non-destructive ones activate lazily per project; any the Runtime finds destructive at dry-run need the creator's consent, recorded in the receipt; a pre-migration image is kept until the next success; downgrade opens read-only unless the older pack declares compatibility; disable and uninstall keep data indefinitely, reinstall reattaches, purge is explicit; backups include namespaces; pack batches are outside creative undo in version 1; (b) the same, with every migration needing consent. Recommendation: (a). Routine compatible migrations should not interrupt creators, and nothing is lost without consent. Default by 15 Jan 2027: (a).
- **D5: First-party witness.** Options: (a) the Ideas pack moving from documents to tables as PD-9, with an independently authored character tool as PD-8, and references considered afterwards as a separate PD-10; (b) references as PD-9 (the owner's original candidate); (c) both in this plan. Recommendation: (a). The Ideas pack starts on documents under table-ready rules and has a populated fixture, so it proves the documents-to-tables step at low risk. References move three core tables with live data, Runtime operations, an SDK family and a CLI ([design.md § 2.7](design.md#27-references-inventory-the-owners-default-pack-candidate)), which is better estimated once the contract exists. Under (a) the Completion line "convert one real existing core creative feature" (`plan.md:84`) is met only when PD-10 lands; until then the owner's choice of (a) is recorded as deferring it, not as meeting it. Default by 15 Jan 2027: (a).
- **D6: Milestone and estimate.** Options: (a) target 0.3 for the local and isolated headless contract, 0.4 for hosted qualification with Plans 26 and 105; 58 to 75 engineering days for PD-1 to R (critical path about 42 to 56 working days), plus a separate estimate for references; (b) another split. Recommendation: (a). The estimate rose from 20–40 days because the design now includes a storage admission channel in two repositories, a registry with crash reconcile, Runtime-side compiling, a schema audit and destructive detection, extensions to every fixed file set in backup and restore, a change feed with a held wait, typed per-pack clients, exported projections, archive primitives and the documents-to-tables protocol ([plan.md](plan.md)). The capability-first direction of 13 Dec 2026 adds about 8 to 10 days: client SQL with reference checks, capture triggers, read-only joins, views, triggers and virtual tables in the audit, dev-mode DDL capture, dynamic tables and six more probes. Default by 15 Jan 2027: (a).

## Gap boundary proposal

Current primary remains LS-003. Consider a distinct gap — **Packs cannot yet independently own and evolve durable creative data** — primarily under the Liquid Software aspiration [Packs are live, portable and extensible](../../vision/pillars/liquid-software.md#packs-are-live-portable-and-extensible). It is observable even with excellent UI/operation composition (LS-003), agent tool authoring (LS-005), reliable installation (F-004) and independent core/client contracts (LS-006). A pack may have all those properties but still lack a supported way to add relational state, migrate it, preserve it through upgrades/removal and transfer it between local/hosted workspaces. Existing JSON documents make a blanket "no pack storage" claim inaccurate; the distinct question is ownership, evolving structured data, isolation and portability without core changes. Closure evidence should be two real data-model journeys including the owner-selected default feature, schema evolution/recovery, denied foreign access and local/hosted portable custody. Have the advisor compare strengthening LS-003/F-004 instead of introducing a gap; only after boundary review and owner disposition create a new gap ID, change primary/backlinks and declare a closure route. Do not manufacture a new gap merely for this plan.

## Source identities

Read for this design on 13 Dec 2026:

- **astrid-runtime** `release/18/main` 889a4159 ("Runtime r18").
- **astrid-agent** `release/18/main` c4253d8d ("Agent r18").
- **astrid-app** `release/18/main` ddea1744 ("App r18").
- **astrid-dev** branch base: the `main` commit this design was written on.

Earlier planning observations (26 Nov 2026): Dev `c965ab185d852445ebde2078589ded13e2fbb0e3`; Runtime `686ca695469bda48cd40a70824c4ccef2a137284`; Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`; App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`. These are planning pins, not release run pins. Before code work, record the release and plan branches in each repository for the release chosen.

## References

- [Plan](plan.md) — outcome, requirements and proofs.
- [Design](design.md) — evidence, contract, layout comparison, security mediation, documents-to-tables protocol, answers to Plan 139.
- [Tasks](tasks.md) — bounded sequence and focused proofs.
- [Plan 106](../106-creative-foundation-investigation/plan.md) — research dependency; coverage above.
- [Plan 139](../139-ideas-pack/plan.md) — first consumer; its asks are answered in design.md § 9.
- [Strategy](../../strategy.md) · [Planning workstream](../../agent/shared/workstreams/plan.md) · [Shared run contract](../../agent/shared/run-contract.md).
- Research method: four read-only helpers, each on its own exported snapshot, inventoried Runtime storage, Agent pack admission and lifecycle, App extension surfaces, and the dependency plans; two more critiqued the draft design. Every finding used here was checked against source before it was cited.
