# Inputs — Ideas pack

[Plan](plan.md) · [Tasks](tasks.md) · [Design](design.md)

## Planning evidence

**Scope decision:** Pending — On 13 Dec 2026 the owner told the Release 18 Lead what they want: several ideas per shot, each with assets and instructions; an idea becomes a pending task bound to a mechanism (for example the `h3_av` pack, through a recipe); its generation lands on the idea and so on the shot; the front end filters ideas, marks one done, chooses one, and adds one to the timeline. Ideas must be a **pack**, not core: data, commands and UI in the pack, with only minimal general primitives added to core. Plan 126's shot plan must move into the pack, and storage was left open ("a new table is not presumed"). This plan writes that down and replaces an earlier draft that built ideas into the core shot plan. Next: the owner accepts this scope and rules on D1 to D8. Later that day the owner delegated the open decisions to the Release 18 Lead, who decided D1 to D8 as recommended (see Owner decisions). Not yet executed.

**Prior art:** Read on 13 Dec 2026 at the commits in [Source identities](#source-identities). The findings, each cited in [design.md](design.md):

- **Shot plans today.**
  - One plan per shot lives at `payload.metadata.plan`, written by a guarded `Timeline.commit`, and takes are added only by hand (Agent r18 `astrid/sdk/shot_plan.py:1-50,500-575`).
  - `release/17/main` and `release/18/main` carry the same pre-126 shape.
  - Plan 126's input list, steps, take clips, TS-17 approval, TS-18 placement and TS-23 card are merged only on the `release/17/plan-126` branches (Agent 0f9bbc82; App 0e302f04).
  - Both shapes say `version: 1` and are told apart by the type of `inputs` (Agent p126 `astrid/sdk/shot_plan.py:155`).
- **Storage that already exists.**
  - Runtime project documents: `document.json:7-15`, with CAS update and list by kind (`workspace-v1.yaml:141-163,1317-1332`).
  - The Agent `astrid documents` CLI "for people and pack authors" (`domain_documents.py:1`) and `stable_document_id` (`sdk/documents.py:27-31`).
  - App `ctx.creative.documents`, live (`src/sdk/context.ts:87-111`; `dataProvider.ts:418-442`).
  - The manifest `documents` format declaration, unused (`pack.json:630-672`).
  - A refusal of pack databases (`canonical.py:892-895`).
  - Transcripts already carried in `.astrid` (`timeline_export.py:237-376`).
- **Tasks and events.**
  - A free `generation_intent`, echoed on read but kept out of events and listing filters (`task.json:27`; `store.py:2160-2168`).
  - Idempotent admission keyed on project and key (`store.py:3296-3307`).
  - Retry keeps the task id (`service.py:8742-8749`).
  - The state enum is `queued, ready, running, succeeded, failed, cancel_requested, cancelled, retrying` (`task.json:11`).
  - A cursor event feed with `from=latest` (`workspace-v1.yaml:818-827`).
  - There is no draft state and no origin field.
- **App extensions.**
  - The contribution kinds include `inspectorSection`, `panel` and `timelineOverlay` (`manifest.ts:61-73`).
  - Pack editor UIs reach the App through a generated catalog that scans every pack (Agent `scripts/gen_editor_extension_catalog.py:92`) and a production allowlist (`extensionReleaseControls.ts:5-8`).
  - Extensions **cannot** learn the inspected shot, read task state, or run Agent commands (`PropertiesPanel.tsx:285-291`; `extensionContextFactory.ts:542-551`).
- **Pack commands and extension points.**
  - `astrid <pack>` routes exist, but packs cannot declare commands (`hivemind.py:25-28,245-260`).
  - The manifest `cli` section is unused (`pack.json:197-208`).
  - Extension points follow `extensions/points/*.yaml` (`sidecar.py:5-10`).
  - `--from-shot` makes core import the shot-plan module (`generation/cli.py:953`).
- **Prior plans and issues.**
  - [Plan 66](../66-h3-composable-core/research/critique.md) asked for writeback rules first, and noted that coverage is recorded after inspection and approval separately (critique line 54).
  - [#4325](https://github.com/banodoco/astrid-dev/issues/4325) is the fullest request, including review comments and project-wide counts.
  - [#841](https://github.com/banodoco/astrid-dev/issues/841): status must not run ahead of takes.
  - [#3573](https://github.com/banodoco/astrid-dev/issues/3573): plan steps and list inputs from a real film.
  - [#751](https://github.com/banodoco/astrid-dev/issues/751): a provenance view, not taken up here.
- **Negative findings.** There is no multi-device sync for any project data. Nothing consumes the manifest `documents` or `cli` sections. No pack hook reacts to task completion. The App never writes plans.

**Approach:** Recommended, pending the owner's decisions:

- The `ideas` pack stores `ideas.idea` and `ideas.brief` records as Runtime project documents, typed by its manifest's `documents` section. There is no new table.
- Core gains five small primitives: records attached to a subject (with archive carriage), an origin convention for tasks, App subject and task reads plus a pack-command bridge, pack-declared CLI commands, and a fill-context seam.
- A core completion hook is rejected in favour of reconciling on read.
- Writeback never edits the timeline. "Use this one" and "add to timeline" reuse Plan 126's TS-17 and TS-18 code as explicit commands.
- The shot plan becomes the pack's brief, with a compatibility read and an idempotent migration.

The alternatives were:

- **Extend the core shot plan** (the earlier draft). Rejected by the owner's brief.
- **Store ideas in namespaced shot metadata.** Rejected: async writes commit into the creator's timeline, and ideas could not attach to tasks or media.
- **A new Runtime table.** Rejected: it is the largest core change, and pack databases are explicitly forbidden.
- **A core event-hook service.** Rejected: task state is durable, so reconciling is enough.

**Challenge:** Pending — Plan 66 named async writeback into a timeline as the main risk; this design avoids it, but it adds an App-to-Agent command bridge (a new security surface) and moves the shot plan out of core while Plan 126 has not yet reached a release main. Next: the sense-check of this design, which is due, should test three things: that a second pack truly needs each primitive, that the bridge's scope is acceptable, and that the migration sequencing against Plan 126 holds. After that, RS1 reviews the integrated core primitives before any pack code builds on them.

**Proof and limits:** The observable proof is the Minkhole fixture example in [plan.md](plan.md#completion), with its negative cases: duplicate submit, crash replay, concurrent writeback, an orphaned subject, and a legacy archive migrated twice. Each task in [tasks.md](tasks.md) names its focused proof command. The limits:

- local proof plus one hosted generation per route used;
- no multi-device claims;
- records carry no history beyond their version counter: the Runtime overwrites a document in place (design.md § 3);
- three Runtime behaviours were settled by reading the source on 13 Dec 2026 and are tested in IP-1 and IP-12: there is no content limit for ordinary document kinds below the 64 MiB request body, so the pack sets its own; old document versions are not kept; and a replay after 24 hours never admits a second task, and the pack recovers the task id from the task list (design.md § 3 and § 5).

**Review rounds:** Pending — The recommendation is three review stops. RS1 after the core primitives (IP-2 to IP-8), at most 1 round, because every pack builds on them and the command bridge is a security boundary. RS2 after submission and writeback (IP-12 and IP-13), at most 1 round, because that is the Plan 66 risk and the UI and timeline actions build on it. And 2 final rounds, because the migration rewrites creators' timelines and the pack writes creators' data. Next: the owner confirms.

**Run start:** Pending — No run is authorised. Next: the owner's go through a release lane once D7 is decided.

## Owner decisions

Each decision applies its default if it is not decided by its date.

- **D1: Storage.** Options:
  - (a) Runtime project documents typed by the manifest `documents` section, with one record per idea and one brief per shot;
  - (b) namespaced shot metadata, as `metadata.plan` is today;
  - (c) a new Runtime table owned by core;
  - (d) the pack's own tables, through [Plan 57](../57-pack-database-extensions/plan.md) (packs extend the database; queued, target milestone 0.3). The owner confirmed on 13 Dec 2026 that packs will be allowed their own tables, with protected core tables and rows.

  Recommendation: (d) as the end state, with (a) until Plan 57 lands. Once pack tables exist, they suit ideas better than documents:
  - ideas, attempts, results and done marks are rows;
  - links to shots, tasks and media are checked foreign keys;
  - "every failed idea in this project" or "counts by state" is one indexed query rather than a scan of documents;
  - each row is written on its own;
  - the pack ships its own migrations instead of the one-time `ideas migrate`.

  So that the change from (a) to (d) is contained, all reads and writes go through one record module in the pack (IP-11), and nothing else touches storage. If Plan 57's storage contract is accepted before IP-2 starts, build on (d) directly: IP-2 becomes a thin adapter to Plan 57, and IP-3 follows Plan 57's archive rules.

  Plan 57's recommended design ([its design.md](../57-pack-database-extensions/design.md)) fixes how (a) becomes (d). Each pack gets its own Runtime-managed SQLite file per project, outside the protected core database. A later version of this pack declares its tables and an import migration, and the Runtime moves the `ideas.idea` and `ideas.brief` documents into rows in one transaction, keeping ids, versions and references, with a fallback read and a rollback until the first table write. The table-ready rules in design.md § 3 are what keep that move a data copy. This is Plan 57's PD-9.

  (b) commits into the timeline being edited and cannot hold task or media subjects. (c) puts a pack's data model into core, which is what this plan avoids.

  **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a) now, (d) when Plan 57's PD-9 lands.**
- **D2: Where the shot brief lives.** Options:
  - (a) move it into an `ideas.brief` record and derive `take_ready` and `approved` from results and the timeline;
  - (b) keep it in `metadata.plan`, owned by the pack.

  Recommendation: (a). It gives the pack one storage model, makes #841's rule structural, and the panel can edit the brief without a timeline commit. (b) keeps timeline undo for the brief, but splits the pack's data across two stores. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a).**
- **D3: How the editor performs actions.** Plan 126 keeps the App read-only for plans. Options:
  - (a) the extension writes its own record fields directly, and Run, Retry, Use this one and Add to timeline go through a pack-command bridge (P4.3) that runs only commands the extension's own pack marks `app: true`, on the local Agent over loopback;
  - (b) record fields are written directly, and those four actions put the exact command in the chat box for the agent;
  - (c) read-only, with filters and links only.

  Recommendation: (a). The owner asked for these actions in the front end, and (a) keeps one implementation of the admission and TS-17 and TS-18 rules. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a), the pack-command bridge, because the owner asked for these actions in the front end.**
- **D4: The origin link on tasks.** Options:
  - (a) a defined `generation_intent.metadata.origin` convention, with no Runtime change;
  - (b) a typed Runtime `origin` field, a contract change across Runtime, the Agent and the App.

  Recommendation: (a). Nothing needs to query tasks by origin, and (b) can follow if the App's task list should show "for: idea on shot" without reading the intent. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a).**
- **D5: Completion.** Options:
  - (a) reconcile on read, plus an optional `ideas watch` using the existing event cursor;
  - (b) a core completion-hook service with a stored per-pack cursor.

  Recommendation: (a). Task state is durable, so catch-up comes for free, and no daemon is needed. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a).**
- **D6: Legacy `metadata.plan` after migration.** Options:
  - (a) `ideas migrate` removes it in one guarded commit once the records are written and checked;
  - (b) keep it as a frozen read-only copy.

  Recommendation: (a). Two truths drift apart, and old archives still read through the compatibility path. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a), after `ideas migrate` has written and checked the records.**
- **D7: Release placement.** Options:
  - (a) IP-1 now as Release 18 preparation (read-only), with code in Release 19 after Plan 126 lands on a release main;
  - (b) code in Release 18.

  Recommendation: (a). Release 18 is past its midpoint, Plan 126 is not on a release main, and Plan 137 owns the archive writer this release. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a).**
- **D8: Names and the second pack.** Options:
  - (a) pack `ideas` with CLI `astrid ideas …`, the old `timelines shots plan …` kept one release as an alias, and `review_notes` as the second pack;
  - (b) another name, or another second pack.

  Recommendation: (a). `review_notes` also delivers #4325's review comments. **Decided (the Release 18 Lead, 13 Dec 2026, under the owner's delegation of that day ("you can make up your mind on the rest")): (a).**

## Source identities

Read for this plan on 13 Dec 2026:

- **astrid-agent** `release/18/main` c4253d8d ("Agent r18"); `release/17/main` 20b5a48e (identical shot-plan files); `release/17/plan-126` 0f9bbc82 ("Agent p126").
- **astrid-runtime** `release/18/main` 889a4159 ("Runtime r18").
- **astrid-app** `release/18/main` ddea1744 ("App r18"); `release/17/main` 97f68364 (identical to r18 for these files); `release/17/plan-126` 0e302f04 ("App p126").
- **astrid-dev** branch base `main` c960e6db.

No code work yet. Before IP-2, record the release and plan branches in Runtime, the Agent and the App for the release chosen in D7. Before IP-10, record Plan 126's accepted commit on that release.

## References

- [design.md](design.md): the full spec, with core primitives, storage comparison, record schemas, commands, submission protocol, writeback rules W1 to W10, derived states, front end, migration and the second pack.
- Issues: [#4325](https://github.com/banodoco/astrid-dev/issues/4325), [#841](https://github.com/banodoco/astrid-dev/issues/841), [#751](https://github.com/banodoco/astrid-dev/issues/751), [#3573](https://github.com/banodoco/astrid-dev/issues/3573).
- Plans: [126](../126-timeline-statuses/plan.md), [66](../66-h3-composable-core/plan.md) and its [critique](../66-h3-composable-core/research/critique.md), [37](../37-generate-time-destination/plan.md), [131](../131-media-short-ids-follow-up/plan.md), [133](../133-modal-execution/plan.md) (Modal generation; a binding's `placement` may name it), [137](../137-predictable-timeline-archives/plan.md).
- Research method: four read-only Ember helpers, each on its own exported snapshot, mapped the shot-plan readers and tests (Agent), the App extension surfaces, the Runtime task and event contract, and pack storage and manifests. Every finding used here was checked against source before it was cited.
