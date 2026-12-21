# FI-9 — Design independent-tool and second-domain witness

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-9` (route `X`, depends on `FI-2`, `FI-3`, `FI-4`, `FI-5`, `FI-6`, `FI-7`, `FI-8`). **Deliverable:** one repeatable contributor-journey design built only from the merged lane evidence — the eight-journey independent-tool witness with its acceptance oracle, the public affordance it exercises, the private import or duplicate model it must not touch and the smallest discriminating probe for each; the non-video second-domain witness with its exact public surface and decisive falsifier; a reusable positive/negative corpus for Plan 100 `NF-2`/`NF-3`; the precise definition of every metric the brief names, with the baseline-vs-proposed comparison method; and an explicit statement of what remains unexecuted. It adds no probe authority, no second SDK, no second renderer and no second grant model.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only **synthesis** with **no authorization step**. `$0`. **This lane contacted no repository and executed nothing.** It reads [fi-1](fi-1.md) … [fi-8](fi-8.md), [tasks.md](../tasks.md) and [investigation.md](../investigation.md) on the dev worktree; every product path, symbol and SHA below is quoted from those files exactly as they recorded it, and no path is re-derived here. No product change, probe, build, product test, GPU, paid provider, hash computation or migration was performed. Nothing here is a run pin for product work; the product repositories stay read-only.

## 1 Pinned tuple and read locations

Copied verbatim from [fi-1](fi-1.md) §1 and [fi-8](fi-8.md) §1. FI-9 adds no read location of its own.

| Repository | Ref | Commit | Read method as recorded by the lanes |
| --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | raw + Contents API ([fi-8](fi-8.md) §1) |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | raw + Contents API ([fi-8](fi-8.md) §1) |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | raw + Contents API ([fi-8](fi-8.md) §1) |
| `banodoco/astrid-dev` | `main` | worktree HEAD (`origin/main`) | worktree ([fi-8](fi-8.md) §1) |
| Otto pin | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` | worktree ([fi-8](fi-8.md) §1) |
| `banodoco/pinokio` | — | **not readable from this host** (GET refused) | deficit ([fi-1](fi-1.md) §3, [fi-8](fi-8.md) §1) |

Two properties of the tuple decide how every claim in this file must be read:

- The three product SHAs are still the **Release 18 forward-merge heads**, so the witness below tests the R18-era product — the correct subject for an R19 read-only trace ([fi-1](fi-1.md) §1).
- The **installed pin is not the R19 tuple**: `public/install-manifest.json` at `857acedc` advertises `release: 17`, `agent.sha = 4bb39aa88ff51e25ed661cd4f963d134e6874b79`, `runtime.sha = 759fa41ed83e8004abd610966379a6e942902c29`, and both locks record `source_commit: 759fa41e...` ([fi-8](fi-8.md) §3.2). Candidate and shipped tuples therefore differ, which is a first-class input to §6's baseline comparison and §7's unproven list.

`FI-9` is a synthesis row: it re-uses the merged lane evidence and **contacts no repository**. Per-lane read locations (`/tmp/prod/*`, `/tmp/fi5/snap/*`, `/tmp/fi6/*`, `/home/ec2-user/wt-fi7`) differ between lanes but change no SHA or path, so they are not repeated here.

## 2 Synthesis — concepts and authority map

The eight lanes reduce to one small canonical set. The disposition column is the FI-10 ledger vocabulary (`keep / reuse / extract / replace / defer`); no row proposes a new store, renderer, registry or grant model.

| Concept (one fact) | Canonical site quoted by the lane | Lane | Disposition |
| --- | --- | --- | --- |
| Resource identity triple `{project_id, kind, id}` + per-`kind` address grammar | `contract/schemas/document.json:7,17-39`; `ScopedId`/`EntityRef`/`TargetKey` grammar `contract/schemas/edit-command.json:41-95` | [fi-2](fi-2.md) §2, §5.1 | **reuse** |
| Operation envelope `{schema_version, op, version, select, args}` + claim fields | `contract/schemas/edit-command.json:864-965`; validation `runtime_protocol/timeline_commit_validation.py:34-39,424-455` | [fi-2](fi-2.md) §5.2 | **reuse** |
| `doc.patch` as the second (untyped) tier through one door | `contract/schemas/edit-command.json:2762-2995` | [fi-2](fi-2.md) §5.2, §6 | **reuse** |
| Concurrency base `(base_revision_id, base_publication_id)` + idempotency lookup preceding CAS | `runtime_protocol/timeline_commit_types.py:78`; `runtime_protocol/timeline_commit_execution.py:603-605` | [fi-2](fi-2.md) §5.3 | **reuse** |
| Pinned extension input `DocumentPin{document_id, version, content_digest}` + first-use race check | `runtime_protocol/timeline_commit_types.py:47`; `runtime_protocol/timeline_commit_inputs.py:42-108` | [fi-2](fi-2.md) §5.4 | **reuse** |
| One refusal value (`status ∈ {conflict, refused, invalid}` + `base/current/conflicts[]/code/hint/suggested_command`) | `runtime_protocol/timeline_commit_types.py:100-102`; App classifier `src/integrations/runtime/client.ts:350-375` | [fi-2](fi-2.md) §5.5 | **reuse** |
| One receipt + one event shape | `MutationReceipt` `runtime_protocol/timeline_commit_types.py:69`; `contract/schemas/event.json:6-15` | [fi-2](fi-2.md) §5.6 | **reuse** |
| Profile-gated semantic provider (`--authoring-profile neutral\|astrid`) | `runtime_protocol/timeline_commit_provider.py:16-31`; `runtime_protocol/cli.py:67` | [fi-2](fi-2.md) §6 | **keep** (Plan 100 `NF-4` subject) |
| Pack declaration `pack.yaml` + `schemas/v3/pack.json` | `astrid/core/pack/schemas/v3/pack.json:6,221-557`; `astrid/core/pack/canonical.py:284,868` | [fi-4](fi-4.md) §2, §3 | **keep** |
| Cross-repo operation identity | App `toolId` `src/sdk/video/families/agentTools.ts:59` vs pack `actions.<local_id>` `schemas/v3/pack.json:221` — no join | [fi-4](fi-4.md) D-1 | **extract** (one qualified id) |
| `ToolResultFamily` vocabulary | four handwritten places (`agentTools.ts:127`, `agentToolContracts.ts:30`, schema enum, two partial UI sets) | [fi-4](fi-4.md) D-8 | **replace** (derive projections) |
| Action-id qualification rule | five re-inlinings (`canonical.py:284` + four) | [fi-4](fi-4.md) D-3 | **replace** (one qualifier) |
| View-mount contribution kind | **absent**: 22 kinds / 12 slots, no `view` (`contributionKinds.ts:17-54`; `TimelineEditorShellReservedSlots.tsx:4-8`) | [fi-3](fi-3.md) §3, §10 | **extract** |
| Public SDK packaging | `@astrid/editor-sdk` is a tsconfig alias to `src/sdk/index.ts` (`tsconfig.json:15`) | [fi-3](fi-3.md) §2 | **extract** (Plan 100 `NF-1`/`NF-5`) |
| Portable read hooks | `src/tools/video-editor/browser/hooks.tsx` marked `@publicContract`, not re-exported | [fi-3](fi-3.md) §6, §10 | **extract** |
| Four state mechanisms M1–M4 | Runtime app-state / browser IndexedDB / realm+CAS / `~/.astrid` files | [fi-5](fi-5.md) §2 | **keep** |
| Extension-state fourth shadow | four implementations, only `browserLocalPersistenceStore` wired | [fi-5](fi-5.md) §2, §5 R1–R3 | **replace** (delete R1/R2, demote R3 to first-paint mirror) |
| Browser shadows of Runtime facts | `lastSelectedProjectId`, `astrid:lastOpenedLocalProjectSlug`, media-import keys | [fi-5](fi-5.md) §5 R7–R9 | **replace** (migrate to Runtime selection/receipts) |
| Timeline client/session identity; mount acknowledgement | both **absent** (only chat/ACP has a session; `mounted` is provider-local) | [fi-5](fi-5.md) §4, §7 | **defer** (Plan 46) |
| Trust statement (same realm; `permission_enforcement: disclosure_only`) | `docs/extensions/trust-and-security.md:49-58,104`; `validate.py:121-125` | [fi-6](fi-6.md) §2.1, §3.2 | **keep** as the honest statement; enforcement **defer** to Plans 15/123 |
| Artifact-identity triad `PIN` / `.group.json` / `.build/definitions.json` | `identity.py:103-139`; `transaction.py:55-71,1718-1731` | [fi-6](fi-6.md) §3.1 | **reuse** |
| Per-artifact worker digests + `ProcessIdentity.argv_digest` | `runtime_protocol/local_worker.py:62-131` | [fi-6](fi-6.md) §3.3a | **reuse** |
| Runtime grant ledger | `runtime_protocol/service.py:5163-5308` — no HTTP route, no production caller | [fi-6](fi-6.md) §3.2, §4.4 | **defer** (wire or drop; do not re-derive) |
| Media identity `sha256:<64hex>` CAS object id | `runtime_protocol/cas.py:31-245`; `service.py:686` | [fi-7](fi-7.md) §7 | **reuse** |
| Composition package pin | `@banodoco/timeline-composition` `0.0.19` (`astrid/core/rendering/_remotion_package.py:7-20`) | [fi-7](fi-7.md) §3 | **reuse** |
| Frame algebra (half-open frames, rational fps) | `astrid/core/rendering/contracts.py:253-267,328-332` | [fi-7](fi-7.md) §2, §13 | **reuse** |
| Provenance v2 sidecar + request digest | `astrid/core/rendering/provenance.py:28-47,310-350` | [fi-7](fi-7.md) §2 | **reuse** |
| Three clock owners (composition frame / scene source+world seconds / ffmpeg sequential) | `runtime.ts:39-43,62-73`; `threejs/run.py:305-306`; `ffmpeg/support.py:1402` | [fi-7](fi-7.md) §8 | **keep** (no common clock) |
| Two-language live-scene validator | `runtime.ts` vs `shared/live_scenes/package.py:50-108` | [fi-7](fi-7.md) §9 | **keep**, flagged duplication |
| Install policy, transaction, rollback | `astrid/installer/{cli,core,installation,launcher,service}.py`; `public/install:52-84` | [fi-8](fi-8.md) §2.1–§2.2, §8 | **retain** (one installer, one rollback) |
| Contract manifest + generated clients | `contract/artifacts.json`; both `runtime.lock.json` files | [fi-8](fi-8.md) §3.1, §8 | **reuse** |
| Platform primitives | `runtime_protocol/platform.py:1-300`; `astrid_runtime/paths.py:60-84` | [fi-8](fi-8.md) §4, §7, §8 | **reuse**; move the Agent's two module-scope imports behind the verified-host-launch allow-list |
| Process custody | `RuntimeBoundary` method set (`astrid_runtime/runtime_boundary.py:1-300`; `bootstrap.py:1-300`) | [fi-8](fi-8.md) §2.4, §8 | **retain** as the only custody contract |
| Worker placement (local vs remote) | `--worker-profile` on one launch path (`runtime_protocol/cli.py:1-143`); TTL-bounded activation record | [fi-8](fi-8.md) §6.1–§6.2, §8 | **reuse** (placement stays a flag/record) |
| External pack grants | `runtime_protocol/external_pack_sources.py:1-63`, `grants.json` | [fi-8](fi-8.md) §6.4, §8 | **move** four underscore names to one public accessor; retain the single grant path |
| Pinokio ownership | unreadable (`banodoco/pinokio` GET refused) | [fi-8](fi-8.md) §12.1 | **defer** |
| Installed pin vs R19 tuple | `public/install-manifest.json:1-10` at `857acedc` names release 17 | [fi-8](fi-8.md) §3.2 | **defer** to the R19 lane brief |

**Authority boundaries distilled (unchanged by this file).** Workspace authority is the product credential checked at the door, **never `Origin`**; the actor set is closed, with `NON_PRODUCT_ACTORS = {owner, astrid-pack-host}` ([fi-8](fi-8.md) §2.3, §6.4). A scoped worker is a distinct actor (`WORKER_ACTOR = "astrid-pack-host"` + `WORKER_SCOPES`) so a worker that loses its activation cannot borrow workspace authority ([fi-8](fi-8.md) §6.4). Grants are per-collection and per-task from exactly one production path ([fi-8](fi-8.md) §6.4). Timeline writes are host-mediated and namespace-scoped to the extension id ([fi-6](fi-6.md) §2.1). The App owns no storage — "the generated WorkspaceClient is the only IO authority" ([fi-2](fi-2.md) §3.1). Media identity is minted once by the Runtime CAS ([fi-7](fi-7.md) §7). Custody is the `RuntimeBoundary` protocol ([fi-8](fi-8.md) §2.4). Per [fi-2](fi-2.md) §5.7 the hypothesised noun set is already carried by the resource identity and the operation envelope; each table row above needs a real caller before it becomes an abstraction, and none of these rows is a fifth noun.

**Reduced vocabulary this map asserts (four nouns).** *Resource* is the `{project_id, kind, id}` triple with a per-`kind` address grammar; *operation* is the envelope plus its typed and `doc.patch` tiers; *view* is a contribution mounted into a region (`slot`/`panel`), with a view-mount kind still to be **extracted**; *pack / capability* is `pack.yaml` with its `actions`/`ui`/`rendering` projections. Everything else the lanes found is either a projection of one of these (registries, locks, generated clients, family-maturity tables) or a domain rule riding on one of them (occurrence/shot identity, `MediaSelection`, the reference family, the ffmpeg structural rules). [fi-2](fi-2.md) §5.7 is the rule this file follows: require a real caller for each abstraction and add no fifth noun.

## 3 Independent-tool witness design

Expands the eight-row journey table in [investigation.md](../investigation.md) §FI-9 (lines 92–101). The investigator knows the product; the independent author must **not** be coached around a failing API ([investigation.md](../investigation.md) §FI-9). Each journey below is a *specification*: oracle, public affordance, the private import or duplicate model it must not touch, and one bounded probe. **No probe was executed.**

Four forbidden families recur across the journeys, so they are named once here. **F1 — the private App host internals:** `src/tools/video-editor/contexts/VideoEditorRuntimeContext.tsx`, `hooks/timelineStore.ts`, `shared/state/{panesStore,selectionStore}.ts`, `shared/contexts/AgentChatContext.tsx`, `runtime/extensionSurface.ts`'s private `DataProvider`, and `runtime/admitted-elements.ts`'s module-level singleton ([fi-3](fi-3.md) §5–§6). **F2 — the Agent→Runtime private seam:** the eight importer rows in [fi-8](fi-8.md) §4 (`platform_helpers.py`, `guards.py`, `boot_manifest.py`, `action_cli.py`, `pack/{cli_manage,discovery}.py`, the installer modules, `worker_staging.py`). **F3 — a second implementation of an existing fact:** the App capture ports vs the Agent handlers ([fi-2](fi-2.md) §3.5), the two byte-identical `edit-command` copies ([fi-2](fi-2.md) §1), the four `ToolResultFamily` sites ([fi-4](fi-4.md) D-8), the four extension-state implementations ([fi-5](fi-5.md) §2), the two-language live-scene validator ([fi-7](fi-7.md) §9). **F4 — a second store, renderer, installer or grant model:** explicitly prohibited by [fi-8](fi-8.md) §10.5 and [fi-6](fi-6.md) §3.4.

### 3.1 Discover and open an existing resource

- **Acceptance oracle** ([investigation.md](../investigation.md) §FI-9 row 1): stable project/resource ID, correct active view, an *actual mount acknowledgement*, no private imports, no duplicate project model.
- **Public affordance:** `ProjectDocumentSurface` (`src/sdk/context.ts:103-110`) and `ctx.creative.timeline` (`context.ts:129`) ([fi-2](fi-2.md) §4.1; [fi-3](fi-3.md) §4); the open path is project id → `localStorage['lastSelectedProjectId']` → Runtime `current_project` ([fi-5](fi-5.md) §4).
- **Must not touch:** the private `DataProvider` (`VideoEditorRenderContext.provider`, `extensionSurface.ts:70`) ([fi-3](fi-3.md) §5); `lastSelectedProjectId` / `astrid:lastOpenedLocalProjectSlug` as a second project model ([fi-5](fi-5.md) §5 R7–R8).
- **Smallest discriminating probe (specification):** open the same project in two tabs of one browser and read `GET /v1/projects/selection` alongside each tab's `localStorage['lastSelectedProjectId']`. Falsifies "open is target-addressed": the open path carries **no session token**, so the two tabs can silently disagree with the Runtime selection ([fi-5](fi-5.md) §4 point 1); the mount acknowledgement is the provider-local `timelineStore.availability.mounted` boolean and is never reported back ([fi-5](fi-5.md) §4 point 3).

### 3.2 Extend an existing view and create a whole React tool

- **Acceptance oracle** (row 2): public pack/SDK only; a supported typed action visible to **both** a human and an external agent, with a declared permission/effect.
- **Public affordance:** manifest contribution kinds (`manifest.ts:61-73,172-193`), `ctx.ui.registerRenderer` (`src/sdk/ui.ts:116-129`), `ctx.commands.registerCommand` (`context.ts:285`), `ctx.agentTools` ([fi-3](fi-3.md) §4, §9); pack side: `actions.<local_id>` projected to the agent index and MCP `invoke` ([fi-4](fi-4.md) §4, §6).
- **Must not touch:** the `CustomTwoPaneVideoEditorExample.tsx` pattern — it imports **10 private `@/tools/video-editor/*` modules** ([fi-3](fi-3.md) §11); the generic `agentToolId?: string` pointer that overlaps the typed `toolId` ([fi-4](fi-4.md) D-2); any second declaration surface.
- **Smallest discriminating probe (specification):** install the [fi-4](fi-4.md) §8 minimal pack (`hello/pack.yaml`, one Python action) and run `astrid action run hello.echo --value x`, then read the agent index and the MCP `invoke` tool. Falsifies "one declaration serves both callers": the App `toolId` and the pack action id share **no join** ([fi-4](fi-4.md) D-1), so a tool that is invocable from the App need not be discoverable to an agent and vice versa.

### 3.3 Apply a real edit or task

- **Acceptance oracle** (row 3): the same authority, receipt, event, revision, undo and readback as the default path; invalid/stale/unauthorized input is rejected.
- **Public affordance:** `ctx.creative.timeline` (`TimelineOps`, `context.ts:129`) → `POST /v1/projects/{p}/timelines/{t}/commit` (`commitSession.ts:218-237`), typed refusal `status ∈ {conflict, refused, invalid}` ([fi-2](fi-2.md) §3.1, §3.3, §5.5); undo is an ordinary command (`dataProvider.ts:800-829`, `op: 'timeline.inverse'`).
- **Must not touch:** the App's ~3.6k-line capture-port family — a second implementation of the Agent handlers (`clipTrimCapture.ts:99-222` vs `_trim_commands.py:15-107`) ([fi-2](fi-2.md) §3.5, §6); `edit-command.json`'s op union vs the registry's 34 entries with 6 registry-only ops ([fi-2](fi-2.md) §2).
- **Smallest discriminating probe (specification):** submit one commit with a stale `base_publication_id` and one with an off-namespace `patch.source`. Expect the App's `stale_head → conflict` classification ([fi-2](fi-2.md) §3.3) and the namespace refusal ([fi-6](fi-6.md) §2.1). Falsifies "the extension path has default-path authority" if any check exists only in App code — the Runtime validates the **envelope against installed artifacts**, not op semantics, and reads `args` as opaque finite JSON ([fi-2](fi-2.md) §3.3, §5.2).

### 3.4 Swap view and return to default

- **Acceptance oracle** (row 4): same data, history, in-flight state and compatible layout; no migration and no special privilege.
- **Public affordance:** **none at this pin.** The contribution vocabulary is 22 kinds / 12 slots with **no `view`, `body`, `timeline` or stage-replacing slot**; `codePanel`/`writingPanel`/`stagePanel` are inert placeholders ([fi-3](fi-3.md) §3). The only precedent is the unrouted `CustomTwoPaneVideoEditorExample.tsx` ([fi-3](fi-3.md) §11).
- **Must not touch:** the shell's private state/context/ui imports — `panesStore`, `selectionStore`, `AgentChatContext`, `timelineStore`, `useKeyboardShortcuts`, `useTimelineRealtime` ([fi-3](fi-3.md) §6); `admitted-elements.ts`'s module-level singleton ([fi-3](fi-3.md) §6).
- **Smallest discriminating probe (specification):** `grep -n "view\|TimelineEditor" src/sdk/index.ts` and `grep -rn "CustomTwoPaneVideoEditorExample" src/app/routes.tsx` at `857acedc`. Expect zero hits; the journey is therefore **not satisfiable through the public SDK**, and the smallest missing affordance is the view-mount contribution kind ([fi-3](fi-3.md) §10, §15). The swap must also not move a value between owners: declared settings live in the Runtime (`ui.timeline.<id>`), undeclared keys silently fall back to device-local with no error ([fi-5](fi-5.md) §3.2).

### 3.5 Change tool source while in use

- **Acceptance oracle** (row 5): a verified revision and either a live update or an explicit refusal; a bad build/mount retains the last working state; old render pins are unchanged.
- **Public affordance:** `astrid packs add \| update \| rollback` ([fi-6](fi-6.md) §3.1), the Runtime inventory (`GET /api/runtime/packs/inventory`), and the App's digest-equality admission plus staged activation ([fi-6](fi-6.md) §2.3, §2.2).
- **Must not touch:** a second extension manager or grant model; the private `extensionLoader` internals; the `runtime.lock.json` vendor pin re-checked in an installed tree ([fi-6](fi-6.md) §4.2).
- **Smallest discriminating probe (specification):** [fi-6](fi-6.md) §3.5 P1 (append one byte to an installed pack → the pack is excluded by name in `discovery.json.refusals[].reason`; if it was *selected*, the whole launch is refused), P2 (edit `.build/definitions.json` → `installed pack definitions record differs from its admission digest`), P6 (symlinked collection → `import materialization contains a symlink`). For render pins, [fi-7](fi-7.md) §12 probes 1–3 (`project_element_binding_missing`; `unexpected version`). Falsifies "a live update is atomic": `extensionLifecycle.ts:596-626` rolls back **only registrations made through staged services**, and "a failed evaluation cannot be undone" ([fi-6](fi-6.md) §2.2).

### 3.6 Reuse on a second workspace or route

- **Acceptance oracle** (row 6): same pack identity/artifact and declared deps; a qualified local/hosted path; no core rebuild or bespoke glue; no private data upload.
- **Public affordance:** the pack artifact identity (`PIN`'s 6 fields + `pack-tree-v1` digest, `identity.py:103-139`) and the hosted/local route split (`connection.ts`, `runtimeProxy.ts`, `astrid-local-connector.ts`) ([fi-6](fi-6.md) §2.3; [fi-8](fi-8.md) §6.3).
- **Must not touch:** a second installer, runtime or credential store ([fi-8](fi-8.md) §10.5); the hosted build must stay local — `package.json:21` runs `check-no-remote-hosts.mjs dist` ([fi-8](fi-8.md) §6.3).
- **Smallest discriminating probe (specification):** install the same pack into a second realm and compare `PIN.digest` (`pack-tree-v1`) — equal digests are the identity claim; then run the hosted gate `node scripts/quality/check-no-remote-hosts.mjs dist` ([fi-8](fi-8.md) §6.3). Falsifies "reuse needs bespoke glue" if any step differs beyond the declared `worker_profile`/route flag; the worker profile is host-supplied and validated for absolute, symlink-free paths ([fi-8](fi-8.md) §6.1; [fi-6](fi-6.md) §3.3a).

### 3.7 Try a different domain

- **Acceptance oracle** (row 7): independent operation and view with **no timeline-shaped data and no video-only public imports**, and explicit domain semantics.
- **Public affordance:** `ProjectDocumentSurface` for opaque content, and `clip.set-element`/`clip.set-params` with `ElementRef` + `DocumentPin` for typed pack payloads ([fi-2](fi-2.md) §4.1, §4.2, §5.4).
- **Must not touch:** the SDK barrel's ~40 unconditional video *value* re-exports (`src/sdk/index.ts:115-248`) ([fi-3](fi-3.md) §2); `MediaSelection`'s `generation_id`/`variant_id`/`catalog_digest` ([fi-2](fi-2.md) §2); the occurrence/shot/cut/word/beat address grammar (`edit-command.json:97-100`) ([fi-2](fi-2.md) §7 item 1).
- **Smallest discriminating probe (specification):** `grep -n "parent/clip:\|occurrence:\|shot:\|cut:\|word:\|beat:" <domain sources>` = 0 **and** the domain's only SDK import is a non-video subpath. A non-empty result falsifies "the identity grammar and the SDK surface are generic" and triggers §4's per-domain fallback.

### 3.8 Failure and scope

- **Acceptance oracle** (row 8): a broken dependency, a disconnected or wrong session, a denied grant, an incompatible version and an absent optional service each produce a **truthful** outcome with no data loss.
- **Public affordance:** the typed refusal and recovery surfaces — `recoveryCard.ts:1-45`, `operationHost.ts:221` self-retirement, `RuntimeConnectionProvider.tsx:1-17`, and the door refusals `503 runtime_unavailable` / `runtime_identity_mismatch` / `acp_unavailable` ([fi-5](fi-5.md) §4.2; [fi-8](fi-8.md) §2.3).
- **Must not touch:** a silent fallback, a suppressed error, or a repaired product path — the brief requires recording "the smallest missing public affordance and how to reproduce it instead of repairing product" ([investigation.md](../investigation.md) §FI-9).
- **Smallest discriminating probe (specification):** run the §5 corpus and assert the exact refusal string per case, plus assert no loss of an unacknowledged edit — the outbox declines a new edit with `'Outbox is already claimed'` rather than merging, and a diverged poll raises the keep-local/discard bar ([fi-5](fi-5.md) §3.6, §4.2). Falsifies "every failure is truthful" where a failure has no public affordance: the commit path returns `503 runtime_unavailable` under `--authoring-profile neutral` ([fi-2](fi-2.md) §6), and uninstalling the provider makes every non-replay commit a 503 while accepted history stays readable ([fi-2](fi-2.md) §6).

## 4 Second-domain witness

The witness is [fi-2](fi-2.md) §7's **layer document domain**: a raster/vector layer stack with nesting, z-order, per-layer masks and per-layer parameters, owned by an extension, stored through the existing generic mechanisms, with its own geometry units and its own inverse. It exists to prove that no timeline-shaped public import is *forced* on a non-video resource.

**The exact public surface it may use** (nothing else):

| Surface | What it provides | Source |
| --- | --- | --- |
| `ProjectDocumentSurface` | `list / get / create / update(id, content, expectedVersion) / onChange` over opaque, integer-versioned content | `src/sdk/context.ts:103-110` ([fi-2](fi-2.md) §4.1) |
| Operation envelope + `doc.patch` tier | one door, two tiers; `args` is opaque finite JSON | `edit-command.json:864-965`, `:2762-2995` ([fi-2](fi-2.md) §5.2) |
| `ElementRef{packId, id, kind, revision}` via `clip.set-element` / `clip.set-params` | typed, pack-owned payload with `schema_source` pin and `placement` | `edit-command.json:735-820` ([fi-2](fi-2.md) §4.2) |
| `DocumentPin{document_id, version, content_digest}` retention + first-use race check | the generic way a typed input enters a committed edit | `timeline_commit_inputs.py:42-108` ([fi-2](fi-2.md) §5.4) |
| `ctx.creative.timeline` (`TimelineOps`) | host-mediated writes scoped to the extension namespace | `context.ts:129`; `extensionContextFactory.ts:190-215` ([fi-3](fi-3.md) §4; [fi-6](fi-6.md) §2.1) |
| `ctx.ui.registerRenderer(renderId, renderer)` | the only UI surface a context exposes | `src/sdk/ui.ts:116-129` ([fi-3](fi-3.md) §4) |
| Refusal + receipt shapes | truthful failure and durable acknowledgement | `timeline_commit_types.py:69,100-102` ([fi-2](fi-2.md) §5.5–§5.6) |
| Runtime CAS `sha256:` object id | media identity, if the domain has any media | `runtime_protocol/cas.py:31-245` ([fi-7](fi-7.md) §7) |

**What it must not use:** `MediaSelection`'s generation/variant fields ([fi-2](fi-2.md) §2); the occurrence/shot/parent-composition tables and their address grammar ([fi-2](fi-2.md) §2); the timeline reference projection ([fi-2](fi-2.md) §2, §4.2); Remotion or the timeline preview as its renderer ([fi-2](fi-2.md) §7 item 6; [fi-7](fi-7.md) §9).

**The falsifiable shape** (from [fi-2](fi-2.md) §7, verbatim intent):

| # | Witness requirement | Falsifies |
| --- | --- | --- |
| 1 | Its addresses never contain `parent/clip:`, `occurrence:`, `shot:`, `cut:`, `word:`, `beat:` | "the identity grammar is generic" |
| 2 | Composition is hierarchical/non-linear (a layer belongs to a group; order is a per-group list), not one flat ordered composition | "one flat ordered composition is enough" |
| 3 | Its geometry is pixel/unit space with its own snapping — not seconds + `Fraction` frames and not six-decimal source seconds | "time rounding is a shared concern" |
| 4 | Its parameters are typed by a pack schema pinned per publication, and an unknown optional parameter round-trips untouched | "one op schema can carry every domain" |
| 5 | Its undo is an authored inverse over accepted records, not a snapshot | "history is timeline-specific" |
| 6 | Its renderer is independent of Remotion/timeline preview | "the renderer is the contract" |

**The decisive falsifier.** If the layer domain can only be expressed by (a) copying the occurrence/shot/parent-composition tables, (b) adding pack tables to the canonical schema, or (c) inventing its own commit/receipt/refusal shapes, then the envelope is **not** domain-neutral and Plan 100 should prefer per-domain operation families over one envelope ([fi-2](fi-2.md) §7). Supporting facts that make the negative case sharp: a canonical realm is never upgraded while opened or inspected ([fi-2](fi-2.md) §6), the op envelope is validated against installed artifacts while `args` stays opaque ([fi-2](fi-2.md) §5.2), and `REQUIRED_SCHEMA_COLUMNS` is a closed whitelist that refuses `unexpected_tables` ([fi-2](fi-2.md) §4.2).

**Partial witness already in the source (so the witness is cheaper than it looks):** a non-video, pack-typed payload already rides the same envelope (`ElementRef` / `clip.set-element` / `clip.set-params`) with pack-declared kinds and a three-field renderability declaration (`effect|animation|transition`; `preview|browserExport|workerExport`) ([fi-2](fi-2.md) §7), and a live 3D authoring pack exists (`astrid/packs/rendering/ui/threejs-live-editor/`, [fi-2](fi-2.md) §4.2; [fi-7](fi-7.md) §5). What remains genuinely untested is identity, composition and history — exactly where a timeline-shaped model leaks.

**Honest limits.** No non-video *view* precedent exists at this pin, so the witness's view half is a gap statement, not a source citation ([fi-3](fi-3.md) §11, §14); and there is **no second-client witness for the trim/commit path** — the conformance fixture exercises health, handshake, project/object, catalog, capability/executor, task and settlement paths only ([fi-2](fi-2.md) §8.6). The §5 corpus is the artefact that closes the latter.

## 5 Behavioral and negative corpus for Plan 100 NF-2/NF-3

Every row is a `(fixture, exact input, expected truthful outcome, evidence)` tuple. `NF-2` consumes the **positive/reference** rows (behaviour a neutral second client must reproduce); `NF-3` consumes the **negative** rows (planted faults that must fail truthfully). Each row is a specification; none was executed.

| # | Case | Exact input (specification) | Expected truthful outcome | Evidence | NF |
| --- | --- | --- | --- | --- | --- |
| C-1 | Planted stale edit | Commit with a `base_publication_id` older than head | `status: conflict` / `stale_head`; `base`, `current`, `conflicts[]` populated; App classifies to `conflict` | [fi-2](fi-2.md) §3.3, §5.5 | NF-3 |
| C-2 | Duplicate / replayed edit | Re-send an identical request under the same idempotency key | The durable idempotency lookup **precedes** any CAS comparison and returns the recorded result; no second mutation | [fi-2](fi-2.md) §3.3, §5.3 | NF-2 |
| C-3 | Unauthorized edit | Request the commit/asset route without the product credential (or as a non-holder) | Door refusal; the actor set is closed and `Origin` is never the authority | [fi-8](fi-8.md) §2.3, §6.4 | NF-3 |
| C-4 | Off-namespace extension write | `patch.source` / `app.update` / `project-data.write` target ≠ the extension id | Host namespace refusal (authorization-in-depth for the host-mediated surface only) | [fi-6](fi-6.md) §2.1 | NF-3 |
| C-5 | Disconnected session | Kill/stop the Runtime with an editor open, then navigate | `recoveryCard` gate; editors suppress their own technical failures; **reads that failed during the stop retry when the card clears**; settings wait rather than write | [fi-5](fi-5.md) §4.2 | NF-2 |
| C-6 | Denied / revoked grant | `approve_grant("pack", "x", digest, k)` → `revoke_grant` → `grant_status` → `approve_grant` again | `{"state": "revoked", "authorized": false, …}`; second approval raises `ConflictError("grant was revoked; re-approval is an explicit act")`; a stale export returns `{"applied": 0, "ignored_newer": 1}` | [fi-6](fi-6.md) §3.5 P9 | NF-3 |
| C-7 | Incompatible version | A pack with `schema_version ≠ 3`; a `worker-profile` with an extra field; `@banodoco/timeline-composition ≠ 0.0.19` | Quarantine / `ValidationError("worker profile contains unsupported fields: …")` / `unexpected version` | [fi-4](fi-4.md) §9; [fi-6](fi-6.md) §3.5 P14; [fi-7](fi-7.md) §12.3 | NF-3 |
| C-8 | Absent optional service | Boot with `--authoring-profile neutral` and commit; or reach the door with ACP absent | `503 runtime_unavailable` on commit while accepted history stays readable; door returns `503 acp_unavailable` | [fi-2](fi-2.md) §6; [fi-8](fi-8.md) §2.3 | NF-2 |
| C-9 | Bad build | A pack whose compile fails before admission | Never admitted — the Runtime lists only admitted refs, so the clip shows its placeholder with the recorded reason; nothing mounted | [fi-6](fi-6.md) §2.2 | NF-2 |
| C-10 | Bad module evaluation | Top-level throw in an admitted entry | `import()` rejects → `loader/module-import-failed`; the lease is released; **already-run side effects are not undone** | [fi-6](fi-6.md) §2.2 | NF-3 |
| C-11 | Bad mount | A contribution whose render throws | Contribution-scoped React boundary, compact fallback, bounded retry (default 3, ≥5 s apart) driven by a monotonic recovery key; the extension's own activator state is untouched | [fi-6](fi-6.md) §2.2 | NF-2 |
| C-12 | Tampered pack bytes | Append one byte to an installed pack file, or hand-edit `.build/definitions.json`, or symlink the collection | `discovery.json.refusals[].reason` (excluded by name, neighbours still launch); `definitions record differs from its admission digest`; `import materialization contains a symlink` | [fi-6](fi-6.md) §3.5 P1–P8 | NF-3 |
| C-13 | Second client writes the same resource | Two clients write one app-state/record key | 409 on `expected_version`; the App re-reads and re-lays **only** its changed fields | [fi-5](fi-5.md) §4.2 | NF-2 |
| C-14 | Live swap while mounted | Manifest identity changes under a mounted extension | Staged registrations are invisible until commit; rollback covers only staged services; arbitrary side effects cannot be rolled back | [fi-5](fi-5.md) §6; [fi-6](fi-6.md) §2.2 | NF-3 |
| C-15 | Media identity collision | Two assets sharing an `asset_id` but differing in `object_id` | Throws (`conflicts with object …`); the Runtime is the only media-identity authority | [fi-7](fi-7.md) §12.4, §7 | NF-3 |
| C-16 | Element revision mismatch | A clip whose `elementRef.revision` is not the admitted one | Runtime `project_element_binding_missing` (409); preview falls to `element_source_missing` placeholder | [fi-7](fi-7.md) §12.1 | NF-3 |
| C-17 | Wrapper / workspace tamper | `PUT /v1/app-state/user/grants.pack`; `list_grants(identity=None)` | `ValidationError("app-state keys starting with 'grants.' belong to the grant ledger")`; `AuthorizationError` | [fi-6](fi-6.md) §3.5 P10 | NF-3 |
| C-18 | Wrong asset/lease request | Fetch a wrong-digest asset, an unlisted path, or a lease for a non-current revision | 404 `pack bundle is not installed and admitted`; 404 `pack asset is not listed in the admitted manifest`; 404 `only an installed admitted revision can acquire a lease` | [fi-6](fi-6.md) §3.5 P11 | NF-3 |

**How NF-2/NF-3 consume the corpus.**

- Express every row in HTTP + DTO terms: the conformance actor `conformance/fake-second-product.ts:2` "imports only the generated client" and forbids the symbols `[Astrid, astrid, pack, thread]`, and the reference fixture is `conformance/second-client-core-v1.yaml` ([fi-2](fi-2.md) §6). A row that needs a Python import is not expressible in this harness and must be rewritten.
- NF-2 takes the reference rows (C-2, C-5, C-8, C-9, C-11, C-13) as the black-box behaviour a neutral client must reproduce **and** extends them to the commit path, which the fixture does not currently exercise ([fi-2](fi-2.md) §8.6).
- NF-3 takes the negative rows as planted-fault cases: each asserts one exact refusal string, never a generic failure. Rows C-3, C-6, C-7 and C-12 are the security-bearing ones and must not be relaxed to make a metric look better (§6).
- The corpus is the FI-10 item 6 deliverable ("reusable behavioral/negative corpus") that the decision pack cites; it is not itself a probe run ([investigation.md](../investigation.md) §FI-10 item 6).

## 6 Measurement definitions

The brief's metric list ([investigation.md](../investigation.md) §FI-9) is defined below so two reviewers at two SHAs produce the same number. **Baseline** is the journey as the lanes recorded it at the §1 pin; **proposed** is the same journey after Plan 100's `NF-1` dispositions in §2. All counting metrics are counted from a pinned source tree by the FI-4 §3–§6 declaration→projection map; the run-time metrics are measured only at Plan 85's venue and **no number is asserted in this file** ([fi-7](fi-7.md) §14.2).

| # | Metric | Precise definition | Baseline count method | Proposed comparison |
| --- | --- | --- | --- | --- |
| M-1 | Handwritten files needed for the actual tool | Distinct files under the tool's own directory (pack dir / extension dir) a contributor must create or edit, excluding build-emitted paths | `git ls-files <tool dir>` minus generated paths; the same fact implemented twice counts twice ([fi-2](fi-2.md) §3.5) | Count once per fact; report **tool-specific creative code separately from glue** ([investigation.md](../investigation.md) §FI-9) |
| M-2 | Duplicate declarations of the same fact | For one fact (id, version, input/output schema, permission/effect, documentation, handler, UI contribution, target/engine, lifecycle, dependency identity — the FI-4 inventory), the number of **authoritative** sites | From [fi-4](fi-4.md) §7: D-3 = 5 sites (action-id rule), D-8 = 4 (`ToolResultFamily`), D-1 = 2 across the seam, D-7 = 3 lifecycle vocabularies | 1 per fact; derivative indexes are **listed, not counted** ([fi-4](fi-4.md) §7 "retain-and-invalidate") |
| M-3 | Private imports | Import statements in the tool resolving outside the public SDK entry (`src/sdk/index.ts`) or the pack schema — i.e. any module a lane recorded as private | [fi-3](fi-3.md) §11: 10 private modules in the two-pane example; [fi-8](fi-8.md) §4: 8 importer rows crossing the Agent→Runtime seam | 0 for the tool; the seam rows move behind the verified-host-launch allow-list ([fi-8](fi-8.md) §4) |
| M-4 | Integration-only glue | Files/functions whose only job is adapting one transport to another — neither the tool's creative code nor a shared contract | The App's ~3.6k-line capture-port family ([fi-2](fi-2.md) §6); the delegated `agentToolAdapter.ts` placeholder ([fi-4](fi-4.md) §5) | Reported as its own line; **never merged into M-1** |
| M-5 | Concepts / API families learned | Distinct public nouns/unions the journey actually forces a contributor to touch: contribution kinds (22), manifest slots (12), `ExtensionContext` members, op-envelope fields, result families (7) | [fi-3](fi-3.md) §3–§4; [fi-2](fi-2.md) §5.2; [fi-4](fi-4.md) D-8 | The count is the union *touched*, not the total; totals-only counting is the vanity metric the brief forbids |
| M-6 | Core modifications | Files outside the tool's own directory the journey forces a contributor to edit | **Non-zero today**: the view swap needs an app-source `import` change ([fi-3](fi-3.md) §5, §15) | 0 — the view-mount kind of [fi-3](fi-3.md) §10 is the affordance that makes this 0 |
| M-7 | Separately maintained adapters | Adapter modules with their own lifecycle/expiry that reproduce another module's job | App capture ports ([fi-2](fi-2.md) §3.5); the two-language live-scene validator ([fi-7](fi-7.md) §9); four `ToolResultFamily` sites ([fi-4](fi-4.md) D-8); four extension-state implementations ([fi-5](fi-5.md) §2) | Each is generated from one canonical source or explicitly named the single owner |
| M-8 | Clean-build / activation / reload / rollback steps | Ordered steps to (a) build from a clean checkout, (b) activate, (c) reload in a running App, (d) roll back | Build = `astrid packs add` then `build_pack_assets` inside the transaction; activation = inventory admission + digest equality; reload = staged replacement; rollback = `rollback_group`/exchanged-out generation ([fi-6](fi-6.md) §2.2–§2.3, §3.1; [fi-8](fi-8.md) §10.3) | The same four steps; a proposal that introduces a fifth step fails this metric |
| M-9 | First-use time | Wall-clock from a clean state to the tool's first successful user-visible result (open → edit → accepted receipt → readback) | Not measured; all numbers deferred to Plan 85 ([fi-7](fi-7.md) §14.2) | Same definition, same venue, same fixture; reported as a baseline/proposed pair |
| M-10 | Interaction / commit latency where measured | Two distinct quantities: (a) gesture → local preview patch visible (the `TimelinePatch`/`projectClipTrimPreview` path); (b) `transmit` → accepted receipt, per idempotency key | (a) [fi-2](fi-2.md) §3.1; (b) [fi-2](fi-2.md) §3.1, §3.3. Preview is deliberately a different clock from commit ([fi-7](fi-7.md) §8) | Measured only at Plan 85's venue; no number asserted here |

**Comparison method.** (i) Both sides are counted from a pinned source tree at a named SHA by the same reviewer, using the FI-4 §3–§6 declaration→projection map as the fact inventory. (ii) Only **authoritative** declarations are counted; derivative indexes are listed with their regeneration/revocation contract ([fi-4](fi-4.md) §7). (iii) The run-time metrics (M-9, M-10) are compared only at Plan 85's venue, on one fixture, reported as a pair. (iv) **No LOC, file-count or performance threshold may be used as a reason to weaken security or behaviour** ([investigation.md](../investigation.md) §FI-9): a metric that improves only by removing a refusal — for example the `project_element_binding_missing` check ([fi-7](fi-7.md) §12.1) or the pack-source digest verification ([fi-6](fi-6.md) §3.1) — is a regression, not a win.

## 7 Run restrictions and unverified outcomes

**Nothing in this file was executed, and no probe specified in it was run.** This lane contacted no repository, started no Runtime, built no App and verified no file by hash. The probes in §3–§5 are *specifications*: an input, a route or command, and an observable oracle. A specification is not a result.

| # | Unproven outcome | Why it is unproven | Smallest next authorized probe |
| --- | --- | --- | --- |
| U-1 | Real contributor failure modes | No independent contributor or coding-agent session was run; the investigator-authored journeys are not a substitute ([investigation.md](../investigation.md) §FI-9; [fi-1](fi-1.md) §7) | Run §3.1–§3.2 in a fresh agent session given only the documented public pack/SDK interfaces and a pinned isolated workspace, recording the first public affordance that fails |
| U-2 | Actual latency (first-use, interaction, commit) | No number is asserted; [fi-7](fi-7.md) §14.2 defers all numbers to Plan 85 | Plan 85's measurement venue on the same fixture |
| U-3 | Pinokio ownership and the private-broker deficit | `banodoco/pinokio` refused the broker read ([fi-1](fi-1.md) §3; [fi-8](fi-8.md) §12.1) | Read the repository from a host whose broker selection includes it, or an owner-provided copy |
| U-4 | Installed deployment | Every byte here is source at a SHA; no installed tree was read ([fi-8](fi-8.md) §12.2) | On a machine running the installed build, compare resolved versions and `contract/` digests against `astrid-agent/runtime.lock.json` |
| U-5 | Installed pin vs R19 tuple | The release-17 drift is verified four ways but intent is unread ([fi-8](fi-8.md) §12.3) | The R19 lane brief plus `plans/124-release-17-qualification/plan.md` and `plans/146-deployment-pin-registry-and-dogfood-gate/plan.md` |
| U-6 | Second-domain (non-video) view | No non-video view precedent exists; §4's view half is a gap statement ([fi-3](fi-3.md) §11, §14) | After the view-mount kind lands, run the §4 witness as an SDK-only contributor |
| U-7 | Second-client commit witness | The conformance fixture does not exercise the trim/commit path ([fi-2](fi-2.md) §8.6) | Run `conformance/fake-second-product.ts` against a live Runtime over the commit route using the §5 corpus |
| U-8 | Runtime grant ledger reachability | No HTTP route and no production caller found ([fi-6](fi-6.md) §4.4) | Read `runtime_protocol/server.py` for a grants route, or confirm none is intended |
| U-9 | ACP handshake | `astrid/chat/{service.ts,service.mjs}` were pinned but not run ([fi-8](fi-8.md) §12.8) | One `service.mjs` handshake against a local door plus the App's ACP route test |
| U-10 | Two-language live-scene validator equivalence | Asserted from both files' existence, not diffed ([fi-7](fi-7.md) §14.6) | Diff `runtime.ts parsePackageBody` against `shared/live_scenes/package.py validate_package` |
| U-11 | Fixture-only claims | `[INFERENCE]` the App test-fixture digest set is carried by the fixture without its assertion sites read ([fi-4](fi-4.md) §11-3); the Plan 136 decoded results are test/fixture evidence, not installed behaviour ([fi-7](fi-7.md) §11) | Read the fixture assertion sites; run Plan 136's TF-1 on the frozen Linux venue |

Every probe above is bounded by the authorized proof limits: no product test, benchmark, tracked-product edit, assertion change, sealed-holdout opening, user-project access or arbitrary pack execution without a separately recorded run authorization ([fi-1](fi-1.md) §7). No probe may be satisfied by relaxing a refusal.

This row's restriction is therefore stronger than a lane's: FI-9 may not *authorize* a probe, only *specify* one. The specifications in §3–§5 are written so that a later run under the shared run contract can execute them unmodified, and so that a failing probe is recorded as "the smallest missing public affordance" rather than repaired in product ([investigation.md](../investigation.md) §FI-9). Any statement above that a product process, a build, a hash check or a repository read occurred would be false.

## 8 Hand-off

FI-9 completes the synthesis row of Plan 106: it distils [fi-2](fi-2.md)–[fi-8](fi-8.md) into one concept/authority map with a per-concept disposition (§2), turns the brief's eight-row journey table into a probe-level independent-tool specification (§3), designs the non-video layer-domain witness with its exact public surface and decisive falsifier (§4), packages the reusable positive/negative corpus for Plan 100's `NF-2`/`NF-3` (§5), defines every metric the brief names with an explicit baseline-vs-proposed method (§6), and states plainly that nothing was executed and what remains unproven (§7).

- **To `FI-10` (evidence pack):** §2 is the consolidation ledger's draft input (FI-10 item 4), §5 is the "reusable behavioral/negative corpus" it must publish (FI-10 item 6), §6 is the evidence baseline it must record, and §7 is the unproven list it must not paper over.
- **To Plan 100:** `NF-1` may fold in the §2 rows immediately, since they cite merged lane evidence and do not depend on this file. `NF-2`/`NF-3` may consume the accepted baseline — the §4 witness, the §5 corpus and the §6 definitions — **only after Plan 106's independent review and owner disposition** ([investigation.md](../investigation.md) §FI-10), and Plan 100 still has its own contract review RS1. `NF-1` stays non-blocking: no finding above waits on it, and the three carry-forward items from [fi-2](fi-2.md) §10 (duplicated App/Agent write implementations, two byte-identical `edit-command` copies with one-sided enforcement, no second-client commit witness) are `NF-1`/`NF-2` inputs rather than gates.
- **To the independent reviewer (row `R`):** the sharpest falsifiers to attack are §3.4 (the view-swap journey is unsatisfiable through the public SDK today), §4's decisive falsifier (if a layer domain needs copied tables, extra canonical tables, or its own commit/receipt shapes, the envelope is not domain-neutral), and §6's rule that no metric may improve by removing a refusal.
