# H4: what a pack needs to RENDER, and what blocks a new rendering engine

Repo: /home/user/r17/ro-agent @ 84602b4d3 (release/17/main). Read-only. Tags: [O] = observed in code read, [I] = inferred from code. "~" = line number approximate.

## Short answer
- Today a pack can already ship per-clip frame code: an element with `runtime.adapter: python` runs its pack `.py` entry, which yields RGBA frames for one clip. Those frames are rendered only through the FFmpeg element pass (`rendering.ffmpeg`). [O]
- Only two adapter ids exist (`remotion`, `python`), and they are hard-coded. A third id needs host code changes in at least 8 places, and a missing branch silently falls to Remotion. [O]
- A whole-film renderer shipped by a pack is discoverable but only runs if its pack is a trusted source. Installed/managed packs need a Runtime grant that is not in this checkout. [O]

## 1. Element adapter contract (Plan 125 stage 1)

Schema: `astrid/core/element/schema.py`
- 581-587 `_validate_runtime_adapter`: only checks `adapter` is a non-empty string. Any other id passes validation. [O]
- 589-590: `python` branch calls `_validate_python_runtime`. [O]
- 591-611: python needs `entry` (normalized, inside pack, `.py`), `function` (identifier), and optional `mode` in {`sequence`,`frame`} (`PYTHON_ADAPTER_MODES` ~577). [O]
- 614-620 `element_pack_root`: nearest ancestor holding `pack.yaml`. A python element must live under such a pack. [O]
- 209, 324, 351-359: element `dependencies` (`js_packages`, `python_requirements`) are parsed only. [O]

`python_adapter.py` (`astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py`):
- 1-12 docstring: "Contract v1". One subprocess per clip, JSON job on stdin, raw RGBA on stdout. [O]
- 46-53 `runtime_problem`: only checks that `sys.executable` exists and the child runner file exists. [O]
- 56-66 `timeout_seconds`: default 600 s (`DEFAULT_TIMEOUT_SECONDS`, line ~27), env `ASTRID_PYTHON_ADAPTER_TIMEOUT` overrides. [O]
- 233-245 `render_window` signature. Inputs: `request` (ignored: `del request, config`, ~line 250), `sub_timeline` (window clips), `workspace`, `config` (ignored), `elements` (one ElementDefinition per clip), `assets`, `assets_dir`, `timeout`. [O]
- Output: returns `Path` to `workspace/element-window.mov`, ProRes 4444 `yuva444p10le`. Frames are composited with `_composite` when clips overlap. [O] (~295-370)
- 246-300: each job carries `pack_root`, `entry`, `function`, `mode` (default `sequence`), `params` (`_clean_params`), `width/height/fps/frames`, `assets` (absolute paths from `stage_element_assets`, 128-140), `media` (`resolve_media_bindings`, 141-203). [O]
- Process isolation: one `subprocess.Popen([sys.executable, "-I", _CHILD])` per clip (~302-306), cwd = fresh `tempfile.TemporaryDirectory` (~296). Popen has no `env=`, so the child inherits the full renderer process environment [I, from code]. Encoder is a separate `ffmpeg` process (~311-318). [O]
- Timeout: `threading.Timer(limit, kill_all)` (~291-292) kills all children and the encoder; error text names the element and clip. [O]
- Progress: no progress reporting in this module (no reference to a progress path). [O]
- Child runner `_python_adapter_child.py` (93 lines): 
  - 46-62 `main`: loads the entry with `spec_from_file_location`, inserts `pack_root` on `sys.path`, gets `function`. [O]
  - `mode == "frame"`: calls `function(params, t, **kw)` per frame t. Otherwise calls `function(params, **kw)` and iterates the result. [O]
  - Kw: `width,height,fps,frames,assets,media`. [O]
  - Frame value: bytes of exactly w*h*4, or a PIL-like image converted to RGBA. [O]
  - Stdout is re-pointed to stderr so stray prints cannot corrupt frames. [O]

`elements.py` (`astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py`):
- 36-37 constants `REMOTION_ADAPTER="remotion"`, `PYTHON_ADAPTER="python"`. [O]
- 55 `ElementWindow.adapter` default remotion. 58-111 `element_windows` groups clips by track and adapter; default adapter is remotion (87, 102). [O]
- 317-322 `element_adapter_id`: returns the declared `runtime.adapter`, else remotion. [O]
- 325-334 `clip_adapter`: an unresolved clip maps to remotion (333). [O]
- 378-400 `_element_digests`: python elements digest via `python_source_digest` (394-397). [O]
- 403-427 `_render_with_remotion`; 430-435 `_render_with_python` (calls `python_adapter.render_window`). [O]
- 441-540 `resolve_element_clips`: 
  - 483 windows built with `clip_adapter`. 
  - 484-495 `rendered_by_adapter` digests per adapter (python: `renderer_digest()`, else Remotion's). [O]
  - 513-516 raises `ValueError("... unsupported runtime adapter ...")` for any id not in `(REMOTION_ADAPTER, PYTHON_ADAPTER)`. [O]
  - 528-535 dispatch: `if window.adapter == PYTHON_ADAPTER: python ... else: _render_with_remotion`. **Any id added to 513 but not given its own branch at 528 is rendered by Remotion.** [O]
  - Cache key (~519-526) includes the renderer digest, so the adapter's source must be in its digest. [O]

FFmpeg support gating (`astrid/packs/rendering/rendering/renderers/ffmpeg/support.py`):
- 1139-1212: `strict_support` takes `element_runtime_problem` (Remotion) and `python_runtime_problem`. 
  - 1198-1203 `python_clips` = clips where `element_adapter(clip) == "python"`; **`remotion_clips` = every other resolved clip**. A third id is therefore gated as a Remotion clip. [O]
  - 1210-1212: `python_runtime_problem` only for python clips. [O]
- `ffmpeg/run.py` 160-178 wires `element_runtime_problem=_element_runtime_problem` (Remotion status) and `python_runtime_problem=python_adapter.runtime_problem`; 181-186 is the Remotion-only status check; 189-196 `_element_adapter_of` uses `element_pass.clip_adapter`. [O]

Preview/catalog: `astrid/core/element/catalog.py` 280-291 `_renderability`: python -> preview blocked, browserExport blocked, workerExport supported; remotion -> supported if component exists; anything else -> `unknown`. [O]

### Adding a third adapter id: every place
1. `astrid/core/element/schema.py:581-590` (add a validation branch, else any string passes). [O]
2. `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:36-37` constant. [O]
3. Same file `:513` allowed tuple (otherwise rejected at 514-516). [O]
4. Same file `:528` dispatch branch (otherwise silent Remotion fallback at 535). [O]
5. Same file `:394-397` source digest for the adapter's elements. [O]
6. Same file `:489-494` renderer digest for the adapter (cache identity). [O]
7. `ffmpeg/support.py:1198-1212` partition and runtime-problem check (otherwise gated as Remotion). [O]
8. `ffmpeg/run.py:167-170` pass the new runtime-problem callable. [O]
9. `ffmpeg/run.py:189-196` `_element_adapter_of` already generic. No change needed. [O]
10. `core/element/catalog.py:280-291` renderability. [O]
11. New adapter module with `render_window`-compatible signature, `renderer_digest`, `runtime_problem`. [I]
12. Bump `ELEMENT_PASS_VERSION` (imported at python_adapter.py ~line 84) so caches invalidate. [I]
13. Routing: `routing.py` `element_pass_reasons` / `structural_reasons(allow_elements=True)` is adapter-agnostic (routing.py ~40-50), so no change expected. [I]

## 2. Whole-film renderer manifests from packs

Registry: `astrid/core/rendering/registry.py`
- 462-546 `load_default_registries`: discovers packs (`discover_pack_metadata`), derives trust per discovered pack, loads renderer/planner/finalizer candidates, builds alias resolvers, `validate_all`. [O]
- ~556-614 `_load_candidates`: parses each manifest, `validate_content_id_in_pack`, for schema v3 requires manifest id = `<pack_id>.<declared key>`. Digest is `sha256_file(manifest_path)`, i.e. the manifest YAML only, NOT the pack's `run.py` or code tree. [O]
- ~616-641 `_candidate_eligibility`: ineligible if the pack's trust is false, or if `required_permissions` are not declared by the pack. [O]
- 643-675 `_derive_pack_trust`: source -> eligible (source_tree); local -> eligible (project_local); managed -> eligible (managed_source); extra -> eligible (explicit_extra_pack_root); env -> NOT eligible; anything else -> NOT eligible ("unknown pack source kind"). [O]
- 82-109 `ExecutionEligibility`; 111-142 `RenderingCandidate`. [O]
- 206-230 `register`: all candidates are kept in `_discovered`, but only eligible ones enter the executable registry (`if candidate.execution_eligible: _register_impl`, ~220-226). [O]

Pack-side declaration: `astrid/core/pack/registry.py`
- Note: the user's cited range 270-296 contains `_BUILTIN_KIND_IDS_BY_CATALOG` and `ELEMENT_KIND_REGISTRY` (~270-282) and `pack_rendering_manifest_paths` (~283-298). It holds no eligibility logic. [O]
- `pack_rendering_manifest_paths`: v3 `rendering:` map with `type` in {renderer, planner, finalizer}; v2 `extensions.rendering`. Paths resolved and contained (rejects traversal and symlink escape). [O]
- 301+ `_resolve_pack_rendering_manifest_paths`. [O]

Which pack origins are executable, and where they come from (`astrid/core/pack/discovery.py`):
- source: 747 (`core_hivemind`), 752 (in-tree packs). EXECUTABLE. [O]
- local: 772 `ExternalPackSource.LOCAL`. EXECUTABLE. [O]
- managed: 776 `_scan_external_root(source.pack_root, MANAGED_SOURCE_KIND)`. EXECUTABLE. [O]
- extra: 779-785 (`~/Astrid/packs`, selected personal root, explicit extra roots). EXECUTABLE. [O]
- env: 789 from `ASTRID_PACKS_PATH` (`ASTRID_PACKS_PATH_ENV`, ~608). NOT executable. [O]
- personal: 456-459 sets `source_kind="personal"` for the selected personal root. `_derive_pack_trust` has no branch for it, so it falls into "unknown" and is NOT executable. [O] (Possibly unintended; flagged for review.)
- Why env is not executable: the code gives no rationale. [I] Likely because `ASTRID_PACKS_PATH` is ambient (any process env can point it anywhere), unlike operator-chosen roots. The comment at ~`registry.py:218-224` says the executable set is a subset of discovery so that "an untrusted, higher-precedence declaration" cannot shadow trusted code.

## 3. Hard-coded engine ids (verified; additions in brackets)

Grep `"rendering.(remotion|ffmpeg|threejs)"` over astrid/ excluding tests gave the sites below. Extra sites found beyond the brief are marked NEW.

| Site | What it decides | Could a pack engine pass? |
|---|---|---|
| `core/rendering/contracts.py:26-27` | Constants `REMOTION_RENDERER_ID`, `FFMPEG_RENDERER_ID` ("the two renderers a host may choose between"). | Constants only. [O] |
| `core/rendering/routing.py:46-59` `choose_renderer` | Returns only REMOTION or FFMPEG. Never a third id. | NO: auto-routing cannot choose a pack engine. [O] |
| `core/execution/generic_host.py:1859-1868` (function ~1845-1880) | Omitted selector -> Remotion if host can run it, else FFmpeg. A named task selector is passed through as given (1866-1868); Remotion-not-ok check at 1870-1874 only. | YES: a named pack id is accepted as-is (chosen_by "task"). [O] |
| `core/execution/host_render_support.py:127-131` `_remotion_selected` | Says "Remotion needed" for `rendering.remotion`, or for `rendering.ffmpeg` with element clips. | YES: other ids get None, so no Remotion gate. [O] |
| `packs/rendering/actions/render/task_adapter.py:43-44`, `448-452` | FFmpeg unless `requires_remotion`; then `choose_renderer`. Fixed policy. | Not reachable by a task param (`_FORBIDDEN_CALLER_PARAMS` ~46). [O] |
| `core/rendering/service.py:160` `_CANONICAL_RENDERER_IDS` | Used ONLY in error text (228, 232). Does not gate. | YES; it is advisory. [O] |
| `core/rendering/service.py:88-90` `_QUALIFIED_ID_RE` | Only format: `a.b` lowercase. | Pack ids pass if they match. [O] |
| `core/rendering/service.py:209-223` `_select_capability` | Default `rendering.remotion` (209). Qualified id is accepted: registered renderer, else planner, else **falls through to `_SelectionPolicy(selected,"renderer")` anyway** (223). Refusal of an unregistered id happens later, not here. | YES at selection. Where execution refuses an unregistered id was not traced. [O/I] |
| `core/rendering/service.py:1954-1956` `_run_command` | Injects `active_pack_order` + input probes only for `rendering.ffmpeg` render. | Pack engine gets no injected order. [O] |
| `packs/rendering/actions/render/run.py:453` `render(selector="rendering.remotion")` default | Default selector. | YES when passed. [O] |
| `packs/rendering/actions/render/run.py:515-516` | `if selector == "rendering.ffmpeg"`: rewrites config via `_with_element_pass_config` (155). | Pack id skips this (no element-pass config). [O] |
| `packs/rendering/actions/render/run.py:656` CLI default `rendering.remotion` | CLI default. | YES when `--selector` is given. [O] |
| `packs/rendering/pack.yaml:1066-1071` | `selector` description (type `string`, no enum). | Documentation only; not enforced. [O] |
| `packs/rendering/run.py:91, 104, 113-115, 130` (NEW) | Transport-launcher dispatch for the rendering pack's own entry: unknown transport backend id raises ValueError (~119-121); only ffmpeg/remotion/threejs/compositor/finalizer. | Only affects requests routed through this entry. A pack's own renderer command does not use it. [O/I] |
| `core/rendering/storage.py:632` (NEW) | Writes `"renderer": "rendering.remotion"` into render records, hard-coded. | A pack engine's renders would be labeled Remotion. [O] |
| `core/rendering/revision_notice.py:96` (NEW) | Looks up `fragments["rendering.remotion"]`. | Remotion-only notice. [O] |
| `packs/rendering/rendering/renderers/ffmpeg/support.py:45` `ALTERNATIVE_BACKENDS` (NEW) | Metadata. | Not a gate. [O] |
| `packs/rendering/shared/runtime_stitch.py:106` (NEW) | Default `selector="rendering.ffmpeg"`. | Not a gate. [O] |
| `packs/rendering/rendering/renderers/ffmpeg/run.py:157` (NEW) | Pops `remotion` config key. | Not a gate. [O] |
| `core/dev/journey.py:66` (NEW) | Dev-only `BACKENDS` tuple. | Not a gate for packs. [O] |
| `packs/rendering/rendering/renderers/{remotion/run.py:124, threejs/run.py:80}` (NEW) | Each engine's own `BACKEND_ID`. | Descriptive. [O] |

Other gate: `astrid/core/rendering/transport.py` (~83, 146-176). The command transport applies a "canonical child-environment allowlist" to a launched renderer's env. [O] This applies to pack renderers launched via the manifest `command`, not to element adapters (see Section 5).

## 4. Host launch and trust

- `core/execution/generic_host.py:390-405`: external sources require the private `runtime_protocol` launcher handle. Imports `runtime_protocol.verified_host_launch`, which is NOT in this checkout (`find` found no such module). [O]
- ~408-460 `_RuntimeExternalSources` custody: parses the Runtime inventory, checks each captured file's sha256, runs `_validate_grants`. Empty grant = built-ins only. [O]
- `bind` (~432-447): every extra pack root must be in the granted list; launch roots = selected pack root + all granted sources. [O]
- `verify` (~449-470): inventory unchanged, owner grant not revoked, repo capture matches. [O]
- `select` (~470-505): if `source_for(record.source_root)` is None: if under the built-in launch root, returns None (normal path); otherwise raises "external source has no Runtime owner grant". Otherwise the definition must match exactly one granted definition by id, digest and manifest path. [O] (~ line numbers)
- Conclusion: a pack under `~/Astrid/packs` or a managed root is reachable only if the Runtime grants it and its exact definition digest is in the inventory. Built-in (source) packs use the normal path. [O/I]
- `generic_host.py:6088-6150` `_startup_identity_attestation`: measures the source checkout digest (`source_checkout_digest`) and `source_checkout_closure` (6132). [O]
- `astrid/core/source_identity.py:29-60` `source_checkout_closure`: components are only `astrid/core/execution/generic_host.py`, `astrid/core/`, `astrid/sdk/`, launcher, entry files, `astrid_runtime_client/`, plus `runtime_protocol` and `astrid_runtime` if present. It does NOT measure `packs/` or any installed pack's code. [O]
- `generic_host.py:16843` uses `source_checkout_closure_digest`. [O]
- `astrid/core/pack/cli_manage.py:454-458`: `SYMLINKED_COLLECTION_REFUSAL = "import materialization contains a symlink"`. Mirrors the Runtime's `_no_alias` walk. Installs into a symlinked collection are refused. [O] (The brief cited 454; the comment starts there and the constant follows.)

Answer: a renderer or adapter shipped by an installed (non-source) pack passes only if (a) its root is granted in the Runtime inventory, (b) its definition digest matches, (c) its collection is not symlinked. For a rendering-engine manifest, trust also needs `source_kind` in {managed, extra, local}, not env or personal. For an element adapter, no trust check runs at all: `python_adapter` executes any pack element whose `element_pack_root` exists [O]. The Runtime grant check applies to executor definitions via the generic host, not to the in-process FFmpeg element pass [I].

## 5. Isolation, environment, dependencies

- Renderer manifest (`ffmpeg/renderer.yaml`): `command: [python3, run.py]`, `required_binaries: [ffmpeg, ffprobe]`, `required_permissions: [project_files, subprocess]`, `timeout` optional (`_CommandManifest` contracts.py ~1983-2000). [O]
- `service.py:2000-2003`: `required_binaries` passed to the transport. The transport's binary check was not traced. [unverified]
- Element python adapter: runs in a subprocess (`python -I`) per clip. Interpreter is `sys.executable` of the renderer process. `-I` drops PYTHON* env and user site, but `sys.path` still includes that interpreter's site-packages. Deps = whatever is installed in the host Python (child docstring says Pillow, numpy). [O]
- Environment: no `env=` in Popen, so the child inherits the parent env (not allowlisted) [I, from code]. Cwd is a temp dir, not the pack. [O]
- Entry `sys.path` gets the pack root inserted (child ~line 46-50), so the pack's own modules import. [O]
- Dependencies: element `dependencies.python_requirements` / `js_packages` are parsed (schema.py 351-359) and checked only statically by `astrid/pack_imports.py` (~65, 232-241: "Declare this Python package in dependencies.python_requirements"). Nothing installs them. [O]
- GPU: not declared. Only `astrid/core/pack/permissions.py:237` uses "GPU" as a reason label. [O]
- Blender: no reference in pack or element code. [O]
- Node: the Remotion renderer uses a host project at `CHECKOUT_ROOT/remotion` (`remotion/run.py:1664, 1717`), with node_modules installed by the installer (`installer/backend.py:130, 640`). A pack cannot declare its own node project through the python adapter. [O]
- A new engine that needs its own binaries or runtime would use a renderer manifest `required_binaries` / `command`, not the element adapter. [O/I]

## Minimum to let a pack contribute a window renderer

Route A (element adapter, no new whole-film renderer; a pack can already ship per-clip frame code):
1. Add the new adapter id constant in `ffmpeg/elements.py:36-37`.
2. Add it to the allowed tuple at `elements.py:513` and give it an explicit dispatch branch at `elements.py:528` (no silent Remotion fallback).
3. Add its source digest at `elements.py:394-397` and renderer digest at `elements.py:489-494`; bump `ELEMENT_PASS_VERSION`.
4. Partition clips in `ffmpeg/support.py:1198-1212` (today every non-python clip is gated as Remotion).
5. Wire `runtime_problem` through `ffmpeg/run.py:167-170`.
6. Add a validation branch in `core/element/schema.py:581-611` for the adapter's required fields.
7. Add a renderability entry in `core/element/catalog.py:280-291`.
8. Write the adapter module (`render_window`-compatible, `renderer_digest`, `runtime_problem`).

Route B (a pack ships a whole-film renderer manifest that the host can pick):
1. Add `_derive_pack_trust` branch for `personal` if personal packs should run (`registry.py:643-675`), and decide on `env`.
2. Make the renderer's digest cover its code tree, not only the YAML (`registry.py` `_load_candidates`, `sha256_file`), so code edits invalidate.
3. Extend `source_checkout_closure` or add a per-pack measurement for installed packs (`source_identity.py:29-60`), and get the Runtime grant for managed/extra roots (`generic_host.py` `select`).
4. Replace the hard-coded `_CANONICAL_RENDERER_IDS` / `choose_renderer` only if the host should ever auto-route to a pack engine (`routing.py:46-59`, `generic_host.py:1859-1868`).
5. Remove or generalize `storage.py:632` `"renderer": "rendering.remotion"`.
6. Add `required_binaries` / `python_requirements` installation or check for the new engine.
7. Keep `packs/rendering/run.py:113-130` only if the engine is routed through the rendering entry.
