# H5: cached intermediates and render outputs (read-only)

Repos: ro-agent (astrid-agent, release/17/main 84602b4d), ro-runtime (astrid-runtime, release/17/main def73d7).
Labels: [observed] = read in code or grep output; [inferred] = my reasoning from observed code.
Agent paths are under /home/user/r17/ro-agent/, runtime paths under /home/user/r17/ro-runtime/.

## 1. Element-window cache (agent `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py`)

Key ingredients [observed]:
- `window_cache_key` (elements.py:142-161) hashes JSON of: `version` (ELEMENT_PASS_VERSION="1", elements.py:35), `timeline` (the sub-timeline), sorted `assets` digests, sorted `elements` digests, `theme` digest, `renderer` digest.
- Sub-timeline (`window_timeline`, elements.py:113-139) copies every top-level key except tracks/clips (so canvas and fps go in), keeps only the window's track, shifts clips to start at 0 (elements.py:117-124), and stamps `metadata.astrid_layer = {"z": 1, "alpha": True}` (elements.py:135-137).
- Element digests: `_element_digests` (elements.py:378-400); `element_source_digest` hashes the element directory plus pack source files (.ts/.tsx/.js/.jsx/.mjs/.cjs/.css) (elements.py:193-204, 43).
- Renderer digest: `renderer_digest` (elements.py:251-270) covers ELEMENT_PASS_VERSION, Remotion BACKEND_VERSION, composition id, package-lock.json, and project src source files.
- Theme digest computed in `resolve_element_clips` (elements.py:466); asset digests from `referenced_asset_digests` (elements.py:207-248).
- No project id, run id, output profile, or render scale appears in the key [observed: elements.py:142-161].

Cache root [observed]:
- `cache_root()` = `default_cache_root() / "element-windows"` (elements.py:164-169).
- `default_cache_root()` = `$ASTRID_TIMELINE_FRAME_CACHE` if set, else `tempfile.gettempdir()/astrid-timeline-frame-cache` (composed_frame.py:546-548).
- So it is one machine-global temp directory, shared by all projects. It is not per project and not per Runtime realm.

File format [observed]:
- Remotion path: `--pixel-format=yuva444p10le --codec=prores --prores-profile=4444`, probed as yuva444p12le (remotion/run.py:1437-1446, 1440).
- Python adapter path: rgba raw input, `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -an`, `-r {fps}` (ffmpeg/python_adapter.py:311-315). Its docstring says it matches the Remotion output (python_adapter.py:7-8).
- Output name `element-window.mov` (elements.py:420).
- Recorded in the asset table as `type: video/quicktime`, `fps`, `resolution` `WxH`, `duration` (elements.py:546-552).

Size per second [observed: no measured figure in code]:
- The only figure is a planning model: ProRes 4444 at 6 bits per pixel per frame (core/rendering/storage.py:35, 417-418).
- [inferred] At 30 fps (the default when canvas lacks fps, ffmpeg/command.py:77): 540x960 is about 93 Mbit/s, roughly 11.7 MB/s (about 700 MB/min). 1920x1080 is about 373 Mbit/s, roughly 46.7 MB/s.

Eviction and cleanup [observed]:
- None for element-windows. The cache write is at elements.py:524-540 (`.{key}.{pid}.tmp.mov` staging, then os.replace). There is no prune or delete for the `element-windows` directory.
- `FrameCaptureCache.prune` (composed_frame.py:630-650) only globs `*.png` in its own root, so it does not touch these `.mov` files [inferred from the glob].

Reuse [observed + inferred]:
- Hit check is `root / f"{key}.mov"` then `is_file()` (elements.py:525-526); a hit skips Remotion (elements.py:519-530) and is reported as `cache_hit` (records).
- Content-addressed and global, so reuse across renders and across projects is possible when keys match [inferred: no project id in key].

Runtime awareness [observed]: 0 references to "element-window" in ro-runtime. It is local scratch in agent temp space, not a managed object.

## 2. Render outputs (publication)

- Agent: `core/rendering/service.py:640-648` calls `publish_render_result` (publication.py:333). That function validates the source video, takes a per-output lock, moves the video into place with os.replace, writes `<video>.provenance.json` atomically last, and deletes previous outputs (publication.py:84-86, 333-410). It is local file publication with no Runtime call.
- Agent `sdk/project_render.py:147-167` adapts a Runtime DB ManagedOutput into the publication shape (`managed_object_reference` = `object_id`).
- Agent `sdk/project_render.py:487-528` `_materialize` writes verified bytes to `~/.cache/astrid/renders/<digest>/<filename>` (default at sdk/project_render.py:88-91), reused only after a size and sha256 check. It is a local cache of managed bytes.
- Agent `sdk/invocation.py:3287-3360` reads a completed task's managed outputs (`list_managed_outputs`).
- Runtime: `runtime_protocol/store.py:6321` `list_managed_outputs`; `service.py:8084` `export_managed_output`; `service.py:8160` `adopt_managed_output`. OpenAPI operations at `contract/openapi/workspace-v1.yaml:269-300`. ManagedOutput fields include `durability: durable|temporary` (`tools/generate_typescript_conformance.mjs:180-210`).
- `publishTimelineRender` is retired: `service.py:9526` is a stub, and OpenAPI `workspace-v1.yaml:948-952` returns 410 and points to `commitTimeline`.

## 3. Material references

- `RenderMaterialRef`, `producerExtensionId`, `materialRef`: 0 hits in both repos [observed, grep].
- Closest mechanisms:
  - Element pass injects the intermediate as an asset row plus a `clipType: media` clip that replaces the element clips (elements.py:541-561, docstring 14-17). This is internal to one render.
  - Generation variant thumbnails (`store.py:5613-5634`, `generators/generate.py:292`).
  - Producer proposal types (`astrid_runtime_client/timeline_commit_types.py:48-52`, `docs/timeline-authoring-capabilities.md:47-55`). These are about commands, not produced media.
- No timeline schema field is clearly meant for "a clip whose pixels come from a produced file" [inferred from the grep].

## 4. Proxies and thumbnails

- Runtime routes: `runtime_protocol/server.py:1354-1375`, GET and POST `/v1/projects/{id}/thumbnails/source-frame`. Service: `service.py:6753` (get) and `service.py:6783` (ensure).
- Storage: the thumbnail is a managed object. The link is a `media_relations` row with `kind='derived_from'` and `metadata.thumbnail` (service.py:6760-6780). Ensure requires a video source and an image object, both in the project (service.py:6783+).
- OpenAPI: `workspace-v1.yaml:667-683`.
- Agent callers: `core/execution/thumbnail_backfill.py:324, 362, 1297-1379`.
- Generation variant thumbnails: `server.py:1547`, `store.py:5628-5634`.
- Filmstrip is a review contact sheet built from timeline_visualize (`sdk/invocation.py:772-776`), not a proxy.
- No preview transcoding or proxy route found in either repo (grep "proxy" hits were network proxies only) [observed].

## 5. Intermediate contracts

- Element windows: ProRes 4444 yuva444p10le at canvas size and canvas fps (fps from elements.py:462, 544-549). No audio (`-an`, python_adapter.py:313). Time base not set in agent code [observed absence; inferred from ffmpeg defaults].
- Whole-film, opaque: H.264 via Remotion, `--crf=18`, max-rate/buffer from `h264_encoder_bitrates` (storage.py:268-279), AAC 320K (remotion/run.py:1465-1475). Output defaults to `hype.mp4`. `.mov` is admitted only with the alpha stamp, ProRes/yuva444p12le, and PCM S16LE 48 kHz stereo (`astrid/packs/rendering/actions/render/STAGE.md:199`).
- Docs: `docs/contracts/render-backend-v1.md:478-484` says stamped remotion/threejs segments emit ProRes 4444. `elements.py:1-22` describes the element pass. No doc states a full intermediate contract (codec, pixel format, fps, time base, key).

## To share one cached piece between final render and app preview, you'd need

- A key that includes output resolution and quality, since the current key has neither and no render_scale (elements.py:142-161; remotion/run.py render_scale branch after line 1430).
- Move the cache from the global temp dir (composed_frame.py:546-548) to a per-project or per-realm store, and register each piece as a Runtime managed object or derived media_relation, as thumbnails do (service.py:6760-6780). Nothing in ro-runtime references it today.
- A retention and eviction policy. None exists for element-windows (elements.py:497-540).
- A preview-friendly derivative. ProRes 4444 alpha .mov is unlikely to play well in an app [inferred]. There is no proxy route today.
- A material link in the timeline schema, since RenderMaterialRef and producerExtensionId do not exist (0 hits).
- The same publish gates as final outputs (publication.py:333; artifacts.py validation) for anything the app treats as authoritative.
