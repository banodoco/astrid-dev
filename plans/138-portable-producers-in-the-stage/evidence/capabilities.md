# PG-1 capability evidence — the three installed examples

Plan 138 · [Tasks](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) ·
[Journey](../journey.md) · [Timeline fit lane brief](../../../releases/18/briefs/timeline-fit.md)

13 December 2026. This file pins the three examples PG-2, PG-3 and PG-4 consume:
a managed file with no producer, an installed Python RGBA producer, and a
registered JavaScript composition via Remotion. Every fact below was read at
the exact commits in the bases table. No product command ran from Dev for this
record, and nothing here changes shipping code or installed behaviour. The
machine-readable recipe is [examples.json](examples.json);
[test_capabilities.py](test_capabilities.py) re-derives its digests and checks
this record against it.

**Install reading.** Per the Lead DECISION recorded in [inputs](../inputs.md),
PG-1 reads a source-built install — Agent, App and Runtime from
`release/18/main` plus the current `release/18/plan-137` and
`release/18/plan-138` heads — not the Release 18 candidate, which does not
exist until the freeze. Every installed path, version and resource baseline
below is therefore recorded as a claim left: source-built install, re-read on
the Release 18 candidate in TF-3. The installed replay in qualification
remains the proof of record.

## Verdicts

| Example | Registration pinned | Portable approved copy |
| --- | --- | --- |
| Managed file | Yes: managed asset identity below | **Bound.** The asset digest is publication media by construction. |
| Python RGBA | Yes: descriptor, entry contract, renderability below | **Held.** No legal binding from saved bundle to approved copy exists on the tuple. |
| Remotion JavaScript | Yes: descriptor, registry generation, renderability below | **Held.** Same missing binding. |

The held verdict is a finding, not a gap in this record. The Runtime clip
route exists on the tuple, but the Agent clip provider and its pack actions
do not (see Missing paths). Even at the Plan 128 provider pin, no declared
managed-copy binding exists in the publication manifest, ZIP writer or import
remap, so an approved copy cannot yet travel as a declared dependency. The
portable claim for the two editable examples stays held until its owner joins
the provider and the binding is decided. Section "Approved-copy trace" gives
the step-by-step evidence.

## Bases

| Surface | Ref | Commit |
| --- | --- | --- |
| Dev (this record) | task base on main | `f7fa8ca2f5d4aeeac5b74867722af00d954f590d` |
| Agent | `release/18/main` | `c4253d8ddcb0540b5d30ab96c6654aa0edece5d4` |
| Agent | `release/18/plan-137` | `7ae3c7fdef16e64b14756defcb6ffc1ecfa8d25a` |
| Agent | `release/18/plan-138` | `0ad9e805e5e85b0a5341516dca82b86dbe88c9c7` |
| Agent provider pin (not in tuple) | `release/17/plan-128` | `d7fce4e35ece5bbc618c51fbf279a8f984b1157a` |
| App | `release/18/main` = `release/18/plan-138` | `ddea17442796d0f377be159846bd006687107d31` |
| Runtime | `release/18/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |

Blob identity was checked, not assumed. `python_adapter.py`, `invocation.py`
and both PG-3-listed test files are byte-identical at Agent main, plan-137
and plan-138. `timeline_export.py` and `timeline_import_prepare.py` differ on
plan-137 (the ARC work); export and import facts below are read at plan-137
and say so. The provider pin differs from main in `python_adapter.py`,
`invocation.py`, `task_adapter.py` and `pack.yaml`; pin facts say so.

## Registered capabilities

The rendering pack at the tuple pins (`astrid/packs/rendering/pack.yaml`,
schema_version 3, id `rendering`, version `1.0.0`) declares capabilities
`render_timeline`, `generate_sprite_sheet`, `scaffold_html_canvas_effect`,
`timeline_export_plan` and `timeline_prepare_import`, with normal entrypoints
`rendering.render`, `rendering.sprite_sheet`, `rendering.timeline_export_plan`
and `rendering.timeline_prepare_import`. The film render action is `render`
(capabilities `rendering.render` when admitted). There is no `clip_check` or
`clip_copy` action on the tuple: both strings occur zero times in the tuple
`pack.yaml`. At the provider pin they exist as actions `clip_check` and
`clip_copy`, and the Runtime submit step refuses any other capability id.

Element registration is pack-side. An element is declared by `element.yaml`
(schema_version 1) inside a pack whose `pack.yaml` lists it under
`rendering` declarations with `type: element`, a path and its resources.
The catalog (`astrid/core/element/catalog.py`) builds descriptors with
`_element_revision`: `sha256:` plus the digest of the definition dict (minus
machine-local `root`, `component`, `assets` and `support_files`, plus
`asset_paths`) followed by component bytes, helper sources
(`.ts/.tsx/.js/.jsx/.mjs/.cjs/.css`) and asset bytes. A clip pins that
revision in `elementRef: {id, kind, packId, revision}`. Output status comes
from `catalog._renderability`:

- Python adapter: `{"preview": "blocked", "browserExport": "blocked", "workerExport": "supported"}`.
- Remotion adapter with a component file: all three fields `supported`.
  A source-less Remotion definition is `unknown`, except the R13 host
  transition case, which reports preview and worker export supported.

## Example 1 — managed file, no producer

Recipe id `managed-file` in [examples.json](examples.json). The clip is
native media (`clipType: media`, `asset: pg1-plate`); there is no
`elementRef`, so the inspector must expose no fictitious controls. The asset
registry entry carries the exact installed path shape
`{file, type, object_id, digest, duration, fps, resolution}`, where
`object_id` and `digest` are the same `sha256:` managed-object identity.
Playback reads the managed object itself; there is no invocation to approve.
Because the saved bundle references that digest as playable media, the digest
enters `dependency_manifest.media` (below) and travels in the ZIP as
`media/<hex>`. This is the one example whose approved bytes already have a
legal portable binding, proven against the ARC-2 P4 shape in the trace
section.

## Example 2 — installed Python RGBA producer

Recipe id `python-rgba`. Descriptor facts read at Agent plan-138
(`tests/packs/rendering/test_python_element_adapter.py` fixture and
`astrid/core/element/schema.py`):

- `runtime: {adapter: python, entry: rendering/python/square.py, function: render, mode: sequence}`.
  `_validate_python_runtime` requires a normalized pack-relative `.py` entry
  (no absolute path, no `\`, no `..` segment), a Python identifier function
  name, and a mode in `PYTHON_ADAPTER_MODES = {"sequence", "frame"}`.
  `python_entry_path` additionally refuses a resolved entry that escapes its
  pack or is not a file. `component.tsx` is optional only because the runtime
  adapter is declared.
- Entry contract v1 (`python_adapter.CONTRACT_VERSION` is `"1"`):
  `render(params, *, width, height, fps, frames, assets, media)` yields one
  raw RGBA frame (`width*height*4` bytes) per frame; `frame` mode returns one
  frame per call. `params` is the clip's `params` minus the host keys
  `__astridAssets` and `__astridMedia`. Declared dependencies in the fixture
  are `python_requirements: [Pillow, numpy]` (unpinned, host-resolved).
- Source identity: `python_adapter.python_source_digest` hashes the element
  tree, every `.py` file of the pack, the manifest's declared
  `sourceClosureSha256` and the canonical runtime dict.
  `python_adapter.renderer_digest` hashes `ELEMENT_PASS_VERSION` (`"1"`),
  the adapter id, the contract version and the child runner bytes
  (`_python_adapter_child.py`).
- Media bindings: `params.mediaBindings` maps slot names
  (`^[A-Za-z0-9_-]{1,64}$`) to asset registry keys. `resolve_media_bindings`
  accepts only managed and materialized assets (object id plus verified
  digest plus a file), image or video kinds only, and video only with a
  verified positive duration. Unmanaged binds refuse by name.
- Invocation: only an explicit film render reaches
  `elements.resolve_element_clips`, which groups clips by
  `(track, adapter)` (`element_windows`), renders Python windows through
  `python_adapter.render_window`, and caches each window under
  `cache_root()` (`default_cache_root()/element-windows`) with
  `window_cache_key` (pass version, sub-timeline, sorted asset digests,
  sorted element digests, theme digest, renderer digest). The child runs as
  `[sys.executable, "-I", _python_adapter_child.py]` with a JSON job on
  stdin, pack root importable, in a temporary working directory; stdout
  frames are composited and piped to FFmpeg (`prores_ks`, profile 4444,
  `yuva444p10le`) as `element-window.mov`. Per-window timeout comes from
  `ASTRID_PYTHON_ADAPTER_TIMEOUT`, default 600 seconds. A Python-only
  timeline renders through FFmpeg without consulting Remotion; the host
  validation seam stays as recorded in Plan 125.

## Example 3 — registered JavaScript composition via Remotion

Recipe id `remotion-js`, pinned to the registered rendering-pack effect
`effects/audio-reactive-colour` (`component.tsx` present,
`runtime: {adapter: remotion}`, schema-required `initialColor` and
`events`, defaults `{schemaVersion: 1, initialColor: "#000000", events: []}`).
Event items are `{frame >= 1, color ^#[0-9A-Fa-f]{6}$, optional id}` with no
other keys. The neighbouring registered elements at the pin are
`effects/text-card` and animations `fade`, `fade-up`, `scale-in`,
`slide-left`, `slide-up`, `type-on`; `fade` is a source-less host wrapper
with default `durationFrames: 12` and no pack component file.

Registration is generated, not hand-written.
`astrid/core/rendering/_effect_registry.py` (`scripts/gen_effect_registry.py`
is its CLI shim) discovers pack elements with `discover_plugins`, skips
Python-adapter elements, and refuses a missing non-public or public rendering
component by name instead of omitting it. `generate_element_registry(kind)`
emits imports from `@banodoco/timeline-composition/theme-api`, aliases each
pack component as `@pack-<pack>-elements-<kind>-<id>/component?astrid=<fingerprint[:12]>`,
and records `EFFECT_FINGERPRINTS` from component, support and asset bytes
plus the manifest. Public membership comes from the installed composition
package: `_public_registry_ids` runs Node
(`ASTRID_NODE_EXECUTABLE` or `node`) in `ASTRID_REMOTION_PROJECT_DIR` (or
`TOOLS_DIR/remotion`) and evaluates `resolveElementRegistries(DEFAULT_THEME)`
from `@banodoco/timeline-composition/registries`. Source-less public winners
resolve through the composition registry (`selectOwnedEffect` /
`PUBLIC_EFFECT_REGISTRY`), never through the pack alias. Render dispatch is
`elements._render_with_remotion` into the Remotion backend
(`rendering.remotion`, backend version `1.0.0`); `elements.renderer_digest`
keys that path on the pass version, backend version, composition id
(default `TimelineComposition`), the project `package-lock.json` digest and
the project `src` tree digest excluding generated registries.

Receipts read back from `tests/packs/rendering/test_remotion_element_generation.py`
at the pin: no `@workspace-` alias appears in generated registries or
`remotion/tsconfig.json`; a canonical pack winner is never replaced by an
equal-priority local shadow; a source-less public winner preserves its local
owner entry; the fingerprint changes on component, support-file, asset and
manifest edits and restores byte-for-byte on revert.

## Parameter paths and the commit provider

Exact paths in the saved timeline bundle and asset registry:

| Path | Example 1 | Example 2 | Example 3 |
| --- | --- | --- | --- |
| `clips[].clipType` / `clips[].asset` | `media` / `pg1-plate` | `py-square` | `audio-reactive-colour` |
| `clips[].elementRef` | absent | `{id, kind, packId, revision}` pinned | `{id, kind, packId, revision}` pinned |
| `clips[].params` | `{}` (no producer) | `{size, color}`, optional `mediaBindings` | `{schemaVersion, initialColor, events}` |
| `assets.assets.<key>` | `{file, type, object_id, digest, duration, fps, resolution}` | bound media only, managed + materialized | bound media only |
| Pack `element.yaml` | n/a | `runtime`, `schema`, `defaults`, `dependencies`, `assets` | `runtime`, `schema`, `defaults`, `dependencies` |

The write path is existing and read-only until an explicit edit. App
`AstridElementParams.tsx` resolves the descriptor through
`resolveAstridElementParamDescriptor` (exact `id` + `kind` + `packId` +
`revision` match against host-provided descriptors, non-empty editable
schema, timeline and clip editability checks). Its `saveParams` re-resolves
against the current descriptor and drops the write if the pinned identity
changed, then emits `onChange({params})`. That change reaches the existing
commit provider — Runtime `service._execute_timeline_commit` — and lands as
a new saved revision with a new `content_digest`. Inspection, selection and
reopen resolve descriptors only; no producer runs. PG-2 proves the
no-invocation half in the App; PG-2a reuses this commit path.

## Approved-copy trace

The approved invocation for a clip copy is explicit and Runtime-owned. The
route is `POST /v1/clip-renders` (Runtime contract
`contract/openapi/workspace-v1.yaml`), body exactly
`{project, revision, clip}` plus optional `quality` (`full` or `preview`;
omitted means `full`). `server._clip_render` requires the Astrid host
profile, then `store.freeze_clip_render_request` freezes only a revision
that is still the current head. The host orchestration then runs one bounded
step (`lookup_only` selects `POST /v1/clip-renders/lookup`):

1. `invoke_host_clip_render` (provider pin, `astrid/sdk/invocation.py`)
   prepares inputs with `_prepare_clip_render_inputs`: the clip must name a
   renderer-owned element (`elementRef.packId`), the owner must be exactly
   one admitted source pack, and its `pack_digest` joins the authority.
2. A `rendering.clip_check` task runs `task_adapter.execute_clip_task`
   (provider pin). Clip identity is contract `astrid.clip-copy.v1` over
   `{contract, snapshot digest, timeline, revision, clip, renderer,
   checked_sources}` — parameters, inputs and profile enter through the
   snapshot digest and checked sources, never through a filename.
3. On approval, a `rendering.clip_copy` task encodes `clip.webm`
   (libvpx-vp9, `yuva420p`, crf 18) and `contact-sheet.png` as fenced
   managed outputs. Settlement verifies task state, attempt, port, digest
   bytes and size before anything is presented as a copy.
4. `lookup_clip_copy` selects the newest admitted usable copy for the exact
   timeline and clip; a newer different-identity admission fences an unsettled
   older result, a settled earlier copy survives a later failure, and
   `current` is true only when the copy identity equals the identity computed
   for the saved revision. Cancellation keeps the last approved copy because
   lookup never reads a mutable local cache.

Publication media, ZIP and import remap (Agent plan-137):
`export_plan` opens the saved bundle, strips workstation paths positionally
(`_strip_machine_paths`, extension data carried verbatim), compiles it with
`compile_authoring_candidate` and takes `publication.dependency_manifest.media`
as `{media_id, content_digest}` rows. Each row is re-verified against Runtime
object metadata (verified flag, id, digest, size) before it enters
`manifest.media` as `{sha256, size, media_type, original_name}`.
`inventory_elements` records element dependencies as
`{packId, kind, id, revision, pinned}` and refuses conflicting pinned
revisions and malformed `elementRef` values by name. `export_timeline`
writes stored ZIP entries `manifest.json`, `timeline.json`,
`transcripts/<hex>.<source_id>.json` and `media/<hex>`, verifying each media
stream's size and digest while writing and replacing the destination
atomically. On import, `check_import_manifest` refuses missing pinned
descriptors and revision mismatches before any candidate is built,
`_crosscheck_inventory` refuses a manifest that disagrees with
`timeline.json`, `prepare_import` copies content under fresh shot identities,
carries media identities unchanged, and `_rewrite_transcript_references`
remaps only the declared `/parent/config/bundle/transcriptReferences`
associations. The App writers mirror the same entry names
(`exportTimelineArchive` / `importTimelineArchive` in
`timeline-transfer.ts`, stored ZIP via `timeline-transfer-zip.ts`).

Binding verdict, against the ARC-2 P4 documented shape (declared
`/assets/0/managedCopy {digest, entry}` beside an undeclared extra file):
manifest membership is decided by saved-bundle references. The managed-file
digest is referenced as playable media, so it is declared publication media,
a ZIP entry and an imported copy at one digest — bound. A producer clip
references its element descriptor and inputs, not its copy; the copy is born
as a task managed output outside the saved bundle, so its digest appears in
no `dependency_manifest.media` row, no ZIP entry and no remap. The synthetic
`managedCopy` declaration itself has no real writer or reader: `managedCopy`
occurs nowhere in Agent Python at the tuple pins or at the provider pin.
No legal binding exists yet, so the portable claim for both editable
examples is held. Closing it needs a contract decision (what declares the
copy, which writer carries it, what import refuses), owned with the provider
join below — not a PG-1-side workaround.

## Versions

| Surface | Pinned value |
| --- | --- |
| Rendering pack | `1.0.0` (pack.yaml schema_version 3) |
| Element pass / Python contract | `1` / `1` |
| Remotion backend | `rendering.remotion` `1.0.0` |
| Timeline composition | `file:artifacts/banodoco-timeline-composition-0.0.19.tgz` |
| Remotion npm (`@remotion/*`, `remotion`) | `4.0.509` |
| Node / npm engines (exact) | `=20.19.4` / `=10.8.2` |
| Python | `>=3.11` (Agent and Runtime `0.1.0`) |
| Archive format | `astrid.timeline/1` (`manifest.format`) |
| Runtime clip contract | `astrid.clip-copy.v1`; quality `full` \| `preview` |

FFmpeg is located with `shutil.which` and carries no source pin; Pillow and
numpy are declared without pins in the fixture pack. Both are host-resolved
values to record from the candidate at TF-3, not numbers this file invents.

## Resource baseline receipts

Read back from `test_python_element_adapter.py` at the pin (canvas 160x90 at
10 fps): a 1.5 s Python window holds exactly 15 ProRes frames with an alpha
plane (square alpha 128 inside, 0 outside; raw RGBA window 864000 bytes);
an element-only 3 s timeline holds 30 frames with transparent regions
composited over black; cache records report `cache_hit` false then true on
repeat, a hit after a pure position move, and misses with new keys after a
parameter change, a `.py` source edit and a declared-closure change; a mixed
Remotion/Python/media timeline invokes the Remotion window renderer exactly
once; failed windows (short, crash, wrong size, timeout at the 1.5 s test
override) name the element and clip and cache nothing. The production
timeout default remains 600 s. Cold and warm host cost (elapsed, CPU, peak
memory, scratch, retained bytes, retries) is method-pinned by
[journey](../journey.md) local check 4 and is not measured here: no product
command ran from Dev. Missing measurements are recorded as missing below,
never as zero.

## Missing paths

| Path | Tuple status | Provider-pin status | Owner |
| --- | --- | --- | --- |
| `invoke_host_clip_render`, `lookup_clip_copy`, `_prepare_clip_render_inputs`, `_invoke_clip_render` (Agent `astrid/sdk/invocation.py`) | Absent at main and plan-138; Runtime route import would fail | Present at `d7fce4e3` (lines 1258, 1360, 1425, 1477) | Plan 128 CR-3/CR-3d join to `release/18/main` |
| `execute_clip_task`, `_clip_identity`, `_encode_clip_copy` (Agent `task_adapter.py`) | Absent; tuple adapter is film-export only | Present at `d7fce4e3` (lines 681, 711, 744) | Plan 128 CR-3/CR-3d |
| Pack actions `clip_check` / `clip_copy` | Absent (0 matches in tuple `pack.yaml`) | Present at `d7fce4e3` | Plan 128 CR-3/CR-3d |
| Python child helper `_communicate_owned` | Absent (tuple adapter inlines subprocess handling) | Present at `d7fce4e3` (`python_adapter.py:284`) | Plan 128 provider join |
| Quality in copy identity (preview vs full) | Runtime freeze accepts `quality` at main; Agent identity has no quality field at the pin | Same at pin; EA-2f owns the join | Plan 125 EA-2f |
| Automatic preview scheduling after commit | Absent | Absent at pin | Plan 125 EA-2g |
| App clip-copy client and status display | Absent at App `ddea1744` (no `clipCopyClient`) | n/a (App pin is the tuple) | Plan 128 CR-5 / Plan 125 EA-2h |
| Declared managed-copy binding in bundle, manifest, ZIP, import | Absent; synthetic ARC-2 shape only | Absent at pin as well | Contract decision with owners above; PG-5/TF-4 consume |

## How downstream cards consume this file

| Card | Pins taken from here |
| --- | --- |
| PG-2 | Example descriptors, renderability values and parameter paths; source-only example exposes no controls; no invocation on selection. |
| PG-2a | `AstridElementParams` / `resolveAstridElementParamDescriptor` commit seam and its stale-identity refusal. |
| PG-3 | Provider-pin functions (`lookup_clip_copy`, `_clip_identity`, `execute_clip_task`, `freeze_clip_render_request`) and the held binding; fixtures at the pin until the join lands. |
| PG-4 | Baseline receipts, canvas and frame math, timeout and cache counters; host cost method from the journey. |
| PG-5 | Publication-media membership rule, ZIP entry names, import refusal and remap rules; the held binding as an explicit rejection case. |

Claims left: source-built install, re-read on the Release 18 candidate in
TF-3 (every path, version and baseline above); FFmpeg, Pillow and numpy host
versions; cold and warm host measurements; the browser alpha format witness
(Plan 125 EA-3b — the pin encodes VP9 `yuva420p` clip copies); the provider
join to `release/18/main` and the declared-copy contract decision, which
together release the held portable claim. No installed claim is made by this
file.

