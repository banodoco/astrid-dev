# FI-3 — Audit public SDK, shell and view replaceability

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-3` (route `X`, depends on `FI-1`). **Deliverable:** the public-vs-private capability matrix for default and third-party views; the proposed minimum portable host/SDK and video-specific module boundary; one alternative timeline-view witness and one non-video view witness; what can be deleted or reused. Layout/bind/open/focus are routed to Plans 24/45/46, not a second framework.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, product test, build, GPU, paid provider or migration was performed. Every path, symbol and line range below was **re-resolved against the §1 SHAs**, not against the 26 November 2026 planning observation in [investigation.md](../investigation.md) (which named `cc1d48f0…` for the App).

## 1. Pinned tuple and read locations

| Repository | Ref | Commit | Read here from |
| --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `/tmp/prod/rt` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | `/tmp/prod/ag` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | `/tmp/prod/app` |
| `banodoco/astrid-dev` | `main` | read at the worktree branch `records/19/plan-106-fi-3` | write worktree |

The App SHA is the §1 tuple of [FI-1](fi-1.md) and is unchanged. All findings below are findings about the **R18-era App**, which is the correct subject for an R19 read-only trace ([FI-1 §1](fi-1.md)).

## 2. The public SDK is an in-repo alias, not a package

- `@astrid/editor-sdk` is a TypeScript path alias to the App's own tree: `tsconfig.json:15` and `tsconfig.app.json:23` both map `"@astrid/editor-sdk": ["./src/sdk/index.ts"]`. There is no separate built/consumed package: `package.json:2` still names the app `vite_react_shadcn_ts`.
- `src/sdk/index.ts` is 250 lines of **named re-exports only** (no logic, no side effects). It is organised into: ids/dispose, commands, chrome, diagnostics, manifest & contribution kinds, packaging, lifecycle, capabilities, settings, state-repository contracts, context, ui, familyBridge, projectRequirements, `core/families/*`, and `video/*` (families, composition, rendering, timeline, assets, exports, live data, transcript).
- **The core barrel unconditionally re-exports about forty *value* symbols from `./video/*`** (`src/sdk/index.ts:115`, `:117`, `:125`, `:141–145`, `:151–166`, `:200–217`, `:233–248`), e.g. `sourceToTimelineTime` (`:115`), `createTimelineOverlayGeometry` (`:117`), `BUILTIN_CLIP_TYPES` (`:203`), `TimelineVersionConflictError` (`:202`). So importing the SDK pulls video/timeline/composition/rendering modules into the module graph; the *video-specific* surface is not behind a separate entry.
- There is a deliberate value-export ceiling enforced by test: `src/sdk/__tests__/sdk-boundary.test.ts` is the public-alias boundary suite (4,934 lines) and asserts a value-export count ceiling below 96 with no forbidden internal names as value exports or namespace properties.

Reading: the "public SDK" today is a **compile-time facade over one app** (`@/` root alias), not an installable contract. An independent tool can only use it inside this repository's build; packaging/PnP identity is Plan 100 `NF-1`/`NF-5` territory, recorded here, not decided.

## 3. Contribution kinds and slots: panels, never a view

Single source of truth is `src/sdk/video/families/contributionKinds.ts`; `src/sdk/manifest.ts` re-exports and validates it.

- `VideoContributionKind` union — `contributionKinds.ts:17–54`: 22 kinds — `slot, dialog, panel, inspectorSection, timelineOverlay, command, keybinding, contextMenuItem, parser, outputFormat, searchProvider, metadataFacet, assetDetailSection, process, effect, transition, clipType, shader, automation, agentTool, dataKind, agent`.
- Runtime array/set — `contributionKinds.ts:55`, `:81`; re-exported as `KNOWN_CONTRIBUTION_KINDS`/`_SET` — `manifest.ts:143`, `:146`. The count is pinned by test: `src/sdk/boundary.test.ts:791–792` ("KNOWN_CONTRIBUTION_KINDS has exactly 22 kinds").
- Slot names the host shell recognises — `manifest.ts:61–73` / `:151–164`: `header, toolbar, leftPanel, rightPanel, codePanel, writingPanel, stagePanel, timelineFooter, statusBar, dialogs, assetPanel, inspectorPanel`. Placements — `manifest.ts:172–193`. Unknown kind/slot is a validation error — `manifest.ts:528–531`, `:580–583`.
- **There is no `view`, `body`, `timeline`, or stage-replacing slot.** Every slot is a *region inside* the one video-editor shell. `codePanel`, `writingPanel`, `stagePanel` are not implemented and render as inert placeholders — `src/tools/video-editor/components/TimelineEditorShellReservedSlots.tsx:4–8` (`RESERVED_SLOT_NAMES`), `:10–14` (milestones `M4/M4/M3`). The `stage` creative member is likewise a reserved stub (`src/sdk/context.ts:156`, milestone `M5` at `:174`).

**R1.7 correction — the view oracle is the closed kind/slot vocabulary, not a substring search.** The finding this lane supports is the narrower one: `VideoContributionKind` is a **closed 22-kind union** (§3, `contributionKinds.ts:17-54`) with **no `view`/body kind**, the 12 slot names are all regions *inside* one shell (§3), and the timeline body is a **static module alias** with no registry key (§5). That is a statement about the **declared vocabulary and the host-mount path**, validated at `manifest.ts:528-531,580-583`. It must **not** be restated as "there are no `view` matches in `src/sdk/index.ts`": that file **does** contain `view` occurrences at lines **61, 118, 138, 176 and 201** (including the re-export of `./video/timeline/viewState`), so a substring-absence oracle is **false**. FI-9 §3.4/§3.7 and FI-10 F-2/F-18/F-19/L-13–L-16/D-10 carried that false oracle; §3/§5 here are the source of the correct one. §10–§12 remain **requirements** (a view-mount seam, keep/reuse/delete), not observed capabilities — the first unavailable public operation is "mount a whole alternate view" (§9, row 8).

## 4. What an extension context actually exposes

`ExtensionContext` — `src/sdk/context.ts:311–350` — has exactly these members: `apiVersion`, `extension`, `chrome`, `services{settings,i18n,diagnostics}`, `creative` (mostly throwing stubs), `commands`, `ui`, `effects`, `transitions`, `clipTypes`, `shaders`, `agentTools`, `liveSceneAuthoring?`, `dataKinds`.

- `CreativeContext` — `context.ts:124–158` — is the **creative data** surface (project documents `:103–110`, timeline ops/reader, timelineView, proposals, assets, materials, sessions, export, projectObjects, reserved `stage`/`writing`), with a per-member milestone map at `:161–176` and `ExtensionNotImplementedError` stubs at `:182–221`.
- `ExtensionUiService` — `src/sdk/ui.ts:116–129` — exposes **only** `registerRenderer(renderId, renderer)`. Its doc comment states the rule: "No other UI surface is exposed: chrome/slot placement, dialogs, and panels are governed by their own manifest contributions and services" (`ui.ts:107–114`).
- The context surface is *frozen and enumerated* and asserted by test — `src/sdk/boundary.test.ts:362` ("ExtensionContext — no internal members exposed"), `:393` ("has exactly the expected own property names"), `:512` ("does not expose DataProvider"), `:524` ("does not expose applyEdit"), `:536` ("does not expose timeline store"), `:547` ("does not expose internal ops"), `:558` (`services` has exactly 3 members), `:581` (`chrome` has exactly 5 methods), `:588` (`creative` has exactly 14 frozen stubs), `:624`/`:636` (context frozen; cannot add properties).

## 5. Mount paths — the default view and an extension panel

**Default view (built-in, no registry substitution).**

| Hop | Path:line |
| --- | --- |
| Route renders the app shell | `src/tools/video-editor/pages/VideoEditorPage.tsx:60` imports `AstridVideoEditorShell` |
| App shell wrapper | `src/tools/video-editor/components/AstridVideoEditorShell.tsx:6`, `:53` — mounts `TimelineEditorShellCore`; also aliased as `VideoEditorShell` (`components/VideoEditorShell.tsx:1`) |
| The shell | `src/tools/video-editor/components/TimelineEditorShellCore.tsx` (1,213 lines; export at `:1213`) |
| The timeline body | `components/TimelineEditor/TimelineEditor.tsx` is a **static alias**: `export { AstridTimelineEditor as TimelineEditor } from '…/AstridTimelineEditor.tsx'` — a module binding, not a registry lookup |

There is no registry, key, or manifest field that selects the timeline body. Substituting it means replacing an `import` in app source.

**Installed extension / whole-tool slot.**

| Hop | Path:line |
| --- | --- |
| Manifest declares `kind:"slot", slot:<name>` | `manifest.ts:83–129`, validated `:580–583` |
| Slot → owner mapping built from manifests | `src/tools/video-editor/components/useVideoEditorShellSlots.tsx:49–66` |
| Slot renderer resolved, wrapped in an error boundary | `useVideoEditorShellSlots.tsx:23` (`useVideoEditorSlotRenderers`), `:74–90` (`resolveSurfaceSlot`) |
| Panel contributions portalled | `src/tools/video-editor/runtime/ExtensionPanelHost.tsx:2`, `:95` (`createPortal`), `:55` (`panel.render(props)`) |
| Render context type | `src/tools/video-editor/runtime/extensionSurface.ts:56–73` — `VideoEditorRenderContext` **includes `provider: DataProvider`** |

Reading: the extension path is real but **panel-shaped**. A slot renderer receives a `VideoEditorRenderContext` whose `provider` is the private `DataProvider` (`extensionSurface.ts:70`). The shell can be *extended in regions*; it cannot be *replaced*.

## 6. The private-dependency wall

A third-party view must import internals that `src/sdk/index.ts` does not export. Confirmed on the one in-repo precedent (§11) and on the shell itself:

- `TimelineEditorShellCore.tsx` imports private state/context/ui: `@/shared/state/panesStore.ts`, `@/shared/state/selectionStore.ts`, `@/shared/contexts/AgentChatContext.tsx`, `@/shared/components/ui/*`, `@/integrations/runtime/recoveryCard.ts`, `@/tools/video-editor/hooks/timelineStore.ts`, `:useKeyboardShortcuts`, `:useTimelineRealtime` (import block, `TimelineEditorShellCore.tsx:1–80`).
- The core private dependency is the runtime context — `src/tools/video-editor/contexts/VideoEditorRuntimeContext.tsx` (`useVideoEditorRuntime`) — plus the timeline store hooks in `hooks/timelineStore.ts`, `VideoEditorProvider.tsx` / `EditorRuntimeProvider.tsx`, and the shared scaffold `contexts/editorRuntimeAssembly.tsx`.
- "Portable" hooks exist but are **not** in the barrel: `src/tools/video-editor/browser/hooks.tsx` is marked `@publicContract` (read-only `VideoEditorHost`, timeline state selectors) yet is not re-exported by `src/sdk/index.ts`.
- `admitted-elements.ts` holds a **module-level singleton** (global, not context-scoped), and `astrid-element-components.tsx` resolves installed/admitted elements — a second mount context a portable host would have to reproduce.

## 7. The boundary rules and how they are enforced

The intended boundary is encoded as executable rules, not prose:

- `src/sdk/boundary.test.ts:213` ("Flagship local extension — import boundary"); `:228` — "imports exclusively from `@astrid/editor-sdk` (no video-editor internals)"; `:243` — "has no bare-specifier imports other than `@astrid/editor-sdk`".
- `src/sdk/examples-governance.test.ts` — every example imports **only** from `@astrid/editor-sdk` (no `src/tools/video-editor` deep imports), and public exports are exercised by examples unless matrix-deferred.
- `src/sdk/__tests__/sdk-boundary.test.ts` — the public-alias boundary (value-export ceiling; no forbidden internal names).
- `src/sdk/extension-security-boundary.test.ts` (197 lines) — manifest least-privilege: bundled extensions valid with empty `permissions`/`processes`, command namespace, undeclared targets, unsafe icons, size limits.
- CLI enforcement: `scripts/quality/check-video-editor-sdk-imports.mjs`, wired as `check:video-editor-sdk-imports` (`package.json:51`) and run inside `test:arch` (`:37`) and `test:extensions` (`:38`).

So the rule "extensions import only the SDK" is **enforced for extensions**. The complementary fact — "the shell itself is built from private internals" — is true and unenforced, because the shell is host code, not extension code.

## 8. Trust model (documented, quoted)

`docs/extensions/trust-and-security.md` (status: describes shipped M4-09c loader):

- "Direct and installed extensions therefore execute as code in the editor page: they share its JavaScript realm, origin, and main thread." — `:49–52`
- "There is no sandbox for extension code: extension modules run same-thread, in the App's realm and origin, and no Worker or iframe isolates them." — `:58`
- "Treat every executable extension as trusted code." — `:62`
- "There is no permission enforcement: manifest permissions are descriptive and the loader does not enforce them." — `:104`
- "The App does not provide a separate JavaScript realm, Worker isolation, an extension-specific CSP boundary, a capability broker for general browser APIs, or code-signing verification." — `:117–119`
- Only the **world preview iframe** is sandboxed (`allow-scripts`, no `allow-same-origin`, opaque origin) — `:123–127`; it "does not change the execution context or privileges of extension modules loaded by the extension loader" (`:145–147`).

Reading: a "minimum portable host" is a **capability and packaging** question, not a sandbox question. Any design that assumes extension/view isolation does not exist today and was not claimed.

## 9. Public-vs-private capability matrix

| Capability a view needs | Public today? | Surface / blocker |
| --- | --- | --- |
| Declare contributions | **Yes** | `manifest.ts` (`ExtensionManifest`, `KNOWN_CONTRIBUTION_KINDS`) |
| Render into a named region | **Yes** | `slot`/`panel`/`dialog`/`inspectorSection`/`timelineOverlay` + `ctx.ui.registerRenderer` (`ui.ts:116`) |
| Register commands / keybindings / menus | **Yes** | `command`/`keybinding`/`contextMenuItem` kinds; `ctx.commands.registerCommand` (`context.ts:285`) |
| Settings, i18n, diagnostics, chrome | **Yes** | `context.ts:325–329`, `:323` (`chrome`) |
| Read the timeline | **Partial** | `ctx.creative.reader` (`context.ts:131`) is milestone-stubbed; live read hooks are private (`browser/hooks.tsx`) |
| Mutate the timeline | **Yes (scoped)** | `ctx.creative.timeline` (`TimelineOps`, `context.ts:129`) |
| Selection / playback / viewport | **Partial** | `ctx.creative.timelineView` (`context.ts:140`) is provider-owned; the shell reads `selectionStore`/playback privately |
| Mount a whole alternate view | **No** | No view/body slot (§3); requires app-source edit (§5) |
| Reach provider / stores | **No — by design** | asserted absent (`boundary.test.ts:512/536`) |
| Style/theme primitives | **No** | `VIDEO_EDITOR_THEME_VARS` and `@/shared/components/ui/*` are private app modules |
| Undo | **Via command** | inverse is an ordinary Agent-authored command, not a UI surface |

## 10. Proposed minimum portable host/SDK and the video-specific boundary

Derived from §5–§9, kept deliberately small:

- **Portable (host-neutral) primitives — promote to the public SDK:** a view *mount* contribution kind (`slot: 'stage'` already reserved, `TimelineEditorShellReservedSlots.tsx:4–8`) that returns a React node; a read-only host-state hook set (already drafted, `browser/hooks.tsx`); the timeline read/observation hooks currently private (`contexts/VideoEditorRuntimeContext.tsx`); and a theme/token module. These are already generic in shape.
- **Video-specific modules — keep private behind the boundary:** `TimelineEditorShellCore`, `AstridTimelineEditor`, the timeline store, `panesStore`/`selectionStore`, `AgentChatContext`, the effect/transition/clip-type registries, `MediaSelection` and the reference projection. Nothing here is domain-neutral.
- **Do not build a second framework.** Layout/bind/open/focus stay with Plans 24/45/46 (§13). FI-3 proposes a *seam*, not a shell rewrite.

## 11. Witnesses

- **Alternative timeline view witness (exists, internal-only):** `src/tools/video-editor/examples/CustomTwoPaneVideoEditorExample.tsx` — a two-pane shell that composes `VideoEditorProvider` (`:145`) with `PreviewPanel`, `TimelineEditor` (`:90`), `PropertiesPanel`, asset panel, and resolves `slotRenderers.{header,toolbar,leftPanel,rightPanel,statusBar,timelineFooter,dialogs}` (`:45–126`). It is **not routed** in the app (no `TOOL_ROUTES` entry, §5) and is exercised only by a test (`src/tools/video-editor/components/__tests__/PreviewPersistence.test.tsx:453`). It imports **10 private `@/tools/video-editor/*` modules** (`:1–19`). It proves a swapped view is *possible by copying host internals* — and is the exact falsifier for "the public SDK suffices".
- **Non-video view witness:** **none exists.** Every example under `src/examples/` declares a slot/panel/effect/command, not a view (`hello-world-extension.ts`, `stage-canary-example.ts` — the latter only exercises diagnostics over the `stagePanel` canary). `src/app/demo/AstridDemoSurface.tsx` is a second *host* (it composes `EditorRuntimeProvider` + the public element host + public timeline service hooks) but reuses the same video surface, so it is not a non-video witness.

## 12. Keep / reuse / delete

- **Keep:** the manifest/contribution-kind authority (`contributionKinds.ts`), the boundary tests and the `check-video-editor-sdk-imports` CLI gate — they are the enforcement an independent author relies on.
- **Reuse:** `editorRuntimeAssembly.tsx` (already shared by both providers); the `@publicContract` hooks in `browser/hooks.tsx` (promote rather than rewrite).
- **Extract:** a view-mount contribution kind over the already-reserved `stagePanel`/`stage` names.
- **Delete/avoid:** do not add a second shell, a second store, or a second declaration surface. The duplicate to watch is the **two-pane example itself**: if a view seam lands, it should become the first SDK-only consumer, not a permanent private-import fixture.

## 13. Plan overlap (do not re-own)

- **Plan 24 (liquid-workspace):** layout/bind/open/focus of the workspace.
- **Plan 45 (component-connections), Plan 46 (agent-workspace-operations), Plan 47 (pack-stress-tests):** the connection/operation/stress surface for tools.
- **Plan 78 (live custom-element editing):** live authoring and update of element components.
- **Plan 15 (openshell safe execution):** the execution/sandbox boundary.
- **Plan 100 `NF-1`:** the downstream contract/conformance owner that folds these findings in.

FI-3 owns only the **public-SDK/shape** finding: which affordances are public, and that no view-mount seam exists.

## 14. Evidence limits and deficits

- **Read-only, no execution.** No product test, build, or probe was run; the boundary suites above were read, not executed. Their assertions are quoted as *intent*, not as a verified green run.
- **Installed/packaged identity unverified.** §2's alias finding is static; whether an installed deployment resolves `@astrid/editor-sdk` identically is [FI-1's installed-tuple deficit](fi-1.md) (§7), not resolved here.
- **`vendor/astrid-build-inputs`** paths referenced by `trust-and-security.md` (`:123–147`) were not read at this pin; the world-preview claims are quoted from the doc, not re-derived.
- **No non-video precedent exists**, so the non-video witness is a *gap statement* (§11), not a source citation.

## 15. Handoff

- **To `FI-9`/`FI-10`:** the view-swap journey's oracle ("swap view and return to default … no special privilege", investigation.md) is **not satisfiable through the public SDK at this pin**; the smallest missing affordance is a view-mount contribution kind (§10), and the reproduce is §11's example.
- **To Plan 100 `NF-1`:** the SDK is an in-repo alias (§2), the contribution vocabulary is 22 kinds / 12 slots with no view kind (§3), and the context surface is frozen and enumerated (§4). These are the contract facts to fold in.
- **To the orchestrator:** FI-3 completeness is the capability matrix (§9), the boundary proposal (§10), the two witnesses with their honest status (§11), the keep/reuse/delete list (§12) and the limits (§14).

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.7 — the view-swap oracle.** §3/§5 are the correct oracle: a closed 22-kind vocabulary with no view kind plus a static-alias mount, validated at `manifest.ts:528-531,580-583`. The false "zero `view` matches in `src/sdk/index.ts`" oracle (used by FI-9/FI-10) is rejected here — the pinned file has `view` at lines 61, 118, 138, 176 and 201, including `./video/timeline/viewState`. §10–§12 are requirements, not observed capabilities.
