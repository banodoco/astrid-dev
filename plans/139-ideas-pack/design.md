# Design — Ideas pack

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

This is the detailed spec behind the plan. Source evidence is cited as `path:line` at these commits (full list in [inputs.md](inputs.md#source-identities)):

- **Agent r18:** astrid-agent `release/18/main` c4253d8d.
- **Agent p126:** astrid-agent `release/17/plan-126` 0f9bbc82 (Plan 126's integration branch; not yet merged into `release/17/main` or `release/18/main`).
- **Runtime r18:** astrid-runtime `release/18/main` 889a4159.
- **App r18:** astrid-app `release/18/main` ddea1744.
- **App p126:** astrid-app `release/17/plan-126` 0e302f04.

"Pending" marks something not yet verified. Each Pending item names the task that settles it.

## 1. What the pack is

The `ideas` pack lets a creator keep several **ideas** on a subject (normally a shot), turn an idea into a **pending task** bound to a mechanism that can run it, and see each finished generation land on that idea. The creator can then filter ideas, mark one done, choose a result ("use this one") or put a result on the timeline.

The pack owns:

- its data, as typed Runtime project documents;
- its commands, under `astrid ideas …`;
- its editor UI, as an editor extension in the video editor;
- the shot brief: today's shot plan (`metadata.plan`), migrated into the pack.

Core gains only the general primitives in section 2. Nothing in core knows what an idea is.

Two stages, as the owner described them:

1. **What we want:** the idea (name, instructions, inputs, subject).
2. **How to run it:** its binding (an `h3` recipe, a generation entry with a request, or "manual"), and then its attempts (Runtime tasks).

## 2. Core primitives

The rule: a primitive goes in core only if a second, unrelated pack would need the same thing, or if it removes a core dependency on pack code. Section 8 proves P1, P4 and P5 with a second pack. P2 and P6 do not pass the first test yet, and the reasons they stay are given under each.

### P1. Pack records attached to a subject — needed; mostly exists

**Exists:**

- Runtime has versioned project documents: `{document_id, project_id, kind, content, version, created_at, updated_at}` (Runtime r18 `contract/schemas/document.json:7-15`).
- Create is idempotent. Update is compare-and-swap on `expected_version` and returns 409 on conflict. List filters by exact `kind` with a cursor (Runtime r18 `contract/openapi/workspace-v1.yaml:141-163,1317-1332`).
- The Agent SDK and CLI already target pack authors:
  - `astrid documents` is described as "Reusable runtime documents for people and pack authors" (Agent r18 `astrid/core/cli/domain_documents.py:1,73-80,103-109`);
  - `stable_document_id(project, kind, name)` gives "one-per-project pack document" ids (Agent r18 `astrid/sdk/documents.py:27-31`).
- App extensions can already read and write these documents through `ctx.creative.documents`, which offers list by kind, get, create, CAS update and onChange (App r18 `src/sdk/context.ts:87-111,124-128`). It is backed live by the Runtime client (App r18 `src/integrations/runtime/dataProvider.ts:418-442`) and wired into the editor (App r18 `src/tools/video-editor/contexts/editorRuntimeAssembly.tsx:797-813`).
- Pack manifests already declare typed `documents` formats: `{format_version, schema, resources}` (Agent r18 `astrid/core/pack/schemas/v3/pack.json:630-672`). Only the schema file is validated at pack load (Agent r18 `astrid/core/pack/validate.py:1183-1186`), and no pack uses the section yet.
- Packs may not bring a database: "database contributions are forbidden; the neutral workspace runtime owns persistence" (Agent r18 `astrid/core/pack/canonical.py:892-895`).
- `.astrid` export already carries project documents of one kind (transcripts) that the timeline references, and import re-ids them (Agent r18 `astrid/sdk/timeline_export.py:237-246,345-376`, `astrid/sdk/timeline_import_prepare.py:156-190`).

**Missing:** a thin, general layer, `astrid/sdk/records.py`, plus its counterpart in archives.

1. **Kind naming.** A pack's record kind is `<pack_id>.<format>`, where the format is declared in the pack's manifest `documents` section. The SDK refuses a record kind that no installed pack declares. The App side validates against the same schema file, vendored with the pack's UI. Runtime itself stays neutral and does not check kinds.
2. **Envelope.** Every record's content carries:
   - `schema` (`<pack>.<format>/v<format_version>`);
   - `subject: {kind, id}`, where kind is one of shot, clip, media, project, task or record. For `record`, `id` is a document id, optionally followed by `#<part>` to name a part of that record (for example an idea result, `#r1`);
   - optional `archived_at`.

   Documents have no delete route, so archiving is a field.
3. **Schema check on write** against the manifest's declared schema, the same file in Python and in the App.
4. **Query by subject:** `records.list(pack, format, subject=…)`. Version 1 lists by kind and filters on the client, paging 100 at a time like transcripts (Agent r18 `astrid/sdk/timeline_export.py:237-246`). A Runtime `subject` filter is added only if a project measurably needs it (decision D1).
5. **Archive carriage:** `.astrid` export includes records whose subject is in the exported timeline (its shots, clips, media, or records of those). Import creates them in the target project and rewrites `subject.id` through the same id map that re-ids shots (Agent r18 `astrid/sdk/timeline_import_prepare.py:219-225`). This lands through [Plan 137](../137-predictable-timeline-archives/plan.md), which owns the archive writer and already aims to keep "extension data intact".
6. **CLI:** `astrid documents list --kind K --subject KIND:ID`, as an extra filter on the existing command.

### P2. An origin link on Runtime tasks — needed; a convention, no Runtime change

**Exists:**

- A task carries a free-form `generation_intent` object (Runtime r18 `contract/schemas/task.json:27`). It is persisted and echoed when a task or run is read back, but it is not put in events. Runtime treats it as opaque by design: "Producer intent and the nested caller spec are deliberately opaque" (Runtime r18 `runtime_protocol/store.py:2160-2168`). It is not a listing filter: "Caller metadata, opaque generation intent and capability names are not classification authorities" (Runtime r18 `contract/openapi/workspace-v1.yaml:241-257`).
- The Agent validates its own intent envelope strictly, as `{version, modality, partial_success_policy, groups, metadata?}`, and `metadata` is free (Agent r18 `astrid/sdk/invocation.py:2028-2041`). The SDK generation call already takes `generation_intent` and `idempotency_key` (Agent r18 `astrid/sdk/generation.py:1690,1696`).
- Idempotency is scoped to the project and the key. The same key with identical input returns the same task, and a different input gets 409 (Runtime r18 `runtime_protocol/store.py:3296-3307`). The key format is `^[A-Za-z0-9][A-Za-z0-9._~-]{0,255}$` (Runtime r18 `contract/openapi/workspace-v1.yaml:1017`).
- Generations record `source_task_id` (Runtime r18 `contract/schemas/generation.json:33`), so the outputs of a task can be found.

**Missing:**

- **The convention.** `generation_intent.metadata.origin = {pack, record, subject, attempt, rev}`, with a small schema in the Agent SDK.
- **CLI and SDK plumbing.** `astrid generate … --origin JSON --idempotency-key KEY` passes both through. Today the CLI exposes neither (Agent r18 `astrid/core/generation/cli.py`: no such flags).
- **A read helper.** `origin_of(task)` reads the origin back from `GET /v1/tasks/{id}`.

A typed Runtime `origin` field is decision D4. The recommendation is not yet: nothing needs to query tasks by origin, because the pack stores task ids in its records.

**Generality:** the second pack does not use P2. It stays because any pack that submits work on someone's behalf (for example post-generation placement, or Plan 37 destinations) needs the same link back, and as a convention plus two pass-through flags it costs almost nothing.

**Correction to the brief:** the Runtime task state enum is `queued, ready, running, succeeded, failed, cancel_requested, cancelled, retrying` (Runtime r18 `contract/schemas/task.json:11`), not "completed". A retry re-queues the **same task id** (Runtime r18 `runtime_protocol/service.py:8742-8749`, event `task.retried`).

### P3. A completion hook or event subscription for packs — rejected as a core primitive

**Exists:**

- A durable, numbered event feed: `GET /v1/events` with a cursor, an `aggregate_id` filter and `from=latest` (Runtime r18 `contract/openapi/workspace-v1.yaml:818-827`, `contract/schemas/event.json:6-16`).
- Task events `task.admitted`, `task.completed`, `task.failed`, `task.cancelled` and `task.retried` (Runtime r18 `runtime_protocol/store.py:3485,6581,7182,6796`; `runtime_protocol/service.py:8749`).
- The Agent's `subscribe_events` polls one run (Agent r18 `astrid/sdk/events.py:128-164`). The App host polls the global feed (App r18 `src/features/tasks/components/TasksPane/hooks/useRuntimeTaskEvents.ts:119-150`).

**Missing, and not proposed:** a core hook service. The pack stores the task id of every attempt, and task state is durable, so the pack **reconciles on read**: whenever ideas are listed or shown (CLI or panel), or `astrid ideas sync` runs, it reads the tasks of unfinished attempts and writes the results back (section 5). This catches up by construction after any gap, and needs no stored cursor, daemon or new core API. An optional `astrid ideas watch` can use the existing event cursor to react sooner. Decision D5.

### P4. App access for pack UI — needed; partly exists

**Exists:**

- **Pack UI reaches the App.**
  - A pack declares editor UI in its manifest `ui` section (Agent r18 `astrid/packs/rendering/pack.yaml:1467-1484`).
  - `scripts/gen_editor_extension_catalog.py:92` scans every discovered pack into the catalog the App imports (Agent r18 `astrid/packs/rendering/editor/catalog.ts:1-24`; App r18 `src/tools/video-editor/dev/localExtensions.ts:9-11`).
  - The vendored copy is refreshed with `scripts/astrid-landing/refresh-vendor.mjs` (App r18).
  - Production admits only allow-listed extension ids (App r18 `src/tools/video-editor/runtime/extensionReleaseControls.ts:5-8`).
  - The transcript editor is the working example (Agent r18 `astrid/packs/rendering/ui/transcript/extension.tsx:20-68`).
- **Contributions** (App r18 `src/sdk/manifest.ts:61-73`, `src/sdk/video/families/contributionKinds.ts:17-78`):
  - `inspectorSection` (`before-default` or `after-default`);
  - `panel` (asset panel);
  - `timelineOverlay`;
  - `dialog`;
  - `command`.

  Renderers get the editor's data, ops, chrome and playback slices (App r18 `src/tools/video-editor/runtime/extensionSurface.ts:67-111`).
- **Records:** `ctx.creative.documents`, under P1.
- **Timeline reads:** `ctx.creative.reader.snapshot()`, including shot placements.
- **Timeline writes:** `ctx.creative.timeline` ops and proposals.

**Missing:**

1. **The inspected subject.** Clicking a shot's footage or its tab on the timeline already selects the shot (astrid-app #439, astrid-dev#3289, merged to `release/17/main` as 4ed3e078 and carried by App r18). The path is:
   - the shot body and tab call `onSelectShotGroup` (App r18 `src/tools/video-editor/components/TimelineEditor/ShotGroupOverlay.tsx:128-145,320-339`);
   - `handleSelectShotGroup` sets the inspector target `{kind: 'shotOccurrence', occurrenceId, shotId, revisionId, …}` (`src/tools/video-editor/components/TimelineEditor/TimelineCanvas.tsx:928-942`);
   - the inspector shows the occurrence and its `metadata.plan` rows (`src/tools/video-editor/components/PropertiesPanel/PropertiesPanel.tsx:169-213,285-310,540`).

   The host already passes this selection to inspector sections (`PropertiesPanel.tsx:46-91,528`; the `shotOccurrence` snapshot is typed at `src/tools/video-editor/runtime/extensionSurface.ts:861-892`), but the wrapper drops it: `render: (ctx, _sel) => originalRender(ctx)` (`extensionSurface.ts:935`). So extensions cannot learn which shot is inspected. Forward the snapshot to the section's renderer, and add a `when` predicate on its `kind`, so the same click shows the brief card and the ideas section.
2. **Task state.** No task member exists on `ctx`. Add a read-only `ctx.creative.tasks.get(ids)` and `subscribe(ids, listener)`, backed by the host's existing event poller.
3. **Running a pack command.** There is no path from an extension to an Agent command: `invokeProcess` returns "not available until M12" (App r18 `src/tools/video-editor/runtime/extensionContextFactory.ts:542-551`), and no RPC member exists. The App already reaches the local Agent bridge for tasks, the catalog and ACP chat. Its base is `/api/astrid` (App r18 `src/integrations/runtime/connection.ts:17-18,88-89`), used by the route modules in `src/integrations/astrid/` (`taskRoutes.ts`, `acpRoutes.ts`).

   Add `ctx.packCommands.run(command, args)`. It is limited to commands the extension's own pack marks `app: true` in its manifest, and it runs through the Agent bridge on loopback. This is the security-relevant part; see decision D3. Without it, buttons fall back to putting the exact command in the chat box, as Plan 126's card does with "Ask about this shot" (App p126 `src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx:225`).

   **Where `/api/astrid` is served (IP-1).** In the local workspace, Vite proxies `/api/astrid/*` to `127.0.0.1:VITE_ASTRID_BRIDGE_PORT` (App r18 `config/vite/astridBridgeProxy.ts:26,75`), and the launcher sets that port to the Runtime's own port (`scripts/dev-local-workspace.mjs:703-708`). In the hosted build the Runtime's browser door serves `/api/astrid/*` through a route allowlist and forwards chat routes to the chat service (Runtime r18 `runtime_protocol/door.py:25,243-250`). So no Agent HTTP server sits behind `/api/astrid` today. The bridge therefore needs a new door route that forwards to a local Agent command process, in the way the door already forwards ACP chat; IP-8 builds it there.
4. **A shot badge, for the timeline band and the Shots panel.** Two host surfaces show a shot, and no contribution kind lets a pack decorate either:
   - The shot band label on the timeline. Plan 126 TS-23 puts its plan chip there (App p126 `src/tools/video-editor/components/TimelineEditor/ShotGroupOverlay.tsx:44-54,193-194`). A `timelineOverlay` cannot replace it: version 1 is ruler-only, with no track or shot anchor (App r18 `src/sdk/video/families/timelineOverlays.ts:13-15`).
   - The Shots panel's row for each shot. astrid-app #438 (astrid-dev#3288, merged to `release/17/main` as 3de9fdba and carried by App r18) lists the open timeline's shot occurrences there: the editor publishes them to a small store (`src/shared/state/timelineShotsStore.ts:9-30`; published from `src/tools/video-editor/components/AstridTimelineEditor.tsx:136-141`), and `TimelineShotOccurrenceList` renders one row per occurrence, where a click seeks (`src/features/editor/components/TimelineShotOccurrenceList.tsx:12-44`; `ShotsPanelContent.tsx:162,219`). The panel renders outside the editor runtime, so it sees no contributions.

   Add a `shotBadge` contribution: `render(ctx, {shotId, occurrenceId})` returns a small node, and optional `filters: [{id, label}]` with `matches(filterId, shot)`. The host renders badges inside the band label (where TS-23's chip sits) and, through the published store, at the end of each Shots panel row, each inside the existing contribution error boundary. The Shots panel shows the contributed filters above its list and hides rows that do not match. A row click keeps seeking and also selects the occurrence, so the inspector shows the brief card and ideas, as a timeline click does.

### P5. Pack-declared CLI commands — needed

**Exists:**

- `astrid <pack> …` is routed for every installed pack (Agent r18 `astrid/core/gateway/dispatch.py:744-757`), but the dispatcher only knows two Hivemind commands. Every other pack gets "installed pack has no declared CLI commands yet" (Agent r18 `astrid/core/gateway/hivemind.py:25-28,245-260`).
- The manifest has a `cli` section, `{command: {action, arguments}}` (Agent r18 `astrid/core/pack/schemas/v3/pack.json:197-208`), which no pack uses and dispatch does not read.
- Families like `timelines` are wired statically (Agent r18 `astrid/core/cli/domain_product.py:282-292`).

**Missing:** dispatch that honours a pack's `cli` declaration. The `cli` schema gains two optional members: `module` (for in-tree packs, a parser module path, as `FAMILY_PARSER_MODULES` uses today) and `app` (a list of the commands an App extension of the same pack may run through P4.3). The MCP server turns every CLI leaf into a tool, so the agent gets the same commands.

### P6. A generic fill-context seam for recipes — needed; small

**Exists:**

- `generate video --entry h3 --template NAME --from-shot SHOT [--write FILE]` fills a recipe from a shot. Core imports the shot-plan module directly to do it (Agent r18 `astrid/core/generation/cli.py:294-296,940-983`, the import at `:952`).
- `--write` emits the filled request without submitting (`:979-983`).
- The template source is attached only to dry-run output (`:1116-1117`); nothing is written back.

**Missing:** core must not import pack code. Add a `generation.fill_context` extension point: a contributor returns `{shot, occurrence, …}` for a reference. This uses the existing points mechanism (Agent r18 `astrid/core/extensions/sidecar.py:5-10`; example `astrid/packs/generation/extensions/points/engine.yaml:1-7`). The fill itself stays in `astrid/core/generation/templates.py`, which only gains a caller-supplied context. The ideas pack contributes `shot:<ref>` (which keeps `--from-shot` working) and `idea:<ref>`.

**Generality:** the second pack does not use P6. It stays because it removes core's import of pack code, which the move to a pack would otherwise break.

### Already in core and reused unchanged

- Plan 126's clip and track `status`, with the `output` promotion and takes-lane placement. These are timeline features; only their entry points move into the pack (section 7).
- `run:` and `task:` media handles (Agent r18 `astrid/sdk/media_handles.py:14,85`).
- Guarded `Timeline.commit` (Agent r18 `astrid/sdk/timeline/commit_session.py:1168-1170`).

## 3. Storage: options and recommendation

The owner asked whether the pack needs its own table or database. On 13 Dec 2026 they also confirmed that packs will be allowed their own tables, with core tables and rows protected. That work is [Plan 57](../57-pack-database-extensions/plan.md) (packs extend the database; target milestone 0.3). Pack tables are therefore the end state for this pack's records. Until Plan 57 lands, the records are Runtime project documents, shaped so that each one becomes a table row with no redesign (see "Table-ready rules" below). Plan 57's recommended design ([its design.md](../57-pack-database-extensions/design.md)) gives each pack one Runtime-managed SQLite file per project, and a documents-to-tables import that this pack ships; "How the move to tables works" below follows it.

| Concern | A. Shot or timeline metadata, namespaced per pack | B. Runtime project documents | C. Manifest-declared `documents` format | D. New table |
| --- | --- | --- | --- | --- |
| Exists today | Yes. Shot plans live at `metadata.plan` (Agent r18 `astrid/sdk/shot_plan.py:1-14`) | Yes: API, Agent SDK and CLI, App `ctx.creative.documents` | Declaration only; no consumer links it to B | No. Pack databases are refused (`canonical.py:892-895`) |
| `.astrid` archives | Free: the whole bundle travels (test `tests/sdk/test_shot_plan.py:309`) | Needs P1.5, through Plan 137; a precedent exists for transcripts | Same as B | New export and import code |
| Import re-ids shots | Free: metadata moves with the shot | Rewrite `subject.id` with the import id map | Same as B | New remap |
| Revision history and undo | Every write is a timeline revision | Version counter only. Old versions are not kept: an update overwrites the content in place (Runtime r18 `runtime_protocol/service.py:5522`), there is no history table or delete route, and an idempotency receipt keeps the response body for 24 hours only (`runtime_protocol/store.py:4038-4071`) | Same as B | Whatever is built |
| Async writeback | Commits into the timeline the creator is editing: the risk Plan 66 named | Touches only the record. The timeline changes only on an explicit action | Same as B | Same as B |
| Concurrency | Guarded commit on the whole timeline head; conflicts with editor sessions | CAS per record (409 and retry) | Same as B | Whatever is built |
| Subjects other than shots and clips | No (tasks, media and project have no timeline home) | Any subject id | Same as B | Any |
| Query and filter | Load and scan timeline bundles | List by kind, filter by subject on the client; an indexed filter can come later | Same as B | Best |
| Offline | Local Runtime | Local Runtime | Same as B | Local Runtime |
| Multiple devices | No sync exists for anything (Agent r18: no sync code found); same as timelines | Same | Same | Same |
| Core cost | None, but every pack would reach into timeline payloads | Small SDK layer (P1) | Small validation hook | Large: Runtime schema, contract, App client, backup and archive |

**Recommendation, until Plan 57 lands:** B, typed by C. The pack declares two formats in its manifest, `idea` and `brief`. Records are Runtime project documents of kind `ideas.idea` and `ideas.brief`, validated against the declared schema and attached to a subject through the P1 envelope. A is kept only as a **compatibility read** of old `metadata.plan` (section 7). D in this table means a table owned by core, which this plan rejects. The pack's *own* tables come from Plan 57 and are the end state (decision D1). Decisions D1 and D2.

**Granularity:**

- **One record per idea.** Writebacks to different ideas never conflict, each idea keeps its own version, and two attempts of the same idea serialise on its CAS.
- **One brief per shot,** with id `stable_document_id(project, "ideas.brief", shot_id)` so the subject lookup is a direct get.
- **Size.** Runtime sets no content limit for ordinary document kinds; only transcripts (1 MiB) and app state (16 KiB) have one (Runtime r18 `runtime_protocol/service.py:143,5035,5079-5080,5399-5400`). The ceiling is the 64 MiB JSON request body (`runtime_protocol/server.py:267,337-345`). But listing reads every matching row of the project before paging (`service.py:5461-5472`), so large records slow every list. The pack therefore sets its own limits in `records.py`: 256 KiB per idea record and 64 KiB per stored request, refused with a clear error naming the idea. An idea that would exceed them needs fewer attempts kept inline, which the move to tables removes, since each attempt becomes its own row.

### Table-ready rules (so the move to Plan 57 tables is a data copy, not a redesign)

Every rule below holds from the first release of the pack. Plan 57's PD-9 relies on them when it moves this pack's records into tables.

1. **One record kind is one future table.** Each record kind gets its own declared schema with a `format_version`. A list inside a record becomes a child table, so its entries must be kept by stable id, not by position:
   - attempts keep their `n`;
   - results keep their `id` (`r1`, …);
   - input rows gain an `id` (`i1`, …), assigned on add and never reused.

   Section 4's input rows take that `id`. Positions are never used as identity.
2. **References are typed ids in their own fields, never paths or embedded copies.** That covers `subject {kind, id, occurrence_id}`, `task_id`, `run_id`, media ids and other records' ids. These become Plan 57 typed reference columns for core resources, and SQL foreign keys for the pack's own tables. A reference to something deleted is kept and reads as missing, never silently dropped; core deletes never cascade into pack data (Plan 57 design § 3.4). A part of another record is named `<document id>#<part>` (for example `#r1`); in tables it becomes a foreign key to that child row, `(idea_id, id)`. Another pack that refers to an idea or a result does so through the Ideas pack's exported read projection (Plan 57 design § 3.7). The shot subject `follow`s the shot; media, tasks and runs are always pinned.
3. **Filterable fields are top-level scalars,** for example `subject.kind`, `subject.id`, `done`, `archived`, `rev` and `updated_at`. No filter reaches into nested JSON, so each one maps to an indexed column. An idea's derived state (section 5) is computed when read and never stored, so there is nothing to keep in sync when the storage changes. Its inputs are stored: each attempt's `last_state`, the latest Runtime task state, written when the panel sees the task event and on read, becomes an indexed column, so counts by task state are one query, as fresh as that write; `chosen` and `on timeline` come from the timeline snapshot the editor already holds.
4. **One record module.** Every read and write goes through `astrid/packs/ideas/records.py` (IP-11), with a small interface: get, list(filter), put with an expected revision, archive. Nothing else in the pack, the CLI or the editor extension touches storage directly. The move to tables replaces that module only.
5. **Per-record expected revision on every write.** This matches Plan 57's row-level expected revisions (PD-4). No write spans two records except through an explicit batch.
6. **A populated fixture.** IP-21 keeps a document-backed project fixture: ideas with attempts, results, done marks, archived ideas and a dangling task reference. Plan 57's PD-9 migrates exactly this fixture and proves every id and every reference survives.
7. **Kinds carry the pack's prefix.** Record kinds are always `ideas.<format>`. Plan 57 imports only kinds whose prefix is the importing pack's id, so this prefix is what lets the pack take its documents with it.
8. **The document id and version carry over.** Each row keeps its `document_id` as its key and its document `version` as its row version, so an expected revision held by an open panel stays valid across the move.

### Asks of Plan 57 from this pack

Plan 57's design (PD-1, PD-2) should answer these, because this pack needs them. Its answers, in [Plan 57 design § 9](../57-pack-database-extensions/design.md#9-answers-to-plan-139s-asks), follow each ask in italics.

- **References from pack rows to protected core resources** (shot occurrences in timeline revisions, Runtime tasks, CAS media). Which reference kinds are allowed, and what a reference does when its target is deleted: restrict, keep as a tombstone, or set to null. *Typed reference columns for shot (with occurrence), clip, media, task, run, generation with its variant, project, timeline and document, each `follow` or `pinned`, checked on write; another pack's data only through its exported projection. On delete the row is kept as a tombstone and the reference reads as missing; there is no restrict and no automatic null. An import keeps a reference whose target is missing and lists it in its receipt, which is how this pack's fixture's dangling task reference survives.*
- **Indexed queries with counts** by subject and by state across a project, for the editor's filter and counts. *Indexes declared in the pack's migrations, and a structured query with filters, `count` and `group_by`. Task-derived state is the indexed `last_state` (rule 3), as fresh as its last write; timeline-derived state comes from the timeline snapshot.*
- **Row change events** an App extension can subscribe to, so that an idea card updates when its run finishes (PD-5). *A per-namespace change feed with a cursor and a held wait, and `ctx.packData.subscribe`. Run completion itself still arrives as a task event (P4.2); the reconcile it triggers writes rows, which the feed then reports.*
- **Archive carriage** of rows whose subject is in an exported timeline, with ids rewritten on import (PD-6, with [Plan 137](../137-predictable-timeline-archives/plan.md)). *Plan 57 supplies row export and import primitives that rewrite declared reference columns through the archive's id map; the pack declares `idea` and `brief` as archive roots. What is selected and disclosed, orphans, collisions and a target without the pack are Plan 137's writer's choices, settled in Plan 57's PD-6.*
- **A documents-to-tables migration step** that a pack can ship: read its own documents, write rows in one transaction, keep a read fallback until the migration is recorded, and support rollback. *Yes: declare, fence the kinds, copy in one transaction on the pack's file, publish, with recovery after a crash at any step and rollback until the first table write ("How the move to tables works" below).*
- **Writes from an App extension** to its own pack's rows through the mediated API. This ties in with this plan's D3. *`ctx.packData.batch`, scoped to the extension's own pack, with expected versions and an idempotency key. On a local machine this guards against mistakes, not malice, because extensions share the App's privileges. Such writes skip the Python validation in `records.py`, so the field writes D3 (a) or (b) allows rely on the extension's own checks and, once in tables, on table constraints.*

### How the move to tables works

This follows Plan 57's documents-to-tables protocol ([Plan 57 design § 8](../57-pack-database-extensions/design.md#8-documents-to-tables)).

1. **A new pack version declares storage.** Its manifest gains a `storage` section with `import_documents: [idea, brief]`, and migrations `0001_init.sql` (tables `idea`, `idea_input`, `idea_attempt`, `idea_result`, `brief`, `brief_input`, `brief_step`, with indexes on subject, `done`, `archived_at` and `last_state`) and `0002_import_documents.sql`, which reads the Runtime's `_astrid_import` table with `json_extract`. A new `idea_revision` table starts recording each `rev`'s want-fields from then on.
2. **The Runtime moves the data, per project, on first use.** It fences `ideas.idea` and `ideas.brief` (document writes get a retryable 409), copies every record into rows in one transaction on the pack's file, checks every reference, records the migration, then lifts the fence onto the tables.
3. **The pack switches with it.** `records.py` reads the namespace state: documents before the switch, tables after. Its `put` becomes a batch: an update of the idea row with its expected version, plus the child-row changes. The reserve step (section 5) is one such batch, so two concurrent runs of one idea still conflict on the idea row and only one reserves. Nothing else changes: commands, panel and protocol use the same ids, `rev`, attempts and results.
4. **The documents stay** as a frozen read-only copy until the creator purges them. Until the first table write, the creator can go back to documents.
5. **`ideas migrate` stays for `metadata.plan` only.** Moving records into tables is the pack's storage migration, not a command the creator runs.

## 4. Records

### `ideas.idea` (format_version 1)

```json
{
  "schema": "ideas.idea/v1",
  "subject": {"kind": "shot", "id": "<shot id>"},
  "name": "Masked variation",
  "rev": 2,
  "instructions": "Keep the performance; replace only the lenses.",
  "inputs": [{"id": "i1", "media": "sha256:…", "use": "mask", "note": "Lens mask from the previs."},
             {"id": "i2", "make": "a still of the left lens reflecting Neo", "use": "keyframe", "at": 1.5, "note": "Still to make."}],
  "inherit_brief_inputs": true,
  "binding": {"kind": "recipe", "entry": "h3", "template": "regional-mask",
              "set": {"strength": 0.6}, "placement": null},
  "attempts": [{"n": 1, "rev": 2, "key": "ideas.<uuid>.a1", "source": "run",
                "task_id": "…", "run_id": "…", "request_digest": "sha256:…",
                "last_state": "succeeded", "retries": 0, "error": null,
                "submitted_at": "…", "settled_at": "…"}],
  "results": [{"id": "r1", "attempt": 1, "retry": 0, "generation": "…", "variant": "…",
               "media": "sha256:…", "covers": null, "note": null}],
  "done": {"at": "…", "note": "Good enough for the rough cut."},
  "chosen": "r1",
  "archived_at": null
}
```

**Identity:**

- The id is the Runtime `document_id`, from `records.new_id()` (`document:<uuid>`). It stays the idea's key when the record becomes a table row (table-ready rule 8); attempts become rows keyed `(idea, n)`, results `(idea, id)` and inputs `(idea, id)`. The brief keeps its stable document id as its key, with a unique index on its shot, so `ideas brief` still finds it directly. An archive import into another project may give ideas new ids; Plan 137's writer rewrites every declared reference to them.
- Commands also accept a short handle: `SHOT/<prefix>`, the shortest unique prefix (at least 6 hex characters) of the uuid among that shot's ideas, in the style of media short ids. It is computed, never stored, so concurrent `add` commands cannot collide. (A stored per-shot counter was rejected: with one record per idea there is no safe place to allocate it.)

**`rev` (the revision).** It counts changes to "what we want":

- what changes it: `name`, `instructions`, `inputs`, `inherit_brief_inputs` and `binding`;
- what does not: results, attempts and the done flag.

Every attempt records the `rev` it ran ([#4325](https://github.com/banodoco/astrid-dev/issues/4325): "Preserve the plan revision each attempt ran").

**Inputs:**

- Inputs use Plan 126's input rows: exactly one of `media`, `clip`, `from` or `make`, plus `note`, `use`, `for`, `at`, `range` and `step` (Agent p126 `astrid/sdk/shot_plan.py:51-53`). The validator moves into the pack and is shared by the brief and ideas.
- `from` may also name another idea's result: `{"idea": "<idea id or SHOT/prefix>", "result": "r1"}`.
- `run:` and `task:` handles are accepted wherever media is.

**Effective inputs** are the brief's inputs plus the idea's, when `inherit_brief_inputs` is true. An idea input with the same `use` and `for` as a brief input replaces it.

**`results[].covers`** is set only by `ideas review`, after inspection. Writeback never sets it. This follows the Plan 66 critique: coverage is recorded after picture and word inspection (`plans/66-h3-composable-core/research/critique.md:54`).

**`chosen`** is a display hint written by `ideas use`. The truth is the timeline: whether that result's clip has status `output` (section 6).

### `ideas.brief` (format_version 1)

This is today's shot plan without `takes`:

- `on_screen`, `line`, `intent` (the overall note), `method`, `check`, `steps` and `inputs`, with Plan 126's shapes (Agent p126 `astrid/sdk/shot_plan.py:17-35,50-53`);
- `status`, stored as `planned` or `in_progress` only.

`take_ready` and `approved` become **derived**:

- `take_ready`: some idea result has `covers` that include every planned method;
- `approved`: an idea result is the shot's `output` clip.

This turns [#841](https://github.com/banodoco/astrid-dev/issues/841)'s rule ("status can't run ahead of the takes") into a structural fact, where today it is a validator check (Agent r18 `astrid/sdk/shot_plan.py:198-209`).

## 5. Commands, binding, submission and writeback

### Commands

All commands take `--project`, plus `--timeline` when a shot is named by name or occurrence. All support `--json`. Commands marked **app** are callable from the panel through P4.3.

- **Ideas, what we want**
  - `ideas add SUBJECT --name N [--instructions T] [--input JSON]… [--no-inherit]`
  - `ideas set IDEA [--name …] [--instructions …] [--input JSON]… [--unset FIELD]` **app** (bumps `rev`)
  - `ideas archive IDEA` and `ideas restore IDEA` **app**
- **Binding, how to run it**
  - `ideas bind IDEA --recipe NAME --entry h3 [--set hole=JSON]… [--placement P]` **app**
  - `ideas bind IDEA --entry ID --request FILE`
  - `ideas bind IDEA --manual`

  A binding is checked by filling it in dry-run (`generate … --dry-run`) before it is saved, so a missing hole is refused when you bind, not when you run (Plan 66 CC-5 refusal rules, `plans/66-h3-composable-core/tasks.md:54`).
- **Running**
  - `ideas run IDEA [--again] [--dry-run] [--write FILE] [--no-wait]` **app**
  - `ideas link IDEA (--task T | --run R | --media M) [--note …]`, for a manual run linked by hand
  - `ideas retry IDEA [--attempt N]` **app** (default: the latest attempt; refused unless it is `failed` or `cancelled`)
  - `ideas cancel IDEA` **app** (cancels the latest attempt if it is not terminal)

  `ideas run --no-wait` returns after step 4 below, with the task id; without it, the command waits for the task and reconciles before returning.
  - `ideas sync [SUBJECT | --timeline T | --all]` **app**, which reconciles (section 5)
  - `ideas watch [--timeline T]`, optional: follows `/v1/events` from `from=latest`
- **Review and choice**
  - `ideas review IDEA RESULT --covers LM,R [--note …]` **app**
  - `ideas done IDEA [--note …]` and `ideas undone IDEA` **app**
  - `ideas use IDEA RESULT` **app** (Plan 126 TS-17)
  - `ideas place IDEA RESULT` **app** (Plan 126 TS-18)
- **Listing**
  - `ideas list [SUBJECT | --timeline T] [--state S,…] [--completed] [--done | --not-done] [--archived] [--orphans]`
  - `ideas show IDEA`
- **Brief, the migrated shot plan**
  - `ideas brief set|show|list|convert SHOT …`, with the flags of today's `timelines shots plan` (Agent p126 `astrid/core/cli/domain_shots.py:228-268`)
  - `ideas migrate --timeline T [--keep-legacy]` (section 7)

### Binding to a capability

The `recipe` binding builds a fill context through P6 and hands it to the existing template machinery. The context is:

```
{shot: brief ⊕ effective inputs, occurrence, idea: {name, instructions, inputs, rev}}
```

- Existing recipes that read `shot.*` keep working. That includes Plan 126 TS-22's tag-addressed holes such as `inputs[use=start].media` (`plans/126-timeline-statuses/tasks.md:53`).
- `--write` and `--dry-run` behave as they do today.
- The `entry` binding sends a stored request file unchanged through normal admission.
- `manual` means the idea is run outside Astrid's knowledge and linked with `ideas link`.

### Submission with no duplicate submit

1. **Read and check.** Read the idea at version v. **One live attempt per idea:** refuse if *any* attempt, whatever `rev` it ran, is not terminal (`submitting`, `unknown`, or a task that is `queued`, `ready`, `running`, `retrying` or `cancel_requested`); refresh its state from Runtime first. Then refuse if an attempt for the current `rev` `succeeded`, unless `--again` is given. Running a newer `rev` after an older one finished needs no flag.
2. **Reserve.** Fill the request and compute its digest. CAS-append attempt `{n, rev, key, request_digest, request, last_state: submitting}`, where `key` is `ideas.<uuid>.a<n>` and `<uuid>` is the document id without its `document:` prefix, so the key has no colon and matches the Runtime key pattern. A 409 means another client got there first: go back to step 1.
3. **Admit.** Submit through the generation path with `idempotency_key=key` and `generation_intent.metadata.origin = {pack: "ideas", record, subject, attempt: n, rev}` (P2).
4. **Record.** CAS-write `task_id` and `run_id` into attempt n. A 409 is resolved by re-reading and re-applying, because the write is a pure merge keyed by `n`.

**Crash after step 2.** The attempt stays `submitting` with no task id. The next `ideas sync` or `ideas run` resubmits **the stored request** with the same key. Runtime then either returns the task it already admitted or admits exactly one (Runtime r18 `runtime_protocol/store.py:3296-3307`). A changed request under the same key would be refused with 409; that is why the attempt stores the request, not just the idea.

**Replay after the 24-hour window (settled by reading the source; IP-12 tests it).** Keys are permanent, and replay bodies are kept for 24 hours (Runtime r18 `runtime_protocol/idempotency.py:1-27`). A task can never be admitted twice under one key, because runs are unique on `(project_id, idempotency_key)` (`runtime_protocol/canonical_schema.py:83-87`). When the stored request is resubmitted with the same key:

- no task was admitted yet (the crash came before step 3): Runtime admits exactly one;
- the task is still `queued`, `running` or `cancel_requested`: Runtime returns it, at any age (`runtime_protocol/store.py:3289-3295`);
- the task is terminal and its receipt is older than 24 hours, or its stored spec has been retired: Runtime returns 409 `idempotency_window_expired`, and "the command was not executed again" (`store.py:3205-3210,3305`; `idempotency.py:60-67`);
- the request differs: 409 "idempotency key was already used with different input" (`store.py:3233-3240`).

On `idempotency_window_expired`, `ideas sync` finds the task by its key: every task resource carries its run's `idempotency_key` (`contract/schemas/task.json:6,17`; `runtime_protocol/service.py:8252`), so the pack pages `GET /v1/projects/{project_id}/tasks` (`contract/openapi/workspace-v1.yaml:239-265`) until it finds the key, then records the task id as step 4 would have. The attempt shows `unknown`, with "link the task by hand", only if no task carries the key.

**Double-click in the panel** is the same path: the second call stops at step 1 or 2.

### Writeback rules

These answer the Plan 66 critique: "define its behavior after asynchronous completion, failed runs, retries and concurrent shot edits" (`plans/66-h3-composable-core/research/critique.md:54`).

- **W1, async completion.** It writes only the idea record, never the timeline. On `succeeded`, it records one `results[]` row per output, with `generation`, `variant` and `media` found through the generation's `source_task_id`. `covers`, `chosen` and timeline placement are untouched.
- **W2, failure.** `last_state` becomes `failed` or `cancelled`, and the error code and message are copied into the attempt. The idea shows `failed` only if it has no results from any attempt.
- **W3, retry.** `ideas retry` calls Runtime retry on the **same task id**, increments `retries` and keeps the previous error in the attempt. Results come only from the settled outcome. Each result is keyed by `(task_id, media)`, so a re-read never duplicates it, and it records in `retry` the attempt's `retries` value when it was observed. Runtime counts retries on the task itself (`version = attempt + 1`, Runtime r18 `runtime_protocol/service.py:8735`), which IP-12 uses to check that value. Retrying only the failed idea is the [#4325](https://github.com/banodoco/astrid-dev/issues/4325) acceptance case.
- **W4, concurrent edits.** Every write is CAS on the one idea record. Writeback touches only `attempts[n]` and `results`, and creator edits touch only want-fields, `done` and `archived_at`, so on a 409 both sides re-read and re-apply without loss. The same field edited by two people (for example `instructions` from two panels) is refused, and the panel reloads.
- **W5, an edited idea.** An attempt keeps the `rev` it ran. The panel marks results from an older `rev` as "made from an earlier version". Nothing is re-run on its own.
- **W6, an archived idea or a missing subject.** Results are still recorded. A record is never moved to another subject. An idea whose subject is gone, for example a deleted shot, is listed by `ideas list --orphans` and shown nowhere else.
- **W7, the timeline changes only on an explicit action.** That means `ideas use` and `ideas place`, each one guarded timeline commit. There is no automatic take recording, which matches Plan 66's cut (`plans/66-h3-composable-core/plan.md:91`).
- **W8, idempotence.** Reconciling twice gives the same record. Two reconcilers at once converge through CAS.
- **W9, manual link.** `ideas link` checks that the task, run or media is in the same project and adds an attempt with `source: link`, so the same derived state applies.
- **W10, a shot with several occurrences.** An idea attaches to the shot. Placement goes on the shot's own takes lane, which every occurrence shares, so no occurrence needs to be chosen (Plan 126 TS-18).

### Derived state and "done"

Each idea shows one state. The first matching state in this list wins.

1. `archived`
2. `chosen`: one of its results is the shot's `output` clip
3. `on timeline`: a result is placed in the shot, with a status other than `output`
4. `generated`: it has at least one result
5. `running`: the latest attempt's task is `running`
6. `queued`: the latest attempt's task is `queued`, `ready`, `retrying` or `cancel_requested`
7. `submitting`
8. `unknown`
9. `failed`: the latest attempt is `failed` or `cancelled` and there are no results
10. `pending`: bound, with no attempts (the owner's "pending task")
11. `draft`: no binding

Filters:

- **Done** is a separate flag set by the creator, never derived: having a generation is not the same as being finished.
- **`--completed`** means generated, on timeline or chosen.
- **`--done` and `--not-done`** filter on the flag.

The panel offers the same filters.

### "Use this one" and "add to timeline"

**`ideas place IDEA RESULT`** is Plan 126 TS-18. It places the result as a `draft` take on the shot's takes lane, binding the exact catalog variant, in one guarded commit. The logic is Agent p126 `astrid/sdk/shot_plan.py:664-727` (`_stage_requested_takes`), moved into the pack unchanged. Plan 37's time and track destination stays out of scope.

**`ideas use IDEA RESULT`** is Plan 126 TS-17. It places the result first if needed, then promotes that clip to `output` and demotes the shot's other take clips to `draft`, all in the same commit. The logic is Agent p126 `astrid/sdk/shot_plan.py:631-661` (`_approval_updates`), moved unchanged. Eligibility keeps #841's rule: the result's `covers` must include every method in the brief, unless the brief has no method or the method is `K`. It then writes `chosen` into the idea record. If that write fails, the timeline is still the truth and the next read repairs the hint.

## 6. Front end

The pack ships one editor extension, `haus.astrid.ideas`: manifest `ui.ideas` with `type: editor` and `target: video-editor`, written in the same style as the transcript extension. It is generated into the editor catalog, vendored into the App, and added to the production allowlist after review.

### Contributions

Four front-end elements already tie a shot to the video editor's timeline. The pack keeps every one and extends it; none is lost when the shot plan leaves core:

| Element today | Source | In the pack |
| --- | --- | --- |
| Clicking a shot's footage or tab selects the shot and shows its plan in the inspector | astrid-app #439 (astrid-dev#3289), App r18 `ShotGroupOverlay.tsx:128-145,320-339` → `TimelineCanvas.tsx:928-942` → `PropertiesPanel.tsx:285-310,540` | The same click shows the brief card and the ideas section (contribution 1), through P4.1 |
| The inspector's shot plan card | Plan 126 TS-23, App p126 `src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx:161-229`; on release mains, the read-only rows at App r18 `PropertiesPanel.tsx:169-213` | The brief card at the top of contribution 1 |
| The plan chip on the shot band | Plan 126 TS-23, App p126 `src/tools/video-editor/components/TimelineEditor/ShotGroupOverlay.tsx:44-54,193-194` | The ideas chip (contribution 2), through P4.4 |
| The Shots panel listing the timeline's shots | astrid-app #438 (astrid-dev#3288), App r18 `src/features/editor/components/TimelineShotOccurrenceList.tsx:12-44`, `ShotsPanelContent.tsx:162,219` | An ideas summary and state filter on each row (contribution 3), through P4.4 |

1. **Shot inspector section** (`inspectorSection`, `before-default`, shown when the inspected subject is a shot occurrence; P4.1). It appears on the same click that selects a shot today, from the timeline or from a Shots panel row. From top to bottom:
   - **Brief card.** This is Plan 126 TS-23's card moved into the pack, with the same content: overall note, line, on screen, method, steps as a checklist, inputs as thumbnails with tag chips, and dashed slots for `make` (App p126 `src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx:161-229`). It replaces the host's read-only "Shot plan" rows (App r18 `PropertiesPanel.tsx:169-213`).
   - **Filter bar.** All · Draft · Pending · Queued or running · Failed · Completed · Chosen, plus a Done / Not done toggle and an archived toggle. These map onto the derived states: Queued or running covers `submitting`, `queued`, `running` and `unknown`; Completed is `--completed`. The choice is kept per user in extension settings (`ctx.services.settings`).
   - **Idea cards,** newest first, with chosen ideas pinned at the top. Each card has:
     - a header with the name, a state chip coloured from Plan 126's status palette (TS-2 colours) and a done check;
     - instructions, clamped to two lines;
     - effective inputs as thumbnails, with inherited ones dimmed;
     - the binding as one line ("h3 · regional-mask");
     - an attempts row with task state, the error on hover, and Retry or Cancel;
     - a results strip of 16:9 thumbnails, each with **Use this one** (primary), **Add to timeline**, and a coverage badge once reviewed.

     An idea with no attempts shows **Run**. A result already placed shows "On timeline"; the chosen one shows "In use".
   - **Add idea:** an inline form for name, instructions and inputs, the inputs chosen from the asset panel by dragging.
2. **Shot band chip** (`shotBadge`, P4.4, on the band label). It replaces TS-23's plan chip, which sits beside the status chip on the shot band (App p126 `src/tools/video-editor/components/TimelineEditor/ShotGroupOverlay.tsx:44-54,193-194`), and shows the shot's ideas with counts and state, for example "3 ideas · 1 running · 1 in use", with a hover summary. It is not a `timelineOverlay`: those are ruler-only in version 1 (App r18 `src/sdk/video/families/timelineOverlays.ts:13-15`).
3. **Shots panel rows** (`shotBadge`, P4.4, in the Shots panel). Each row of the timeline's shot list (App r18 `src/features/editor/components/TimelineShotOccurrenceList.tsx:26-41`) shows the same summary as the band chip. The pack contributes the same state filters as the inspector's filter bar, and the panel shows only the shots with matching ideas. A row click keeps seeking and also selects the shot, so the inspector shows contribution 1.
4. **Ideas panel** (`panel` in the asset panel). It lists ideas across the timeline with the same filters and project-wide counts. #4325's "planned, queued, running, failed, ready for review and selected" map to `pending`, `queued`, `running`, `failed`, `generated` and `chosen` ([#4325](https://github.com/banodoco/astrid-dev/issues/4325)). Clicking an idea selects its shot.

**Freshness.** Runtime documents emit no change events, and `ctx.creative.documents.onChange` fires only for writes made through that surface (App r18 `src/sdk/context.ts:108-109`; Runtime r18 `runtime_protocol/canonical_schema.py:97-101`). So while records are documents, the panel re-reads the ideas of the shots on screen when a task event for one of their attempts arrives (P4.2), when the panel gains focus, and every 10 seconds while it is visible. An edit made by the agent therefore appears within about 10 seconds. Plan 57's change feed replaces the poll once the pack is on tables.

### Who writes

Today the App never edits plans: TS-23's card is read-only, and its footer reads "To change this plan, ask the agent" (`plans/126-timeline-statuses/tasks.md:54`). The proposal (decision D3):

- **The extension writes its own record fields directly** through `ctx.creative.documents` with CAS and the shared JSON Schema: name, instructions, inputs, done, archive. These are pack data, and no timeline rule applies to them.
- **Run, retry, cancel, review, use and place go through P4.3,** the pack-command bridge, which runs the same `astrid ideas …` command the agent would. So admission, recipe fill and the TS-17 and TS-18 timeline rules live in one place, in Python.
- **Fallback without P4.3:** those buttons put the exact command in the chat box for the agent, as TS-23 does today.

### Look and feel

- Use the editor's existing panel styling, as in the transcript panel, and its status colours.
- Thumbnails come from each variant's `thumbnail` descriptor (Runtime r18 `contract/openapi/workspace-v1.yaml:1407`; `contract/schemas/generation.json`, `ThumbnailDescriptor`).
- States are announced to screen readers, and every action is reachable by keyboard.
- Empty, loading and error states are designed, not blank.
- Proof is component tests plus light and dark screenshots of a shot with three ideas in different states.

## 7. Migration of the shot plan into the pack

### Where the shot plan stands

- **Release 17 and 18 mains** carry the pre-126 shape, identical on both: `release/17/main` and `release/18/main` show no difference in the shot-plan files. `inputs` is an object (`references`, `voice`, `masks`), takes are added only by hand with `--add-take`, and there is no approval promotion (Agent r18 `astrid/sdk/shot_plan.py:16-50`).
- **Plan 126's branch** carries the new shape:
  - an `inputs` list with `media`, `clip`, `from` or `make`, and `steps`;
  - takes with a `clip`;
  - `--approve-take` (TS-17) and placement (TS-18);
  - `plan convert`.

  Its card (TS-23) is on App `release/17/plan-126` (Agent p126 `astrid/sdk/shot_plan.py:17-60`; `astrid/core/cli/domain_shots.py:228-268`). Plan 126's tasks are merged into that branch (`plans/126-timeline-statuses/tasks.md:45,46,51,54`), but the branch is not merged into either release main.
- **Both shapes say `version: 1`.** They are told apart by the type of `inputs`, as Plan 126 does (Agent p126 `astrid/sdk/shot_plan.py:155`). This plan calls them "v1" (object inputs) and "v2" (list inputs).

The migration starts from Plan 126's accepted commit on the release that carries it. If Plan 126 lands in a different shape, IP-10 re-reads it first.

### What moves

| From (core) | To (pack `ideas`) |
| --- | --- |
| `astrid/sdk/shot_plan.py` (validators, merge, convert, TS-17 approval, TS-18 placement) | `astrid/packs/ideas/brief.py`, `inputs.py`, `timeline_actions.py`. `astrid/sdk/shot_plan.py` becomes a deprecation shim for one release |
| `astrid timelines shots plan set/show/list/convert` (`astrid/core/cli/domain_shots.py`) | `astrid ideas brief …`. The old verbs stay one release as aliases that print the new command |
| `add_shot(…, plan=)` and `_AddedShot.plan` (Agent r18 `astrid/sdk/timeline/commit_session.py:418-426,549`) | Deprecated. For one release it still writes legacy `metadata.plan`, which the compatibility read accepts. Afterwards, `ideas brief set` follows `add_shot` |
| `generate --from-shot` importing the shot-plan module (Agent r18 `astrid/core/generation/cli.py:953`) | P6 `generation.fill_context`, contributed by the pack |
| Visualize `--shot-plans` labels (Agent r18 `astrid/packs/timeline/cli_visualize.py:1247-1294,1444-1475`; `cli_visualize_clip.py:60-80`) | A `timeline.shot_labels` point in the timeline pack, contributed by `ideas`. The timeline pack never imports the ideas pack |
| Docs: `astrid/packs/timeline/docs/shots/SKILL.md:82-151`; Retake `astrid/packs/h3_av/docs/retake/{shots,takes,materials,finish}/SKILL.md`, `checklist.md` | `astrid/packs/ideas/docs/SKILL.md`; Retake docs updated to the new commands |
| App: the host "Shot plan" rows (App r18 `src/tools/video-editor/components/PropertiesPanel/PropertiesPanel.tsx:169-213,285-291`) and TS-23's `ShotPlanCard` and `ShotPlanStatusChip` (App p126) | The pack's inspector section and band chip (section 6). The host code is removed |

### Old data

- **Compatibility read.** The pack reads `metadata.plan` in either shape whenever a shot has no `ideas.brief` record. v1 inputs are converted in memory with Plan 126's rules (Agent p126 `astrid/sdk/shot_plan.py:770-796`). The panel shows it read-only with a "Migrate" button.
- **One-time migration,** `ideas migrate --timeline T`. It is idempotent: record ids are stable per shot (`stable_document_id`), and the idea id is `ideas.idea` named `imported-<shot>`. It:
  1. writes the brief;
  2. writes one "Imported takes" idea per shot that has takes, with each take as a result carrying its `generation`, `media`, `clip`, `covers` and `note`, and an attempt of `source: link` when `generation` is a `run-…` id;
  3. checks that the derived `take_ready` and `approved` match the stored status, and reports any shot where they do not;
  4. last, removes `metadata.plan` in one guarded timeline commit, unless `--keep-legacy` is given (decision D6). If that commit fails, rerunning finishes it.
- **Old archives.** `.astrid` files keep `metadata.plan` inside `timeline.json` (Agent r18 `astrid/sdk/timeline_export.py:405-445`), so import needs no special case. The compatibility read shows it, and `migrate` converts it.
- **Archives exported after the migration** carry the records through P1.5.

### Tests that move

All of these must keep their intent.

- **Agent r18, about 36 test functions:**
  - `tests/sdk/test_shot_plan.py`, 22 functions, including `:309` export–import round trip and `:390` conflict;
  - `tests/sdk/test_take_coverage.py`, 3 functions;
  - `tests/sdk/test_media_ids.py:229`;
  - `tests/core/generation/test_templates.py:70`;
  - `tests/test_mcp_generation_parity.py:291`, the `--from-shot` argv parity;
  - `tests/packs/h3_av/test_skill_examples_admitted.py:484`;
  - `tests/packs/timeline/test_visualize_clip_cli.py:186-257`;
  - `tests/packs/rendering/test_visualize_readable_pages.py:156-253`.
- **Agent p126:** the TS-17, TS-18 and TS-20 additions to `tests/sdk/test_shot_plan.py` (+564 lines) and `tests/sdk/test_take_coverage.py`.
- **App:**
  - `src/tools/video-editor/components/PropertiesPanel/PropertiesPanel.test.tsx:1290-1301` (r18);
  - `ShotPlanCard.test.tsx` and `ShotGroupOverlay.test.tsx` (p126).

Each moves to the pack's tests or is rewritten against `ideas brief`. The `--from-shot` parity test stays in core and runs through P6.

## 8. Second pack: `review_notes`

This proves that P1, P4 and P5 are general, and it delivers the review comments that [#4325](https://github.com/banodoco/astrid-dev/issues/4325) asks for and that the ideas pack leaves out.

- **Record:** `review_notes.note` v1:

  ```json
  {"subject": {"kind": "clip|media|record|task|shot", "id": "…"}, "at": 1.25,
   "text": "Left lens edge flickers here.", "resolved_at": null}
  ```

  `at` is optional, in seconds into the subject media, and makes the note frame-specific.
- **Commands:**
  - `astrid review_notes add SUBJECT --text T [--at S]`;
  - `astrid review_notes list [SUBJECT]`;
  - `astrid review_notes resolve NOTE`.
- **UI:** an `inspectorSection` for a selected clip, with notes, a seek-to-`at` link and an add box. Notes are written directly through `ctx.creative.documents`, so no bridge is needed.
- **Generality checks:**
  - it attaches to a clip, to media, to a task and to **another pack's record** (an idea result, `{kind: "record", id: "<idea id>#r1"}`);
  - it shares no code with `ideas`, and no file imports the other pack;
  - its notes survive an `.astrid` round trip through P1.5 with re-id'd clips.

It does not use P2 or P6, so it does not prove them general; section 2 says why each stays anyway, and the challenge in [inputs.md](inputs.md#planning-evidence) asks a reviewer to test that.

## 9. Not in this plan

- Side-by-side comparison of results; it may come later through the panel.
- Placing a generation at a timeline time or track ([Plan 37](../37-generate-time-destination/plan.md), paused to Release 19).
- Automatic placement after generation.
- A Runtime `origin` field (D4) and a core completion-hook service (D5): rejected for now, with the upgrade path described above.
- Multi-device sync. None exists for any project data today.
