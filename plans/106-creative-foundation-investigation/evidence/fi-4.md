# FI-4 — Trace contribution and operation discovery

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-4` (route `N`, depends on `FI-1`). **Deliverable:** the fact-level **declaration→projection map**, an **example minimal pack** using the actual current public format, the **duplicate-definition and drift inventory with owners**, the **minimal changes and deletion list**, one **canonical source per fact**, and the retained-and-invalidatable indexes. Plan 18 pack-op semantics and Plan 06 lifecycle are kept, not re-owned.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, product test, build, GPU, paid provider, hash computation or migration was performed. Every path, symbol and line range is **re-resolved against the §1 SHAs**, not the 26 November 2026 planning observation in [investigation.md](../investigation.md).

## 0. Answer to the lane-C question

**One fact, declared twice at the repository seam; within each repository, declared once and projected many times.**

- **Inside `astrid-agent`** the canonical source for every contribution and operation fact is a single per-pack `pack.yaml`, admitted by `astrid/core/pack/canonical.py` against `astrid/core/pack/schemas/v3/pack.json`. Every other artifact — the base `PackDefinition`, the agent index, `ExecutorDefinition`/`OrchestratorDefinition`, `definitions.json`, the capability-census lock, `cli-surface.json`, the generated `capabilities.md`, and the MCP tool/prompt definitions — is a **derivative projection with exactly one input** (§3–§4). No caller needs a handwritten adapter; every caller re-derives from the manifest, and the drift risk is the *re-derivation* (five separate re-inlinings of the action-id rule, §7).
- **Inside `astrid-app`** the canonical source is the extension manifest (`src/sdk/manifest.ts` + `src/sdk/video/families/{contributionKinds,agentTools}.ts`) with its JSON-Schema twin `config/contracts/astrid-extension.schema.json`; the registry, the invocation service/adapters and the family registries are projections (§5).
- **Across the seam** the *fact* "an agent tool exists" **is declared twice, in two languages, with no shared id authority.** The App mirrors the Python pack's **result shape** (`ToolResultFamily`), not its **tool ids**: the App `agentTool` contribution declares its own `toolId` (`src/sdk/video/families/agentTools.ts:59`) and the Python pack declares `actions.<local_id>` (`astrid/core/pack/schemas/v3/pack.json:221`). Nothing joins them (§7 D-1). This is the FI-4 finding with the largest consequence for Plan 100.

## 1. Pinned tuple and read locations

| Repository | Ref | Commit | Read here from |
| --- | --- | --- | --- |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | `/tmp/prod/ag` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | `/tmp/prod/app` |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `/tmp/prod/rt` |
| `banodoco/astrid-dev` | `main` | read at the worktree branch `records/19/plan-106-fi-4` | write worktree |

These are the [FI-1 §1](fi-1.md) SHAs and are unchanged. All findings are findings about the **R18-era product**, which is the correct subject for an R19 read-only trace ([FI-1 §1](fi-1.md)).

## 2. Two declaration authorities, and how they meet

| | Agent / Python authority | App / TS authority |
| --- | --- | --- |
| Canonical file | `<pack>/pack.yaml` | `src/sdk/manifest.ts` + `src/sdk/video/families/{contributionKinds,agentTools}.ts` |
| Schema | `astrid/core/pack/schemas/v3/pack.json` | `config/contracts/astrid-extension.schema.json` (header: *Runtime owns schema authority* — `src/integrations/runtime/contract-metadata.ts:1-3`) |
| Admission | `astrid/core/pack/canonical.py:_admit:868` → `validate_canonical_pack:959` | `manifest.ts:validateManifest:374` (+ `validateInstalledPackage:911`) |
| Operation unit | `actions.<local_id>` → `f"{pack.id}.{local_id}"` | `agentTool` contribution with `toolId` |
| Join between them | **none** — no shared id, only a mirrored result vocabulary | **none** |

Reading: the two authorities are **separate declaration systems**. The App's `ToolResultFamily` (`agentTools.ts:127`) mirrors the Python pack's tool-result contract; the App's `toolId` and the pack's qualified action id are **independent strings**. A pack action is discoverable to agents (agent index, MCP `invoke`) and an App `agentTool` is invocable from the App frontend; nothing today asserts they name the same operation.

## 3. Agent-side: the pack v3 declaration and its canonical admission

Canonical schema: `astrid/core/pack/schemas/v3/pack.json` (draft 2020-12; **closed** — `additionalProperties:false` at `:6`, so an undeclared top-level key is a hard admission failure).

**Declaration fields (each is one fact about a pack/action):**

- **Identity:** `schema_version` const 3 (`:14`), `id` `^[a-z][a-z0-9_]*$` (`:17`), `name` (`:21`), `version` (`:26`); required set `:7-12`.
- **Classification:** `description:30`, `status:33` (active|experimental|deprecated), `visibility:40`, `domain:46`, `stability:58`, `support:65`.
- **Discovery text:** `keywords:72`, `capabilities:80`.
- **Permissions/effects:** `permissions:88` = `$defs/permission` (`:719`, id/reason/access/services); pack-level `secrets:163`; per-action `secrets` `:544-548`.
- **Documentation:** `documentation:106-162`, `oneOf` `{kind:"skill", path:"docs/SKILL.md", sync_name?}` | `{kind:"agents", path:"AGENTS.md"}` | `{kind:"none", reason}`.
- **Agent guidance:** `agent:103` (unconstrained object; consumed fields `purpose`, `do_not_use_for`, `normal_entrypoints`, `required_context` — `agent_index.py:_assemble_pack_entry:419-425`, `canonical.py:_normalize_definition:637-641`).
- **Extensions/aliases/deps:** `extensions:94` (allowed keys enumerated `permissions.py:_optional_pack_extensions:167-213`), `aliases:97` (`$defs/alias:745`), `dependencies:179`, `default_addons:169`, `astrid_version:188`, `pack_api:191` (`^\d+\.\d+$` or internal — external packs are quarantined without it, `cli_basic.py:_starter_manifest:127-131`).
- **CLI/resource declarations:** `cli:197-208` = `{<verb>:{action, arguments}}`; `resources:209` (`$defs/resource:767`); `authoring_only:215` (`$defs/authoring:783`).
- **Operations:** `actions:221-557`; each requires `description, invocation, inputs, outputs` (`:550-555`). `invocation` is `oneOf` **python** (`kind,path,function` — `:235-256`) or **command** (`kind, command:{argv[], cwd?, env?, input_args[{input,flag?,repeatable?,optional?,before?}]}` — `:257-321`). `inputs` is `oneOf` a **port array** (`name, type∈{boolean,directory,file,html,integer,json,number,path,string}, …` — `:325-409`) or an **external JSON-Schema ref**; `outputs` mirrors it with `mode∈{create,create_or_replace,mutate}` (`:410-459`). Version is **per action** (`:461+`), not per pack.
- **UI contribution:** `ui:558-598`, `oneOf` `{type:"editor", entry, target, compatibility?, resources?}` (`:575`) or `{type:"tool", entry, target:"astrid", compatibility:{host:"1"}, resources?}` (`:595`).
- **Rendering / documents contributions:** `rendering:600-628` (`type∈{renderer,planner,finalizer,element}`), `documents:630-672`.
- **Lifecycle:** **there is no lifecycle keyword in the pack schema.** Lifecycle is carried in `execution_request.lifecycle` (`astrid/sdk/execution_request.py:_LIFECYCLE_MODES:22`) or a machine-extension manifest (`astrid/packs/cloud_tools/extensions/points/machine.yaml:14`) — see §7 D-7.

**Canonical admission (single reader).** `canonical.py:read_normalize_validate:939` / `validate_canonical_pack:959` → `_admit:868` → `_validate_path:847` (must be `pack.yaml`, non-symlink), `_read_manifest:435`, `_validate_schema:446` (loads `schemas/v{n}/pack.json`, `n∈{2,3}`), `_normalize_definition:533`, `_normalize_declarations:472` (qualifies every declared identity; confines `actions/*.py`, `ui/*`, `rendering/*` to role dirs), `_resolve_resources:810`. It **refuses** database manifests (`_admit:891-896`) and legacy manifests beside `pack.yaml` (`LEGACY_MANIFEST_NAMES:41`). `declaration_id:284` is the **only** place a local key becomes a public id (`f"{self.id}.{key}"`). `CanonicalPackEntry:357` wraps it with `CatalogProvenance` (digest identity, computed `_admit:919-928`).

**Derivative vs canonical inside the repo.**

- **Canonical:** `CanonicalPackDefinition:197` and its projections `capability_projection:378`, `resource_projection:389`, `documentation_projection:392`, `tool_entry_projections:398`; `BundledCatalog:978.from_root:983`.
- **Derivative:** `loader.py:load_pack_manifest:523` re-projects into `definition.py:PackDefinition:24`, which **every registry consumes** and which can drift from the canonical definition if normalizers disagree.
- **Discovery (layered, read-only):** `discovery.py:discover_pack_metadata:404` walks `source < local < managed < extra < env` (`SOURCE_KINDS:57`), reserving names before opening manifests (`:601-648`) and isolating per-pack failures; `discover_canonical_pack_metadata:285` is the canonical-only route. `loader.py:scan_packs:105` / `_scan_packs_locked:143` is the strict scanner; `_isolate_incompatible_packs:276` quarantines non-v3/incompatible externals; `FAIL_CLOSED_PACK_FOLDERS:44` fail-closes `_core`.
- **Cache (retain, invalidatable):** `_DiscoveryCache:63` + `pack_discovery_scope:99` + `reuse_pack_projection:178`, keyed on `_tree_fingerprint:113` / `_discovery_fingerprint:149`, revoked per scope.
- **Agent index (derivative, currently uncached):** `agent_index.py:build_agent_index:340` enumerates via discovery and, for v3 packs, calls `validate_canonical_pack(...).definition` (`:381-384`) then `_canonical_components:239` (projects actions/ui/rendering/documents **without importing pack code**); v2/mixed packs fall back to `_scan_components:111`. It is the **one projection recomputed per call with no cache**.

## 4. Agent-side transport projections

- **Resolution → execution:** declaration `actions.<local_id>` → `canonical.py:_normalize_declarations:472` → `ExecutorDefinition`/`OrchestratorDefinition` via `astrid/core/execution/executor/actions.py:_action_definition:91` (`action_executor_definition:150`, `action_is_local_orchestrator:137`). Registration: `executor/registry.py` (collision guard `:190-195`), `orchestrator/registry.py:331-341`. Late callable resolution **never at discovery**: `resolver.py:resolve_callable_from_metadata:44` / `PackResolver:84`; the runner reads `executor.metadata["action_invocation"]` (`runner.py:339`).
- **MCP server** (`astrid/mcp_server.py`): tools are **derived from the CLI argparse tree** — `build_tools:108` = `_tools_for_parsers(family_parsers())`, `_leaves:51`, `_schema:62`, `_tool_name:104`. Extra groups `_extra_tools:529` (`invoke`, `skills_list`, `skill_get`, `comfy_*`, `timeline_document_*`). Operation truth for `invoke` is **re-read from the manifest** (`_invoke:384`, matching `capability_id`/`kind` against `pack.actions` at `:401-405`) then admitted via `astrid/omp_invoke.py` (`:415`). Prompts come from pack `SKILL.md` (`build_prompts:640`). Dispatch runs `astrid-tools <family> <verb> --json` (`call_tool:266`, `argv_for:165`).
- **CLI surface** is a **generated artifact**: `scripts/gen_cli_surface.py:build:47` walks `astrid/core/cli/domain_product.py:family_parsers:303` plus `gateway/dispatch.py:_top_level_commands:51` and writes `cli-surface.json` (`render:56`, `check:67`).
- **Python SDK schemas:** action I/O validated against the admitted definition — `astrid/sdk/actions.py:validate_action_inputs_definition:78` / `validate_action_output_definition:96` read `metadata.action_inputs_schema`/`action_outputs_schema` set by `executor/actions.py:_action_definition:99-131`. Requests typed by `astrid/sdk/execution_request.py` dataclasses with closed field frozensets (`_REQUEST_FIELDS:36`, `_TARGET_FIELDS:24`).
- **Versioned pack API:** `astrid/pack_api.py:VERSION = (2, 3)` (`:17`).

## 5. App-side: manifest, registry, invocation, families, admission

- **Extension manifest / contribution kinds.** Canonical kind union `VideoContributionKind` — `src/sdk/video/families/contributionKinds.ts:17` (22 members incl. `agentTool` at `:44`, reserved `agent` at `:67-68`), compiled to `VIDEO_CONTRIBUTION_KINDS:55` / `_SET:81`. `manifest.ts` aliases it (`ContributionKind:58`) and re-exports `KNOWN_CONTRIBUTION_KINDS:143`. `ExtensionManifest:232` declares `contributions?` as a union (`:232-263`) incl. `AgentToolContribution` (imported `:37`). A permissive generic branch `ExtensionContribution:83` carries `agentToolId?: string` at `:120` — a **descriptor pointer, not the tool declaration** (drift risk, §7 D-2).
- **`agentTool` shape** — `src/sdk/video/families/agentTools.ts:AgentToolContribution:54`: required `id`, `kind:'agentTool'`, `toolId:59`, `label:61`; optional `description`, `inputSchema:68` (`AgentToolInputSchema:95`/`AgentToolInputProperty:104`), `resultFamilies:73`, `order:75`, `when:77`. The module is documented **data-only**. JSON-Schema twin `config/contracts/astrid-extension.schema.json:AgentToolContribution:898` (required `[id,kind,toolId,label]`, `additionalProperties:false`, enum-validated `resultFamilies`).
- **agentToolRegistry** — `src/tools/video-editor/runtime/agentToolRegistry.ts`, provider-scoped (`createAgentToolRegistry:351`). Declarative `ingestAgentToolContribution:441` validates schema + result families, then admits **first-registered-wins across extensions** (duplicate → `callbacks.onDuplicateTool`); same-extension re-registration **preserves the existing handler**. Imperative `registerTool:520` requires a prior ingested contribution and matching `extensionId`. `invokeTool:583` looks up by `toolId`, requires a handler, runs it, validates `ToolResult`, tracks a generation/session result.
- **Invocation service & adapters (React ↔ Runtime boundary)** — `agentToolInvocationService.ts` is *the canonical frontend invocation path* (`:65`, `createAgentToolInvocationService:313`); it routes valid mutation/proposal results through host-owned `ProposalRuntime.create()` so agent tools never emit raw patches; artifact promotion `promoteArtifactRef:152`. Execution boundaries in `agentToolInvocationAdapters.ts`: local / worker / edge / process adapters; worker/edge carry **explicit serializable slices only**; `createProcessInvocationAdapter:336` returns a structured **pending** diagnostic (`PROCESS_INVOCATION_PENDING_CODE:24`, "not available until M12"). Validation/conversion in `agentToolContracts.ts` (`SUPPORTED_TOOL_RESULT_FAMILIES:30`, `validateAgentToolInputSchema:324`, `validateToolResult:453`, `toolResultToTimelineProposalInput:892`).
- **Wiring** — `contexts/editorRuntimeAssembly.tsx`: registry created `:386-387`, invocation service `:771`/`:789`, declaration→registry ingestion loop calls `ingestAgentToolContribution` at `:841-843` **inside `host.synchronize`**, per-extension `ctx.agentTools` built `:912-916`. A missing wire exposes a **fail-closed stub** (`agentTools/not-wired`, `extensionContextFactory.ts:532-541`).
- **Family registries** — `familyDefinitions.ts:VIDEO_FAMILY_REGISTRY:43` is *the single source of truth for family maturity*; the `agentTool` row (`:80-114`) says `declarationMaturity:'schema-backed'`, `executionMaturity:'delegated'`, `manifestSchemaDefinition:'AgentToolContribution'`, `hostAdapter: …/families/agentToolAdapter.ts` (a **delegated placeholder**, `agentToolAdapter.ts:createPlaceholderAdapter`, expiry `M10`), `legacyMilestone:'M10'`. Derivative index `config/extensions/family-maturity.json` mirrors it row-for-row, asserted in sync by `familyDefinitions.test.ts:564,576,773`.
- **Runtime capability admission** — manifest→package (`validateManifest`, `validateInstalledPackage`, `extensionPackageManifest.ts`), dependency resolution (`extensionLoader.ts:resolveDependencies:1243`, `resolveConflicts:1075`); runtime-admitted packs (`useRuntimePackExtensions.ts` polls `/packs/inventory`; 404 ⇒ packs unsupported) with **byte-match identity** admitted or **fail-closed** (`extensionLoader.ts:79-131`); App↔Runtime **session admission** `integrations/runtime/client.ts:openSession:649` (schema digest → `RUNTIME_TARGETED_EXECUTION_CAPABILITY` → forbidden actors + exact scopes), second chokepoint `operationHost.ts:validateAuthority:154`; **transactional activation** `extensionActivationTransaction.ts:stageExtensionContext` (staged `ctx.agentTools.registerTool`, committed or rolled back). **Permissions are descriptive only** (`manifest.ts:ExtensionPermissionDeclaration:216` — "descriptive until sandboxing exists"; no reader).

## 6. Cross-transport trace — three real operations

Each names the canonical site, then each projection, and marks intentional-vs-drift. (`ag` = `/tmp/prod/ag`, `app` = `/tmp/prod/app`, `rt` = `/tmp/prod/rt`.)

### (a) `clip.trim` v1 — built-in timeline edit operation

| hop | transport | path:symbol:line | canonical-or-projection |
|---|---|---|---|
| 1 | Python SDK op registry (identity, args schema, handler, intent, singleton) | `ag/astrid/sdk/timeline/commands.py:operations:106` | **canonical** |
| 2 | JSON Schema op→args binding | `ag/astrid/core/timeline/schema/edit-command.schema.json:allOf/clip.trim:1527` (version const `"1"` `:1544`) | canonical ("Agent semantic source; Runtime byte-identical pinned projection", `:5`) |
| 3 | JSON Schema argument shape | `…edit-command.schema.json:$defs.ClipTrimArgs:2232` | canonical |
| 4 | Python handler | `ag/astrid/sdk/timeline/_trim_commands.py:clip_trim:15` | canonical impl |
| 5–9 | Python SDK capture / fluent / checkout / sync / commit-session | `_trim_commands.py:capture_clip_trim:109`, `model.py:Clip.trim:503`, `native_checkout.py:trim:407`, `sync.py:trim:883`, `commit_session.py:trim:389` | projection |
| 10–12 | CLI verb + flags + native router | `domain_timelines.py:CommandSpec("edit"):1538`, `_configure_edit:453`, `--trim-in:476`/`--trim-out:478`; `packs/timeline/cli_native.py:commit_trim:446` | projection |
| 13–14 | Generated CLI surface; MCP tool | `ag/cli-surface.json:"trim-in":2376`; `ag/astrid/mcp_server.py:_tools_for_parsers:112` → tool `timelines_edit` | projection (auto-derived; no hand-written MCP def) |
| 15–18 | React frozen copy + gesture + commit + generic patch member | `app/src/tools/video-editor/commands/clipTrimCapture.ts:trim:104` (op `'clip.trim'` `:254`), `clipTrimGesture.ts:22`, `commitSession.ts:1068`, `ordinaryTrimMember.ts:22` | projection, **intentionally frozen** |
| 19–21 | App DTO; Runtime TS DTO; Runtime JSON-Schema copy | `app/src/integrations/runtime/timeline-commit-types.ts:ClipTrimArgs:43`; `rt/packages/typescript/src/timeline-commit-types.ts:1`; `rt/runtime_protocol/schemas/edit-command.json:3` | projection (byte-identical pin) |

Parity for the frozen App copy is **tested, not assumed**: `app/src/tools/video-editor/commands/clipTrimCapture.test.ts:36` ("… matches the frozen source-unit command, recorder, and authored output exactly"). **Legitimate distinct route:** `astrid-tools media trim <ref> --range` is a *different* operation — frame-exact trim of a media file into a new media item — `ag/astrid/core/cli/domain_media.py:CommandSpec("trim"):690` (family `media:57`), surface `cli-surface.json:"trim":1317`.

### (b) `generation.generate_image` — pack-defined backend action

| hop | transport | path:symbol:line | canonical-or-projection |
|---|---|---|---|
| 1–8 | Pack declaration, version `2.1`, `invocation.kind:command`, input/output ports, resources, permissions, docs + `normal_entrypoints` | `ag/astrid/packs/generation/pack.yaml:actions.generate_image:267`, `:513`, `:515`, `:486`, `:499`, `:537`, `:11-18`, `:52`/`:45` | **canonical** |
| 9 | Manifest schema | `ag/astrid/core/pack/schemas/v3/pack.json:actions:221` | canonical schema |
| 10–12 | Normalization view; executor definition; executor registry | `canonical.py:_normalize_declarations:472`; `executor/actions.py:_action_definition:91`; `executor/registry.py:190` | projection |
| 13 | Execution runtime | `executor/runner.py:277`, `:566` | projection |
| 14–15 | CLI public action verb + dispatch | `ag/astrid/core/action_cli.py:49` (`astrid action run ACTION …`); `console.py:149` | projection |
| 16 | SDK I/O validation seam | `ag/astrid/sdk/actions.py:80`, `:85` | projection |
| 17 | MCP `invoke` tool | `ag/astrid/mcp_server.py:_extra_tools:529`, `tool("invoke", …):544`, `_invoke:384` | projection (**MCP carries capability ids, not argv** — intentionally different) |
| 18–19 | Agent discovery index + CLI verb | `agent_index.py:_canonical_components:260-263`, `build_agent_index:340`; `cli_search.py:_handle_agent_index:16` | projection (derivative index — invalidatable) |
| 20–21 | Capability-census lock; shipped readiness matrix (byte-duplicate in `astrid/resources/`, equality-tested) | `ag/config/astrid-capability-census.lock.json:executor_inventory:2`; `ag/config/astrid-beta-capabilities.json` | projection (generated index) |

A **local-orchestrator** action is a declared-but-divergent route: `metadata.local_orchestrator: true` routes the *same* declaration to the orchestrator registry instead of executors (`actions.py:action_is_local_orchestrator:137`, `orchestrator/registry.py:333`; the index reports `kind: orchestrator`).

### (c) `rendering.video-editor` — frontend/session-dependent Tool

| hop | transport | path:symbol:line | canonical-or-projection |
|---|---|---|---|
| 1–2 | Pack `ui` declaration + schema | `ag/astrid/packs/rendering/pack.yaml:ui.video-editor:1483` (`type: tool`, `entry`, `target: astrid`, `compatibility:{host:'1'}`); `pack.json:ui:558` | **canonical** |
| 3–4 | Identity qualification; whole-Tool projection object | `canonical.py:declaration_id:284`; `canonical.py:ToolEntryProjection:328`, `tool_entry_projections:398` | projection |
| 5–7 | Host catalog generator; catalog artifact; entry descriptor | `ag/scripts/gen_tool_catalog.py:_entry_contract:39` (asserts `target=="astrid"`, `compatibility=={"host":"1"}` `:40`); `ag/astrid/tools/catalog.json:1`; `ag/astrid/packs/rendering/ui/video-editor/entry.json:1` (digest `artifacts.json:95`) | projection (derivative, `--check` invalidation) |
| 8–9 | App catalog import + source resolution | `app/src/shared/lib/tooling/toolCatalog.ts:26` (alias `@astrid` → `astridSource.sourceRoot`); `app/config/vite/astridSource.ts:resolveAstridSource:133`, `:149` | projection |
| 10–11 | App **session gate** + mount boundary | `toolCatalog.ts:resolveToolLaunch:41` (owner gate `:54`, target/host gate `:58`); `app/src/shared/components/ToolLaunchBoundary.tsx:6` | projection — **intentionally session/host-gated** |
| 12–14 | React route + page + tool manifest | `app/src/app/routes.tsx:102`; `app/src/tools/video-editor/pages/VideoEditorPage.tsx:302-306` (refuses without `projectId`+`timelineId`), `:497`; `toolManifest.ts:30`, `:144` | projection — **intentionally needs an active session/target** |
| 15 | MCP | — | **no MCP projection exists** (deficit §11-1) |

Sibling route (same declaration site, different target — intentionally distinct): `rendering.transcript` (`pack.yaml:1488`, `type: editor`, `target: video-editor`) projects into React as `defineExtension(...)` — `packs/rendering/ui/transcript/extension.tsx:18`. Same pattern for `rendering.threejs-live-editor` (`pack.yaml:1493`).

**R1.4 correction — the three cross-transport journeys are distinct operations.** The traces in §6 are deliberately separate and share **no caller and no operation identity**: (a) `clip.trim` is the **built-in** timeline edit registered at `ag/astrid/sdk/timeline/commands.py:106`, with the semantic commit provider at `ag/astrid/sdk/timeline/commit.py:1269-1284`; (b) `generation.generate_image` is **pack capability execution** whose MCP projection is `invoke` (`ag/astrid/mcp_server.py:109-112,384-412`, which distinguishes parser-derived tools from `invoke` and carries capability ids, not argv); (c) `rendering.video-editor` is a **whole-Tool session UI launch** with no MCP projection (§6c). Placing them in one row set does **not** demonstrate one shared operation identity, so any cross-repo operation identity (D-1, FI-10 L-9) is a **hypothesis requiring a new contract**, not an observed fact.

## 7. Duplicate-definition and drift inventory (with owner)

**Drift (same fact, different bytes or re-derived):**

- **D-1 — Cross-repo: no shared tool id (owner: Plan 100 `NF-1`).** The App `agentTool.toolId` (`agentTools.ts:59`) and the pack `actions.<local_id>` (`pack.json:221`) are independent; only the **result shape** (`ToolResultFamily`, `agentTools.ts:127`) is mirrored. Nothing asserts an App tool and a pack action name the same operation. *This is the primary FI-4 seam finding.*
- **D-2 — App: two tool pointers (owner: App SDK / Plan 18).** `agentToolId?: string` on the generic `ExtensionContribution` (`manifest.ts:120`) overlaps typed `AgentToolContribution.toolId` (`agentTools.ts:59`); nothing forbids using both. Legitimate generic-vs-typed routes, flagged.
- **D-3 — Agent: action id re-inlined 5× (owner: Agent `pack`).** Canonical `canonical.py:declaration_id:284`; re-typed at `executor/actions.py:_action_definition:117`, `mcp_server.py:_invoke:402`, `skills/discovery.py:capability_index:311`, `executor/registry.py:190-193`, `orchestrator/registry.py:333`.
- **D-4 — Agent: I/O in two representations (owner: Agent `pack`).** Inline port arrays vs JSON-Schema file refs (`pack.json:325-459`), reconciled at `executor/actions.py:_contract:59` and re-validated `sdk/actions.py:78`. Two representations of one contract.
- **D-5 — Agent: v3 vs legacy component scan (owner: Agent `pack`/`executor`).** `agent_index.py:_canonical_components:239` (v3) and `_scan_components:111` (v2 content roots) both emit rows; `executor/folder.py:discover_folder_executor_roots:31` is a third route.
- **D-6 — Agent: legacy `docs:`/`content:` read-path in the index (owner: Agent `pack`).** `agent_index.py:_assemble_pack_entry:473` and `:408` read keys not in the v3 schema; dead fallback for v3 packs (`canonical.py:to_dict:277-281` pops `content` for v3).
- **D-7 — Agent: three "lifecycle" vocabularies (owner: Agent `execution`).** Request `_LIFECYCLE_MODES:22`; manifest `machine.yaml:14`; driver `machine_protocol.py:_check_driver:221`.
- **D-8 — App: `ToolResultFamily` vocabulary in four handwritten places (owner: App SDK).** Canonical union `agentTools.ts:127`; runtime array `agentToolContracts.ts:SUPPORTED_TOOL_RESULT_FAMILIES:30`; schema enum `astrid-extension.schema.json:~953-963`; two **partial UI sets** `AgentToolsPanel.tsx:FAMILY_LABEL:95` and `CopilotPrompt.tsx:COPILOT_RESULT_FAMILIES:134` (5 of 7 — mirror-drift risk as families grow). Counts pinned by `sdk-boundary.test.ts:1083`, `agentToolContracts.test.ts:437`.
- **D-9 — App: `rendering.video-editor` release digests differ across three copies (owner: App vendor pin / Plan 100 `NF-5`).** R19 pin (`ag/astrid/tools/catalog.json:22,:27`) vs App vendored checkout (`app/vendor/astrid-browser/astrid/tools/catalog.json`; commit `app/vendor/astrid-browser/provenance.json:2`) vs App test fixture (`app/src/shared/lib/tooling/fixtures/astrid-agent-0f792afb1-tools-catalog.json`). The **entry digest is identical** (`ae53de8e…`, 87 bytes) — only manifest/release digests churn, i.e. the drift is `rendering/pack.yaml` bytes, not the Tool entry. The App's `VIDEO_EDITOR_OWNERS` list (`toolCatalog.ts:35-38`) does **not** catch it; only the release-digest gate does.
- **D-10 — Agent: capability inventory in three places (owner: Agent `execution`).** Manifest declarations; `astrid-capability-census.lock.json:executor_inventory:2`; `astrid-beta-capabilities.json` (+ byte-duplicate in `astrid/resources/`, equality-tested `tests/test_capability_matrix_sync.py:9`). **Retain, do not consolidate** — each has a `--check`/regeneration contract.
- **D-11 — `clip.trim` effect surface is captured, not declared (owner: Plan 18 / Plan 100 `NF-2`).** The op registry entry carries only args/handler/intent/singleton (`commands.py:106`); reads/writes/expect/selections are observed at execution. **Consequence:** a declaration→projection map can be complete for identity/version/schema facts but **not** for effect facts.
- **D-12 — Generated artifacts checked in (owner: each producer).** `cli-surface.json`, `capabilities.md`, `astrid-capability-census.lock.json`, `astrid_runtime_client/{generated,contract_metadata}.py` — all derivative, each with a staleness check (`gen_cli_surface.py:check:67`, `capability_ledger.py:_census_check:247`).

**Intentional (not defects):** frozen App copy of `clip.trim` (D1-parity test); `timelines edit --trim-in` vs `media trim --range` (same word, different op); declaration module ≠ dispatch module for `timelines` (`domain_product.py:299` vs `packs/timeline/cli.py:286`); MCP `invoke` taking capability ids, not argv; session-gated Tool refusing to mount without a verified project/timeline; Runtime/App op-schema copies as byte-identical pins (`rt/runtime_protocol/schemas/edit-command.json:5`).

**Retain-and-invalidate (do not collapse into a god-object):** `_DiscoveryCache:63`/`reuse_pack_projection:178`; `family-maturity.json`; `VIDEO_FAMILY_LEGACY_MILESTONE_MAP`; `KNOWN_CONTRIBUTION_KINDS(_SET)`; `ADAPTER_DISPATCH`; `VIDEO_EDITOR_FAMILY_ADAPTER_REGISTRY`; `astrid-capability-census.lock.json`; `cli-surface.json`; `capabilities.md`. Each is a faithful projection of one canonical input with its own revocation/regeneration contract.

**R1.13 correction — counts and removal proofs distinguish authoritative definitions from projections.** Reconciling this lane's drift inventory (FI-10 §5 and its authoritative-declaration counts depend on it):

- **D-8 (`ToolResultFamily`).** §7 already names the canonical union (`agentTools.ts:127`), a runtime array (`agentToolContracts.ts:SUPPORTED_TOOL_RESULT_FAMILIES:30`), a schema enum (`astrid-extension.schema.json`), and **two partial UI sets** (`AgentToolsPanel.tsx:FAMILY_LABEL:95`, `CopilotPrompt.tsx:COPILOT_RESULT_FAMILIES:134`, 5 of 7). That is **one authority plus four projections with different responsibilities**, not "four handwritten authorities for one fact": the runtime array and schema enum are machine-enforced mirrors, and the two UI sets are intentional subsets. The removal proof is "derive every projection from the union", not "delete independent definitions".
- **D-7 (three lifecycle vocabularies).** Request policy (`execution_request.py:_LIFECYCLE_MODES:22`), machine-extension declaration (`machine.yaml:14`) and driver validation (`machine_protocol.py:_check_driver:221`) are **three vocabularies with different semantics**; the source read does not establish that they are interchangeable or that one may be removed. This is a **machine-enforcement deficit**, kept separate from semantic ownership.
- **D-3 (action-id qualification).** The canonical qualifier is `canonical.py:declaration_id:284`; `canonical.py:284-292` checks **membership** in the qualified-id set and carries an **element-specific identity exception**, so a single-grep equivalence proof is insufficient — the removal check must exercise qualified-id membership and the element exception, not just that the qualifier string is the only one.
- **D-2 (generic `agentToolId` overlap).** The generic `ExtensionContribution.agentToolId?` (`manifest.ts:120`) and the typed `AgentToolContribution.toolId` (`agentTools.ts:59`) overlap; their not being used together in-tree does not by itself prove that deleting the generic public field preserves every supported caller, so the removal needs a caller/equivalence check.

## 8. Minimal pack (actual current public v3 format)

Shape and required keys verified against `ag/astrid/core/pack/schemas/v3/pack.json` (`actions` requires `description,invocation,inputs,outputs`; `invocation.kind: python` requires `kind,path,function`; `documentation.kind: skill` is path-const to `docs/SKILL.md`), the role roots (`validate_layout.py:51`), and the product starter (`cli_basic.py:128-200`).

```yaml
# hello/pack.yaml — canonical manifest name is exactly `pack.yaml` (canonical.py:38)
schema_version: 3
id: hello
name: Hello Pack
version: 0.1.0
pack_api: "2.3"          # astrid.pack_api.VERSION at the R19 pin (cli_basic.py:135)
description: Minimal v3 pack with a single Python action that echoes one value.
domain: integration
stability: experimental
support: project
documentation:
  kind: skill
  path: docs/SKILL.md
agent:
  purpose: Prove one v3 action round-trips through agent discovery, the CLI and MCP.
  normal_entrypoints:
    - hello.echo
actions:
  echo:
    description: Return the supplied value unchanged.
    version: "1.0"
    invocation:
      kind: python
      path: actions/echo.py
      function: run
    inputs:
      - name: value
        type: string
        required: true
        description: The value returned unchanged.
    outputs:
      - name: value
        type: string
        description: The echoed value.
    resources:
      - kind: implementation
        path: actions/echo.py
```

```python
# hello/actions/echo.py
def run(value: str) -> str:
    return value
```

**R1.3 correction — the §8 minimal pack and its proposed CLI route are incomplete.** Two defects make the example unrunnable as written, and neither establishes the claimed App/Agent identity mismatch:

- **Missing documentation file.** `docs/SKILL.md` is declared (`documentation.kind: skill` is path-const to `docs/SKILL.md`) but not supplied; `astrid/core/pack/canonical.py:681-682,810-827` resolves declared documentation as a **file**, so admission refuses the pack until it exists. The file it needs:

```markdown
# Hello Pack

Echo one value through the v3 action route.
```

- **No public CLI runs an arbitrary installed action.** `astrid/core/action_cli.py:32-35,49-64` has an **empty `ACTIONS` mapping**, constrains the action id to that mapping's keys, and requires `--request`, `--asset-map`, `--placement` and `--out` — it declares **no `--value`**. The probe `astrid action run hello.echo --value x` (FI-9 §3.2, FI-10 F-1) therefore fails before any discovery comparison.

Recorded result: **no public CLI accepts an arbitrary installed pack action**, so the identity-mismatch comparison cannot be driven through that route. It must go through the surfaces that actually admit an action — MCP `invoke` (`mcp_server.py:_invoke:384`, matching `capability_id`/`kind` against `pack.actions`) and App `agentTool` registration — which are **separate** surfaces (D-1). No pack was executed for this review.

## 9. Supported vs reserved/deferred

| Path | Status | Evidence |
|---|---|---|
| `schema_version: 3`; `pack.yaml` name | supported (v2 accepted, v1 legacy) | `pack.json:14`; `canonical.py:38`; `loader.py:298` quarantines ≠3 |
| `actions.<id>.invocation.kind: python` | supported | `pack.json` invocation `oneOf`; `runner.py:_run_python_action:334` |
| `actions.<id>.invocation.kind: command` | supported, dominant real form | bundled generation/rendering actions; `runner.py:566` |
| `actions.<id>.inputs/outputs` (port arrays or refs) | supported | `pack.json` `oneOf`; `canonical.py:500-506` |
| `actions.<id>.metadata.local_orchestrator: true` | supported (separate registry) | `actions.py:137`, `orchestrator/registry.py:333` |
| `ui.<id>.type: tool` + `target: astrid` + `host:"1"` | supported but **single-admitted** | `gen_tool_catalog.py:40`; `toolCatalog.ts:58`; `astridSource.ts:137` |
| `ui.<id>.type: editor` + `target: video-editor` | supported | `pack.yaml:1488,:1493`; `cli_basic.py:194-200` |
| `rendering.<id>` | supported | `pack.yaml:1389-1481`; `canonical.py:_validate_rendering_identities:754` |
| `documentation.kind: skill` → MCP prompt | supported | `mcp_server.py:_frontmatter:623` |
| `permissions` (pack-level) | supported (declarative only in App; consumed by `cli_manage.py:47-51`) | `pack.json:$defs.permission`; `manifest.ts:216` "descriptive" |
| `cli.<name>` | schema-admitted, **unused in-tree** → reserved | no `^cli:` in `ag/astrid/packs/**/pack.yaml` |
| `documents.<id>` | schema-admitted, projection-only — **reserved/deferred** | printed by `cli_inspect.py:84`; no runtime consumer found |
| `authoring_only` | schema-admitted, **unused in-tree** | no `^authoring_only:` in-tree |
| App `agentTool` execution → `process` | **reserved** until M12 | `agentToolInvocationAdapters.ts:24` pending diagnostic |
| App `agentTool` host adapter | **delegated placeholder**, expiry M10 | `agentToolAdapter.ts`; `familyDefinitions.ts:80-114` |
| App `agent` kind | **no interface** — placeholder-only | `src/sdk/video/agent/index.ts:24-28` |

## 10. Minimal changes and deletion list

Derived from §7; each names its owner and the invariant it preserves.

- **Add (Plan 100 `NF-1`): one cross-repo operation identity.** A single qualified id that both an App `agentTool` and a Python pack action resolve to, replacing the two independent strings (D-1). Preserves: the App's `ToolResult` shape and the pack's `actions` grammar.
- **Generate (App SDK): derive `ToolResultFamily` projections.** Make `SUPPORTED_TOOL_RESULT_FAMILIES` and the schema enum **derived** from the union rather than re-literalised, and derive the two partial UI sets (D-8). Preserve the counts pinned by `sdk-boundary.test.ts:1083`.
- **Delete (App): the generic `agentToolId` overlap** — collapse to the typed `toolId`, or make one authoritative (D-2). Preserve the generic contribution branch for non-tool kinds.
- **Generate (Agent): one action-id qualifier.** Replace the five re-inlinings with `declaration_id` (D-3). **Delete** the legacy `docs:`/`content:` read-path for v3 packs (D-6).
- **Keep, don't merge (Agent): the census lock, `cli-surface.json`, `capabilities.md`, the discovery cache, `family-maturity.json`** (D-10, §7) — invalidatable derivative indexes, not duplication to remove (explicitly: *do not consolidate into a god-registry*).
- **Defer (Agent): `cli:` and `authoring_only`** either become real or are dropped from the schema (§9).
- **Keep Plan 18 pack-op semantics and Plan 06 lifecycle** — Plan 06 = managed-source acquisition/custody (`source_setup.py:SourceDeclaration:46`, `active_sources:356`); Plan 18 is referenced only by one timeline INTERIM marker (`astrid/sdk/timeline/commit_session.py:91`) — **no pack-operation semantics document exists in `astrid-agent`** (§11-4).

## 11. Evidence limits and deficits

- **Read-only, no execution.** No product test, build, probe or hash computation was run; test files were read for behavioural anchors, not executed. Digest "equality" statements rest on two or more files publishing the same value, not on a recomputed hash.
- **Installed/packaged identity unverified** — whether an installed deployment resolves the same catalogs is [FI-1's installed-tuple deficit](fi-1.md) (§7).
- **Deficits (named, with proposed oracle):**
  1. **No MCP projection of a whole-Tool UI declaration.** `mcp_server.py` tools are CLI-parser-derived plus a fixed `_extra_tools` set; no tool exposes `rendering.video-editor`. Oracle: confirm with Plan 100 whether exactly one session-bound Tool is intended, or a gap.
  2. **`documents:` has no runtime consumer** in this read — projected (`agent_index.py:252`) but no loader/route found.
  3. **App test-fixture assertions unread** — the third digest set (D-9) is carried by the fixture; its assertion sites were not read.
  4. **Plan 18 pack-op semantics not in `astrid-agent`.** Producing them needs `astrid-dev`/App sources or Plan 18's own record; **flagged, not inferred**.
  5. **Runtime-side handler not opened** — the op's Runtime handling is inferred from the pinned schema copy and its stated provenance.
  6. **`ag/astrid/packs/timeline/cli.py`** (the dispatch module) was not opened; the `clip.trim` CLI route is verified at declaration + native-router level, not through the dispatcher.

## 12. Plan overlap (do not re-own)

- **Plan 18** — command layer and pack-op semantics (`FI-2`, `FI-4`); no pack-op document exists in `astrid-agent`, so its home is the plan.
- **Plan 06** — extension/pack lifecycle (managed-source custody), referenced as the managed layer here.
- **Plan 24 / 45 / 46 / 47 / 78 / 15** — layout, connections, agent-workspace operations, pack stress tests, live custom-element editing, openshell execution (`FI-3`, `FI-6`).
- **Plan 35 / 36 / 46 / 63 / 76** — state custody, credentials, targeting, save, co-editing (consumer of `FI-5`).
- **Plan 100** — the downstream contract/conformance owner; `NF-1` folds these findings in, `NF-2`/`NF-3` consume the baseline only after Plan 106's independent review and owner disposition.

FI-4 owns only the **contribution/operation declaration-and-discovery** finding: what must be declared twice, which projection is canonical, and where the two authorities fail to join.

## 13. Handoff

- **To `FI-9`/`FI-10`:** the minimal-pack example (§8) and the declaration→projection map (§3–§6) are the reusable baseline; the cross-repo join gap (D-1) and the effect-fact gap (D-11) are the two findings a contributor journey must exercise.
- **To Plan 100 `NF-1`:** the canonical pack authority is `pack.yaml` + `schemas/v3/pack.json` (`canonical.py:declaration_id:284`); the App authority is `manifest.ts` + `agentTools.ts`; the two share no id (D-1). The v3 field inventory (§3), the retained derivative indexes (§7), and the supported-vs-reserved table (§9) are the contract facts to fold in.
- **To the orchestrator:** FI-4 completeness is the declaration→projection map (§3–§6), the minimal pack (§8), the duplicate/drift inventory with owners (§7), the minimal-changes/deletion list (§10), the supported-vs-reserved table (§9) and the limits (§11).

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.3 — the minimal pack and its CLI route.** §8's example must supply `hello/docs/SKILL.md` (`canonical.py:681-682,810-827` resolves declared documentation as a file), and `astrid action run hello.echo --value x` is invalid: `astrid/core/action_cli.py:32-35,49-64` has an empty `ACTIONS` mapping, constrains the id to its keys, requires `--request/--asset-map/--placement/--out`, and declares no `--value`. The recorded result is that no public CLI accepts an arbitrary installed action; the comparison belongs on MCP `invoke` and App `agentTool` registration, which are separate surfaces.
2. **R1.4 — three journeys, not one operation.** §6 traces the built-in `clip.trim` (`commands.py:106`, provider `commit.py:1269-1284`), pack capability execution (`mcp_server.py:109-112,384-412`), and whole-Tool session launch (§6c) as distinct journeys with no shared caller. The "two authoritative declarations of one fact" is a hypothesis requiring a new contract, not an observed identity.
3. **R1.13 — counts vs responsibilities.** D-8 is one canonical union plus four projections (not four authorities); D-7's three lifecycle vocabularies have different semantics and are a machine-enforcement deficit, not a duplicate fact; D-3's `canonical.py:284-292` membership check with an element-specific identity exception makes a single-grep proof insufficient; D-2 needs a caller/equivalence check before deleting the generic field.
