# Plan 41 — Agent-facing pack/tool authoring, testing and updating: operations inventory

**Evidence for:** `41-1` ("Identify missing agent-facing operations in current pack authoring, tests and updates").
**Source pin:** `banodoco/astrid-agent` `release/19/plan-41` @ `895d76957cac23c8628673cfc33094444d6bb571` (verified `git rev-parse HEAD`). App pin for cross-reference: `banodoco/astrid-app` `release/19/plan-41` @ `e7ad73e88d479defc6e59cb51aa76f10d6ee4d02`.
**Method:** read-only. Static inventory of the agent's element/pack authoring, test and update surfaces plus targeted `grep` for the operations the plan's outcome needs; no product file changed, no test executed, no spend. (The agent repo's Python environment is not installed on this host, so this card records pinned source and the exact test files that pin each behaviour rather than a green test run.)
**Status:** prep record only. It edits no `tasks.md` row and no `rounds.md`. Dispatch of `41-2` still needs the lane's ordinary go.

---

## 1. Existing authoring operations

**Element CLI — `python3 -m astrid.core.element.cli …`** (`prog` at `astrid/core/element/cli.py:67`; `main` at `cli.py:25`). It is **not** a top-level `astrid …` verb: `astrid/console.py:143-146` and `astrid/omp_agent.py:732-735` route only `packs`, `engines`, `machines`, `action`.

| Operation | `path:line` | Entrypoint | What it does |
| --- | --- | --- | --- |
| `list`/`ls` | `cli.py:68`, `cli.py:137` | `_cmd_list` | Projects the registry (optional `--kind`, `--pack`); `--json` emits `to_capability_handle` + `_authoring`. |
| `search` | `cli.py:75`, `cli.py:145` | `_cmd_search` | Ranked search over descriptors via `astrid.core.search.run_search`. |
| `inspect` | `cli.py:82`, `cli.py:189` | `_cmd_inspect` | Resolves via alias resolver + `registry.get(kind,id)`; `--json` adds the handle and, with `--realm/--project`, `project_authoring`. |
| `validate` | `cli.py:89`, `cli.py:215` | `_cmd_validate` | Loads element(s) through the registry and prints `kind/id: ok`. No schema/behaviour check; **no `--json`**. |
| `project-pack init` | `cli.py:94`, `project_packs.py:303` | `init_project_pack` | Scaffolds a v3 pack (`pack.yaml`, `docs/SKILL.md`) outside the checkout, publishes a Runtime document, writes `selection.json`. |
| `project-pack inspect` | `project_packs.py:491` | `inspect_project_pack` | Reads pack + Runtime doc, parses declared elements, reports `admitted`/`not-yet-admitted`/`source-invalid`. |
| `project-pack admit` | `project_packs.py:513` | `admit_project_pack` | Validates imports, captures a byte-exact snapshot, compiles TSX→ESM (`project_packs.py:455`), ingests a CAS snapshot object and CAS-publishes admissions. |
| `project-pack materialize` | `project_packs.py:675` | `materialize_project_pack` | Rebuilds the derived selection index from stored admissions. |
| `project-pack resolve` | `cli.py:39`, `project_packs.py:866` | `resolve_admitted_element` | Resolves one owner-qualified `{packId,id,kind,revision}` to a descriptor + binding, verifying snapshot bytes. |
| `--pack-root` discovery | `cli.py:73`, `registry.py:207-225` | `_pack_roots` | Adds extra pack roots (`ASTRID_PACKS_PATH` also honoured) — additive, no Runtime needed. |

**Pack CLI — `astrid packs …`** (`astrid/console.py:145`, `astrid/omp_agent.py:734`):

| Operation | `path:line` | Entrypoint | What it does |
| --- | --- | --- | --- |
| `new` | `cli_parser.py:102`, `cli_basic.py:674`, skeleton `cli_basic.py:572` | `_handle_new`/`_create_pack_skeleton` | v3 starter for `--starter standalone/wrapper/nested` and `--role action\|ui\|rendering\|shared` (`cli_basic.py:61`, `cli_basic.py:327-329`); emits actions/ui/renderer files — **no `elements/<kind>/<id>/` folder**. |
| `validate`/`check` | `cli_parser.py:88`, `cli_basic.py:415`, `pack/validate.py:1420` | `_handle_validate` | Static structural + semantic validation of a pack dir; `--json`, `--warnings`. |
| `inspect` | `cli_parser.py:165`, `pack/cli_inspect.py:21` | `_handle_inspect` | Per-pack detail; `--agent` subset. |
| `list` / `status` / `search` / `agent-index` | `cli_parser.py:136,186,239,216` | `cli_basic`/`cli_search` handlers | Discovery, effective status, ranked search, machine index. |
| `add` / `remove` | `cli_parser.py:61`, `cli_manage.py:319,389` | `_handle_add`/`_handle_remove` | One dependency-group transaction through a git source. |
| `update` / `rollback` | `cli_parser.py:64,77`, `cli_manage.py:570,598` | `_handle_update`/`_handle_rollback` | Group install to a revision / restore the previous generation, with fsync-checked exchange and consent prompts (`cli_manage.py:548-568`). |

**Catalog projection (App-facing):** `scripts/gen_element_catalog.py` writes `astrid/packs/rendering/elements/catalog.ts` (`gen_element_catalog.py:23,56`) from `catalog.list_element_descriptors` (`catalog.py:78`); `--check` reports staleness (`gen_element_catalog.py:196`).

**Timeline verbs that carry element identity** (`astrid/core/cli/domain_timelines.py:1576` `CommandSpec("elements")`, `:1043` `_configure_update_element`): `astrid timelines elements <ref>` → `packs/timeline/cli.py:1467` → `timeline_element_authoring` (`project_packs.py:904`); `astrid timelines update-element` → `cli.py:1480` → `sdk/remote.py:1416`/`sdk/timeline_elements.py:238`; `place-element` → `cli.py:1489` → `sdk/remote.py:1420`. These are Runtime-client backed and require `--realm`/`--expected-head`.

## 2. Existing test surface

| File | Pins |
| --- | --- |
| `tests/core/element/test_element_metadata.py` | Metadata contract: valid block (`:42`), role vocabulary / `x-*` (`:46`), text/geometry/preset param existence (`:53,60,66`), reserved clip-field refusal (`:70,82`), name reserved-for-later not enforced (`:93`), loader raises per problem (`:121-135`). |
| `tests/core/test_element_definition_io.py` | `ElementDefinition` IO: ports tuples (`:41,61`), asset normalisation + rejection of missing/traversal/absolute/dir (`:124-218`), capability-handle propagation (`:234,259`), real pack IO (`:298-366`), `runtime.adapter` makes `component.tsx` optional (`:404-458`). |
| `tests/core/test_element_kind_registry.py` | Builtin kind constants/normalisation (`:39-133`), custom descriptors + atomic `register_many` (`:143-322`), invalid declarations (`:341-359`), pack-declared kinds loading/walkers (`:372-714`), typo detection (`:775-783`). |
| `tests/core/test_element_catalog_cutover.py` | Workspace tree is not an element source; only packs supply elements (`:16`). |
| `tests/core/test_elements_registry.py` | Registry behaviour: clip-type alias → schema (`:88`), selected-definition during provider exchange (`:125`), single discovery for a stable tree (`:190`), retry after in-process install (`:214,256`), cache hit does not resample state (`:335`), dynamic kind export (`:370`), singular aliases (`:375`). |
| `tests/core/test_registry_discovery_concurrency.py` | Cache/invalidation concurrency: `clear` waits for in-flight discovery (`:17`), per-root isolation (`:61`), install during discovery seen on retry (`:89`), managed-root activation (`:138`), symlink retarget (`:195`), one resolve per lookup (`:232`), stale assembly cannot refill (`:299`), mtime decrease still refreshes (`:353`), peer publication (`:388,445`). |
| `tests/core/test_elements_cli.py` | CLI verbs end-to-end: `list/inspect/validate` (`:62`), singular kind aliases (`:77`), pack-declared kind + search (`:97,115`), invalid-kind error lists dynamic kinds (`:130`). |
| `tests/core/test_editor_element_catalog.py` | Projection covers each kind (`:17`), path-free + revision-stable (`:34`), checked-in `catalog.ts` current (`:51`). |
| `tests/core/test_project_packs.py`, `test_project_pack_inputs.py`, `test_project_pack_snapshots.py`, `test_project_rendering_contract.py` | init/admit/inspect/materialize (`:83,111,115,128`), admission input capture (`:45-99`), snapshot idempotence/corruption (`:29-151`), rendering contract enforcement. |
| `tests/core/test_timeline_element_publication.py`, `…_runtime.py`, `test_timeline_element_placement.py` | Admitted resolve without re-admission (`:289,326`), revision progression (`:216`), placement/publication wiring. |
| `tests/packs/test_element_admission.py`, `tests/sdk/test_element_inverse_source_retention.py` | Doctor `elementSkips` section (`:16`); changed-revision inverse reads the historical declaration (`:43`) and refuses a forged one (`:99`). |
| `tests/conftest.py:98-107` | Session fixture clears the shared registry cache around tests. |

## 3. Existing update / maintenance operations

- **Content addressing (revision):** `_element_revision` (`catalog.py:222`) sha256s manifest + component + helpers + assets; surfaced per descriptor (`catalog.py:114`) and as a pin for `get(..., revision=)` (`registry.py:118-124`).
- **Registry cache + invalidation:** `_default_registry_lock`/`_default_registry_cache` (`registry.py:198-200`), root-mtime state (`registry.py:227`), serialized publication with `clear=True` (`registry.py:249-272`), `clear_default_registry_cache()` (`registry.py:320`) which also clears the SDK schema cache (`astrid/sdk/timeline_address.py:287`); miss-driven rediscovery `lookup_default_registry` (`registry.py:325`); the documented staleness limitation ("Root mtimes cannot see in-place edits or a pack landing after the stamp read until a later miss", issue #1584) at `registry.py:325-329`; doctor skip report `element_skip_section` (`registry.py:83`, consumed at `astrid/core/gateway/diagnostics.py:291`).
- **Pack version / API / dependency tracking:** `PackDefinition.version` (`pack/definition.py:35`), `dependencies` (`:60`), `pack_api` (`:59`); v3 schema `pack_api` field (`astrid/core/pack/schemas/v3/pack.json:191`); scaffold writes `pack_api` (`cli_basic.py:125,134`); loader surfaces `pack_api` (`loader.py:381`); import-policy check of declared `python_requirements` (`astrid/pack_imports.py:65`, `astrid/pack_validation.py:127`).
- **Release pins:** `release_pins` (`release_manifest.py:25`), `installed_release_manifest` (`:31`), `installed_release_pins` (`:92`), `admitted_pack_pin` (`:100`), `verify_release_default` (`:140`), `install_release_manifest` (`:227`).
- **Install / update / rollback (pack-generation level):** `install_group` (`transaction.py:1386`), `rollback_group` (`transaction.py:1839`), pending-refresh repair (`transaction.py:1164,1201,1210`), read/retired snapshots (`transaction.py:509,518`); CLI at `cli_manage.py:570,598`.
- **Element admission / snapshot / rollback-by-pin:** admit + closure digest (`project_packs.py:513`, `_closure` `:379`, `_build_receipt` `:289`), index rebuild `materialize_project_pack` (`:675`), snapshot-verified resolve (`:840`, `:866`), timeline-level pin/update commands (`project_packs.py:904`, `sdk/timeline_elements.py:238,430`).
- **Element manifest → ESM compile:** `_compile_components` (`project_packs.py:455`) + toolchain pins (`_esbuild_pin` `:399`, `_renderer_compiler` `:414`, `_node_env` `:448`) — reachable only inside `admit`.
- **No element-level rollback/unadmit:** `none found` — `grep -n 'rollback|revert|unadmit|uninstall|downgrade' astrid/core/element/` → 0 matches.
- **No element dependency resolution:** declarations parsed at `schema.py:351-358` and shape-checked only; `none found` for a resolver — `grep -rn 'js_packages|python_requirements' astrid/` → `schema.py`, `pack_imports.py:65`, `pack_validation.py:127-157`, schemas, manifests.
- **No element cache-invalidation CLI verb:** `none found` — `clear_default_registry_cache` (`registry.py:320`) has no CLI caller; `grep -rn 'clear_default_registry_cache' astrid/ scripts/` → `registry.py`, `catalog.py:61` (internal refresh), `core/rendering/remotion_runtime.py:688-704`, `packs/rendering/.../run.py:390-454`, `sdk/timeline_address.py:491-493`, `scripts/gen_element_catalog.py:41`.

## 4. Missing agent-facing operations

1. **No element scaffold.** The `elements` CLI has no `new`/`scaffold` (`cli.py:66-133`); `packs new --role rendering` emits `rendering/demo/renderer.yaml` (`cli_basic.py:327-329`), never `elements/<kind>/<id>/`. *Minimal op:* `elements new <kind> <id> --pack-root P` writing `element.yaml` + `component.tsx`.
2. **No way to author the metadata contract.** `check_element_metadata` only reports (`metadata.py:78`); no verb writes `role`/`text`/`geometry`/`presets`. *Minimal op:* `elements describe <kind> <id> …` or a `validate --fix` that rewrites `element.yaml`.
3. **No standalone compile/preview.** Compilation exists only inside `admit_project_pack` (`project_packs.py:455`) and needs a live Runtime (`_open_client` `:78`, `configured_realm` `:896`). *Minimal op:* `elements compile <pack-root> <kind>/<id>` reusing `_definitions`+`_compile_components` with no client.
4. **Element dependencies are declared but never resolved.** `ElementDependencies` (`schema.py:50-52`) is parsed (`:351-358`) and never installed or verified on the element path. *Minimal op:* `elements deps <pack-root>` printing declared vs importable, reusing `pack_imports.ImportContract`.
5. **Revision is surfaced by no CLI verb.** Descriptors carry `revision` (`catalog.py:114`), but `inspect --json` prints only `to_dict()` + `_authoring` (`cli.py:189-211`). *Minimal op:* add `revision: _element_revision(element)` to `inspect`.
6. **No cache invalidation the agent can drive.** Only internal callers and `scripts/gen_element_catalog.py:41` clear the cache; the element CLI never imports `clear_default_registry_cache`. *Minimal op:* a global `--refresh` that calls `clear_default_registry_cache()` before load.
7. **`elements validate` is not machine-readable.** `_cmd_validate` prints plain `ok` (`cli.py:215-221`) and its subparser has no `--json` (`cli.py:89-92`), unlike `packs validate --json` (`cli_parser.py:88-99`). *Minimal op:* `--json` emitting per-element problems from `check_element_metadata`.
8. **No admission preview / dry run.** `admit_project_pack` validates, compiles, ingests and CAS-publishes in one call (`project_packs.py:513-654`); `inspect` shows only status (`:491-511`). *Minimal op:* `project-pack admit --dry-run` returning pending descriptors + closure digest without ingest/publish.
9. **No rollback or unadmit of a single admitted element.** Pack generations roll back (`cli_manage.py:598` → `transaction.py:1839`); an element can only be re-admitted forward or resolved at an old revision (`project_packs.py:866`). *Minimal op:* `project-pack unadmit --pack P --element E --kind K --revision R` removing the admission entry and republishing.
10. **Project-pack verbs cannot run offline.** `init/inspect/admit/materialize/resolve` all open a launcher client (`project_packs.py:78-81`) and `configured_realm()` requires `ASTRID_WORKSPACE_DISCOVERY` (`:896-901`), while `list/inspect` accept plain `--pack-root` (`cli.py:73`). *Minimal op:* a `--pack-root`-style offline admission that writes the snapshot/index without the document CAS.
11. **`catalog.ts` must be regenerated for pack elements, and admitted elements never appear in it.** In-checkout elements project an importable path (`catalog.py:118-127`) and require regeneration (`gen_element_catalog.py:23`, asserted at `test_editor_element_catalog.py:51`); admitted project-pack elements get `external/<pack>/<sha>` paths (`project_packs.py:570,671`) that no generator projects. *Minimal op:* a mode that appends admitted descriptors from `resolve_admitted_element` without rewriting the checked-in file.
12. **No element-level test scaffold.** Guidance says put tests in `tests/packs/<pack>/` and run `packs … validate` for structure only (`astrid/packs/_core/docs/pack-testing/SKILL.md:33,42`); no tool writes an element test or editing scenario. *Minimal op:* `elements test-scaffold <pack-root> <kind>/<id>` emitting a `tests/packs/<pack>/test_<id>.py` skeleton.

## 5. Key `file:line` index

1. `astrid/core/element/registry.py:84` — `ElementRegistry` (register/get/list/conflicts)
2. `astrid/core/element/registry.py:249` — `_publish` serialized cache publication
3. `astrid/core/element/registry.py:320` — `clear_default_registry_cache` (+ schema cache)
4. `astrid/core/element/registry.py:486` — `_load_pack_elements_with_diagnostics` (skip + v3 identity)
5. `astrid/core/element/schema.py:57` — `ElementDefinition`
6. `astrid/core/element/schema.py:236` — `validate_element_definition`
7. `astrid/core/element/schema.py:351` — `_parse_dependencies` (js/python, never resolved)
8. `astrid/core/element/metadata.py:78` — `check_element_metadata`
9. `astrid/core/element/catalog.py:78` — `list_element_descriptors`
10. `astrid/core/element/catalog.py:222` — `_element_revision` (content-addressed)
11. `astrid/core/element/cli.py:66` — element CLI parser (verbs)
12. `astrid/core/element/project_packs.py:513` — `admit_project_pack`
13. `astrid/core/element/project_packs.py:866` — `resolve_admitted_element` (rollback-by-pin)
14. `astrid/core/pack/cli_parser.py:64` — `astrid packs update` / `:77` rollback
15. `astrid/core/pack/cli_manage.py:570` — `_handle_update` / `:598` `_handle_rollback`
16. `astrid/core/pack/transaction.py:1386` — `install_group` / `:1839` `rollback_group`
17. `astrid/core/pack/release_manifest.py:25` — `release_pins` / `:227` `install_release_manifest`
18. `astrid/core/pack/cli_basic.py:572` — `_create_pack_skeleton` (no element folders)
19. `scripts/gen_element_catalog.py:23` — catalog output path / `:196` `--check`
20. `astrid/core/cli/domain_timelines.py:1576` — `timelines elements` / `:1043` `update-element` config

---

**Handoff to `41-2`.** The narrow create/adapt/test/preview and proposed-activation operations in `41-2` should reuse existing interfaces, and the smallest useful set to build first is items 1, 3, 6 and 8 above (scaffold, standalone compile, `--refresh`, admit `--dry-run`): each is additive to the current CLI, needs no Runtime, and gives the edit → verify → preview loop a machine-drivable seam. Items 9 and 11 are the rollback/reopen pair the plan's Completion and Move B exit depend on and are the natural `41-6`/`R` evidence; they are named here, not claimed.
