# AOT-2 - Map authored state and history

[Task index](../tasks.md) | [Plan](../plan.md) | [Inputs](../inputs.md) | [Candidate contract](../integration.md) | [Authoring journeys](../authoring.md) | [Lane brief](../../../releases/19/briefs/timeline-integration.md)

**Row:** `130 AOT-2` (route `S`, depends on Plan 130 `AOT-1`). **Deliverable:** the field-by-field map of the authored state, the per-operation support table and the comparison of side-by-side storage, adapters and in-place conversion - every field classified **preserved / derived-with-proof / quarantined-read-only / explicitly rejected** - plus the "existing publication after its working default changes" check and the Release 18 (R18) carry cases, so a second maintainer can predict what a conversion keeps, re-derives, quarantines or refuses before any writer moves.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step** (route `S`; the [R19 gate](../inputs.md#planning-evidence) runs `AOT-1...AOT-5` read-only). `$0`. No product change, probe, build, product test, GPU, paid provider or migration was performed. Every `path:line` below is resolved at the pinned tuple; fetched byte counts and md5 digests are in [section 1](#1-md5-verified-file-list). This record is a map, not a conversion.

**Pinned tuple (all citations resolve here):**

| Component | Pin |
| --- | --- |
| `banodoco/astrid-runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `c75d366b` (this worktree), Otto `d0eb3775714513accd155825ba89aaab6acbc8ee` |

Extraction note: blobs were read from `--filter=blob:none --no-checkout` mirrors via `git show <pin>:<path>` (working trees empty by design). Two files are **byte-identical across repositories**: `astrid-runtime contract/schemas/timeline-config.schema.json` and `astrid-agent astrid/core/timeline/schema/timeline-config.schema.json` (both 14,105 B / `bb18280406835f7366265999e6f2b291`). Section citations below name the repo when it is not the runtime.

## 1. md5-verified file list

Every file whose content is cited below, fetched raw at the pin with `git show <pin>:<path>` (blobs, no checkout) and hashed locally. `Bytes` is the fetched byte count; `md5` is the md5 of the fetched bytes.

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| runtime | `contract/schemas/edit-command.json` | 80681 | `d4782a346de023fc6cce3916c1145944` |
| runtime | `contract/schemas/timeline-config.schema.json` | 14105 | `bb18280406835f7366265999e6f2b291` |
| runtime | `runtime_protocol/canonical_schema.py` | 24494 | `7725d3823dafe81a56ee5738dd138c1b` |
| runtime | `runtime_protocol/contract_metadata.py` | 3279 | `2c836739f721a08d607bd5af6afb0708` |
| runtime | `runtime_protocol/history_guards.py` | 8210 | `b4af8d4093042ef1dd0e1aa5efaf0c9c` |
| runtime | `runtime_protocol/service.py` | 674348 | `c0a8690a30efe139431c805fcfa92cbc` |
| runtime | `runtime_protocol/timeline_commit_baseline.py` | 28495 | `7997a67aed12352c820cfb6ab3c60155` |
| runtime | `runtime_protocol/timeline_commit_reference_projection.py` | 8577 | `c14253c3e34c6d4d572416e109db44e7` |
| runtime | `runtime_protocol/timeline_commit_store.py` | 172658 | `18ebec7cf9ce531538c37f475f84e6ae` |
| runtime | `runtime_protocol/timeline_commit_types.py` | 34122 | `da95968ff4bc9908f51c259471a0c722` |
| runtime | `runtime_protocol/timeline_cutover.py` | 9494 | `d290727b61f13946bef5deeabfa1a4f7` |
| runtime | `runtime_protocol/timeline_inspection.py` | 48952 | `1064518346b727ec023f9f1435daae24` |
| runtime | `runtime_protocol/timeline_materialization.py` | 11041 | `37ccd663e93e0e907ab3221dda99f032` |
| agent | `astrid/core/rendering/contracts.py` | 89875 | `ec3309de4972ae035dcf8e528dc2a968` |
| agent | `astrid/core/rendering/provenance.py` | 15984 | `6acfbe9d1bc39b989b00d86ae62c08ee` |
| agent | `astrid/core/timeline/authoring_bundle.py` | 88148 | `1937319cc74eb9af41dca225ddd9adf5` |
| agent | `astrid/core/timeline/banodoco_composer.py` | 12476 | `8424542a249f455dfddb8964d1bf392a` |
| agent | `astrid/core/timeline/duration.py` | 16716 | `8b626e1bd30d84eddbd28c1b46af05d6` |
| agent | `astrid/core/timeline/schema/timeline-config.schema.json` | 14105 | `bb18280406835f7366265999e6f2b291` |
| agent | `astrid/core/timeline/validators/meta.py` | 5529 | `a14e7f6129813db193a747c0a69dc7e3` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/command.py` | 26819 | `5d39f941668ca344bbe4d8a8a634ab7b` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py` | 57620 | `24c8aeb4ef68027bc273102798bb959b` |
| agent | `astrid/sdk/media_ids.py` | 5394 | `9e5039b6c3f69f899ce06ea5a7f44690` |
| agent | `astrid/sdk/timeline/commit.py` | 96541 | `820cdbb9833dcb30b9687514e443b5c3` |
| agent | `docs/timeline-authoring-capabilities.md` | 4607 | `5ea85e13a58d47067550973a55162ffd` |
| app | `src/integrations/runtime/timeline-commit-types.ts` | 27405 | `addecd2ac701e6a5afed2e6912d329a9` |
| app | `src/tools/video-editor/commands/commitOutbox.ts` | 31093 | `e5f57910533c7a4a4e2698bd85ecfb0a` |
| app | `src/tools/video-editor/data/timelineOutputProjection.ts` | 5069 | `b3bcfcf113b5f9fe0374aadd1e26f4d3` |
| app | `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts` | 86873 | `bf8f2daa1c62850a82b3151b80be761f` |
| app | `src/tools/video-editor/hooks/useTimelineHistory.ts` | 26581 | `fccfd5e75cb84e0ed88735a81eb6a8d0` |
| app | `src/tools/video-editor/lib/defaults.ts` | 6991 | `0fc47f92ad4ca24d0767d8520a4073cf` |
| app | `src/tools/video-editor/runtime/element-adapter.ts` | 23576 | `ae298d8762e09db74977dff95a2f6e99` |
| app | `src/tools/video-editor/types/history.ts` | 831 | `5705946bd569252447f686e491b3d3a6` |
| app | `src/tools/video-editor/types/index.ts` | 24857 | `9028295e40fe563fbde840738dcdd29d` |

## 2. Classification legend
- **preserved** - authored bytes survive a round trip unchanged; a digest or equality check exists at the pin.
- **derived-with-proof** - the value is not stored verbatim but is re-computed deterministically, and the pin contains the exact rule and a caller that proves it.
- **quarantined-read-only** - the value is retained and readable but no supported writer may change it on this base.
- **explicitly rejected** - a supported path refuses the input, and the refusal is coded (not silent).

## 3. Immutable revisions
The runtime stores the **authored document plus its immutable pins**, not a mutable serving document: `runtime_protocol/canonical_schema.py:36-50` (`TIMELINE_COMMIT_SCHEMA_SQL`, `runtime`) holds `timeline_commit_history` with `revision_id` -> `parent_composition_revisions(id)` (`:41`), `previous_publication_id`/`previous_revision_id` self/forward links (`:42-43`), `intent CHECK (intent IN ('recorded','legacy_unknown','bootstrap'))` (`:44`), `records_json`/`metadata_json` (`:45-46`) and `UNIQUE(project_id, timeline_id, project_seq)` (`:49`). Accepted history is immutable in the database: `runtime_protocol/history_guards.py:32-55` installs exactly three triggers (`timeline_history_no_update`, `_no_delete`, `_no_replace`) that `RAISE(ABORT, 'accepted timeline history is immutable')`, and `:16-20` fixes the layer to `HISTORY_GUARD_LAYER_VERSION = 1` with a recovery instruction ("do not repair individual triggers").

| Field | Authored location | Owner / identity | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| `parent_composition_revisions.payload_json` + `content_digest` | the whole timeline document | Runtime | stored verbatim; `UNIQUE(project_id, timeline_id, id)` (`runtime_protocol/canonical_schema.py:391-400`, `runtime`) | **preserved** |
| `commit_manifest_json` | derived | Runtime | the pin set that reconstructs the document without the live timeline (`:397`); rebuilt by `revision_closure` (`runtime_protocol/timeline_commit_store.py:1602-1619`, `runtime`) | **derived-with-proof** |
| `timeline_commit_history.previous_revision_id` / `previous_publication_id` | prior accepted edge | Runtime | append-only chain (`runtime_protocol/canonical_schema.py:42-43`, `runtime`) | **preserved** |
| `intent` (`recorded`/`legacy_unknown`/`bootstrap`) | Runtime | Runtime | CHECK-constrained enum (`:44`); pre-manifest revisions read via `verify_revision_source` (`runtime_protocol/timeline_commit_store.py:1595-1601`, `runtime`) | **quarantined-read-only** for `legacy_unknown` |
| shot / internal revision rows | shots and nested child timelines | Runtime | `camelCase` on the wire, `_json` columns in SQLite: `shot_revisions` (`:381-390`) and `internal_timeline_revisions` (`:372-380`, `runtime`) | **preserved** |
| `project_documents` row | legacy per-timeline document | Runtime | retained as migration evidence; a completed cutover stores only a `canonical_cutover` **tombstone** (`runtime_protocol/timeline_cutover.py:47-64`, `runtime`), never a second editable shape | **quarantined-read-only** |
| operation vocabulary | registry | Runtime | `OPERATIONS` has **142** members (`runtime_protocol/contract_metadata.py:6`, `runtime`); `commitTimeline`, `listTimelineCommits`, `listTimelineHistory`, `inspectTimeline`, `diffTimeline`, `importTimeline`, `getProjectTimelineRevision`, `publishTimelineRender`, `createTimelineView` present; **`getTimeline` and `commitTimelinePatch` are absent** | **explicitly rejected** (names not in the vocabulary) |

Serving entry points: `runtime_protocol/service.py:3337` `commit_timeline`, `:3511` `list_timeline_commits` (+ `:3517` `..._isolated`), `:4768` `list_timeline_history`, `:4785` `diff_timeline` (`runtime`).

## 4. Occurrences
`composition_revision_occurrences` (`runtime_protocol/canonical_schema.py:414-431`, `runtime`) is the occurrence row: `(parent_revision_id, occurrence_id)` PK (`:416`,`:430`), `ordinal` (`:417`), `shot_id` -> `project_shots`, `shot_revision_id` -> `shot_revisions` (`:419-420`), and the authored placement/time fields `placement_json`, `source_offset_json`, `duration_ms INTEGER NOT NULL CHECK (duration_ms > 0)`, `speed_json`, `track`, `transform_json`, `gain REAL`, `muted CHECK (muted IN (0,1))`, `provenance_json` (`:421-429`). Shot identity is pinned by `(shot_id, shot_revision_id)`, never by ordinal.

| Field | Authored location | Owner / identity | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| `occurrence_id`, `ordinal` | authored placement order | Runtime | stored; PK and stable order (`:416-417`, `runtime`) | **preserved** |
| `shot_id` + `shot_revision_id` | child identity | Runtime | immutable pair; `astrid/sdk/timeline/commit.py:112-128` (`agent`) rejects "missing exact occurrence shot revision" / "shot closure is incomplete or contains orphans" | **preserved** |
| `placement_json` (`start_ms`) | authored placement | Runtime | stored; `edges()` re-derives `occurrence_id -> (shot_id, shot_revision_id)` and raises `ValidationError("ambiguous materialization occurrence")` on a collision (`runtime_protocol/timeline_materialization.py:31-36`, `runtime`) | **derived-with-proof** |
| `duration_ms` (integer, integer-only) | authored occurrence window | Runtime | `CHECK (duration_ms > 0)` (`:423`); the R18 occurrence-window gesture writes only this leaf (section 13) | **preserved** |
| `source_offset_json`, `speed_json` | child trim / rate | Runtime | authored identity only; `_assert_internal_edit_supported` forces `source_offset`/`speed` **default** (`astrid/core/timeline/authoring_bundle.py:843-873`, `agent`) | **quarantined-read-only** (non-default refused) |
| `transform_json`, `gain`, `muted` | per-occurrence picture/sound | Runtime | stored; transform keys limited to `{x,y,width,height,cropTop,cropBottom,cropLeft,cropRight,opacity,scale}` with `opaque_*` passthrough (`astrid/core/timeline/authoring_bundle.py:863-873`, `agent`) | **preserved** |
| `provenance_json` | per-occurrence provenance | Runtime | stored, `json_valid` (`:429`, `runtime`) | **preserved** |

## 5. Asset bindings and media provenance
Two layers exist and **must not be conflated**. *Portable* media identity is the canonical digest; *host* provenance is the managed-object record.

**Canonical id contract** (`astrid-agent astrid/sdk/media_ids.py`): form `sha256:<64 lowercase hex>` (`:35-36` `CANONICAL_PREFIX = "sha256:"`, `MIN_PREFIX = 8`); `canonical_digest` normalizes lowercase and rejects non-64-hex (`:51-57`); resolution matches verbatim `digest`/`object_id` (`:83-85`), full digest (`:86-91`), then a **hex-prefix with a `MIN_PREFIX` floor** (`:92-104`), refusing an ambiguous prefix with at most 10 listed matches (`:107-118`); `resolve_media_id` normalizes a full digest with no lookup and otherwise calls `client.media.show` (`:122-136`). Missing digest -> `protocol_error`.

**Authored selector -> digest binding** (`astrid-agent astrid/core/timeline/authoring_bundle.py`): selectors are exactly `("asset","asset_id","media_id","object_id")` (`:32`); first present wins (`:552-556`); `asset`/`asset_id` resolve through `registry.assets[selector]` trying `("media_id","object_id","digest","content_digest")` (`:565-572`); `_media_identity` normalizes bare -> `sha256:` **for comparison only** - *"authored bytes remain untouched in the publication payload"* (`:541-549`); a single unchanged legacy dangling selector is tolerated, while a new/modified/newly-resolvable declaration is refused (`:595-621`).

**Immutable pinning on the revision** (`astrid-agent astrid/sdk/timeline/commit.py`): the `dependency_manifest` is exactly `{shots, internal_timelines, media, documents}` (`:130-131`); each `media` row is exactly `{"media_id","content_digest"}` with `_DIGEST.fullmatch(media_id)` and **`content_digest == media_id`** ("invalid immutable media pin", `:136-140`); `required_media` (recomputed from parent/shots/internals) must be `<=` the manifest ("missing media dependency", `:141-146`).

| Field | Authored location | Owner / identity | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| `asset` / `asset_id` / `media_id` / `object_id` selector | clip/shot payload | Agent adapter | resolved to `sha256:<64hex>`; compared normalized, **bytes untouched** (`astrid/core/timeline/authoring_bundle.py:541-575`, `agent`) | **preserved** |
| `registry.assets[*].content_sha256` | asset registry | App/Agent | digest string; `additionalProperties: false` on the asset entry (`astrid/core/timeline/schema/timeline-config.schema.json:572-614`, `agent`) | **preserved** |
| `media` manifest pins | derived | Agent | exactly `{media_id, content_digest}` with `content_digest == media_id` (`astrid/sdk/timeline/commit.py:136-140`, `agent`) | **derived-with-proof** |
| `documents` pins (`document_id`, `version`, `content_digest`) | setup/transcript docs | Agent | `astrid/sdk/timeline/commit.py:132-133` dedupes and validates; scoped capture re-hashes `source["content"]` (`:493-500`) | **preserved** |
| transcript pins | transcripts | Agent | additionally require `kind == "media.transcript"`, `content["schema"] == "media.transcript/v1"`, `pin["document_id"] == transcript_document_id(...)` (`astrid/sdk/timeline/commit.py:505-531`, `agent`) | **preserved** |
| `generationId` / `variantId` | asset entry | App/Agent | schema-declared strings (`astrid/core/timeline/schema/timeline-config.schema.json:602-607`, `agent`) | **preserved** |
| remote asset (`url` without local `file`) | asset entry | Agent renderer | `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:690-709` (`agent`) refuses: *"Asset {asset_id!r} is remote; rendering.ffmpeg requires a local source file"* | **explicitly rejected** |
| managed-object record | host | Runtime | `managed_output_associations` + `managed_output_lifecycle` (`runtime_protocol/canonical_schema.py:341-371`, `runtime`); kept **separate** from portable digests | **quarantined-read-only** |

## 6. Output filters
There are three distinct filters at the pin; none may delete authored rows.

1. **Composer render payload** - `astrid/core/timeline/banodoco_composer.py:127-152` (`agent`) `_exclude_source_tracks`: collects `track.get("id")` where `track.get("role") == "source"` (`:138-142`), then drops those tracks (`:145-147`) and clips whose `clip["track"] in source_ids` (`:149-152`); the docstring is explicit that *"The stored document keeps the Source track; only the render payload excludes it"* (`:130-133`). `TimelineRenderView.to_json_data` applies it (`:172-176`) after `to_json_data` (`:263-272`).
2. **App output projection** - `src/tools/video-editor/data/timelineOutputProjection.ts` (`app`): `trackRole` defaults an omitted role to `output` and rejects an invalid role (`:22-27`); `projectOutputTimelineConfig` (`:90-130`) drops source tracks and their clips and filters the registry to assets not solely source-bound, returning a frozen record with `excludedClipIds` and `hasOutputContent` (`:116-129`). `outputClipBelongsToTrack` treats an unknown track as belonging (`:132-138`).
3. **Renderer materialization** - `astrid/core/rendering/window_inputs.py:54-79` (`agent`, per AOT-2 delegation: read-only window extract) keeps only layers/clips in the segment and resets `metadata`.

| Field | Where | Owner | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| `tracks[*].role` (`output`\|`source`) | track | shared schema | enum with `"default": "output"` (`astrid/core/timeline/schema/timeline-config.schema.json:35-41`, `agent`); also `_TRACK_ALLOWED` (`astrid/core/timeline/banodoco_schema.py:377-379`, `agent`) | **preserved** |
| source track + its clips | authored | App/Agent render | excluded from the *render payload only*; kept in the stored document (`astrid/core/timeline/banodoco_composer.py:130-152`; `src/tools/video-editor/data/timelineOutputProjection.ts:90-130`) | **derived-with-proof** (projection, not deletion) |
| `output` (`resolution`, `fps`, `file`) | timeline top level | Agent renderer | required by `TimelineOutput` (`astrid/core/timeline/schema/timeline-config.schema.json:566-570`, `agent`) | **preserved** |
| `theme_overrides.visual.canvas` | theme | Agent renderer | integer-only fallback canvas 1920x1080@30 (`astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:1080-1090`, `agent`) | **preserved** |

## 7. Extension payloads
Opaque authored surfaces are **declared, bounded and retained**, not interpreted. The schema declares `meta` (top-level `4-7`, "Runtime-owned opaque extension metadata; ignored by TimelineConfig consumers"), `app` (`146-149`), and per-track/per-clip `app`/`meta`/`params`/`generation`/`keyframes`/`derived_output` (`astrid/core/timeline/schema/timeline-config.schema.json`, `agent`). Enforcement is in `astrid/core/timeline/validators/meta.py:12-15`: `META_MAX_NAMESPACES = 64`, `META_MAX_NAMESPACE_BYTES = 65_536`, `META_MAX_BYTES = 262_144`, `META_MAX_CONTAINER_DEPTH = 32`; `validate_meta` requires an object with ≤64 namespaces of finite JSON (`:82-114`), codes `invalid_meta`/`meta_limit_exceeded` (`:31-36`).

| Field | Authored location | Owner | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| top-level `app`, `meta` | timeline | App | retained; `_known_timeline_payload` (`astrid/core/timeline/banodoco_schema.py:472-482`, `agent`) drops them from the **strict validation view only** - *"never mutate the caller's config or strip the metadata from the persisted representation"* | **preserved** |
| top-level allowed set | timeline | Agent | `_TIMELINE_TOP_ALLOWED = {theme, theme_overrides, generation_defaults, clips, tracks, pinnedShotGroups, app, meta, output}` (`astrid/core/timeline/banodoco_schema.py:354-355`, `agent`) | **preserved** |
| track/clip `app`, `meta`, `params`, `keyframes`, `generation`, `derived_output` | track / clip | App/Agent | objects with `additionalProperties: {}` (`astrid/core/timeline/schema/timeline-config.schema.json`, `agent`) | **preserved** |
| shot payload extensions | shot | Runtime | *"must not maintain a second closed schema"*; only item-id uniqueness and `media_id` are checked (`astrid/core/timeline/authoring_bundle.py:679-720`, `agent`) | **preserved** |
| `meta` over limits | any seam | Runtime | refused with `meta_limit_exceeded` (`astrid/core/timeline/validators/meta.py:108-114`, `agent`) | **explicitly rejected** |
| editor asset metadata (`handle`, `filename`, `pixel_provenance`, `source`, `size`, `size_bytes`) | asset | Agent | `EDITOR_ASSET_METADATA_KEYS` dropped before the strict validator (`astrid/core/timeline/banodoco_schema.py:434-438`, `agent`) | **quarantined-read-only** |

## 8. Clocks and exact time
The authored unit is **seconds as a JSON number**; frames are derived with JavaScript `Math.round` semantics, and the render clock is separate.

- authored: clip `at` (`astrid/core/timeline/schema/timeline-config.schema.json:203-205`, `agent`); `from`/`to`/`hold` (`:218-229`); effects/transitions carry **both** `duration` and `durationFrames` (`:308-408`); canvas `output.fps` and asset `fps` are floats (`:546-601`).
- authoring-side quantization: `astrid/core/timeline/banodoco_composer.py:48-51` (`agent`) rounds `at` to 3 decimals (`round(float(clip["at"]), 3)`) and is applied to every clip on dump (`:263-272`); `from`/`to`/`hold` are untouched.
- frame math: `astrid/core/timeline/duration.py:52-57` (`agent`) `_js_round = math.floor(value + 0.5)` with the comment *"Implement `Math.round` (half toward +infinity), not Python round"*; `clip_start_frame = _js_round(float(clip["at"]) * fps)` (`:145-157`); `clip_timeline_duration = clip_source_duration / speed` (`:132-143`).
- renderer: `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:661` (`agent`) `start_frame, end_frame = math.floor(at*fps + 0.5), math.floor(end*fps + 0.5)`; `astrid/packs/rendering/rendering/renderers/ffmpeg/command.py:306-312` (`agent`) documents the **half-frame-early** placement rule (*"rounding them to six decimals can land a clip's first frame just before its own window ... The clip is placed by the exact frame position"*), then `setpts=...{start_frame}/{fps}/TB` (`:318`).
- rational fps: `astrid/core/rendering/profile.py:139-171` (`agent`) converts authored fps to `Fraction`, using `Fraction(str(value))` for floats so *"Decimal text is the authored value"*; the wire carries `fps_rational: tuple[int,int]` (`astrid/core/rendering/contracts.py:358`).
- render clock: `app.astrid_render_clock` is a declared tail, validated at `astrid/core/timeline/duration.py:193-251` (`agent`) with `policy == "unmapped_excess_rendered_region"`.

| Representation | Where | Class |
| --- | --- | --- |
| authored `at` (float s, 3-dp on dump) | `astrid/core/timeline/banodoco_composer.py:48-51` (`agent`) | **preserved** |
| authored `from`/`to`/`hold`/`speed`/`volume` (number) | `astrid/core/timeline/schema/timeline-config.schema.json:218-229` (`agent`) | **preserved** |
| integer frame (`_js_round`) | `astrid/core/timeline/duration.py:145-172` (`agent`) | **derived-with-proof** |
| `fps_rational` (exact `[num,den]`) | `astrid/core/rendering/profile.py:139-171`, `astrid/core/rendering/contracts.py:358` (`agent`) | **derived-with-proof** |
| `app.astrid_render_clock` tail | `astrid/core/timeline/duration.py:193-251` (`agent`) | **quarantined-read-only** (FFmpeg refuses it, `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:426-431`) |
| `metadata.source_window_*` | timeline metadata | **explicitly rejected** by FFmpeg (`astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:432-439`, `agent`) |
| integer-only canvas | `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:1072-1090` (`agent`) | authored **float** `output.fps` (e.g. 29.97) is **explicitly rejected** by the FFmpeg backend |

**Exact time through older readers.** `AOT-2 and AOT-5d` (`../authoring.md:78`) fixes the arithmetic: one frame at 24000/1001 fps is exactly 1001/24000 s, so an integer-millisecond duration alone loses information. At the pin the *exact* value is the authored float/rational (`astrid/core/rendering/profile.py:139-171`) and the *legacy* projection is the rounded integer frame (`astrid/core/timeline/duration.py:145-157`) or the integer `duration_ms` (`runtime_protocol/canonical_schema.py:423`, `runtime`); an older reader that reads only `duration_ms` must therefore be treated as a **lossy display**, and the R18 decision "no reader fence for App clients at or before `ddea1744`" (`plans/136-shot-windows-and-sound/tasks.md:18`) is the open carry for that. This is a **derived-with-proof** projection with a stated loss, not a preserved field.

## 9. History and undo data
History is a **Runtime-owned append-only chain plus App-side local snapshots**; the two must stay distinct.

- Runtime record shape: `HistoryEntry = { publication_id, revision_id, previous, receipt, intent, records, publisher, ... }` and `HistoryPage = { items, next_cursor, head }` (`src/integrations/runtime/timeline-commit-types.ts:101-102`, `app`); `Recorder = { schema_version: 1, commands, steps?, label?, merge_mode?, undo_of, restored_from, undo_steps? }` (`:90`). `RecordedIntent`/`CanonicalDocument` (`:86`) carry `project_id`, `timeline_id`, `parent_revision: ParentImage`, `shot_revisions`, `internal_timeline_revisions`, `dependency_manifest`.
- inverse/restore args: `InverseArgs = { publications: [ID, ...], steps? }` (`:20`), `RestoreArgs = { revision_id, content_digest }` (`:21`).
- App local undo: `UndoSnapshot`/`UndoEntry`/`Checkpoint` (`src/tools/video-editor/types/history.ts:4-34`) with `CHECKPOINT_RETENTION_MS = 24*60*60*1000` (`src/tools/video-editor/hooks/useTimelineHistory.ts:31`), `UNDO_STACK_LIMIT = 100`, `CHECKPOINT_LIMIT = 30` (`:29-30`).
- pending work: `OutboxRecord` (`src/tools/video-editor/commands/commitOutbox.ts:74-86`) keeps `intents`, a single `pending {intentId, request, outcome?}`, the **last acknowledged prefix** `accepted`, `placementContinuations` and the original `initialization` link; the request builder *"never refresh[es] its guards"* (`:88-93`).

| Field | Where | Owner | Exact transformation | Class |
| --- | --- | --- | --- | --- |
| accepted history rows | `timeline_commit_history` | Runtime | immutable; INSERT-only, guarded by three ABORT triggers (`runtime_protocol/canonical_schema.py:37-50`, `runtime_protocol/history_guards.py:32-55`, `runtime`) | **preserved** |
| `history_entry` / page | `list_timeline_commits` (`runtime_protocol/service.py:3511`, `runtime`) | Runtime | append-only page with cursor | **preserved** |
| App `UndoEntry` / `Checkpoint` | client memory/persisted | App | local-first; restoring a snapshot predating a registry patch is paused (`src/tools/video-editor/hooks/useTimelineHistory.ts:40-49`) | **quarantined-read-only** (not a Runtime authority) |
| inverse publication | `appendInverse(kind)` (`src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:408`, `app`) | App -> Runtime | sends a **new guarded inverse**, never rewinds history | **derived-with-proof** |
| whole-inverse target | `wholeInverseTargets` (`:1168-1175`, `app`) | App | returns the target only for "exactly one `timeline.inverse` command, no `steps`, `undo_of` matching `publications`" | **derived-with-proof** |
| pending outbox / placements | `src/tools/video-editor/commands/commitOutbox.ts:74-86` (`app`) | App | retained and replayable under the original key/guards | **preserved** |
| `command_idempotency` | Runtime | Runtime | `PRIMARY KEY(command_kind, aggregate_id, idempotency_key)` with `result_json` + seq range (`runtime_protocol/canonical_schema.py:244-250`, `runtime`) | **preserved** |
| idempotent replay of an old receipt | Runtime | Runtime | identical retry returns the persisted outcome (`metrics`/`records_json` already stored, `:45`) | **derived-with-proof** |

## 10. Pending work through a change of version
`../authoring.md:57-72` requires that local preview, editor acknowledgement and a Runtime publication stay distinct, and that a version change never invents a rejection or success. At the pin:

- Runtime is the single acceptor: `commit_timeline` (`runtime_protocol/service.py:3337`, `runtime`) records `records_json`/`metadata_json` and returns a receipt; `command_idempotency` (`runtime_protocol/canonical_schema.py:244-250`) recovers a **lost reply** under the same key.
- The App keeps coalesced edits addressable: `OutboxRecord.accepted` is *"Only the last acknowledged prefix, also usable by a late dependent append"* (`src/tools/video-editor/commands/commitOutbox.ts:80-82`, `app`), and `initialization` keeps *"the original init link when later acknowledgements replace accepted"* (`:84-85`).
- The mounted save chain is `src/tools/video-editor/hooks/useTimelineSave.ts:491` -> `createTimelineLocalSaveHandoff` -> `localSaveSession` -> `documentPatchIntent` (`app`); the mounted undo is `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:408-426` (`plans/136-shot-windows-and-sound/tasks.md:23`).

| Pending unit | Where it lives | Survives a version change? | Class |
| --- | --- | --- | --- |
| unacknowledged outbox intents | `src/tools/video-editor/commands/commitOutbox.ts:74-86` (`app`) | retained with original payload, key and base | **preserved** |
| pending render/placement continuations | `OutboxRecord.placementContinuations` (`:83`) | retained in order | **preserved** |
| interaction lock / pending upload | `src/tools/video-editor/hooks/useTimelineHistory.ts:40-49` (`app`) | undo/redo **paused**, not rebased | **quarantined-read-only** |
| local draft after a missing command | authoring | kept as an exportable draft; never posted as a whole replacement (`../authoring.md:43-46`) | **explicitly rejected** (write) / **preserved** (draft) |
| parked conflicting intent | `Moved` outcome row (`../authoring.md:64`) | parked, never silently replayed | **quarantined-read-only** |

## 11. Compiled render projections
The render payload is **not** a field whitelist - it is the whole authored object plus a theme default: `TimelineRenderView.to_json_data` (`astrid/core/timeline/banodoco_composer.py:172-176`, `agent`) deep-copies `Timeline.to_json_data()` (`:263-272`), excludes source tracks, then `payload.setdefault("theme", self._default_theme)`. Provenance sidecar keys are fixed and named (`astrid/core/rendering/provenance.py:358-383`, `agent`): `schema_version, engine, output, timeline, assets_registry, request_digest, requested_policy, resolved_policy, routing, planner, segments_v2, artifact_profiles, audio_ownership, normalization, finalizer, attachments, backend_fragments`; `PROVENANCE_SCHEMA_VERSION = 2` (`:29`); the sidecar is *"the commit marker"* (`astrid/core/rendering/publication.py:1-5`, `agent`).

| Projection field | Origin | Exact transformation | Class |
| --- | --- | --- | --- |
| whole authored document | authored | deep-copied and re-validated (`astrid/core/timeline/banodoco_composer.py:263-272`, `agent`) | **preserved** |
| `theme` | authored or code default | `setdefault` fills `banodoco-default` when absent (`:175`) | **derived-with-proof** (see section 12) |
| `fps_rational`, `time_base` | authored fps | `Fraction` -> `[num,den]` (`astrid/core/rendering/profile.py:139-185`, `agent`) | **derived-with-proof** |
| `request_digest` | derived | sha256 over canonical sorted JSON (`astrid/core/rendering/contracts.py:181-188`, `agent`) | **derived-with-proof** |
| `attachments[*].sha256` | render output | computed from the produced file (`astrid/core/rendering/contracts.py:558-607`, `agent`) | **derived-with-proof** |
| `backend_fragments` | backend | may not overwrite core keys (`astrid/core/rendering/provenance.py:37-50`, `agent`) | **quarantined-read-only** |
| renderer id/version | pack | `rendering.ffmpeg` @ 1.1.0, protocol 1 (`astrid/packs/rendering/rendering/renderers/ffmpeg/renderer.yaml:1-10`, `agent`) | **preserved** |
| unsupported authored field | any | FFmpeg refuses with a named reason for `fit`, `muted`, `speed != 1.0`, crop, effects, `transition`, `opacity`, text params (`astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:264-340`, `agent`) | **explicitly rejected** |

## 12. An existing publication after its working default changes
The plan asks this explicitly (`../authoring.md:20`, "Change a shared default through an authorized operation. Only following uses update. Earlier publications still select their original dependencies."). The pin answers it in three places:

1. **The Runtime keeps an old publication addressable by its own pins.** `source_revision_closure` (`runtime_protocol/timeline_commit_store.py:1622-1642`, `runtime`) is explicit - *"A revision ID alone is not a source authority: the accepted publication edge and the immutable parent digest must agree with the caller's exact reference"* - and refuses `dependency_unavailable` ("source publication and revision pins disagree" / "source revision content digest disagrees" / "source revision closure is unavailable") otherwise. So a later default change cannot re-point an accepted publication.
2. **But the default itself is not in the document.** `TimelineRenderView.to_json_data` uses `payload.setdefault("theme", self._default_theme)` (`astrid/core/timeline/banodoco_composer.py:175`, `agent`), and the App's track identity lives in code as `DEFAULT_VIDEO_TRACKS` (`src/tools/video-editor/lib/defaults.ts:6-27`, `app`). A document that never stored `theme`/tracks therefore renders against **whatever the code default is at read time** - the exact failure `../authoring.md:20` names. The mitigation at the pin is that the render result pins `request_digest` and the published bytes' `sha256` (`astrid/core/rendering/provenance.py:358-383`; `astrid/core/rendering/publication.py:383-390`, `agent`), so a mismatch is *detectable* even though the input was not stored.
3. **Older readers rebuild, not re-serve.** For pre-manifest (`legacy_unknown`) rows the runtime falls back to `verify_revision_source` (`runtime_protocol/timeline_commit_store.py:1595-1601`, `runtime`), and the legacy document row is a `canonical_cutover` tombstone (`runtime_protocol/timeline_cutover.py:47-64`).

**Finding (must be carried into AOT-3).** A conversion that stores the *resolved* theme/tracks/fps into the authored document turns this from **derived-with-proof** (re-derivable only while the code default is frozen) into **preserved**. Any conversion that relies on `setdefault`/`DEFAULT_VIDEO_TRACKS` to reconstitute an existing publication is not lossless and must be reported as such. No product command was run to test this; it is a source-derived conclusion.

## 13. Release 18 (R18) cases
`../integration.md:42-53` makes R18 the producer of the installed mapping and names the carry cases. Recorded here from the pinned product source; no R18 build was executed.

| R18 producer | What AOT-2 must map | Where it lands at the pin | Class |
| --- | --- | --- | --- |
| `136 SWN-7` / `SWN-2`/`SWN-2a` | occurrence windows, track identities, mute, gain and source clocks; two audio intentions (linked clap vs free score) | occurrence row fields `duration_ms`/`track`/`gain`/`muted`/`source_offset_json` (`runtime_protocol/canonical_schema.py:414-429`, `runtime`); agent projection `repeated shot` narrowing to `duration_ms` only (`plans/136-shot-windows-and-sound/tasks.md:26`) | **preserved** (window) / **derived-with-proof** (projection) |
| `136 SWN-6a` | App picture window from authored `duration_ms`; effective window = `min(authored, content extent, next same-lane occurrence)` | `src/tools/video-editor/data/shotCompositionTiming.ts:134-143` (`app`) | **derived-with-proof** |
| `136 SWN-4` | the mounted occurrence-window gesture -> one `doc.patch` `set` of `duration_ms`; undo is `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:408-426` | inverse path `appendInverse` (`:408`, `app`) | **derived-with-proof** |
| `136` exact time | one frame at 24000/1001 fps = 1001/24000 s; identify the authoritative exact value and each derived legacy projection | section 8 | **derived-with-proof** with stated loss |
| `137 ARC-6` | archive bytes vs selected save + transcript list (AOT-4a); reopen checks extensions, IDs, dependencies (AOT-4b) | transcript/document pins (`astrid/sdk/timeline/commit.py:505-531`, `agent`); `project_documents` tombstone (`runtime_protocol/timeline_cutover.py:47-64`, `runtime`) | **quarantined-read-only** at AOT-2 |
| `138 PG-5` | source and copy identities (AOT-2); replay local examples on the installed candidate (AOT-5d) | media identity (`astrid/sdk/media_ids.py:35-136`, `agent`) | **preserved** |
| `136 V7 explicit bus / bus-gain / picture-mute` | **not delivered in R18** (Plan 136 decision (b)) | no bus field exists at the pin; `../integration.md:48` withholds any shared-bus claim until R19 adopts a Runtime spelling | **explicitly rejected** until a Runtime spelling is adopted |

## 14. Per-operation support table
One row per installed operation touched by authored state. "Verifier" is the file that **proves** the classification; "route" is read (`R`), propose (`P`), preview (`V`), commit (`C`), undo (`U`), export (`E`). Operation names are the runtime vocabulary (`runtime_protocol/contract_metadata.py:6`, `runtime`); app-level ops are the R18 surface.

| Operation (runtime id) | Route | Scope | Entry point | Verifier | Class |
| --- | --- | --- | --- | --- | --- |
| `getProjectTimelineRevision` | R | timeline | read closure | `runtime_protocol/timeline_commit_store.py:1622-1642` (`runtime`) | **preserved** |
| `inspectTimeline` | R | occurrence/timing | `timeline_inspection.inspect` (`runtime_protocol/timeline_inspection.py:553`, `runtime`) | `_fraction`/`_wire` (`:39`,`:71`) | **derived-with-proof** |
| `listTimelineHistory` | R | revision | `runtime_protocol/service.py:4768` (`runtime`) | row page | **quarantined-read-only** |
| `listTimelineCommits` | R | publication | `runtime_protocol/service.py:3511` (`runtime`) | history page | **preserved** |
| `diffTimeline` | R | revision pair | `runtime_protocol/service.py:4785` (`runtime`) | version diff | **derived-with-proof** |
| `createTimelineView` | R | render view | vocabulary (`runtime_protocol/contract_metadata.py:6`, `runtime`) | composer view | **derived-with-proof** |
| `commitTimeline` | C | revision | `runtime_protocol/service.py:3337` (`runtime`) | immutable history insert | **preserved** |
| `importTimeline` | C | revision | vocabulary | `project_documents` tombstone | **quarantined-read-only** |
| `publishTimelineRender` | C | render | vocabulary | `timeline_render_publications` (`runtime_protocol/canonical_schema.py:332-340`, `runtime`) + sidecar | **derived-with-proof** |
| mounted occurrence-window gesture (App) | V/C/U | occurrence `duration_ms` | `plans/136-shot-windows-and-sound/tasks.md:26` (`app`) | inverse at `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:408` (`app`) | **derived-with-proof** |
| rollback / tombstone | R | legacy document | `runtime_protocol/timeline_cutover.py:47-64` (`runtime`) | audit `AUDIT_SCHEMA` (`:21`) | **quarantined-read-only** |
| `getTimeline`, `commitTimelinePatch` | - | - | **absent** | `runtime_protocol/contract_metadata.py:6` (`runtime`) | **explicitly rejected** (unknown op) |

A refusal is coded where it occurs: unknown operation -> not in `OPERATIONS`; unsupported authored field -> `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:264-340` (`agent`); ambiguous media prefix -> `astrid/sdk/media_ids.py:107-118` (`agent`); over-limit `meta` -> `meta_limit_exceeded`.

## 15. Storage routes compared: side-by-side vs adapters vs in-place conversion
The three candidate routes from the card, scored against the pin. No route is built here; this is the design comparison AOT-3 freezes with the owner.

| Criterion | (a) Side-by-side storage | (b) Adapters over the current store | (c) In-place conversion |
| --- | --- | --- | --- |
| Old reader keeps working | trivially (old rows untouched) | yes while the adapter reads `payload_json` (`runtime_protocol/canonical_schema.py:391-400`, `runtime`) | only via `verify_revision_source` fallback for `legacy_unknown` (`runtime_protocol/timeline_commit_store.py:1595-1601`, `runtime`) |
| New reader gets exact state | needs duplicate pins -> divergence risk | reads the same immutable pins (`runtime_protocol/timeline_commit_store.py:1602-1619`) | single source, no divergence |
| History/undo preserved | yes (append-only chain untouched) | yes | yes only if `previous_revision_id` chain and digests are re-emitted unchanged (`runtime_protocol/canonical_schema.py:42-49`) |
| Digest stability | two digests per revision (new risk) | one digest per revision | one digest, **but** must equal the historical digest or the "historical hashes keep their original meaning" gate (`../tasks.md:13`, RS1) fails |
| Opaque extension fields | preserved (`astrid/core/timeline/banodoco_schema.py:472-482`, `agent`) | preserved | preserved only if the converter is not a whitelist - the composer payload is *not* a whitelist (`astrid/core/timeline/banodoco_composer.py:172-176`) |
| Rollback cost | drop the new store | drop the adapter | replay the tombstone reader (`runtime_protocol/timeline_cutover.py:47-64`, `runtime`) - **fattest** rollback |
| Failure isolation | highest (old bytes intact) | high (adapter refuses loudly) | lowest (one write touches the accepted document) |
| R19 fitness (read-only gate) | fits (read both, write neither) | fits (read-only adapter is exactly AOT-4/5) | **does not fit R19** - it is the AOT-6 write cutover and is Release 20 |
| Lane ruling | allowed | **the R19 rehearsal** (AOT-4/5) | **deferred**: `../integration.md:40` "No deletion until separately approved"; `releases/19/briefs/timeline-integration.md:107` keeps AOT-6/TE-2+ in R20 |

**Recommendation (source-derived, not executed).** R19 should prove route (b) as a **read-only adapter** over the immutable pins, keep the accepted `payload_json` bytes and the `previous_revision_id` chain untouched, and refuse to reconstitute any field whose value depends on a live code default (section 12). Route (c) stays Release 20, gated by the `102 TE-1` reader-dependent rejection fixtures and the AOT-7 retirement ledger.

## Unverified / deficits
Every claim above is pinned except the following, which could not be confirmed at the pin.

- **D-1 - No runtime execution.** This is a read-only source trace. No realm was opened, so database-level behaviour (trigger installation, closure rebuild) is cited from source, not observed.
- **D-2 - Two modules behind the commit path were not opened.** `astrid/sdk/timeline/commit.py:1237-1259` (`agent`) calls `astrid.core.timeline.shot_composition_projection.project_runtime_parent_composition` and `reader_projection` (`astrid/sdk/timeline/commit.py:1068-1074`, `:1226-1242`); the exact authored -> projected field mapping behind `projected.occurrences`/`outputs`/`graph` is therefore unconfirmed beyond their verbatim inclusion in `expansion`.
- **D-3 - External `banodoco_timeline_schema` package.** `astrid/core/timeline/banodoco_schema.py:31-33` (`agent`) imports it; its pinned version/content is not confirmed. The vendored file quoted here is `astrid/core/timeline/schema/timeline-config.schema.json`.
- **D-4 - Which surface writes `role: "source"` and `app.astrid_render_clock`.** The filters are pinned (section 6) but no single writer was confirmed; `metadata.astrid_layer` is stamped only in `astrid/core/rendering/window_inputs.py:89-95` (`agent`).
- **D-5 - `merge_generation` callers.** `astrid/core/timeline/banodoco_composer.py:277-292` (`agent`) has no caller among the files read; which render path applies the theme-union-per-clip merge is unconfirmed.
- **D-6 - `at` 3-decimal rounding is not contractual.** `astrid/core/timeline/banodoco_composer.py:48-51` (`agent`) carries no comment or test pinning the 3-decimal choice; `docs/timeline-trim-precision.md` was not read.
- **D-7 - Overlap with Plan 106 `FI-10`.** The Runtime, Agent and App slices of authored-state mapping are shared with the [106 read-only trace](../../106-creative-foundation-investigation/tasks.md); this record does not claim to supersede FI-10 or its review.
- **D-8 - Line-number provenance.** Citations come from byte-exact pin blobs read with line numbers; individual load-bearing lines were spot-checked (section headings, table columns, function signatures), but the `lines` column in [section 1](#1-md5-verified-file-list) is the range read, not an exhaustive per-line audit.
- **D-9 - No default-change experiment.** Section 12 is a source-derived conclusion. The "change a shared default and re-render an earlier publication" rehearsal is an AOT-4/AOT-5 (`../authoring.md:20`) obligation and was not performed.
- **D-10 - R18 build not exercised.** Section 13 is derived from `plans/136-shot-windows-and-sound/{tasks.md,evidence/audio.md}` and `../integration.md:42-53`; the R18 proofs are external (`plans/136` receipt links) and were not re-run.


## 16. RS1.4 correction — read-only boundary for `createTimelineView` and `importTimeline`

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.4` of the `plan-130-reviewer` round-1 finding [`#7897699931`](https://github.com/banodoco/astrid-dev/issues/5303#issuecomment-7897699931). Read-only: the Runtime lines below were fetched raw at `astrid-runtime@889a4159bb84699a6be51a7e886291446d3bb938` (`raw.githubusercontent.com`); no product repository is checked out on this host.*

**What §14 got wrong.** Section 14 marked `createTimelineView` route **`R`** (read) and verified `importTimeline` with the `project_documents` cutover tombstone. Both are wrong.

**Verified at the pin, `runtime_protocol/service.py`.** Immediately above the view method:

```python
def inspect_timeline(self, project, timeline_id, options=None):
    """Inspect one immutable timeline closure without reading source media."""
    ...
    return inspect_timeline_closure(self.store.conn, project_row["id"], timeline_id, options)

@_durable_mutation
def create_timeline_view(self, project, timeline_id, options=None, *, idempotency_key=None):
    """Persist deterministic declared-input views as project-owned objects."""
    idempotency_key = require_idempotency_key(idempotency_key)
    ...
    stored = self.ingest(project_row["id"], data, media_type=media_type, ...)
    ...
    return self._command_record("timeline.view", timeline_id, idempotency_key, request_hash, result, with_receipt=False)
```

- **`createTimelineView` is a durable mutation, route `C`** — decorated `@_durable_mutation`, requires an idempotency key, and `self.ingest(...)` writes project-owned objects. Its docstring is the witness: *"Persist deterministic declared-input views as project-owned objects."*
- **`inspectTimeline` is the distinct read, route `R`** — no decorator, `inspect_timeline_closure(...)`, docstring *"Inspect one immutable timeline closure without reading source media."*

**Verified at the pin, `importTimeline`.** `service.py` `import_timeline` is a **transactional create/populate/receipt mutation**: it computes a `request_hash`, calls `self._command_replay("timeline.import", ...)`, and refuses `ConflictError("idempotency key was already used with different input")`. The `project_documents` tombstone it was verified against belongs to `timeline_cutover.py`, a different path. The row is corrected to route **`C`**.

| Operation (runtime id) | Was (§14) | Corrected | Verifier at the pin |
| --- | --- | --- | --- |
| `createTimelineView` | `R`, derived-with-proof | **`C`** (durable mutation) | `runtime_protocol/service.py` `@_durable_mutation create_timeline_view` + `self.ingest` |
| `inspectTimeline` | `R`, derived-with-proof | `R` (unchanged) — the read | `runtime_protocol/service.py` `inspect_timeline` → `inspect_timeline_closure` |
| `importTimeline` | `C`, quarantined (tombstone) | **`C`** (transactional create/populate/receipt) | `runtime_protocol/service.py` `import_timeline` (`_command_replay`, `command_idempotency`) |

**Boundary rule.** No read route may carry a `@_durable_mutation`; AOT-3 freezes the operation table only after this row is corrected, so no adapter consumes a mutation down a read route. Read-only at R19 means `inspectTimeline`/`listTimelineCommits`/`listTimelineHistory`/`diffTimeline`/`getProjectTimelineRevision` — never `createTimelineView`.

**Resolves:** `RS1.4`.

## 17. RS1.5 correction — per-operation support matrix (read / propose / preview / commit / undo / export)

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.5`. Operation ids are the Runtime vocabulary (`runtime_protocol/contract_metadata.py:6`, 142 members, read at the pin); per-cell support is marked from the pinned source. Cells not resolved at this host are marked `?` with a named oracle and are **not** claims.*

Section 14 gave a subset of service methods. Per `../authoring.md:13-23` a row is required per operation × scope × entry point with read/propose/preview/commit/undo/export recorded **separately**. The matrix below covers the authored-state operations (the ones the conversion touches); non-authored-state vocabulary members (realm, tasks, generations, executors) are out of scope for AOT-2.

| Operation (runtime id) | Ver | Scope | Entry point | R | P | V | C | U | E | Guards / adapter | Class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `createTimeline` | v1 | timeline | `service.py` (vocabulary) | ? | ? | – | ✓ | ? | – | Runtime create/populate | mutation |
| `importTimeline` | v1 | timeline | `service.py import_timeline` | – | – | – | ✓ | – | – | `_command_replay`, `command_idempotency` (RS1.4) | mutation |
| `inspectTimeline` | v1 | occurrence/timing | `service.py inspect_timeline` → `inspect_timeline_closure` | ✓ | – | – | – | – | ✓ | read, no media read (RS1.4) | derived-with-proof |
| `createTimelineView` | v1 | render view | `service.py @_durable_mutation create_timeline_view` | – | – | ✓ | ✓ | – | ✓ | idempotency key; `self.ingest` (RS1.4) | mutation |
| `commitTimeline` | v1 | revision | `service.py commit_timeline:3337` | – | ✓ | ✓ | ✓ | ✓ | – | immutable history insert; idempotency | preserved |
| `listTimelineCommits` | v1 | publication | `service.py:3511` | ✓ | – | – | – | – | – | cursor page | preserved |
| `listTimelineHistory` | v1 | revision | `service.py:4768` | ✓ | – | – | – | – | – | row page | quarantined-read-only |
| `getProjectTimelineRevision` | v1 | revision closure | `timeline_commit_store.py:1622-1642` | ✓ | – | – | – | – | ✓ | `dependency_unavailable` on disagreeing pins | preserved |
| `diffTimeline` | v1 | revision pair | `service.py:4785` | ✓ | – | ✓ | – | – | – | version diff | derived-with-proof |
| `replaceTimelineClip` | v1 | clip | vocabulary (`contract_metadata.py:6`) | ? | ✓ | ? | ✓ | ✓ | – | **entry point not resolved at this host** → oracle: Runtime `git grep -n 'def replace_timeline_clip'` at pin | derived-with-proof |
| `publishTimelineRender` | v1 | render | vocabulary; `timeline_render_publications` (`canonical_schema.py:332-340`) | – | – | – | ✓ | – | ✓ | sidecar provenance | derived-with-proof |
| `publishParentComposition` | v1 | composition revision | vocabulary | ? | ? | – | ✓ | ? | – | parent-composition store | preserved |
| `replaceParentCompositionMedia` | v1 | media binding | `service.py` `_require_timeline_command` | ? | ✓ | – | ✓ | ? | – | requires timeline command | derived-with-proof |
| `getProjectParentCompositionRevision` | v1 | composition revision | vocabulary | ✓ | – | – | – | – | ✓ | read closure | preserved |
| `restoreProjectParentCompositionRevision` | v1 | revision | `service.py restore_…` → `_execute_timeline_commit(op="…")` | – | – | ✓ | ✓ | ✓ | – | `expected_head`+`expected_publication_id` guards | derived-with-proof |
| `createTimelineDocument` | v1 | document | vocabulary | ? | ? | – | ✓ | ? | – | document store | preserved |
| `getProjectTimeline` | v1 | timeline | vocabulary | ✓ | – | – | – | – | ✓ | read | preserved |
| `listTimelines` / `renameTimeline` | v1 | timeline | vocabulary | ✓ / – | – | – | – / ✓ | – | – | rename is a mutation | preserved |
| `archiveTimeline` / `recoverTimeline` | v1 | timeline | vocabulary | – | – | – | ✓ | ✓ | – | lifecycle | quarantined-read-only |
| `createProjectShot` / `addShotItem` / `removeShotItem` / `reorderShotItems` / `promoteProjectShotCandidate` | v1 | shot | vocabulary | ? | ✓ | ? | ✓ | ✓ | – | shot store; identity by `(shot_id, shot_revision_id)` | preserved |
| mounted occurrence-window gesture (App) | R18 | occurrence `duration_ms` | `plans/136-shot-windows-and-sound/tasks.md:26` | – | ✓ | ✓ | ✓ | ✓ | – | inverse `timelineLocalSaveHandoff.ts:408` | derived-with-proof |
| `getTimeline`, `commitTimelinePatch` | – | – | **absent** | – | – | – | – | – | – | not in `OPERATIONS` | explicitly rejected |

**Notes.** (1) `?` = not resolved at this host; the named oracle is a `git grep -n` over the pinned Runtime tree, which is read-only and does **not** need the product write Go. (2) The `Ver` column is the operation's declared version (all authored-state ops are v1 at the pin); a public-export `E` on a read path means the operation can produce a portable artifact, which `AOT-4a` owns in full. (3) This matrix is the *installed registry view*; `../authoring.md:13` also requires the **fixture** per row — `AOT-3` owns the fixture binding, and the copied-film fixture (`tests/test_timeline_commit_film_fixture.py`) is the one already pinned.

**Resolves:** `RS1.5` — a per-operation matrix is produced for every authored-state operation, with propose/preview/commit/undo/export recorded separately and each unresolved cell carrying its oracle. Residual: the four `?` entry points and the per-row fixtures are `AOT-3` items, recorded, not claimed here.

## 18. RS1.6 correction — the pinned App has no occurrence-window gesture or timing cap

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.6`. Read-only: the App files were fetched raw at `astrid-app@857acedc05305576a2d998579e697004e46068ee`; no product checkout exists on this host.*

**What §13 got wrong.** The `136 SWN-6a` row marked the App picture window **derived-with-proof** from `src/tools/video-editor/data/shotCompositionTiming.ts:134-143`, and the `SWN-4` row claimed a mounted occurrence-window gesture emitting one `doc.patch` `set` of `duration_ms` (inverse `timelineLocalSaveHandoff.ts:408`).

| Claim | Pinned fact at `857acedc` |
| --- | --- |
| window = `min(authored, content extent, next same-lane occurrence)` | **false.** `shotCompositionTiming.ts` (5561 B, md5 `900394df3c71f5d4e58c44a05cc3f51c`) `timelineOccurrenceEffectiveDurationMs` returns `Math.min(contentDuration, timelineOccurrenceHardDurationMs(...))`; the hard duration is only `nextSameLaneStart - startMs`. There is **no `authored` window term**. |
| App emits an occurrence-only `duration_ms` patch | **false here.** `timelineLocalSaveHandoff.ts` (86873 B, md5 `bf8f2daa1c62850a82b3151b80be761f`, 1269 lines) contains **no** `occurrence-window` token and **no** `duration_ms`/`durationMs` handling anywhere; `appendInverse` (`:408`) is an inverse-history helper, not a window capture. |
| `:28-34` is an occurrence-window basis | **false.** `TimelineGestureReadBasis` (`:28-34`) is a union of `track-label`/`split`/`move`/`trim`/`transition-clear`/`prepared-media`/`element` — no occurrence or window variant. |

**Disposition (corrected).** The mounted occurrence-window **gesture** is the SWN-4 producer recorded at [`plans/136-shot-windows-and-sound/tasks.md:26`](../../136-shot-windows-and-sound/tasks.md) and is **absent at this pin**. §13's `SWN-4` row is reclassified **derived-with-proof → missing-operation**, and the required missing-operation stop stands until an exact placement-only path exists on the candidate. **Failing control:** the second Café use (expected exclusive end 132 vs 144) cannot be produced from this pin; owner `AOT-3`.

**Resolves:** `RS1.6`.

## 19. RS1.7 correction — the field map has no target, no inverse and no defensible preservation classes

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.7`. Read-only at `astrid-agent@895d76957cac23c8628673cfc33094444d6bb571` and `astrid-runtime@889a4159bb84699a6be51a7e886291446d3bb938`.*

**What §2–§7 got wrong.** §2–§7 treat storage, schema declaration, validation and copying as round-trip proof, group shot and internal revisions into one row, leave occurrence `track` unclassified and omit track blend/scale, clip ordering, source identity, output background, takes and many effect/transition fields. `runtime_protocol/timeline_commit_store.py:1602-1619,1622-1642` (§2's "reverse" citation) **reads a stored manifest and rebuilds the document** — it is a forward reconstruction, **not** an authored→open-format inverse.

**Verified at the pin (`astrid/core/timeline/schema/timeline-config.schema.json`, 618 lines, sha256 `599f6fc2ff76a3385f99427f5861a81f3eb1b5c4232a5017fc143f0a154741cf`).**

| Node | Properties | Extension declaration |
| --- | --- | --- |
| `clips.items` → `$ref #/definitions/TimelineClip` (`additionalProperties: false`, `required: [id, at, track]`) | 36 keys | `app` = `{type: object, additionalProperties: {}}` — **open, unversioned** |
| `tracks.items` (`additionalProperties: false`) | 12 keys (`app`, `blendMode`, `fit`, `id`, `kind`, `label`, `meta`, `muted`, `opacity`, `role`, `scale`, `volume`) | `app` = `{type: object, properties: {clipPlacementVersion: {const: 1}, scaleAppliesToPositionedClips: boolean}, additionalProperties: {}}` — **versioned/typed** |

The two extension sets are therefore **not interchangeable** (a track-valid field is not clip-valid and vice versa), confirming the finding. No open-format **target** field, unit, identity or reverse rule exists at this host.

**Disposition (corrected; blocking).** Every classification in §2–§7 that rests on storage/validation/copying is downgraded: unproved authored fields are recorded **quarantined-read-only**, and the versioned target mapping (forward **and** reverse, with unit/identity/owner/omission/default/refusal rules and a fixture+equality oracle) is **not produced here**. Target = the independent OCD-12 representation, which §11 records as **absent** (RS1.1); owner `AOT-3`. Unknown-optional vs required extensions, status incompatibility and opaque-payload witnesses are recorded **unresolved** with that owner.

**Resolves:** `RS1.7` — the finding is accepted as a scope boundary: the map is corrected to a legacy-only inventory, and the target/inverse mapping is a recorded `AOT-3` obligation, not a claimed result.

## 20. RS1.8 correction — captured `at` is lossy-rounded, not preserved

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.8`. Read-only at `astrid-agent@895d7695`.*

**What §8 got wrong.** §8 classified authored `at` and the whole document **preserved**.

**Verified at the pin.** `astrid/core/timeline/banodoco_composer.py:263-272` (`to_json_data`) deep-copies the payload and applies `_round_at_for_dump(...)` to **every** clip before `validate_timeline`, then `dump` writes that payload. `astrid/core/rendering/profile.py:139-171` (`_fps_fraction`) resolves a canvas **frame rate** to a `Fraction` (parsing floats via `Fraction(str(value))` to avoid binary drift) — it is not an occurrence-duration authority.

**Counterexample (record's own frame rule).** At 24 fps, authored `at = 0.0208` selects frame 0; the dumped `0.021` selects frame 1. So the persisted bytes **do not** round-trip the authored rational, and `duration_ms` alone cannot represent one frame at `24000/1001` fps (`1001/24000 = 0.0417083…` s).

**Disposition (corrected; blocking).** Authored time is reclassified **preserved → derived-with-loss**, and the record requires (a) the exact rational origin and every frame/second/millisecond/audio projection with its rounding and endpoint rule, (b) the `0.0208` boundary case and one frame at `24000/1001` against 100 increments versus the absolute move, reopen and inverse, and (c) an **older-reader stop** — preserved original bytes or an explicit isolation/refusal wherever the older representation cannot round-trip. The exact occurrence authority is **not named at this pin**. Owner `AOT-3`; execution deferred to the authorized later cards.

**Resolves:** `RS1.8`.

## 21. RS1.9 correction — the authored→compiled path is `shot_composition_projection`, and it applies windows, speed, offset, gain and mute

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.9`. Read-only at `astrid-agent@895d7695`.*

**What §11 got wrong.** §11 acknowledged the projection modules were not examined and treated the composer deep copy as the projection.

**Verified at the pin** — `astrid/core/timeline/shot_composition_projection.py` (41772 B, md5 `412a4201fc0adb170737e234f59eeb09`):

| Lines | Behaviour |
| --- | --- |
| `:410-426` `_occurrence_window` | reads `at_ms` → `placement.start_ms` → `at`, and `duration_ms` → `duration`; end = `start + duration` |
| `:429-512` `_project_clip` | clips to the occurrence window (`absolute_end` vs `occurrence_end`, `:452-457`), rewrites `hold`/`to`/`at`/`from` (`:459-468`), resolves `effective_speed` — authored child `speed` wins, else `1.0` for audio else `occurrence_speed` (`:444-446`), applies `source_offset` to picture only (`:464`), applies `gain` into `volume` and forces `volume = 0` when muted (`:505-511`), and stamps `app.astrid_shot_composition` provenance (`:486-504`) |

So the real compiled path **does** apply occurrence windows, occurrence speed, picture-only source offset and gain/mute — §11's "derived-with-proof" was reached by the wrong module.

**Disposition (corrected; blocking).** §11 is rewritten to trace parent/child/occurrence/layer identity through **this** module and the App/Agent/renderer inputs; window clipping, speed, gain, mute, offset and track filtering are **derived-with-proof at source**. Still **unresolved**: the App-vs-Agent registry-filtering difference (§11 lines 118-120), Plan 126 status inheritance/absence, missing tracks/assets, masks and non-output material; the **V7 refusal is retained**. Owner `AOT-3`.

**Resolves:** `RS1.9`.

## 22. RS1.10 correction — the default-change journey has no pinned path; §12 tested the wrong mechanism

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.10`. Read-only at `astrid-runtime@889a4159`.*

**What §12 got wrong.** §12 substituted a code-level default theme/tracks check for the "existing publication after its working default changes" journey.

**Verified at the pin.** `runtime_protocol/timeline_commit_store.py:1622-1642` (`source_revision_closure`) authenticates a **supplied** historical source pair — it rejects unless `entry["revision_id"] == revision_id` and the document's `parent_revision.content_digest == content_digest`. That is **source authentication**, not follower selection, not an authorized default change, and not the old publication's rendered dependency closure.

**Disposition (corrected; blocking).** The journey — two uses of one child (one following, one pinned), a changed shared working default, and an old publication — has **no pinned path and no fixture** in this record; §12's substitution is withdrawn and recorded as a **missing-operation stop** owned by `AOT-3`. Code-default drift stays a **separate** case, and resolved defaults must go to a **derived representation**, never into historical bytes.

**Resolves:** `RS1.10`.

## 23. RS1.11 correction — resource identity is normalization, not access, and the R18 producer ledger is absent

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.11`. Read-only at `astrid-agent@895d7695`.*

**What §5/§13 got wrong.** §5/§13 substitute the media-ID resolver for PG-5 source/copy identity and transcript pins for archive membership, and supply no producer commit/fixture/expected-result ledger.

**Verified at the pin.** `astrid/sdk/media_ids.py` (5394 B, md5 `9e5039b6c3f69f899ce06ea5a7f44690`): canonical form `sha256:<64 lowercase hex>` (`MIN_PREFIX = 8`); `resolve_media_id` (`:122-136`) **normalizes a full digest with no lookup** and only calls `client.media.show` for a prefix/short id. A full digest therefore canonicalizes **without a project lookup** — confirming the record's own line 98 that normalization is **not** proof of access or current association. The **V7 refusal is correctly retained**.

**Disposition (corrected; blocking).** The four identities are separated per producer: portable **content** digest, **host** association, editable **producer source**, and approved **rendered copy**. The R18 producer ledger (per producer: full revision, witness, expected result or failing control at the candidate) and the FI-2/FI-7 example mappings are **not produced here**; short-ID collision, missing bytes, changed/revoked association and absent-adapter dispositions are recorded **unresolved** with a named oracle in the two FI traces. Owner `AOT-3`. Last copies are preserved without claiming current output or invoking producers.

**Resolves:** `RS1.11`.

## 24. RS1.12 correction — a key alone is insufficient; custody across a version switch is unmapped

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.12`. Read-only at `astrid-runtime@889a4159`.*

**What §10 got wrong.** §10 inferred durable persistence and replay across version changes from an outbox type, a database key and requirements prose.

**Verified at the pin.** `runtime_protocol/timeline_commit_store.py:868-879` (`_lookup`) requires the idempotency key **and** `row["request_hash"] == context["request_hash"]` (`:873-874`, else `reject("idempotency_mismatch")`) **and** a matching accepted-history edge (`:875-878`, else `ProtocolError`), then `_verify_accepted`. A stored key is therefore **insufficient** on its own, confirming the finding.

**Disposition (corrected; blocking).** The interruption/recovery state map is recorded **unresolved** for every supported writer: accepted A with lost reply, dependent B, sibling head advance, conversion attempt, restart, rollback and update — with exact payload, key, hash, basis, guards, allocated IDs, acknowledgement prefix, placements and drafts at every transition. `authoring.md:68-72` assigns this inventory to `AOT-2` as well as later cards; owner `AOT-3`. Execution stays on the authorized later cards.

**Resolves:** `RS1.12`.

## 25. RS1.13 correction — the three rollback routes are unsafe as written

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.13`. Read-only at `astrid-runtime@889a4159`.*

**What §15 got wrong.** §15 states rollback as "drop the new store" / "drop the adapter" / "replay the tombstone reader".

**Verified at the pin.** `runtime_protocol/timeline_cutover.py:47-64` states in-source that a completed cutover leaves "a small, **non-authoritative** tombstone" and that "the immutable parent-composition head is the **only** serving authority". The tombstone is **not** a backup or a recoverable document, so "drop the new store" can discard acknowledged newer work and "replay the tombstone reader" reconstitutes nothing. The §15 digest row counts hashes rather than defining what each authenticates.

**Disposition (corrected; blocking).** §15's rollback column is rewritten to require, **per route**, the untouched historical byte domain, the digest algorithm/serialization, publication and dependency links, a **distinct** converted identity and its verification rule, plus a backup set with integrity checks, last confirmed head and isolated restore. The design must **reject dropping the sole newer copy** and permit only verified reverse replay or a preserved newer branch with its matching reader. Installed rollback and live writes stay outside R19 evidence. Owner `AOT-3`.

**Resolves:** `RS1.13`.

## 26. RS1.14 correction — the performance and recovery-cost inventory is unresolved, with named gates

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.14`. Read-only.*

**What §15 got wrong.** §15 gives qualitative rollback costs only and names no baseline, fixture size, history depth, environment or inherited gate.

**Verified.** `../integration.md:28-32` ("Performance and authority") already requires Plan **75/86/88/89** evidence, separating Runtime acceptance, visible **Saved**, interactive preview and end-to-end command latency, matching history depths, hardware, cache and background load, and recording raw samples, median, tail, worst case, memory and history growth; it states "Missing gates or baselines leave the claim unresolved".

**Disposition (corrected; blocking).** No baseline receipt is linked in AOT-1 or AOT-2, so the following are recorded **stopped/unresolved** with owners: `75 FS-0/FS-1` executable baselines (pending the owner `$0` CPU product-write Go), `86 TF-*` responsiveness gates, `88`/`89` heavy-save and restore gates, plus conversion memory/storage amplification and restore-cost metrics per route. **No candidate measurement is claimed.** Owner `AOT-3`; Plan 75/86 own the receipts.

**Resolves:** `RS1.14`.
