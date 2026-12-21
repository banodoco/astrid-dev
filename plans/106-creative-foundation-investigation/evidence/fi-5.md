# FI-5 — Audit state ownership, session targeting and recovery

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-5` (route `X`, depends on `FI-1`). **Deliverable:** the state-ownership and lifecycle matrix for every load-bearing value (lane D's ten categories), the side-store removal/migration list, the target-session/client trace for open/bind/arrange/focus with mount acknowledgement, stale/disconnected/headless and human-conflict behaviour, the reconnect/live-swap failure cases, and what Plans 35/36/46/63/76 already own.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, product test, build, GPU, paid provider or migration was performed. Every path, symbol and line range below was **re-resolved against the §1 SHAs**, not against the 26 November 2026 planning observation in [investigation.md](../investigation.md) (which named `cc1d48f0…` for the App). Snapshot bytes were re-verified against the pins by digest (§1).

## 1. Pinned tuple and read locations

| Repository | Ref | Commit | Read here from |
| --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `/tmp/fi5/snap/rt` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | `/tmp/fi5/snap/ag` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | `/tmp/fi5/snap/app` |
| `banodoco/astrid-dev` | `main` | read at the worktree branch | write worktree `/tmp/wt-fi5` |

The App/Agent/Runtime SHAs are the §1 tuple of [FI-1](fi-1.md) and are unchanged. All findings below are findings about the **R18-era product**, which is the correct subject for an R19 read-only trace ([FI-1 §1](fi-1.md)).

Snapshot integrity: `md5` of the local snapshot equals `md5` of `raw.githubusercontent.com/<repo>/<sha>/<path>` for `astrid-app/src/shared/settings/settingsStore.ts`, `astrid-app/src/tools/video-editor/runtime/extensionSettingsBacking.ts`, `astrid-agent/astrid/core/user_choices.py`, `astrid-agent/astrid/core/compute_profile.py`, `astrid-runtime/runtime_protocol/canonical_schema.py`, `astrid-runtime/runtime_protocol/service.py`. Line numbers below are therefore at the pin.

## 2. The three real homes (and the fourth shadow)

Everything lane D classifies resolves to **four** physical mechanisms, not ten:

| # | Mechanism | Owner | Key / path form | Where |
| --- | --- | --- | --- | --- |
| M1 | Runtime per-user app-state (one value per key, `expected_version`) | Runtime | `ui.panes`, `ui.timeline.<id>`, `ext.<extension>` | `astrid-runtime/runtime_protocol/canonical_schema.py:179` (`user_app_state`), read/write `runtime_protocol/service.py:5061,5069` |
| M2 | Browser-local IndexedDB / localStorage | the tab | `astrid.timeline-drafts`, `astrid.sync-ledger`, `astrid.command-outbox`, `astrid.ext-state.*`, `astrid.extension-state`, `astrid:previewPlayback`, … | app `src/tools/video-editor/**`, `src/shared/settings/settingsStore.ts:53` |
| M3 | Runtime realm database + CAS + support directory | Runtime | `realm.sqlite3`, `objects/sha256/aa/rest`, `discovery.json`, `credentials/<actor>.token` | `astrid-runtime/runtime_protocol/platform.py:51-65`, `runtime_protocol/daemon.py:117,196` |
| M4 | `~/.astrid` plain files (agent + runtime dotfiles) | the human / the agent | `astrid.env`, `skills.json`, `compute-profiles/*.json`, `astrid/<profile>/pack-sources.json`, `runpod/<acct>/claim.json` | `astrid-agent/astrid/core/compute_profile.py:3-8`, `astrid/skills/state.py:3-4`, `astrid/core/pack/source_setup.py:159` |

The App's settings store is the **single adapter** over M1+M2 and is explicit about it: one record per group, group loads once (again on focus or Runtime connect), writes are debounced per group with `expected_version`, a 409 re-reads and lays only the changed fields on top, a localStorage snapshot per group covers first paint and an unreachable Runtime, and a declaration's legacy key is imported once then removed (`src/shared/settings/settingsStore.ts:1-12`, `:52-53`; `src/shared/settings/instance.ts:18-33`). The counterpart on the Agent side is the same discipline: `user_state.APP_STATE_MAX_BYTES = 16 * 1024` and `KEY_PATTERN = [a-z0-9][a-z0-9._-]{0,63}` (`astrid-agent/astrid/core/user_state.py:16-17`).

**The fourth shadow is the extension-state surface.** Four independent implementations exist in the App for "extension metadata (enablement, overrides, settings, events, lock)":

1. `src/tools/video-editor/runtime/extensionStateRepositoryProvider.ts:7-17` — provider-backed, reserved Runtime keys `astrid.ext.state.enablement|overrides|settings|events|lock|packs`.
2. `src/tools/video-editor/runtime/extensionStateRepositoryIndexedDB.ts:18-33` — DB `astrid.extension-state`, seven stores including `bundle-content`.
3. `src/tools/video-editor/runtime/browserLocalPersistenceStore.ts:1-36` — localStorage mirror `astrid.ext-state.{userId}.{timelineId}` plus one authoritative IndexedDB full snapshot per scope.
4. `src/tools/video-editor/runtime/extensionSettingsBacking.ts:7-18` — the `ext.<id>` Runtime group, with a one-time import of `astrid.ext.<id>.*` localStorage keys.

Only #3 is wired into the product: the Runtime `DataProvider` does **not** implement `createExtensionPersistenceService` (grep of `src/integrations/runtime/dataProvider.ts` for `extensionPersistence` returns nothing; `src/tools/video-editor/data/DataProvider.ts:551` declares it optional), and the only production caller of a repository factory is `createBrowserLocalExtensionPersistenceService` (`browserLocalPersistenceStore.ts:560`) reached through `createCachedExtensionPersistenceService` (`extensionPersistenceCache.ts:1202`). `extensionStateRepositoryProvider.ts:436` and the IndexedDB variant are unwired alternates. **So the same fact ("is extension X enabled") can be stored in four places and only one is authoritative today.**

The rename migration makes the exposure concrete rather than theoretical: it copies 12 browser keys/stores from the old `reigh.*` names, but deliberately **skips extension state and proposal data, extension ids embedded in keys or values, the dev-disable list, the transcript-lane preference and Cache Storage** (`src/migrations/astridRenameBrowserMigration.ts:1-11`). Extension enablement and settings therefore do **not** survive the origin rename in the migrated copy — and because browser storage is origin-scoped, "this copier cannot reach data from another origin" (`:4-5`) is the same limit that makes any purely browser-local extension state non-portable.

**R1.8 correction — implementation #4 is live Runtime settings backing, not another enablement store.** §2 treats #4 as one more enablement store and says only #3 is wired. At `857acedc` the App wires **two** of the four mechanisms, with different responsibilities:

- `src/tools/video-editor/runtime/extensionContextFactory.ts:21,277` uses `createRuntimeSettingsBacking`, and `extensionSettingsBacking.ts:6-34` implements **individual settings** over per-extension Runtime `ext.<id>` groups (#4 — live Runtime backing).
- `browserLocalPersistenceStore.ts:4-10,413-417,487-504` **separately commits full scoped snapshots** in IndexedDB and maintains a localStorage fallback mirror (#3 — authoritative local snapshot + fallback).

Only #1 (`extensionStateRepositoryProvider`) and #2 (`extensionStateRepositoryIndexedDB`) are unused repository variants. #4 is therefore **not** a second enablement store: it is the Runtime settings backing, already acknowledged here in §3.10 (`ext.<id>`) and in FI-6 §3.2. The four mechanisms are **not four redundant authorities for one fact**, and the FI-10 F-8 / L-17 / L-18 first-paint demotion proof cannot rest on that count — it must account for the full scoped snapshot, the proposals path and the fallback mirror (R1.8).

## 3. State-ownership and lifecycle matrix

Categories are lane D's, verbatim. "Version" is the concurrency token; "Replication" is how a second client/machine learns of a change.

### 3.1 Authoritative creative resource

| Value | Owner | Lifetime | Version | Replication / invalidation | Backup / recovery | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Timeline document, revisions, events, commit history | Runtime | forever | `revisionId`/`publicationId` heads; `command_idempotency` | Runtime is the only writer; clients re-read a canonical basis each save | `timeline_recovery.inventory()` export; full realm recovery image + `astrid-runtime upgrade --recover` (`runtime_protocol/timeline_recovery.py:20-60`) | `runtime_protocol/canonical_schema.py:64`+, `timeline_recovery.py` |
| Project + timeline records, assets, generations | Runtime | forever | row `version`; `expected_version` on writes | Queries + `timelines-updated` realtime event | CAS manifest + authenticated backup key (`runtime_protocol/backup.py:195,265,497`) | `runtime_protocol/canonical_schema.py:64,155`; `runtime_protocol/store.py:2002-2046` |
| Media bytes (CAS objects) | Runtime | until GC | content digest `sha256` | by digest; verified on read | `cas_manifest` + `verify_cas_manifest` | `runtime_protocol/cas.py:24`+, `backup.py:265,292` |
| Extension bundle bytes | browser-local only | until cleared | bundle digest | **none** — not in the Runtime, so never replicated | none found | `extensionStateRepositoryProvider.ts:6-8` (explicit: bytes stay in IndexedDB) |

### 3.2 Saved workspace / layout / binding

| Value | Owner | Lifetime | Version | Replication / invalidation | Backup / recovery | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Pane layout (`panes.tasks.locked`, `expandedHalf`, `runtimeHistoryPinned`) | Runtime per user | forever | group version | group re-read on focus / Runtime connect | Runtime record | `src/shared/settings/declarations.ts:13,22,31,34` |
| Per-timeline editor layout (`ui.timeline.<id>`: scale, active tab, right panel, lanes) | Runtime per user | forever | group version | debounced put with `expected_version`, 409 merge | Runtime record | `src/tools/video-editor/settings/useEditorSettings.ts:16-22`; `src/tools/video-editor/hooks/useEditorPreferences.ts:66-101` |
| Selected project / last-opened slug | **browser** | until cleared | none | none | none; recoverable from URL | `src/shared/contexts/projectSelectionStore.ts:6`; `src/tools/video-editor/pages/VideoEditorPage.tsx:106` |
| Task-pane/diagnostics/selected-session UI | browser | until cleared | none | none | none | `src/shared/hooks/usePersistentState.ts`, `src/shared/state/panesStore.ts` |

Reading: the App already **split layout into two owners with the same user-visible meaning** — declared settings live in the Runtime (`ui.*`), undeclared keys silently fall back to `{ group: 'device', device: true }` (`src/shared/settings/defineSetting.ts:80`, `src/shared/hooks/usePersistentState.ts:22-36`). A caller that renames a key from declared to undeclared moves the value from machine-safe to machine-local with no error.

### 3.3 User preference

| Value | Owner | Lifetime | Version | Replication | Backup / recovery | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Theme hour (mirrored to `theme-hour` for the boot script) | Runtime per user | forever | group version | Runtime; `mirrorKey` local mirror | Runtime record | `src/shared/settings/declarations.ts:90-96` |
| Disabled built-in extensions / agent new-chat choice / per-agent thought visibility | Runtime per user | forever | group version | Runtime; legacy `astrid.*` keys imported once | Runtime record | `src/shared/settings/declarations.ts:49-70` |
| Skill opt-outs | Runtime per user (`agent.choices`, `astrid.agent-choices.v1`) with `~/.local/state/astrid/skills.json` mirror | forever | mirror **digest** decides direction (`file-newer` / `runtime-newer`) | `push_skills` after the file's local mirror is saved | file left intact for rollback | `astrid-agent/astrid/core/user_choices.py:10-12,82-141`; `astrid/skills/state.py:3-4` |
| Compute profiles | Runtime (`agent.compute-profiles`, `astrid.compute-profiles.v1`); legacy `~/.astrid/compute-profiles/*.json` imported once | forever | import-once receipt | Runtime; env `ASTRID_COMPUTE_PROFILE` selects at run time | file left intact | `astrid-agent/astrid/core/compute_profile.py:1-18,31-38` |
| Prompt-preference inclusion | env `ASTRID_PREFERENCES_IN_PROMPT=0` | session | — | none | — | `astrid-agent/astrid/agent_context.py:56` |

### 3.4 Per-device bootstrap

| Value | Owner | Lifetime | Replication | Source |
| --- | --- | --- | --- | --- |
| "Runtime was reachable before" (`astrid.runtime.connectedBefore`) | browser | until cleared | none; read by onboarding | `src/integrations/runtime/RuntimeConnectionProvider.tsx:55`; `src/app/onboarding/welcomeProgress.ts:11,53` |
| "Runtime is Pinokio-managed" (`astrid.runtime.managedByPinokio`) | browser | until cleared | none | `RuntimeConnectionProvider.tsx:56` |
| Auto-connect request + entry (`astrid.runtime.autoConnect`, `astrid.runtime.autoConnectEntry`) | browser | until cleared | none | `src/integrations/runtime/autoConnectRequest.ts:8-9` |
| Preload reload guard (`astrid:preload-reloaded`) | browser session | one reload | none | `src/app/main.tsx:52` |
| Entry preference (`astrid:prefers-app`) | browser | until cleared | none | `src/app/entryClassification.ts:33` |
| Device-typed settings (`theme-include-environment`, `device.*`, `astrid.setting.<id>`) | browser | until cleared | none | `src/shared/settings/declarations.ts:101-104`; `defineSetting.ts:80` |
| Effective project selection | Runtime (`project_selections`, scope `workspace`/`user`) | forever | Runtime | `runtime_protocol/canonical_schema.py:290`; `runtime_protocol/store.py:2005-2046` |
| Browser rename migration (`reigh.*` → `astrid.*`: 5 localStorage keys, 3 prefixes, 1 local-media store, 3 IndexedDB databases, plus completion marker `astrid.rename-migration.v1`) | browser | until cleared; source names a 30-day removal window | none; **extension state/proposal data, embedded extension ids, the dev-disable list, transcript-lane preference and Cache Storage are explicitly excluded** | `src/migrations/astridRenameBrowserMigration.ts:1-37` |

### 3.5 Per-client transient focus / playback / selection

| Value | Owner | Lifetime | Notes | Source |
| --- | --- | --- | --- | --- |
| Preview volume + mute | browser (`astrid:previewPlayback`) | until cleared | intentionally device-remembered; never touches audio levels or export | `src/tools/video-editor/components/PreviewPanel/previewPlaybackPreferences.ts:1-24,78-90` |
| Preview playback **rate** | browser memory | session | deliberately not persisted | same file, `:9-10,23` |
| Viewport + playhead | provider-local store | mount | rAF-coalesced, created per host | `src/tools/video-editor/lib/timeline-overlay-stores.ts:389-421` |
| Timeline availability `mounted` | provider-local store | mount | `MOUNTED`/`UNMOUNTED` frozen singletons | `src/tools/video-editor/hooks/timelineStore.ts:42-55,109,468-472` |
| Task realtime mirror | browser memory (scoped by project) | session | `resetScope`/`resetAll` | `src/shared/state/realtimeStore.ts:1-40` |
| Selection / shots / overlay stack | browser memory | session | — | `src/shared/state/selectionStore.ts`, `timelineShotsStore.ts`, `overlayStack.ts` |
| Editor tour state | browser memory | session | — | `src/shared/state/editorTourStore.ts` |
| Agent session control (writer/follower, `activeRequestId`) | chat bridge | session | the only "who is driving" token found | `src/integrations/astrid/acpSessionControl.ts:1-7` |

### 3.6 Durable pending outbox / draft

| Value | Owner | Lifetime | Version | Recovery | Source |
| --- | --- | --- | --- | --- | --- |
| Commit outbox (`astrid.command-outbox` / store `owners`) | browser, one **fresh durable owner per editor** (no cached/sessionStorage owner) | until acknowledged | per-intent ULID + `basis`; exclusive claim via `navigator.locks`, `ifAvailable: true` | declines a new edit ("Outbox is already claimed") rather than merging | `src/tools/video-editor/commands/commitOutbox.ts:117-126,143-159,201-207` |
| Local save session | browser | until acknowledged | state machine `saved|dirty|saving|retry|conflict|blocked|recovery|error` | `LocalSaveDeclined` when earlier retained saves are unresolved; `recoverableOwners[]` + optional `skipRetainedOwners` | `src/tools/video-editor/commands/localSaveSession.ts:18-68` |
| One-slot timeline draft (`astrid.timeline-drafts`) | browser | until an **acknowledged save receipt** | compare-and-delete fence on `ownerId` | "deliberately NOT an outbox: no ULIDs, no ordering, no automatic replay" — offers Retry / Save as copy | `src/tools/video-editor/data/timelineDraftIndexedDb.ts:1-45` |
| Save handoff (`capture`/`flush`/`writeRecoveryDraft`) | browser, owned by the shell | session | — | durable draft must be `isTimelineDraftDurableForReload()` before reload | `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:36-45`; `src/tools/video-editor/hooks/useEditorBrowserDefaults.ts:1-24` |
| Sync ledger (`astrid.sync-ledger`: bookmarks + keep-both artifacts) | browser | until reconciled | per `timeline_id` + spoke (`local`/`app`) | keep-both artifacts preserved | `src/tools/video-editor/data/syncLedgerIndexedDb.ts:1-41` |
| Media import progress (`astrid.runtime.media-import.v1:`) | browser | until import completes | — | — | `src/integrations/runtime/dataProvider.ts:1753` |
| Pending adds to editor (`astrid:videoEditor:pendingAdds`) | browser | until consumed | — | — | `src/domains/media-lightbox/hooks/addToVideoEditorConstants.ts:6` |
| Transcript draft (`astrid:transcript-draft:<projectId>:<id>`) | browser | until saved | — | — | `src/tools/video-editor/lib/project-transcript-host.ts:276` |

### 3.7 Cache

| Value | Owner | Lifetime | Invalidation | Source |
| --- | --- | --- | --- | --- |
| Runtime objects (CAS) | Runtime | until GC | digest | `runtime_protocol/cas.py:24`+ |
| Runtime in-process document/record caches (`document_schema_cache_*`, `selected_record_cache_*`) | Runtime process | one process lifetime | eviction counters exposed; no on-disk cache directory exists | `runtime_protocol/_timeline_reopen_diagnostics.py:11-14` |
| App query cache (React Query) | browser memory | session | invalidated by `timelines-updated` | `src/tools/video-editor/hooks/useTimelineRealtime.ts:28-43` |
| Extension persistence cache (`extensionPersistenceCache`) | browser | session | fail-closed on corrupt snapshot | `extensionPersistenceCache.ts:1202` |
| Admitted element bundles (digest-verified ESM) | Runtime serves, browser caches | session | digest mismatch refuses import | `src/tools/video-editor/runtime/admittedElementLoader.ts:1-18` |
| Perf diagnostics (`astrid:perf-diagnostics`) | browser | until cleared | manual | `src/tools/video-editor/lib/perf-diagnostics.ts:5` |
| Realtime event payload cache | browser memory | session | `RealtimeEventProcessor` | `src/shared/realtime/RealtimeEventProcessor.ts:408` |

### 3.8 Secret

| Value | Owner | Lifetime | Form | Source |
| --- | --- | --- | --- | --- |
| Runtime actor credentials | Runtime | until rotated | `<support>/credentials/<actor>.token` + `.json` + `.commit`, owner-only, non-symlink, three-file generation with commit marker written last | `runtime_protocol/daemon.py:196`; `runtime_protocol/auth.py:16-65,105-127` |
| Product/Hosted door credential | Runtime | until rotated | holds the scoped product credential; the door authenticates **by credential, never by Origin** | `runtime_protocol/door.py:1-16` |
| Chat service endpoint + token | agent/chat service | until restart | `<support>/chat.json`, read on every chat request | `runtime_protocol/door.py:17-24` |
| Scalar API keys | the human | until rotated | `~/.astrid/astrid.env` / `ASTRID_ENV_FILE`, `0600` | `astrid-agent/docs/reference/credentials.md:3-13` |
| Compute-profile credentials | **names only** | profile lifetime | env-var **names**, resolved at execution | `astrid-agent/astrid/core/compute_profile.py:1-18` |
| Browser credentials | none found | — | no browser-stored secret found in the traced surfaces | evidence deficit, §8 |

### 3.9 Receipt

| Value | Owner | Lifetime | Bound | Source |
| --- | --- | --- | --- | --- |
| One-time legacy imports (`state-imports`) | Runtime | forever | `MAX_RECEIPTS = 64`, then refuses | `astrid-agent/astrid/core/user_state_import.py:12-13,49-69` |
| Command idempotency receipts (`command_idempotency`; `app_state.update`, `project.create`, …) | Runtime | forever | per `(aggregate_id, idempotency_key, request_hash)` | `runtime_protocol/service.py:5069`+; `runtime_protocol/store.py` `_record_command_receipt` |
| Task-request idempotency keys | Runtime | forever | `astrid.runtime.task.<action>.<projectId>.<taskId>.v<version>.<revision>` | `src/features/tasks/components/TasksPane/hooks/useRuntimeTasks.ts:142` |
| Save receipts (acknowledged write clears the draft) | Runtime → browser | forever | compare-and-delete on `ownerId` | `timelineDraftIndexedDb.ts:29-45` |
| Backup manifest + handoff digests | Runtime | forever | authenticated MAC over manifest | `runtime_protocol/backup.py:131-147,247-265` |

### 3.10 Runtime-owned documents and app-state (the canonical set)

| Key | Schema/table | Writer(s) | Source |
| --- | --- | --- | --- |
| `ui.panes` | `user_app_state` | App settings store | `settingsStore.ts:7,31`; `canonical_schema.py:179` |
| `ui.timeline.<id>` | `user_app_state` | App settings store | `useEditorSettings.ts:16` |
| `ext.<id>` | `user_app_state` | App settings store (extension backing) | `extensionSettingsBacking.ts:7-18` |
| `agent.choices` (`astrid.agent-choices.v1`) | `user_app_state` | Agent skills | `user_choices.py:10-11` |
| `agent.compute-profiles` (`astrid.compute-profiles.v1`) | `user_app_state` | Agent compute profile | `compute_profile.py:31-32` |
| `state-imports` | `user_app_state` | Both, import-once receipts | `user_state_import.py:12` |
| `grants.*` | reserved — Runtime rejects App writes (`GRANT_KEY_PREFIX`) | grant ledger only | `runtime_protocol/service.py:5070-5072` |
| `project_selections`, `projects`, `user_preferences` | realm tables | Runtime | `runtime_protocol/canonical_schema.py:64,174,290` |

Reading: the App and the Agent write the **same table** (`user_app_state`) through two different code paths (`SettingsStore` / `user_state`+`user_state_import`). The Runtime enforces one row per `(actor_id, key)` with `expected_version` and a 16 KiB ceiling (`service.py:5069-5082`; `user_state.py:16`), but nothing arbitrates **which client** produced a value.

## 4. Target session / client trace — open / bind / arrange / focus

Lane D asks for an *explicit* target session/client. The pins give four distinct verbs with **four different target notions**, and only one of them is a session id.

| Verb | Target the code actually uses | Acknowledgement | Source |
| --- | --- | --- | --- |
| **open existing** | project id / timeline id, from URL, then `localStorage['lastSelectedProjectId']`, then Runtime `current_project` | none — a read either returns a canonical basis or fails | `src/shared/hooks/projects/useProjectSelection.ts:51,81,116`; `src/shared/contexts/projectSelectionStore.ts:6-20`; `runtime_protocol/store.py:2044` |
| **bind (mount)** | the editor provider's own React tree | `timelineStore.availability.mounted` + `hasProvider` gate every read; `hookedTimeline()` exists precisely so no unmounted consumer can reach data | `src/tools/video-editor/hooks/timelineStore.ts:42-55,219` |
| **arrange** | an in-process **operation binding** (single `current`), not a session | `RuntimeOperationHost.bind()` retires the previous binding; a stale call throws `'Runtime operation retired; exact request outcome may be unknown'` | `src/integrations/runtime/operationHost.ts:52-116,221-248` |
| **focus / drive a chat session** | `connection_id` + `session_id` + `mode: ensure \| ensure_main \| new`, with `expected_revision` | `AcpSessionControl { role: 'writer' \| 'follower', active: true, activeRequestId }` | `src/integrations/astrid/acpRoutes.ts:97-166`; `src/integrations/astrid/acpSessionControl.ts:1-7` |

Three consequences worth naming:

1. **Open-existing is target-less by construction.** Because "last project" lives in `localStorage` and the Runtime selection is per actor, two tabs of the same browser on the same machine share the *session-scoped* `lastSelectedProjectId` key and can silently disagree with the Runtime's `current_project` (§3.2 row 3). There is no session token in the open path.
2. **There is no "session" for the timeline at all.** Cross-client invalidation is a *broadcast*, not a directed message: a `timelines-updated` realtime event invalidates the query cache for **every** subscriber whose `timelineId` matches (`useTimelineRealtime.ts:28-43`; `src/shared/realtime/types.ts:146,233`). The only directed session identity present is the chat/ACP one.
3. **Mount acknowledgement is real but local.** `mounted` is a provider-local boolean; there is no ack back to the Runtime or the agent that says "the component you opened is live". The nearest thing is the extension activation transaction, which keeps imperative registrations invisible until synchronous activation succeeds (`extensionActivationTransaction.ts:10-19,68-85`).

### 4.1 The four verbs lane D asks to distinguish

| Verb | Meaning in the pins | Session target | Source |
| --- | --- | --- | --- |
| **open existing** | read a canonical basis and adopt it (`prepareDisplay(...).adopt()`) | none | `localSaveSession.ts:63-64` |
| **create resource** | Runtime `POST /v1/projects`, `POST /v1/projects/<id>/timelines`, `POST /v1/tasks` with an idempotency key | none | `runtime_protocol/server.py:668,1057,1460`; `runtime_protocol/service.py:1645-1671`; `store.py:1985-2000` |
| **run capability** | Runtime `POST /v1/tasks` with `head.{revisionId,publicationId}`, `readClosure`, `ownerRef`, `createdIds`, `autoApprove: true` | an executor id + `runtime_epoch`, with `readiness` and `last_seen_at` | `commitOutbox.ts:187-199`; `runtime_protocol/store.py:498,4419,4712` |
| **activate new code** | Runtime admits compiled ESM by digest; the App fetches verified bytes and imports them | none (digest is the identity) | `admittedElementLoader.ts:1-18` |

### 4.2 Stale / disconnected / headless, and human conflict

| Situation | Observed behaviour | Source |
| --- | --- | --- |
| Runtime unreachable | `RuntimeConnectionProvider` probes `/v1/health` then `/v1/realm`; two unanswered readings show install/start help, or the `refused` card when a `no-cors` follow-up shows something answered; **background probes leave the current panel in place** (the editor is not unmounted) | `src/integrations/runtime/RuntimeConnectionProvider.tsx:1-17` |
| Runtime stopped/restarted | a single `recoveryCard` gate; editors suppress their own technical failure messages while the card is up, and **retry the reads that failed during the stop** when the card clears — no click | `src/integrations/runtime/recoveryCard.ts:1-45` |
| Settings while disconnected | `SettingsStore({ connected: false })` sends nothing until the Runtime answers; reads come from the localStorage snapshot; changes wait. On navigation away, settings are flushed and acknowledged *before* navigating | `src/shared/settings/instance.ts:18-31`; `settingsStore.ts:35-45` |
| Stale operation | the binding self-retires on origin/base mismatch and on `401/403/410` or `>= 500` | `operationHost.ts:114-116,221` |
| Headless / no active editor | timeline reads are gated by `mounted && hasProvider !== false`; a caller that reaches an unmounted store is a programming error, not a silent empty read | `timelineStore.ts:42-55,219` |
| Headless agent edit | the Agent has **no** mount ack to wait on; its writes are `user_app_state`/realm writes, which do not require a mounted App | §3.10 |
| Two humans, one timeline | a second editor starts a **fresh durable owner**; the browser lock refuses the second claim (`'Outbox is already claimed'`); an edit authored on another chain is declined via `LocalSaveDeclined`; a diverged poll sets `isConflictExhausted` and the realtime hook opens a keep-local / discard-and-reload bar | `commitOutbox.ts:120-126,201-207`; `localSaveSession.ts:18-24`; `useTimelinePersistence.ts:441-483`; `useTimelineRealtime.ts:45-59` |
| Two clients, one resource write | Runtime `expected_version` / `expected_revision` mismatch → 409; the App re-reads and re-lays only its changed fields | `settingsStore.ts:5-6`; `service.py:5069-5082` |
| Two clients, one chat session | `AcpSessionControl` role `writer` vs `follower` with `activeRequestId` | `acpSessionControl.ts:1-7` |
| Recovery after crash | draft offers Retry / Save as copy; a **rejected** change can be exported; offline inspection is metadata-only and never evaluates an unverified document | `timelineDraftIndexedDb.ts:4-7`; `localSaveSession.ts:18-24`; `runtime_protocol/timeline_recovery.py:1,54-60` |
| Runtime-epoch change (restart) | executors carry `runtime_epoch` + `readiness`; readiness is `not_ready` until explicitly set, and claiming is impossible until an executor is `ready` **and** live | `store.py:498,4419-4447,4539` |

## 5. Side-store removal / migration list

Every row is a **browser-local shadow of a fact that has (or could have) a Runtime owner**. Removal order matters: lane D's rule — *never silently delete unsent edits or state just because another copy exists* — binds every row, and R4/R5 are the rows where the browser copy is the **only** copy of an unacknowledged edit (see §6, and §7 on Plan 63/18).

| # | Side store | Shadows | Disposition | Evidence the Runtime side exists |
| --- | --- | --- | --- | --- |
| R1 | `extensionStateRepositoryProvider` (`astrid.ext.state.*`) | M1 `ext.<id>` | **delete the unwired provider variant**; keep one repository | unwired: `createProviderBackedExtensionStateRepository` has no non-test caller |
| R2 | `extensionStateRepositoryIndexedDB` (`astrid.extension-state`) | M1 `ext.<id>` | **delete the unwired IndexedDB variant** | same |
| R3 | `browserLocalPersistenceStore` local **mirror** `astrid.ext-state.{userId}.{timelineId}` | M1 `ext.<id>` | keep only as first-paint snapshot (same rule as `astrid.settings.snapshot.v1:`), never as authority | `settingsStore.ts:52-53` mirrors this pattern already |
| R4 | `astrid.command-outbox` | nothing yet — Runtime has `command_idempotency` but no client-queue equivalent | **keep; name the gap** — this is a genuinely local durable queue | `commitOutbox.ts:117`; `canonical_schema.py` `command_idempotency` |
| R5 | `astrid.timeline-drafts` | the outbox | keep (one slot, not a queue) | `timelineDraftIndexedDb.ts:4-7` |
| R6 | `astrid.sync-ledger` | Runtime revision history | keep as a **reconciliation bookmark**, not a second document store | `syncLedgerIndexedDb.ts:8-26` |
| R7 | `lastSelectedProjectId` | Runtime `project_selections` | **migrate to the Runtime selection**, keep the local key only as a cold-start hint | `canonical_schema.py:290`; `store.py:2005` |
| R8 | `astrid:lastOpenedLocalProjectSlug` | `projects.slug` | same as R7 | `VideoEditorPage.tsx:106` |
| R9 | `astrid.runtime.media-import.v1:` | Runtime import receipts | collapse into the Runtime receipt once import is admitted | `dataProvider.ts:1753` |
| R10 | Legacy `reigh.*` keys | renamed `astrid.*` | already migrated once; the module names its own removal window ("30 days after deployment (F-WINDOW)") | `astridRenameBrowserMigration.ts:9,13-37` |
| R11 | `astrid:videoEditor:pendingAdds`, `astrid:transcript-draft:*`, `astrid:perf-diagnostics`, `astrid:prefers-app`, `astrid.runtime.*` bootstrap keys | per-device / transient | **keep** — they are correctly device-local | §3.4, §3.5 |
| R12 | `astrid:previewPlayback` | nothing | keep (device preference by design) | `previewPlaybackPreferences.ts:4-11` |

R3/R7/R8/R9 are the only rows that are true duplicates of Runtime facts; R1/R2 are dead code. R4/R5/R6/R11/R12 are legitimately browser-local and should be **named as such**, not migrated.

**R1.8 correction — the R1–R3 dispositions depend on the §2 correction.** R1/R2 stay unused repository variants (no non-test caller) and may be deleted. R3's demotion to "first-paint snapshot only" must **keep** the full scoped IndexedDB snapshot and the localStorage fallback mirror that `browserLocalPersistenceStore.ts:4-10,413-417,487-504` commits, and must name a source-backed recovery oracle for offline state, interrupted persistence and existing pending work; #4 (`extensionSettingsBacking`, live Runtime `ext.<id>` groups) is the settings owner, not a duplicate of R3.

## 6. Reconnect and live-swap failure cases

| Case | Failure mode at the pin | Owner |
| --- | --- | --- |
| Runtime restarts while an editor is open | binding retires on `>= 500`/`401/403/410`; the recovery card takes over; reads retry on clear | `operationHost.ts:221`; `recoveryCard.ts:30-45` |
| Runtime restarts mid-save | operation outcome is **explicitly unknown** — no automatic replay of an already-sent request | `operationHost.ts:52,114-116` |
| Live code swap while a component is mounted | staged registrations are invisible until commit; `suspend()`/`restore()`/`dispose()` exist, but arbitrary extension side effects **cannot be rolled back by the host** (stated in-source) | `extensionActivationTransaction.ts:10-19,76-85` |
| Bundle re-admitted under a new digest | the loaded module keeps running until the host disposes it; there is no digest-change subscription found | `admittedElementLoader.ts:1-18` |
| Second editor claims the same outbox | refused, not merged | `commitOutbox.ts:120-126` |
| Same-timeline divergence | conflict bar (keep local / discard and reload); `conflictExhausted` blocks the poll gate | `useTimelineRealtime.ts:45-59`; `useTimelinePersistence.ts:441-483` |
| Resource written from two clients | 409 on `expected_version`; App re-reads and re-lays changed fields | `settingsStore.ts:5-6` |
| Window navigates away with a pending save | flush + acknowledge **before** navigation; if it cannot flush, the durable draft is preserved for reload | `instance.ts:28-31`; `useEditorBrowserDefaults.ts:32-46` |
| Actor credential rotated | three-file generation; a crash leaves hashes that cannot authenticate as one generation; pre-marker format read once for upgrade | `auth.py:105-127` |
| Executor not live at claim time | claim refused until `readiness == 'ready'` **and** `_executor_live()`; recovery image + `astrid-runtime upgrade --recover` is the human path | `store.py:4539,4636`; `timeline_recovery.py:54-60` |

## 7. What Plans 35 / 36 / 46 / 63 / 76 already own

| Plan | Already owns | This lane's relationship |
| --- | --- | --- |
| **35** — one home for user state | "one home for user state"; user-file/env/project-file/cache classes; a **shrink-only ratchet** that keeps a baseline of side stores, and a stated rule that moving a store requires proof it is no longer the only copy | §5 R1-R3, R7-R10 are candidate **baseline shrink** entries, not new design |
| **36** — one credential path | every secret stored, granted and revoked through one path (`~/.astrid/credentials`, `credential.json`, control remote credential); settings documents and plaintext dotenv explicitly excluded | §3.8 rows 1-5 are the same path; no new credential store proposed |
| **46** — agent-workspace operations | agent open/bind/arrange/focus **is its subject**: "the same files, the same agent, inspectable, savable, placable, attach, resize, bind and restore operations"; "attach is the part that is genuinely open" (§7); "live-visible vs stale mount, one timeline id and one dominant domain; missing/failed component and disconnected client must not present success or corrupt saved layout"; "a headless agent can edit resources but cannot show an interface without an active target"; "the target session and active pane cannot blink" | §4 is an **input to** 46, not a competing design. 46 owns the fix; this lane records the target-less open path and the absent mount ack |
| **63** — dependable saving | save/accepted-save discipline: D6 "assume a single resolved saved state", Identity "(G1) recorded then saved, when the user and agent both finish", CC-4/CC-5 handoffs, the two-writer test (ET-6), "how fine the merge is in practice depends on how narrow each writer's patch paths are" | §3.6 rows 1-4 and §6 rows 5-7 are 63's. **The `LocalSaveDeclined` path in `localSaveSession.ts:18-24` explicitly says "Plan 18 CC-5 deletes the declines"** — so neither 63 nor this lane owns it; Plan 18 does |
| **76** — editing together | the two-writer test over a whole timeline; UC, NC, conflict/rollback cases; "the person sees who changed what within seconds"; `useTimelineRealtime` is its ET-2 subject | §4.2 rows 6-9 and §6 row 6 belong to 76; this lane confirms the mechanism is a broadcast (no directed session) |

**Not owned anywhere found:** (a) a *client/session identity* for the timeline (only chat/ACP has one); (b) a mount acknowledgement back to the Agent/Runtime; (c) the decision of which of R4/R5/R6 is the durable pending-edit owner.

## 8. Evidence deficits

1. **Installed tuple unverified.** This record reads source at the §1 SHAs, not a machine running the installed build. Oracle: on an installed deployment, read resolved versions and compare `contract/` digests against `astrid-agent/runtime.lock.json` (fi-1 §4). Not run: no installed deployment on this read-only host.
2. **Browser-stored secrets not exhaustively searched.** Grep found no secret in browser storage on the traced surfaces, but a whole-repo sweep for cookies/`sessionStorage` secrets was **not** performed. Stated as a deficit, not a claim: no browser credential is *confirmed absent*, only *not found in the traced paths*.
3. **Live-swap of an admitted bundle mid-mount not exercised.** The source states the host cannot roll back arbitrary extension side effects (`extensionActivationTransaction.ts:10-19`); whether a digest change while mounted is even reachable was not traced to a caller. `[INFERENCE]` the reachable path is dispose-then-reload only.
4. **`astrid-pack-host` and executor liveness** were read as code (`store.py:4539`), not observed on a live runtime; no runtime process was started (`$0`, read-only gate).
5. **Plan 35's ratchet baseline** (`scripts/reshape/baselines/user_state_side_stores.json`) was read as the ownership baseline in a prior session; the §5 dispositions are mine and have **not** been applied to that baseline. `[INFERENCE]` R1/R2/R10 are new entries; R3/R7/R8/R9 may already be listed.

## 9. Handoff

- **To `FI-9`:** §2's four mechanisms and §3's matrix are the state inputs; §4's "no session identity for the timeline" is the sharpest falsifiable claim against any proposed universal session/graph abstraction.
- **To `FI-2`/`FI-3`/`FI-4`:** §3.10 is the shared app-state key set; do not re-derive it. §2's fourth-shadow finding is the concrete duplicate-definition witness FI-4 asked for.
- **To Plan 46:** §4 is the target-session input. The two gaps it must close are the target-less open path (§4 point 1) and the missing mount ack (§4 point 3).
- **To Plan 100 `NF-1`:** §2's M1 record shape (one value per key, `expected_version`, 16 KiB ceiling) is the smallest app-state contract the pins already enforce.
- **To the orchestrator:** `FI-5` completeness is the matrix (§3), the session trace (§4), the side-store list (§5), the failure cases (§6), the ownership statement (§7) and the deficits (§8).

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.8 — extension settings and enablement counted as four authorities.** §2 said only #3 was wired and treated #4 as another enablement store. Corrected: `extensionContextFactory.ts:21,277` uses `createRuntimeSettingsBacking` and `extensionSettingsBacking.ts:6-34` implements individual settings over Runtime `ext.<id>` groups (#4, live Runtime backing); `browserLocalPersistenceStore.ts:4-10,413-417,487-504` commits full scoped IndexedDB snapshots and a fallback mirror (#3, authoritative local snapshot). Only #1/#2 are unused variants, so this is not four redundant authorities for one fact, and the F-8/L-17/L-18 demotion proof must preserve the full snapshot, proposals and fallback (oracle required for offline/interrupted state).
