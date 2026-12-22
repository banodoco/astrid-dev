# Verdict — AG-WC-CA22

**Card:** AG-WC-CA22 (read-only verdict, route `N`, cluster `ci:C147–C150`, `ci:C382–C384`, `ci:C395`).
**Question:** pack-declared element kinds (`widgets`, custom kinds such as `glow`) and the third-party integration `KeyError`s — retired on purpose (D5, cited) or lost product behaviour?
**Base:** astrid-agent `release/18/plan-91` @ `40a40cc1e1fcd9a83c1047f3983688b652596367` (tree verified identical to the CA22 test tree below).
**Author:** `agent-green-orchestrator` (host `i-0f5ba4fcf5c3b74ef`), 2026-12-19.
**Prior art:** the 13 Dec `records-13dec/runs/AG-WC-CA22/a1/final.md` reached the same kind independently; this verdict re-runs the ids on the current base and settles the method.

## Verdict

**stale-test.** Pack-declared element kinds are *current* product behaviour: v3 pack manifests declare kinds under `extensions.elements.kinds` (`astrid/core/pack/canonical.py:712–716`, "The platform contract lets a pack declare element kinds under ``extensions.elements.kinds``") and ship them through **rendering declarations** (`astrid/core/pack/walkers.py:44,90`). The eight failing fixtures still write **schema_version 2** folders, and the loader now **quarantines every manifest that is not `schema_version == "3"`** — so their packs never reach the kind registry or the backend registry.

No D5 retirement is warranted: the behaviour the tests assert (a pack declares a kind and it loads, lists and reaches the SDK) is exactly what v3 supports. The fixtures are on the retired v1/v2 manifest format, not the retired behaviour.

## Per-id first failure (observed)

Run: `bash scripts/worker-env/agent-pytest.sh -v -rA <8 ids>` in the pinned worker environment (Python 3.13, runtime `35a1cda7` pins), on the `40a40cc1` tree. **8 failed, 0 passed.**

| Id | First failure |
| --- | --- |
| `tests/core/test_element_kind_registry.py::PackDeclaredKindLoadingTest::test_load_pack_elements_derives_pack_declared_kinds` | pack `demo` quarantined (`loader.py:90`, "Migrate to v3 and add it again"); derived kinds list is empty |
| `tests/core/test_elements_cli.py::ElementsCliTest::test_invalid_kind_error_lists_dynamic_valid_kinds` | `'...transitions, widgets]' not found in '...transitions]\n'` — declared kind never registered |
| `tests/core/test_elements_cli.py::ElementsCliTest::test_pack_declared_kind_is_searchable_in_cli` | `Lists differ: [] != ['glow']` |
| `tests/core/test_elements_cli.py::ElementsCliTest::test_pack_declared_kind_works_in_cli` | `2 != 0 : element kind must be one of [effects, animations, transitions]` |
| `tests/test_third_party_integration.py::test_env_backend_pack_registers_descriptor_and_dispatches_generate_image` | `KeyError: "unknown generation backend 'synth'; available: cloud, codex, local, openai, wavespeed"` (`astrid/core/generation/backends/registry.py:133`) |
| `tests/test_third_party_integration.py::test_env_discovery_populates_sdk_discovery_dto` | `KeyError: 'third_party_backend'` (`tests/test_third_party_integration.py:51`) |
| `tests/test_third_party_integration.py::test_env_element_pack_validates_loads_lists_and_reaches_sdk` | `ElementRegistryError: element kind must be one of [effects, animations, transitions]` (`astrid/core/pack/registry.py:147`) |
| `tests/timeline/test_timeline_elements_catalog.py::TimelineElementsCatalogTest::test_catalog_exposes_pack_declared_custom_kinds` | `ValueError: element kind must be one of [effects, animations, transitions]` at `astrid/core/element/catalog.py:71` → `astrid/core/pack/registry.py:147` |

Every failure emits the same root warning on stderr:

```
astrid.core.pack.loader:loader.py:90 quarantined optional pack '<demo|third_party_backend|third_party_elements>':
  Pack manifest needs an explicit schema upgrade. Migrate to v3 and add it again.
```

## Cause, with file:line

1. **Quarantine.** `astrid/core/pack/loader.py:298` files any pack whose `pack.schema_version != "3"` as a `QuarantinedPack` with reason *"Pack manifest needs an explicit schema upgrade. Migrate to v3 and add it again."* (`:172`; the v1/v2 branch is chosen by `_legacy_schema_refusal`, `:261`). `loader.py:90` logs it.
2. **Registry never sees the pack.** The element-kind registry is built only from *discovered* pack definitions (`astrid/core/element/registry.py:299`, `_element_kind_registry_for_packs(pack_defs)`), and the backend registry iterates *discovered* manifests only (`astrid/core/generation/backends/registry.py:184`, `discover_pack_metadata(...)`). A quarantined pack contributes neither.
3. **Consequence.** `ElementKindRegistry.normalize` (`astrid/core/pack/registry.py:147`) and `GenerationBackendRegistry.get_descriptor` (`astrid/core/generation/backends/registry.py:133`) fall back to the built-ins (`effects, animations, transitions`; `cloud, codex, local, openai, wavespeed`), and the asserted declared kinds/backends (`widget`, `widgets`, `glow`, `synth`, `third_party_backend`) are unknown.
4. **The fixtures write v2.** `tests/core/test_element_kind_registry.py:387`, `tests/core/test_elements_cli.py:25` (`write_custom_pack`) and `tests/timeline/test_timeline_elements_catalog.py:81` all write `"schema_version": 2`; `tests/test_third_party_integration.py` builds its `env-packs/` from the same v2 helper shape. Under the loader they are quarantined before any kind assertion runs.

**Correction to the card's draft cause:** `astrid/core/timeline/onscreen.py:31` `_ELEMENT_KINDS = (effects, animations, transitions)` is *not* the culprit — it is defined once and is not the registry that refuses the kind. `pack/registry.py:147` only lists built-ins because the declaration was never discovered, not because the kind set was closed in product code.

## Type and evidence (triage rule 2)

- **Kind: stale-test** — the behaviour changed on purpose (v3 manifest, rendering declarations) and the fixtures were not updated.
- **Source that states the new behaviour and postdates the fixtures' last change:** the v3 contract is stated in-tree at `astrid/core/pack/canonical.py:712–716` (pack-declared kinds) and implemented at `astrid/core/pack/walkers.py:44,90` (rendering declarations). The quarantine message itself is the product statement of the change (`loader.py:172`).
- **Not retired under D5:** v3 still supports declared kinds by contract and passing tests exercise the v3 form (`tests/test_sdk_public_surface.py:542,694` write `"schema_version": 3`). No removed user path; no refusal test is owed.
- **Not a product bug:** the loader's v1/v2 quarantine is intended; nothing the fixtures do is supported today.

## Proposed fix (rule 3, stale-test)

Migrate each failing fixture to the v3 manifest form already used in-tree, instead of the folder-scan v2 form:

- `schema_version` → `3`, `pack_api` → `"2.0"`, add `documentation: {"kind": "none", "reason": ...}`;
- keep `extensions.elements.kinds` (`["widgets"]`) and `extensions.generation.backends` (`["synth"]`);
- move the element under `rendering/elements/widgets/glow` and add the rendering declaration `{"widgets/glow": {"type": "element", "path": ..., "resources": [...]}}`.

Files:
- `tests/core/test_element_kind_registry.py` (the failing id's fixture, ~`:373–420`) — test-only; siblings that call `load_pack_manifest` directly already pass.
- `tests/core/test_elements_cli.py` (`write_custom_pack`, ~`:16–60`).
- `tests/timeline/test_timeline_elements_catalog.py` (~`:65–125`).
- `tests/test_third_party_integration.py` + its `env-packs` helper — the three third-party ids build packs outside this card's four allowed files; **route the helper change separately** (its `env-packs/` fixture is not in this card's scope).

## Held-file check

Read-only card; no merge. R18-0 keeps every read-only diagnosis card free (`tasks.md` §Free and held). No file this verdict needs is on the held list; `astrid/core/element/catalog.py` (dependable, Plans 125/128) is read, not changed.

## Method

- Reproduction: `bash scripts/worker-env/agent-pytest.sh -v -rA` over the eight ids in `records-13dec/cards/AG-WC-CA22.ids`, in the pinned worker environment, on a `40a40cc1`-equivalent tree (8 failed, 22.3 s).
- Source: read at `40a40cc1`; line numbers above are from that tree.
