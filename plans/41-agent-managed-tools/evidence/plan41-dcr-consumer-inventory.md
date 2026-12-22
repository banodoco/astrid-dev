# Plan 41 — `DynamicComponentRegistry.ts` consumer inventory (Move B Wave 2 prep)

**Evidence for:** `41-6` ("Migrate every `DynamicComponentRegistry.ts` consumer onto the one content-addressed admission/loading path, then delete `DynamicComponentRegistry.ts`").
**Source pin:** `banodoco/astrid-app` `857acedc05305576a2d998579e697004e46068ee` (`release/19/plan-24`, verified `git rev-parse HEAD`).
**Method:** read-only. Static inventory of every symbol reference; no product file changed, no test run, no spend.
**Status:** prep record only. It edits no `tasks.md` row and no `rounds.md`. Dispatch of `41-6` still needs the lane's ordinary go.

---

## 1. The class and its public surface

`src/tools/video-editor/runtime-components/DynamicComponentRegistry.ts` (132 lines).

| Member | Lines | Kind |
| --- | --- | --- |
| `DynamicComponentRegistryOptions<TProps,TSchema>` | 4–12 | exported interface (`builtIn`, `compile`, `compileAsync`, `schemasEqual?`, `normalizeName?`) |
| `class DynamicComponentRegistry<TProps, TSchema = unknown>` | 20–130 | exported class |
| `subscribe` | 43–46 | public |
| `getSnapshot` | 48 | public |
| `batch` | 50–61 | public (async batch-admission depth counter) |
| `register` | 63–71 | public (sync source compile) |
| `registerAsync` | 73–84 | public (async source compile, stale-guarded) |
| `unregister` | 86–92 | public |
| `get` | 94–97 | public (**built-in precedence**: `builtIn[name] ?? dynamic[name].component`) |
| `getCode` | 99–101 | public |
| `getSchema` | 103–105 | public (schema lookup) |
| `listAll` | 107–109 | public |
| `isDynamic` | 111–114 | public |
| `getAllDynamicCode` | 116–120 | public |
| `_notify` | 122–129 | protected (version bump + listener fan-out) |
| re-export `CompileResult` | 132 | pass-through of `./compileWithGlobals.ts` |

The compile legs (`compile`, `compileAsync`) are injected by the caller; the pipeline's only compiler today is `runtime-components/compileWithGlobals.ts` (sucrase, in-browser source transform).

## 2. Direct importers of the module — complete

`grep -rn "DynamicComponentRegistry" src` at `857acedc` returns exactly these files:

| File | Line | Form |
| --- | --- | --- |
| `runtime-components/index.ts` | 9–12 | barrel re-export (`DynamicComponentRegistry`, `DynamicComponentRegistryOptions`) |
| `effects/DynamicEffectRegistry.ts` | 4 | `class DynamicEffectRegistry extends DynamicComponentRegistry<EffectComponentProps, ParameterSchema>` |
| `sequences/DynamicSequenceRegistry.ts` | 4 | `class DynamicSequenceRegistry extends DynamicComponentRegistry<SequenceComponentProps, object>` |
| `runtime-components/DynamicComponentRegistry.test.tsx` | 3 | the class's own unit test |

**The class is never instantiated outside its two subclasses.** There is no third importer, so deletion touches exactly these four files plus the call sites in §3.

## 3. Production call sites, by API member

### 3.1 Instantiation

| Site | Code | Live? |
| --- | --- | --- |
| `effects/index.tsx:102` | `effectRegistry = new DynamicEffectRegistry(allBuiltInEffects)` inside `getEffectRegistry()` | **deprecated bridge** — the function carries an explicit `@deprecated Legacy compatibility bridge for provider-unaware renderers and tests` (`effects/index.tsx:95-99`) |
| `sequences/SequenceComponentRegistryContext.tsx:42` | `useMemo(() => new DynamicSequenceRegistry({}), [])` | mounts, but its payload is already severed (see 3.3) |

### 3.2 Effects side — `getEffectRegistry()` consumers

| Site | Member used | Guard |
| --- | --- | --- |
| `effects/index.tsx:130` | `get(name)` — inside `lookupEffect()` | none (the legacy path itself) |
| `effects/index.tsx:264,284` | `getSchema(continuousEffect.type)` | `legacyRegistry = effectRegistrySnapshot ? null : getEffectRegistry()` |
| `effects/index.tsx:319` | `getSchema(entranceType ?? '')` | same |
| `effects/index.tsx:354` | `getSchema(exitType ?? '')` | same |
| `compositions/EffectLayerSequence.tsx:79` | `getSchema(clip.continuous.type)` | `shouldUseLegacyFallback = !effectRegistrySnapshot && !providerRegistryContext` |
| `compositions/EffectLayerSequence.tsx:51` | `lookupEffect(continuousEffects, …)` (which calls `get()`) | same `shouldUseLegacyFallback` |
| `runtime/exportGuard.ts:234-236` | `listAll()` — merges dynamic effect ids into `effectTypes` | `try { … } catch { /* built-in set is sufficient */ }` |

Every effects-side call site is already behind an "is the modern registry absent?" guard. The **live** effect path is `hooks/useEffectRegistry.ts:54-…` → `effects/registry/EffectRegistry.ts` (`createEffectRegistry()`) with the adapters in `effects/registry/adapters/effectSourceAdapters.ts` — that is pipeline A (§5), not this class.

### 3.3 Sequences side

| Site | Member used | Note |
| --- | --- | --- |
| `sequences/SequenceComponentRegistryContext.tsx:46` | `registry.subscribe`, `registry.getSnapshot` via `useSyncExternalStore` | the only live call |
| `sequences/SequenceComponentRegistryContext.tsx:50` | `entries` hard-coded `[]` | **payload severed** |
| `sequences/SequenceComponentRegistryContext.tsx:51` | `void components` | provider prop is accepted and discarded |
| `sequences/SequenceComponentRegistryContext.tsx:91-98` | `useSequenceComponentRegistry()` returns the instance | **no production consumer** — grep finds only the definition and a comment |

The provider's own comment states the position: *"Persisted code is retained as migration data, never compiled into the editor. Admitted pack components use AstridElementHost instead of this legacy source registry."*

### 3.4 No production caller of the write API

`register`, `registerAsync`, `unregister`, `getCode`, `getAllDynamicCode`, `isDynamic` and `batch` have **zero non-test call sites** in `src/` at `857acedc`. The only callers are `runtime-components/DynamicComponentRegistry.test.tsx`, `effects/DynamicEffectRegistry.test.tsx`. `.batch(` has no call site at all outside the class body (the `sequences/…Context.tsx:17` comment warns future devs not to call it during render — the call it warns about no longer exists).

## 4. Corrections to the call sites the plan cites

The plan page and brief name four call sites. Two are exact; two are stale at this pin and should be re-anchored before `41-6` is dispatched:

| Plan citation | Reality at `857acedc` |
| --- | --- |
| `DynamicEffectRegistry.ts:7` | correct — the `extends` clause |
| `DynamicSequenceRegistry.ts:12` | correct — the `extends` clause |
| `effects/index.tsx:102` | correct — the singleton mount |
| `sequences/registry.ts:274` | **comment only** (`"mirroring DynamicComponentRegistry's default normalizeName"`). The DB-stored **sequence** source path it stands for is already severed at `SequenceComponentRegistryContext.tsx:48-51`. No code loads sequence source into this registry. |

Two live consumers the plan does not list, both effects-side and both guarded: `compositions/EffectLayerSequence.tsx:51,79` and `runtime/exportGuard.ts:234-236`.

**Consequence for scope.** "Migrate every consumer" at this pin is smaller than the plan page implies: there is no DB-stored source producer left to move. `41-6` is (a) repoint the effects legacy fallback and the `exportGuard` id-enumeration onto the unified loader/manifest, (b) collapse the sequence context's vestigial registry to the same path or delete it, (c) delete the two subclasses and the class. The "stored user source moves onto the unified loader" clause is a **Plan 41 authoring** concern (cards `41-1`/`41-2`), not something `41-6` can migrate because no current caller feeds it.

## 5. The two pipelines (Move B target)

- **A — target, digest-verified compiled ESM.** `runtime/admittedElementLoader.ts` (`fetchVerifiedBytes` / `importRuntimeModule` / `assertHostSharedModules`, digest = sha256 of the served bundle `project-elements/<projectId>/<digest>.js`), `runtime/runtimeModuleImport.ts`, `runtime/extensionIntegrity.ts`; and the provider-scoped record registry `effects/registry/EffectRegistry.ts` fed by `effects/registry/adapters/effectSourceAdapters.ts`.
- **B — legacy, in-browser source compile.** `runtime-components/DynamicComponentRegistry.ts` + `runtime-components/compileWithGlobals.ts` (sucrase) + the two subclasses.

Move B deletes B. Nothing in B is reachable from the App's live mount path today (§3), which is what makes deletion a repo-local migration rather than a behaviour change.

## 6. What must stay (thin projections)

Per the owner amendments, these are **not** collapsed into one god-object and must survive the deletion:

- `runtime/clipTypeRegistrationService.ts:7-9` — live HMR and exactly-once disposal.
- `clip-types/ClipTypeRegistry.ts:158-170` — provider-scoped subscriptions.
- `astrid-agent/astrid/core/element/registry.py:161-191,320-330` — Python discovery/cache invalidation.

They live in other repositories/modules and reference DCR by neither import nor type, so `41-6` should not touch them.

## 7. Test inventory (files that must move or die with the class)

| File | Coupling |
| --- | --- |
| `runtime-components/DynamicComponentRegistry.test.tsx` | the class's own unit test — delete with the class (exercises `subscribe`/`getSnapshot`/`register*`/`getCode`/`unregister`) |
| `effects/DynamicEffectRegistry.test.tsx` | subclass behaviour, incl. `registerAsync` stale-guard (lines 82–89, 423–454) and built-in precedence (781) |
| `compositions/EffectLayerSequence.test.tsx` | seeds via `replaceEffectRegistry(new DynamicEffectRegistry(…))` (120–247) |
| `compositions/ClipEffectsSnapshot.test.tsx` | seeds via `replaceEffectRegistry` (164–214) |
| `runtime/exportGuard.test.ts` | asserts built-in `effectTypes` only (329–364); the `listAll()` block only *adds* dynamic ids, so these assertions hold whether or not the block exists — verify, do not assume |

`replaceEffectRegistry` is test-only in production terms (`@deprecated`, seeds the module singleton); its removal is part of the deletion, not a separate migration.

## 8. Not consumers — do not migrate

Distinct classes with their own `unregister`/`register` that a name-grep will surface and that are **out of scope**: `effects/registry/EffectRegistry.ts` (pipeline A target), `transitions/registry/TransitionRegistry.ts:261`, `shaders/registry/ShaderEffectRegistry.ts:289`, `clip-types/ClipTypeRegistry.ts:442`, `data-kinds/DataKindRegistry.ts:379`, `runtime/extensionRendererRegistry.ts:221`. None imports `DynamicComponentRegistry`.

## 9. Suggested `41-6` rows (for the manager to author — not written here)

1. Repoint `effects/index.tsx` `getEffectRegistry`/`lookupEffect`/`replaceEffectRegistry` and the four `getSchema` sites onto the provider-scoped registry; delete the module singleton.
2. Repoint `compositions/EffectLayerSequence.tsx:51,79` off the legacy fallback.
3. Repoint `runtime/exportGuard.ts:234-236` onto the manifest's effect-id enumeration.
4. Collapse `sequences/SequenceComponentRegistryContext.tsx` to the unified path (or delete it plus `DynamicSequenceRegistry.ts`), and drop the `sequences/registry.ts:274` comment's claim.
5. Delete `DynamicComponentRegistry.ts`, `DynamicComponentRegistryOptions`, the `runtime-components/index.ts` re-export, and both subclasses; retire the tests in §7 through the retirement ledger.
6. Focused proof: `runtime/exportGuard.test.ts` + `effects/DynamicEffectRegistry.test.tsx` + `compositions/EffectLayerSequence.test.tsx` + `compositions/ClipEffectsSnapshot.test.tsx` + `sequences/SequenceComponentRegistryContext` consumers, then one browser mount of the real editor showing a built-in and a `custom:` effect still render, with the class gone from the bundle.

## 10. Verification of this record

```sh
cd <astrid-app checkout at 857acedc>
git rev-parse HEAD                                   # 857acedc05305576a2d998579e697004e46068ee
grep -rn "DynamicComponentRegistry" src              # 4 files (§2)
grep -rnE "\.(registerAsync|getAllDynamicCode|isDynamic|getSchema|getCode|listAll)\(" src | grep -v '\.test\.'
grep -rn "\.batch(" src                              # no call sites outside the class
```
