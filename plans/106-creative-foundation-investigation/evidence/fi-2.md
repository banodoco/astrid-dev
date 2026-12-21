# FI-2 — Trace resource/edit authority and domain semantics

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-2` (route `X`, depends on `FI-1`). **Deliverable:** the state/operation authority table, the domain/core boundary, the candidate smallest resource/operation contract, exact keep/adapt/remove candidates and safe migration constraints, a second-domain witness that can falsify a timeline-only abstraction, and the explicitly named unresolved multi-resource semantics — in lane A's own words: *"state and operation authority table, domain/core boundary, candidate smallest resource/operation contract, exact keep/adapt/remove candidates and safe migration constraints. Select a second-domain witness that can falsify a timeline-only abstraction. Explicitly name unresolved multi-resource semantics; no universal graph or generic CRDT unless real evidence requires one."*

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, product test, GPU, paid provider or migration was performed to produce this record; the three product repositories stayed read-only. Every path, symbol, table name and digest below was **re-resolved against the §1 SHAs**, not against lane A's 26 November 2026 planning observation. Where a plan document and the pinned source disagree, the source is reported as the finding and the plan text is named as plan text (§1 note, §6).

## 1. Pinned tuple (re-resolved, not the 26 Nov planning observation)

| Repository | Ref | Commit | Read here from |
| --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `/tmp/prod/rt` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | `/tmp/prod/ag` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | `/tmp/prod/app` |
| `banodoco/astrid-dev` | `main` | `018e2f1b9815b30e0eff267478b3b369cbcbc818` | write worktree, branch `records/19/plan-106-fi-2` |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` | `git show main:otto.toml` |

Notes that matter to this lane:

- The three product SHAs are the §1 tuple of [FI-1](fi-1.md) and are **unchanged**. The dev records repository moved: `FI-1` recorded `f48ce7612a632b2dff5c5ea1fe2879e0aab454f7`, which is now an ancestor of `main`; `main` at `018e2f1b…` already carries `plans/106-creative-foundation-investigation/evidence/fi-1.md`. Lane paths under `plans/` are therefore read at `018e2f1b…`; nothing in this record depends on a dev line number.
- Lane A's runtime/agent entrypoints were re-checked at the §1 SHAs and all resolve: `contract/schemas/document.json`, `runtime_protocol/canonical_schema.py`, the timeline commit provider/port/store module family under `runtime_protocol/timeline_commit*.py`, `conformance/second-client-core-v1.yaml`, `conformance/fake-second-product.ts`, the agent SDK timeline/authoring paths under `ag/astrid/sdk/timeline/` and `ag/astrid/core/timeline/`, and the app runtime integration under `app/src/integrations/runtime/`. The 26 November line numbers in lane A were **not** reused.
- **Plan-vs-source discrepancy.** [Plan 18](../../18-timeline-editing/plan.md) item 8 ("One schema owner") states the Agent owns `edit-command.schema.json` and *"the Runtime keeps no copy of it"*. At this pin the Runtime does keep a copy: `rt/contract/schemas/edit-command.json` and `ag/astrid/core/timeline/schema/edit-command.schema.json` are **byte-identical** (`sha256:66b2990f50c6e6b4adf6ba7d80971b5076f1f557515cdd0f77e394cdaaaa74b7`), that digest is recorded in `rt/contract/artifacts.json`, and the Agent's `ag/runtime.lock.json` pins only `contract/schemas/timeline-config.schema.json` (`sha256:599f6fc2…`) plus the generated client and response fixtures. So the timeline-commit command schema is duplicated with **one-sided** machine enforcement today (the plan's own later item 6 assumes a Runtime copy checked by CI, so item 8's parenthetical is stale on both counts). Recorded as a drift surface (§6), not as a defect claim.

## 2. Canonical identities (state authority table)

Paths are relative to `/tmp/prod/rt` unless prefixed. "Owning schema/type" names the artifact that actually constrains the value; "store" names the canonical SQLite object in `runtime_protocol/canonical_schema.py`.

| Identity | Owning schema / type | File at the pin | Store | Core-generic or domain |
| --- | --- | --- | --- | --- |
| realm, project | `project.json` (`project_id`, `realm_id`, `slug`, `name`, `metadata`, `version`) | `contract/schemas/project.json:7`; canonical SQL `canonical_schema.py:60`, `:64` | `realm`, `projects`, `project_sequences` | **core-generic** |
| versioned project document | `document.json` — `document_id`, `project_id`, `kind`, `content`, `version`, `created_at`, `updated_at`; `content` is `{}` (any JSON); the reserved `kind`s are constrained by the service layer, not by this schema | `contract/schemas/document.json:7`, `:17-39` | `project_documents` (`canonical_schema.py:168`) | **core-generic** (content domain-owned) |
| app-state (actor-owned) | `app-state.json` — `scope:"user"`, `actor_id`, `key`, `content`, `version` | `contract/schemas/app-state.json:6-16` | `user_app_state` (`canonical_schema.py:179`) | **core-generic**, actor-scoped not project-scoped |
| user/project preferences | `preferences.json` — `scope ∈ {user,project}`, `actor_id`/`project_id` exclusive | `contract/schemas/preferences.json` | `user_preferences` (`canonical_schema.py:174`) | **core-generic** |
| selection | `ActorScope` + `scope ∈ {workspace,user}` | `contract/schemas/common.json` `$defs.ActorScope`; API `server.py:1041-1054` (`GET/PUT /v1/projects/selection`) | `project_selections` (`canonical_schema.py:290`) | **core-generic**, per-actor workspace focus |
| media relation | `media-relation.json` — `from_object_id`, `to_object_id`, `kind ∈ {derived_from, variant_of, uses_as_input, mask_for, audio_for}`, `ordinal` | `contract/schemas/media-relation.json` | `media_relations` (`canonical_schema.py:217`) | **core-generic** media provenance |
| managed object (CAS) | `managed-object.json`, `object-location.json` | `contract/schemas/managed-object.json` | `objects`, `project_objects` (`canonical_schema.py:70`, `:74`) | **core-generic** |
| generation, variant | `generation.json` (`generation_id`, `project_id`, `type`, `status`, `metadata` incl. `ThumbnailDescriptor`) | `contract/schemas/generation.json` | `generations`, `generation_variants` (`canonical_schema.py:186`, `:192`) | **core-generic** record shape, provider-specific values |
| managed output | `managed-output.json` | `contract/schemas/managed-output.json` | `managed_output_associations`, `managed_output_lifecycle` (`canonical_schema.py:341`, `:365`) | **core-generic** |
| envelope / idempotency / receipt | `envelope.json` (`idempotency_key`, `expected_version`); `MutationReceipt` (`receipt_id`, `command_kind`, `project_seq[]`, `event_ids[]`) | `contract/schemas/envelope.json:6-9`; `runtime_protocol/timeline_commit_types.py:69` | `command_idempotency` (`canonical_schema.py:244`) | **core-generic** |
| durable event | `event.json` — `event_id`, `sequence`, `cursor`, `event_type`, `aggregate_type`, `aggregate_id`, `payload`, `occurred_at` | `contract/schemas/event.json:6-15` | `events` (run-scoped, hash-chained, `canonical_schema.py:97`), `timeline_events` (`:326`), `shot_text_binding_events` (`:307`) | **core-generic** shape, three separate streams |
| edit-command (the operation) | `EditCommand` — `schema_version` const 1, `op`, `version`, `select`, `args` + optional claim fields (`resolved`, `expect`, `bindings`, `created`, `authorship`, `reads`, `selections`, `intent`, `rationale`, `group_id`) | `contract/schemas/edit-command.json:864-965` | none (a request value) | **domain** — op names are timeline-shaped (`clip.*`, `shot.*`, `occurrence.*`, `track.*`, `placement.*`, `timeline.*`) plus `doc.patch` |
| media selection (5-field pin) | `MediaSelection` — `asset`, `generation_id`, `variant_id`, `object_id`, `catalog_digest` | `contract/schemas/edit-command.json:1978-2005`; wrapper `contract/schemas/media-selection.json` | resolved through `objects`/`generation_variants` | **domain** (generation/variant are video-provider concepts) |
| document pin (typed extension input) | `DocumentPin` — `document_id`, `version`, `content_digest` | `timeline_commit_types.py:47`; retained by `runtime_protocol/timeline_commit_inputs.py:42-88` | `timeline_document_input_contents`, `_bindings`, `_links` | **core-generic** mechanism |
| timeline (catalog) | `timeline.json` — `timeline_id`, `version`, `shots[]`, `references[]`, `head_revision_id`, `head_publication_id` | `contract/schemas/timeline.json` | `timelines`, `timeline_shots`, `timeline_references` (`canonical_schema.py:155`, `:159`, `:164`) | **domain (video)** |
| shot | `shot-composition.json` ("Canonical one-level shot composition publication" — `project_id`, `timeline_id`, `expected_head`, `parent_composition`) | `contract/schemas/shot-composition.json` | `project_shots`, `shot_items`, `shot_revisions`, `shot_revision_heads` (`canonical_schema.py:251`, `:258`, `:381`, `:401`) | **domain (video)** |
| parent composition ("the film") | `CanonicalDocument` / `ParentImage` | `timeline_commit_types.py:88`, `:81` | `parent_composition_revisions`, `parent_composition_heads` (`canonical_schema.py:391`, `:407`) | **domain (video)** |
| occurrence (timeline element/clip) | `Occurrence` in `shot-composition.json`; addressed as `parent/clip:<id>`, `occurrence:<id>`, `cut:<id>` | `contract/schemas/edit-command.json:41-46` (`ScopedId` grammar), `:414-431` (`composition_revision_occurrences`) | `composition_revision_occurrences`, `composition_revision_dependencies` (`canonical_schema.py:414`, `:432`) | **domain (video)** — a clip is a set of columns on one occurrence row, not a row of its own |
| element reference (pack-typed layer payload) | `ElementRef {packId, id, kind, revision}` | `contract/schemas/edit-command.json:778-820` | no table — content lives in the parent payload/config; admission lives in an `astrid.project-pack/v1` project document | **extension-owned** payload in a video envelope |
| creative reference | `project_references`/`media_references`/`reference_links` with closed `kind` enums (`character|place|object|clothing|other`; `canonical|used_as_input|depicts|inspired_by`; `belongs_to|wears|located_in|associated_with|related_to`) | `canonical_schema.py:264-289` | same | **domain (video/character)** — Plan 57 names references as a candidate core feature to move to a pack |
| timeline reference projection | `timeline_commit_reference_projection.py` derives the read model from `config.app.astrid.timeline_references` after the closure passes | `runtime_protocol/timeline_commit_reference_projection.py:30-64` | `timeline_references`, `timeline_reference_state` | **domain (video)** |

Reading of the table:

- **Core-generic and reusable as-is:** realm/project, project document (+ its CAS version), app-state, preferences, project selection, managed object/CAS, media relation, generation/variant record, managed output, envelope/idempotency/receipt, the durable-event shape, the `DocumentPin` retention mechanism. None of these names a video concept.
- **Video/timeline-specific and therefore *not* the shared foundation:** `edit-command`'s op vocabulary, `MediaSelection`, timeline/shot/occurrence/parent-composition identities, `ElementRef`'s placement inside a timeline clip, the reference family, and the reference projection. The identities here are dense, relational and closed-enum (`canonical_schema.py:159-167`, `:264-289`), which is the opposite of the "opaque content" posture of the generic document.
- **The generic document's `content` is genuinely unconstrained** (`"content": {}` in `document.json:12`) and constrained only for reserved `kind`s: `media.transcript` (`document.json:17-39`), the preference kinds (`service.py:5519-5520`), and `astrid.project-pack/v1` (`runtime_protocol/timeline_commit_inputs.py:203-310`). Everything else is opaque, versioned by an integer, and has no schema.
- **The op vocabulary is duplicated between artifacts.** `contract/schemas/edit-command.json` enumerates 30 `EditCommand` ops in its `allOf` union; the Agent's runtime registry (`ag/astrid/sdk/timeline/commands.py:75-115`) has 34 entries and also accepts `timeline.inverse`/`timeline.restore` outside the registry (`commands.py:142`). Six registry ops are absent from the schema op union — `media.admit`, `timeline.duplicate`, `timeline.restructure`, `occurrence.fork`, `occurrence.place-shared`, `clip.duplicate-media`. That is consistent with the schema's own note that *"Unknown operations pass the envelope only and require installed registered schemas/handlers"* (`edit-command.json:965`); it is still the concrete list of ops the Runtime schema does not describe.

## 3. Operation/authority table (core vs domain boundary)

Two traces of the same op, one from the UI and one from the SDK/CLI. Both converge on one neutral route, one Runtime admission, one provider call.

### 3.1 UI trim

| Step | Path / symbol at the pin |
| --- | --- |
| gesture | `app/src/tools/video-editor/hooks/useClipResize.ts:207` (`useClipResize`) drives the editor resize interaction; the Runtime-bound trim is exposed as a capture port in `app/src/tools/video-editor/commands/clipTrimGesture.ts:22-40` (`captureClipTrimEdit`, `submitClipTrimEdit`) |
| capture + preview | `app/src/tools/video-editor/commands/clipTrimCapture.ts:249-262` (`captureClipTrim`), `:99-222` (`trim`), `:240-247` (`executeClipTrim`); local preview via `TimelinePatch` in `clipTrimGesture.ts:43-59` (`projectClipTrimPreview`) |
| session | `app/src/tools/video-editor/commands/commitSession.ts:177` (`createTimelineCommandSession`), clip trim port `:1032-1087`, request builder `:218-237` (`buildRequest` → `POST /v1/projects/{p}/timelines/{t}/commit`), transport `:238-251` (`transmit`) |
| durable outbox | `app/src/tools/video-editor/commands/commitOutbox.ts:1` ("Local persistence only"), IndexedDB database `astrid.command-outbox` store `owners` (`:117-118`), fresh durable owner per editor (`:202-207`); capability interface at `app/src/tools/video-editor/data/DataProvider.ts:93-104` |
| operation transport | `app/src/integrations/runtime/operationHost.ts:54-311` (`RuntimeOperationHost.bind`, `transmit` at `:280-307`) — same-origin, launch-identity-pinned, refuses a body whose `project_id`/`timeline_id`/`dry_run` disagrees with the saved scope (`:284-291`) |
| provider client | `app/src/integrations/runtime/dataProvider.ts:124-139` (`RuntimeDataProvider`; "owns no storage: the generated WorkspaceClient is the only IO authority"), `:776-797` (`commitTimeline`), `:836-843` (`acceptedCommitResult`) |

**R1.1 correction — the mounted resize gesture does not follow the trace above.** The table above is the **command-session / capture-port** path (`clipTrimGesture` → `clipTrimCapture` → `commitSession` → outbox). It is not demonstrably the path the mounted editor resize takes. At the App pin `857acedc`, the actual mounted chain is:

| Step | Path / symbol at the pin |
| --- | --- |
| gesture | `app/src/tools/video-editor/hooks/useClipResize.ts:377-395` calls `applyEdit` with a trim gesture basis |
| local-save handoff | `app/src/tools/video-editor/hooks/useTimelineSave.ts:491` constructs the local-save handoff |
| ownership / sibling check | `app/src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:573,707-730,1038-1059` checks ownership and sibling dependencies and, for an ordinary trim, takes the **document-append** route |
| guarded command + outbox | `app/src/tools/video-editor/commands/localSaveSession.ts:330-338,506-514` builds the guarded `doc.patch` and runs it through the durable outbox |

Two discriminators make the distinction load-bearing: the mounted path **refuses the pinned-group trim** at `timelineLocalSaveHandoff.ts:707-710`, and it treats a concurrent same-track sibling change as a document append rather than a new command session. `plans/136-shot-windows-and-sound/evidence/mapping.md:139-158` already distinguishes the mounted handoff from the command-session ports. The frozen native capture (`clipTrimCapture.ts`) **exists**, but its use by the mounted resize gesture is **not established** by the source read here. The "duplicated transformation" claim in §3.5, the "single op encoder" removal in §6 and FI-10 F-4/L-22 therefore describe the **capture-port** route and must not be read as the mounted editor's write path; reassessing which implementation can be removed requires the mounted chain above.

### 3.2 SDK / CLI trim

| Step | Path / symbol at the pin |
| --- | --- |
| CLI verb | `ag/astrid/packs/timeline/cli.py:3286-3287` (`clip.trim(in_s=…, out_s=…)`), option surface `:3060-3090` |
| op handler | `ag/astrid/sdk/timeline/_trim_commands.py:15-107` (`clip_trim`), capture adapter `:109-115` (`capture_clip_trim`) |
| op registry | `ag/astrid/sdk/timeline/commands.py:106` (`'clip.trim': Operation(_SCHEMA['$defs']['ClipTrimArgs'], clip_trim, {}, True)`), validation `:132-143` |
| semantic provider | `ag/astrid/sdk/timeline/commit.py:1109-1115` (`RuntimeCommitService`, `provider_id = "astrid-v1"`), `:1269-1333` (`commit(context, port)`), factory `:1608-1612` (`create_runtime_commit_service`) |
| authoring model | `ag/astrid/core/timeline/authoring_bundle.py` (the bundle the Agent compiles); compiled document type `CanonicalDocument` in `runtime_protocol/timeline_commit_types.py:88` |

### 3.3 Shared path from admission to reopen

| Stage | Runtime symbol at the pin | Owner |
| --- | --- | --- |
| admission | `runtime_protocol/server.py:512-558` (`_timeline_commit`: route/body identity must agree, one `Idempotency-Key`, publisher identity captured), `runtime_protocol/service.py:3337-3351` (`commit_timeline`), `:3354-3410` (`_execute_timeline_commit`) | Runtime (neutral) |
| provider gate | `runtime_protocol/timeline_commit_provider.py:16-18` (`PROVIDER_ID = "astrid-v1"`, `INTERFACE_VERSION = 1`, `PROVIDER_FACTORY = "astrid.sdk.timeline.commit.create_runtime_commit_service"`), `:55-67` (`validate_timeline_commit_provider` requires `contract_digest == SCHEMA_DIGEST`), `:70-93` (`load_timeline_commit_provider`, importlib, zero-arg factory); selected by `--authoring-profile {neutral,astrid}` (`runtime_protocol/cli.py:67`, default `neutral`) via `runtime_protocol/daemon.py:323` | Runtime loads **Agent** code in-process |
| execution / replay | `runtime_protocol/timeline_commit_execution.py:524-675` (`CommitExecutionCoordinator.execute`): durable idempotency lookup **before** any CAS comparison (`:603-605`), request-hash guard (`:594-595`), provider call (`:625`), post-call reconciliation (`:654-656`), and a preview is only legal for `dry_run` (`:665-670`) | Runtime |
| preview | `runtime_protocol/timeline_commit.py:34-60` (`RuntimeCommitPort.preview` / `.accept`); `CommitPreviewResponse` (`timeline_commit_types.py:98`), `CommitPreview` (`:97`) | Agent semantics, Runtime persistence |
| request schema validation | `runtime_protocol/timeline_commit_port.py:59-65` (`validate_request` → `validate_commit_value(request, "CommitRequest")`); validator set `runtime_protocol/timeline_commit_validation.py:34-39` (`_REVIEWED_TARGETS`: `edit-command.json#JSON`, `edit-command.json#AgentState`, `timeline-commit.json#AgentState`, `timeline-commit.json#CommitRead`), `:424-455` (`validate_commit_value`) | Runtime validates **installed artifacts**, not op semantics |
| value validation | `runtime_protocol/timeline_commit_auth.py:2872` (`CanonicalDocument`), `:2999` (`Recorder`); `PreparedCommit` at `service.py:3308-3309` / `store.py:2538` | Runtime |
| conflict | `CommitRejected` / `StaleHead` (`runtime_protocol/timeline_commit.py:13-22`); `Conflict` DTO (`timeline_commit_types.py:100`); app classifier `app/src/integrations/runtime/client.ts:350-375` (`classifyRuntimeCommitFailure`, incl. `stale_head` → `conflict`, `head_busy`/`runtime_unavailable` → retryable `unknown`) | both |
| commit | `CommitAcceptedMutation` (`timeline_commit_types.py:99`), `CommitAccepted.status ∈ {accepted, rebased, merged}` (`:96`), `MutationReceipt` (`:69`); store writes `parent_composition_revisions` + `parent_composition_heads` + `timeline_commit_history` (`canonical_schema.py:391-413`, `:36-51`) | Runtime (survives provider failure) |
| undo | App builds the inverse as an ordinary command: `app/src/integrations/runtime/dataProvider.ts:800-829` (`undoTimeline` → `op: 'timeline.inverse'`, `args.publications`); Agent inverse `ag/astrid/sdk/timeline/inverse.py:1` ("Guarded authored inverses over trusted accepted records, never snapshots"), `_root_inverse.py:1`, `_step_undo.py`; Runtime provider handles `timeline.inverse` with `steps` stripped (`ag/astrid/sdk/timeline/commit.py:1292-1296`) | Agent owns inverse semantics |
| revision / event | `Recorder` (`timeline_commit_types.py:92`), `DomainEvent` (`:93`), `HistoryEntry`/`HistoryPage` (`:103`/`:104`); `timeline_commit_history.records_json` + `metadata_json` (`canonical_schema.py:36-51`) | Runtime |
| reopen | App `app/src/integrations/runtime/dataProvider.ts:587` (`inspectCanonicalTimelineHead`), `:771-775` comment ("the Runtime response is the accepted basis"); Runtime diagnostics `runtime_protocol/_timeline_reopen_diagnostics.py:10-23`, `:28-45`; provider reads `head()`, `revision_closure()`, `shot_closure()`, `history()` (`runtime_protocol/timeline_commit.py:36-46`) | Runtime |

### 3.4 Shared invariants vs video-specific rules

**Shared invariants (needed by any domain):** one route shape `/v1/projects/{p}/timelines/{t}/commit`; one idempotency key + one durable replay lookup that precedes head comparison; an explicit base pair (`base_revision_id` + `base_publication_id`) rather than an integer version; a preview/accept split; a typed refusal carrying `status ∈ {conflict, refused, invalid}` with `base`, `current`, `conflicts[]`, `code`, `hint`, `suggested_command` (`timeline_commit_types.py:100-102`); an accepted closure returned whole so the caller never rebuilds; a durable receipt; verification of installed artifacts by digest (`SCHEMA_DIGEST = sha256:8680169973…`, `runtime_protocol/contract_metadata.py:5`, equal to `_REVIEWED_CONTRACT` in `timeline_commit_validation.py:31`); advisory locking of one request identity in-process (`timeline_commit_execution.py:530-552`).

**Video-specific rules that ride on them:** the op set and their arg schemas; occurrence/shot/track/word-anchor/beat/cut identity grammar (`edit-command.json:97-100`); six-decimal source seconds and frame snapping; `MediaSelection`'s catalog fields; the reference projection; `merge: 'fields' | 'atomic'` being chosen only by whether a `doc.patch` is present (`app/src/tools/video-editor/commands/commitSession.ts:221-235`).

### 3.5 Duplicated transformations, rounding, direct-write alternatives, replay, dependency projection

- **Duplicated transformation.** The trim is implemented twice: TypeScript `app/src/tools/video-editor/commands/clipTrimCapture.ts:99-222` and Python `ag/astrid/sdk/timeline/_trim_commands.py:15-107`. Both refuse the same unsupported timing fields, both re-read the registry source duration, and both null the intent container — and the App's port verifies the captured command's claims are unchanged before submitting (`commitSession.ts:1055-1074`). [Plan 18](../../18-timeline-editing/plan.md) phase B already owns deleting the App copy ("The App's capture ports are not reused: they are a second implementation of the Agent's handlers").
- **Time/frame rounding is duplicated and deliberate.** App: `clipTrimCapture.ts:51-69` documents "Trim uses Python round(binary64, 6), with an exact inward floor at the file end" and decodes the non-negative input itself so `value * 1e6` cannot erase a tie. Agent: `ag/astrid/sdk/timeline/units.py:29-48` (`trim_source_interval`) keeps nearest six-decimal precision, does the floor in exact arithmetic, steps to the immediate binary64 predecessor if needed, and refuses a collapsed interval. Frame math is `Fraction`-based (`units.py:51-54` `frame_time`, `:105-113` `quantize_time`, `:116-155` `quantize_interval`). This is a real cross-language agreement requirement, not shared code.
- **Direct-write alternatives are closed.** `PATCH /v1/timelines/{id}` (`server.py:1194`), `POST /v1/timelines/{id}/replace-clip` (`:1196`), `POST /v1/projects/{p}/timelines/{t}/replace-parent-media` (`:1152`) and `POST /v1/projects/{p}/timelines` with a timeline-shaped document (`:1264-1271`) all funnel into `RuntimeService._require_timeline_command()` → `reject_retired_timeline_writer()` (`service.py:465-473`, `RetiredRouteError` with `replacement: POST …/commit`). Timeline-document reads/CAS writes return 410 with a named replacement (`server.py:1274-1278`); the matching fixture is `conformance/responses/retired_route_410.json` in the Agent's lock. `update_timeline` and `replace_timeline_clip` are stubs that only call the rejection (`service.py:1961-1965`).
- **Exact replay.** Agent `ag/astrid/sdk/timeline/rebase.py:9-21` (`replay`) re-executes the **original captured commands** on the accepted head with `check_intervening` and optional `replay_bindings`; Runtime never infers intent from bytes — `runtime_protocol/timeline_commit_execution.py:603-605` looks up durable idempotency first, inside an in-process advisory lock on the request identity (`:531-552`) and returns the recorded result, and `CommitAccepted.status` can be `rebased`/`merged`.
- **Dependency projection.** Agent declares dependencies per command (`AgentDependency`, `timeline_commit_types.py:21`, `policy ∈ {exact, follow-identity}`) and per binding (`AgentBinding`); the Runtime retains them in `composition_revision_dependencies` (`canonical_schema.py:432`) and in the manifest (`Manifest`/`DependencyManifest`), and derives the timeline reference read model in `timeline_commit_reference_projection.py:30-64` (refusing media outside accepted custody). `intent.anchor ∈ {follow, fixed}` and `ownership ∈ {shared, occurrence, parent}` (`timeline_commit_types.py:16`) are the visible pin/follow semantics.

### 3.6 Shared-shot boundary (tasks.md row)

The tasks table asks this lane to trace the [shared-shot boundary](../../136-shot-windows-and-sound/inputs.md) through preview, authority, publication and inverse. At this pin the source path is: op `occurrence.place-shared` (Agent registry `ag/astrid/sdk/timeline/commands.py:95-96`; **not** in the Runtime schema op union, §2) → `ag/astrid/sdk/timeline/native_occurrence_shared.py:186-203` (`_place_foreign`: refuses a same-timeline source, requires exactly one Runtime-authenticated source, refuses legacy `pinnedShotGroups` as `migration_needed`) → authority/immutable images installed by `:154-183` (`install_shared_source`, refusing a changed revision or immutable image) → dependencies `shared.foreign`/`shared.shot`/`shared.*` verified against accepted history (`:40-95`) → inverse requires accepted history (`:40`). Publication is the ordinary commit; there is no separate published artifact for a shared placement, which is the interesting asymmetry: the *source* is cross-timeline, while the *placement* is a normal occurrence on the destination.

**R1.2 correction — this is not the shared-shot boundary trace.** §3.6 traces the op `occurrence.place-shared` and its historic-source validation. That is **not** the preview, authority, publication and inverse of the shared-shot boundary the row asked for (`tasks.md:12`): a **foreign-source placement** is a different operation from **shortening one use of a shared shot while preserving the other use and its child source**. The pinned mounted App path explicitly **refuses** the pinned-group trim at `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:707-710`, and Agent `astrid/sdk/timeline/native_occurrence_shared.py:35-61` concerns **accepted historical placement sources**, not a second-use window edit. The `place-shared` path and the historic-source facts above remain useful distinct observations, but the requested preview / authority / publication / inverse of a shared-shot second-use edit is **not established** at this pin. Residual: trace the second-use window edit through its first actual refusal or accepted path and identify which preview/publication/inverse evidence belongs to later Plan 136 heads — owner Plan 136 with Plan 100 `NF-6`, or the lane orchestrator.

## 4. Generic document edit vs 3D/canvas-like layer edit

### 4.1 One generic project document edit

| Aspect | Observed at the pin |
| --- | --- |
| API | `POST /v1/projects/{project_id}/documents` (`runtime_protocol/server.py:1263-1271`), `GET …/documents` (`:1260-1262`), `GET/PATCH …/documents/{document_id}` (`:1272-1283`) → `RuntimeService.create_document` (`service.py:5433`), `list_documents` (`:5461`), `get_document` (`:5474`), `update_document` (`:5482`) |
| content typing | `content` is `{}` — any finite JSON (`contract/schemas/document.json:12`); validation is `_validate_project_document` (`service.py:5410-5416`) which delegates to preference (`:4949`), transcript (`:5338`) and project-pack (`timeline_commit_inputs.py:313-320`, `:321-339`) validators only |
| versioning | integer `version` compared against caller-supplied `expected_version` (`service.py:5503-5504` → `ConflictError`); update **replaces** content wholesale and may change `kind` in place (`:5505`, `:5522`) |
| history / undo | **none.** No revision table, no event append, no `doc.patch` path. `_command_record` writes the idempotency row and receipt (`service.py:2794-2835`, `store.py:4032-4036`) but `update_document` passes no `event_ids`/`primary_stream_id`. `doc.patch`'s `ref` pattern is `^(parent|(?:shot|shot-revision|internal|internal-revision):.+)$` (`contract/schemas/edit-command.json:2769`) — it cannot address a project document |
| timeline-shaped documents | refused: `_reject_canonical_document_write` (`service.py:5427-5430`) rejects a `timeline_id` in the body, a `timeline:` id, or `kind == "timeline.composition"`; `list_documents` excludes `timeline:%` rows (`:5464-5469`) |
| deletion / backup / restore | `project_documents` has no `archived_at`; `backup.py:1-8` copies SQLite via the online backup API plus every CAS object with a digest manifest, and restore **prepares a new directory and atomically renames** it after SQLite, foreign keys and every CAS hash pass |
| client surface | `app/src/sdk/context.ts:103-110` (`ProjectDocumentSurface`: `list/get/create/update(id, content, expectedVersion)/onChange`) |

### 4.2 One 3D/canvas-like layer edit

The closest real source path at this pin is a **pack-typed element on a timeline clip**, admitted through the same commit envelope but owned by a pack:

| Aspect | Observed at the pin |
| --- | --- |
| op | `clip.set-element` (`ElementRef {packId,id,kind,revision}` + optional `schema_source` pin + `placement: "place"`) and `clip.set-params` (`values`, `clear`, optional `schema_source`) — `contract/schemas/edit-command.json:778-820` and `:735-777` |
| pack declaration | agent element model and pack-declared kinds: `ag/astrid/core/element/schema.py` (`REQUIRED_ELEMENT_FILES = ("element.yaml",)`, `ELEMENT_KIND_REGISTRY` from `astrid.core.pack`), `ag/astrid/core/element/registry.py:93` (`ElementRegistry` keyed by `(kind, id)`), `ag/astrid/core/element/project_packs.py` |
| admission | `astrid.project-pack/v1` project documents: `_project_pack_header` requires exactly `{schema, pack_id, source_binding_key:"project-packs", relative_manifest, admissions}` and a document id inside the project's derived identity set (`timeline_commit_inputs.py:203-229`); each admission must carry `{id, kind ∈ {effect,animation,transition}, revision: sha256, snapshot_digest}` plus optional `snapshot_object`/`compiled`/`descriptor`/`authoring` (`:232-247`) |
| typed descriptor | `_require_editor_descriptor` pins the fields the editor reads — `label`, `description`, `componentPath`, `defaults`, `parameters[{name,type}]`, `renderability{preview,browserExport,workerExport} ∈ {supported,blocked,unknown}` (`:264-278`); `_compiled_descriptor` additionally requires a `snapshot_object` and consistent `descriptor`/`authoring` paths (`:281-310`) |
| binary/portable payload | portable snapshot is a managed CAS JSON object (`application/json`), verified for size/media-type/association before read (`:321-374`) |
| reference pin/follow | the element's schema document is pinned per accepted publication (`DocumentPin` retained in `timeline_document_input_bindings`/`_links`, `timeline_commit_inputs.py:42-88`); a first-use capture records `live_version`/`live_digest` so acceptance can reject a capture/update race (`:91-108`); the app prefetches the retained pack input for numeric PARAM authority (`app/src/integrations/runtime/retainedParamInputs.ts:34-40`) |
| 3D witness in the product | `ag/astrid/packs/rendering/ui/threejs-live-editor/{authoring.ts,runtime.ts,extension.tsx,SceneSurface.tsx}` plus `ag/astrid/core/rendering/contracts.py` (Plan/FI-7 owns the render path) |
| unknown types | legal: `EditCommand.args` is `additionalProperties: {$ref: JSON}` with the note *"Unknown extension values are opaque finite JSON; no global clear sentinel"* (`edit-command.json:886-891`) |
| migrations | `update_document` mutates `kind` in place with no migration record; pack migrations are **Plan 57's** subject, and Plan 57 states at its own pin that *"The current integrity report rejects unexpected tables and columns; generic documents are not proof of a general pack relational ownership or migration contract"* ([Plan 57](../../57-pack-database-extensions/plan.md#existing-work-and-decision)) — which the source confirms: `REQUIRED_SCHEMA_COLUMNS` (`store.py:491-549`) is a closed whitelist and `integrity_report` fails on `unexpected_tables` (`store.py:7301-7312`), so a pack cannot create a table in the canonical realm |

### 4.3 What the source does **not** show (explicit non-claims)

- **No arbitrary pack SQL and no general transaction manager.** Nothing at this pin exposes DDL/DML to a pack; the only extension-owned persistence paths are (i) opaque `project_documents.content` rows and (ii) pack CAS snapshot objects referenced from one. The canonical realm schema is closed and version-checked (`runtime_protocol/canonical_schema.py:1-6`: "an existing database must already match it and is never upgraded while being opened or inspected").
- **No multi-resource atomicity beyond one commit.** The only atomicity switch is `merge ∈ {fields, atomic}` (`timeline_commit_types.py:73`), chosen by the App from whether a `doc.patch` is present (`commitSession.ts:221-235`); it is a patch-merge policy inside one timeline commit, not a cross-resource transaction.
- **No schema-change machinery for opaque documents.** `kind` can change through `PATCH`, and the reserved kinds are additionally immutable in specific fields (`service.py:5512-5520`), but a non-reserved document has no declared schema, no schema version and no migration.
- **Deletion is not a first-class document operation.** There is no document DELETE route; `archived_at` exists on `project_shots`, `project_references`, `timelines`, `timeline_shot_state`, `timeline_reference_state` only (`canonical_schema.py:157`, `:211`, `:215`, `:256`, `:270`).

## 5. Candidate smallest resource/operation contract for Plan 100

Derived only from what already works at the pin; each line names the existing authority that makes it true.

1. **One resource identity triple:** `{project_id, kind, id}` where `id` is an opaque non-empty string and the address grammar for nested/extended content is a closed, published pattern per `kind` (today: the `ScopedId`/`EntityRef`/`TargetKey` grammars, `contract/schemas/edit-command.json:41-95`). Evidence for keeping `kind` in the identity: reserved-kind dispatch in `document.json:17-39` and `service.py:5410-5416`.
2. **One operation envelope:** `{schema_version (const), op, version, select, args}` with optional claim fields; the Runtime validates the **envelope against installed artifacts** and treats `args` as opaque finite JSON (`edit-command.json:864-965`; `timeline_commit_validation.py:34-39`, `:424-455`). Two tiers already exist through one door: the typed op tier and `doc.patch` (`edit-command.json:2762-2995`).
3. **One concurrency base:** an explicit `(revision_id, publication_id)` pair on the wire (`CommitRequest.base_revision_id`/`base_publication_id`, `timeline_commit_types.py:78`), backed by durable idempotency lookup that precedes CAS (`timeline_commit_execution.py:603-605`). The integer `expected_version` should stay a **document-tier** mechanism (`service.py:5503`) rather than being generalised.
4. **One pinned-input mechanism:** `DocumentPin {document_id, version, content_digest}` retained per accepted publication with a first-use race check (`timeline_commit_inputs.py:42-108`). This is the generic, domain-neutral way an extension's typed data enters a committed edit.
5. **One refusal value:** `{http_status, code, message, details{status, reason, base, current, conflicts[], code, path, hint, suggested_command}}` (`timeline_commit_types.py:100-102`), with the App's classification already depending only on `status`/`reason`/HTTP status (`app/src/integrations/runtime/client.ts:350-375`).
6. **One receipt + one event shape:** `MutationReceipt` (`timeline_commit_types.py:69`) and the `event.json` record (`contract/schemas/event.json`).
7. **Do not add a fifth noun.** The candidate vocabulary the investigation hypothesises ("resources", "operations") is already carried by (1) and (2); views, capabilities and packs are FI-3/FI-4/FI-6 subjects and are not needed to express a trim or a layer edit.

## 6. Keep / adapt / remove candidates and safe migration constraints

**Keep (already load-bearing and domain-neutral):**

- The canonical SQLite realm schema and its closed integrity whitelist (`canonical_schema.py`, `store.py:491-549`).
- The neutral Runtime with a **profile-gated** semantic provider: `--authoring-profile` default `neutral`, `TimelineCommitUnavailable` (`503`, `reason: runtime_unavailable`) when absent (`timeline_commit_provider.py:21-31`, `cli.py:67`), and the same gate pattern for clip render (`server.py:827-828`). This is the cleanest existing core/domain seam in the product and the direct subject of Plan 100 `NF-4`.
- The op envelope + `doc.patch` two-tier door (`edit-command.json:864-965`, `:2762-2995`).
- `DocumentPin` retention with first-use race detection.
- The conformance harness's shape (`conformance/second-client-core-v1.yaml`, `conformance/fake-second-product.ts:2` — "imports only the generated client"; forbidden symbols `[Astrid, astrid, pack, thread]`).

**Adapt:**

- **Single op encoder.** The App's ~3.6k-line capture-port family is a second implementation of the Agent handlers (trim shown twice, §3.5). Plan 18 phase B already owns the conversion; this lane adds only that the duplication is present at this pin and is the largest single source of drift risk on the write path.
- **Schema ownership.** Acknowledge two byte-identical copies today (`edit-command.json`; §1) and make the Agent-side pin real — or move to one copy — instead of relying on the Runtime's own `artifacts.json --check` lane. `runtime.lock.json` currently pins only `timeline-config.schema.json` plus the client and fixtures.
- **Op vocabulary.** Reconcile the 6 registry-only ops (§2) into the published op union, or make the union explicitly advisory in the schema description.

**Remove candidates (already removed, keep removed):**

- `PATCH /v1/timelines/{id}`, `POST /v1/timelines/{id}/replace-clip`, `POST …/replace-parent-media`, timeline-shaped project documents, and timeline document reads/CAS writes — all currently 410/refused with a named `replacement` (`service.py:465-473`, `server.py:1194-1198`, `:1264-1283`).
- `update_timeline`/`replace_timeline_clip` stub bodies (`service.py:1961-1965`) once no route can reach them.

**Safe migration constraints (observed, not proposed):**

- A canonical realm is **never** upgraded while opened or inspected; it must already match (`canonical_schema.py:1-6`). Any schema evolution is a separate migration path (`upgrade.py`, `v33_*`), so a new domain's storage cannot be "just added" by a pack.
- Every state-changing request carries an idempotency key and mutating resources expose an opaque version (`contract/README.md:42-43`), and the commit path additionally requires the `(revision, publication)` pair.
- Restore never replaces an existing realm; it verifies then atomically renames a new directory (`backup.py:1-8`).
- Unknown extension values must be preserved as opaque finite JSON (`edit-command.json:891`); the timeline schema deliberately keeps shot payloads open (`contract/README.md:21-22`: "The payload stays open so consumers can preserve opaque app extensions").
- Rolling back the semantic provider is not free: uninstalling it turns `commitTimeline` into a 503 for new requests while accepted history remains readable, because the provider is required for any non-replay commit (`service.py:3423-3432`).

## 7. Second-domain witness that can falsify a timeline-only abstraction

**Candidate (design only; not executed, not authorised):** a *layer document* domain — a raster/vector layer stack with nesting, z-order, per-layer masks and per-layer parameters — owned by an extension and stored through the existing generic mechanisms, with its own geometry units and its own inverse.

Required shape so the result is falsifiable:

| # | Witness requirement | Falsifies |
| --- | --- | --- |
| 1 | The domain's addresses never contain `parent/clip:`, `occurrence:`, `shot:`, `cut:`, `word:`, `beat:` (`edit-command.json:97-100`) | "the identity grammar is generic" |
| 2 | Composition is hierarchical/non-linear (a layer belongs to a group; order is a per-group list) rather than a single parallel-track timeline | "one flat ordered composition is enough" |
| 3 | Its geometry is pixel/unit-space with its own snapping, not seconds + `Fraction` frames (`units.py:51-155`), and it does not use six-decimal source seconds (`_trim_commands.py:78-95`) | "time rounding is a shared concern" |
| 4 | Its parameters are typed by a pack schema pinned per publication (`clip.set-params` + `DocumentPin`), and an unknown optional parameter round-trips untouched | "one op schema can carry every domain" |
| 5 | Its undo is an authored inverse over accepted records (`inverse.py:1`) rather than a snapshot | "history is timeline-specific" |
| 6 | Its renderer is independent of Remotion/timeline preview | "the renderer is the contract" |

**What the source already supports as a partial witness (so the witness is cheaper than it looks):** a non-video, pack-typed payload already rides the same envelope (`ElementRef`/`clip.set-element`, `clip.set-params`), with pack-declared kinds and a three-field renderability declaration (`effect|animation|transition`; `preview|browserExport|workerExport` — `timeline_commit_inputs.py:232-278`), and an existing live 3D authoring pack (`ag/astrid/packs/rendering/ui/threejs-live-editor/`). A dedicated canvas/layer domain would therefore test the *identity, composition and history* claims, which is exactly where a timeline-shaped model would leak.

**What would falsify the "small shared contract" preference instead (state honestly):** if the layer domain can only be expressed by (a) copying the occurrence/shot/parent-composition tables, (b) adding pack tables to the canonical schema, or (c) inventing its own commit/receipt/refusal shapes, then the envelope is not actually domain-neutral and Plan 100 should prefer per-domain operation families over one envelope.

## 8. Unresolved multi-resource semantics (explicitly named)

Named as unresolved; **no universal graph and no generic CRDT is claimed or required** by anything read here (nothing in `contract/schemas/` or `runtime_protocol/` implements or mentions one; the only merge notions are patch merge modes `fields`/`atomic`, `timeline_commit_types.py:73`).

1. **Cross-root atomicity inside one commit.** A batch may touch several shots/occurrences; the Runtime accepts one accepted closure and one receipt, but the source does not state what guarantees hold for a batch whose patches span roots — `merge: 'atomic'` is selected only when a `doc.patch` is present.
2. **Core ↔ pack atomicity.** A commit can bind a pack document pin and write timeline content in one accepted publication; nothing here makes a pack's *own* storage participate in that transaction, and Plan 57 explicitly leaves the choice open.
3. **Reference delete/backup semantics across owners.** `project_references`/`media_references`/`reference_links` use `ON DELETE CASCADE` and restricted roles (`canonical_schema.py:264-289`), while pack→core references are Plan 57's open ask; the timeline reference projection refuses media outside accepted custody (`timeline_commit_reference_projection.py:63`) but the deletion behaviour of a referenced pack object is not defined at this pin.
4. **No public document-change event cursor.** The App states it deliberately: *"Runtime has no public timeline-document event cursor yet. Until that contract exists, the consumer catches up through its canonical versioned read on a bounded cadence"* (`app/src/integrations/runtime/dataProvider.ts:134-139`). Three event streams exist (`events`, `timeline_events`, `shot_text_binding_events`) with no single subscription contract.
5. **Multi-writer sequencing.** Ordering relies on `project_sequences.next_seq` plus the durable idempotency row (`canonical_schema.py:295-297`, `:244-250`); there is no general transaction/queue owner for a second domain.
6. **Conformance coverage of the commit path.** The second-client fixture exercises health, handshake, project/object, catalog, capability/executor, task and settlement paths (`conformance/second-client-core-v1.yaml:9-44`); its own comment says the catalog responses deliberately omit timeline-projection revision fields and that legacy publication "is not exercised by this neutral actor" (`conformance/fake-second-product.ts:43-45`). There is therefore **no second-client witness for the trim/commit path** at this pin — a gap Plan 100 `NF-2` should close rather than assume.
7. **Cross-realm/cross-project sharing.** §3.6 shows a placement can cite an authenticated foreign source, but which authority owns the shared object's lifetime, retention and deletion is not settled by the source read here.

## 9. Evidence deficits

1. **Nothing was executed.** This record is a source read at the §1 SHAs. Proposed oracles, and why not run: (a) boot the Runtime with `--authoring-profile neutral` versus `astrid` and observe `503 not_ready` versus `200` on `POST /v1/projects/{p}/timelines/{t}/commit` — needs a running realm and a product test environment, outside the read-only gate; (b) run the neutral second-product actor (`conformance/fake-second-product.ts`) against a live Runtime — same reason; (c) run the agent commit-provider tests already named in the tree (for example `ag/tests/sdk/test_timeline_commit_provider_runtime.py`, `ag/tests/editing_conformance/`) — product tests are not authorised for this lane.
2. **Installed tuple unverified** (carried from [FI-1](fi-1.md) §4/§7). Oracle: on a machine running the installed build, compare resolved runtime/agent/app versions and `contract/` digests against `ag/runtime.lock.json`. Not run: no installed deployment on this read-only host.
3. **Pack-side write path partly unverified.** I could read the Runtime's validation of `astrid.project-pack/v1` documents and the app's prefetch of retained pack inputs (`retainedParamInputs.ts`), but I did not establish which component *creates* an admission (pack build/browser admission vs installer) — `runtime_protocol/service.py:6401-6462` (`pack_inventory`, `_project_pack_elements`) reads admissions; the writer is not in these three repositories at this pin. Oracle: trace `pack_inventory` callers and the pack admission writer in the installation path. Reason not run: out of this lane's stated scope (FI-6/Plan 41 own pack install), and the three-repository pin may not contain the writer.
4. **Plan 57's transactional claims are plan text.** Its "existing work" paragraph asserts the integrity report rejects unexpected tables and columns; I verified that in source (`store.py:491-549`, `:7301-7312`). Its proposed namespace/SQL mediation does not exist at this pin and is **not** asserted here.
5. **Plan 18 phase state is plan text.** "Phase A accepted in Release 17, phase B unscheduled, phase C (alternate view) optional/deferred" is read from `plans/18-timeline-editing/plan.md` at the dev pin; this record uses it only to attribute ownership, never as product evidence.
6. **No live multi-resource transaction was observed** (§8.1–§8.2). Oracle: a two-root batch with a crash injected between acceptance and response, checked against durable idempotency. Not run: read-only gate.
7. **No inference of GPU, platform or security support** from any source or CPU fixture result; a large file, many registries or multiple representations are clues, not defects.

## 10. Handoff

- **To the orchestrator:** `FI-2` completeness is §2 (state authority), §3 (operation authority and the core/domain seam), §4 (generic document vs pack-typed layer), §5 (the candidate smallest contract), §6 (keep/adapt/remove + migration constraints), §7 (the second-domain witness design) and §8 (the named unresolved semantics), with §9's deficits stated rather than papered over. One product source is unchanged from FI-1: the §1 SHAs.
- **To Plan 100 `NF-1`:** the contract draft may cite (i) the op envelope and its claim fields, (ii) the `(revision, publication)` base pair and idempotency-first lookup, (iii) the `DocumentPin` retention mechanism, and (iv) the refusal/receipt shapes — each with the exact files named above. The three carry-forward items are: the duplicated App/Agent write implementations, the two byte-identical `edit-command` copies with one-sided enforcement, and the absence of a second-client witness for the commit path.
- **To `FI-9`:** §7 is the witness design this lane owes; §8.6 is the specific conformance gap to fill before any second domain is declared proven.
- **To `FI-3`/`FI-4`/`FI-5`:** reuse §2 rather than re-deriving identities; the extension-persistence surface (`ProjectDocumentSurface`, `app/src/sdk/context.ts:103-110`) and the client-local operation transport (`operationHost.ts`) are the two app-side seams this lane touched least.

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.1 — the mounted trim path.** §3.1's table is the command-session / capture-port path, not the mounted resize gesture. The mounted chain at `857acedc` is `useClipResize.ts:377-395` → `useTimelineSave.ts:491` → `timelineLocalSaveHandoff.ts:573,707-730,1038-1059` (ownership + sibling checks, document-append route for ordinary trim) → `localSaveSession.ts:330-338,506-514` (guarded `doc.patch` through the durable outbox); the pinned-group trim is refused at `timelineLocalSaveHandoff.ts:707-710`. The frozen native capture exists but its use by the mounted gesture is not established, so the §3.5/§6 removal and parity claims describe the capture-port route only.
2. **R1.2 — the shared-shot boundary.** §3.6 traces `occurrence.place-shared` and historic-source validation, which is not the requested preview/authority/publication/inverse of a shared-shot second-use edit. A foreign-source placement is not shortening one use while preserving the other use and child source; the mounted App path refuses the pinned-group trim (`timelineLocalSaveHandoff.ts:707-710`) and `native_occurrence_shared.py:35-61` concerns accepted historical placement sources. The shared-shot preview/publication/inverse is marked **not established**, residual owned by Plan 136 with Plan 100 `NF-6`.
