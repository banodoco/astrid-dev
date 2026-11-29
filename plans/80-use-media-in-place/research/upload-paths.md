# Every route by which media reaches the Runtime

[Plan](../plan.md) · [Inputs](../inputs.md)

Inventory taken on 29 November 2026 at the `release/16/main` commits named in [inputs.md](../inputs.md#planning-evidence), by read-only helpers, with the rows this plan changes re-read by the planner. Line numbers drift: re-check against the code at dispatch.

## Runtime (astrid-runtime)

| Route or path | Entry | Media validation | Catalog rows | Limit |
| --- | --- | --- | --- | --- |
| `POST /v1/projects/{id}/media-imports` | `server.py:1215` → `service.py:import_media` → `_validate_media_file` → `ingest` → `cas.publish` → `_settle_media_import_catalog` | Yes: ffprobe and a one-frame decode, the only live validation | Yes | Object limit, 5 GiB at most (`cas.py:16`) |
| `POST /v1/projects/{id}/objects` | `server.py:1253` → `ingest` → `_ingest_transfer` | No | No (managed project object only) | Object limit |
| `POST /v1/objects` with `X-Output-Binding` | `server.py:1374` → `ingest_object` | No | No | Object limit |
| Settle-time inline outputs | `service.py:_stage_outputs` (base64 written to attempt staging), published at settle | No | Through settle | Object limit |
| Snapshots, shot text, timeline views | `snapshot_refs.py:152`, `service.py:4514`, `service.py:3725` | No | Objects | Small |
| Backup, restore, workspace adoption | `backup.py`, `astrid_runtime/workspace_adopt.py` (the only user of `fsclone.py`) | No | Database copied | Whole realm |

The browser door forwards `POST …/objects` and `POST …/media-imports` from the hosted origin (`door.py:215-228`); a route it does not list is refused. Staging lives at `<root>/staging/uploads`, on the store's volume (`store.py:1096`); abandoned `.upload` files there are removed at Runtime start (`service.py:763-774`).

## Agent (astrid-agent)

| Caller | Entry | Read | Route | Placeable |
| --- | --- | --- | --- | --- |
| `astrid media import <file>` | `astrid/core/cli/domain_media.py:_cmd_import` → `astrid/sdk/remote.py:import_file` | Streamed | objects | Only if one catalog entry matches (Plan 79 LM-3) |
| `astrid media import <folder>` | `remote.py:import_directory` (`rglob`, key by file name) | Streamed per file | objects | As above; same-name files collide |
| Timeline add by path | `astrid/sdk/timeline/media_add.py:_selection` → `authoring_media._metadata` | Whole file, 64 MiB cap | media-imports | Yes |
| Timeline commit re-hash | `astrid/sdk/timeline/commit_session.py` (two `read_bytes`) | Whole file | — | — |
| Detached authoring apply | `authoring_media.py:import_authoring_media` | Whole file, 64 MiB cap | media-imports | Yes |
| Derived media (mask, crop, trim) | `astrid/core/media_*.py` → `import_file` | Streamed | objects | As `media import` |
| Generation and render outputs | `astrid/core/execution/generic_host.py:upload_object` | Whole file | `/v1/objects` | Through settle |
| Thumbnails | `astrid/core/execution/thumbnail_backfill.py` | Small JPEG | objects | — |
| Generation engines (ComfyUI, fal, OpenAI, RunPod) | backends under `astrid/core/generation` | Host-materialized files from the store | Not the Runtime | — |

The chat agent has no import tool; it runs `astrid media import` (`astrid/packs/_core/docs/SKILL.md`). The SDK accepts only loopback endpoints (`astrid/sdk/workspace_client.py:99-127`); nothing proves the Agent and the Runtime share a file system.

## App (astrid-app)

| Caller | Entry | Route | Limit | Folders |
| --- | --- | --- | --- | --- |
| Gallery drop, timeline drop, `prepareAsset` | `src/integrations/runtime/dataProvider.ts:prepareMediaImportAtBoundary` | media-imports, the file as one fetch body | 5 GiB in the browser | No |
| Chat composer upload (Plan 79 LM-8b, on its plan branch) | Plan 79 LM-8a's shared import function | media-imports | 5 GiB | No |
| Generation inputs | `src/shared/lib/taskCreation/createTask.ts:ingestProjectInput` | objects, through the bridge | 8 MiB or 512 KB per tool | No |
| Timeline archive import | `src/tools/video-editor/lib/timeline-transfer.ts:xhrUpload` | objects | None found | No |

A browser drop gives file handles, never paths (`getAsFileSystemHandle` in `useUnifiedDrop.ts`); handles are kept only for "upload replacement" (`localHandleStore.ts`), and `materializeLocalGeneration.ts` is a stub.

## Other repositories

- **VibeComfy** refers to inputs by file name in ComfyUI's input folder; the Agent's ComfyUI backend uploads them. Unaffected.
- **astrid-pinokio** runs the Runtime as the same user on the same machine, with no sandbox; the data root comes from `install.json`, outside the app folder.
- **runpod-lifecycle** ships local files and folders to pods over SFTP or HTTPS chunks. Unaffected.
