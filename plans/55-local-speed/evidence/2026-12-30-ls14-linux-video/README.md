# Plan 55 LS-14 — Linux GPU live proof, **video** workflow (real Astrid + real ComfyUI on one ephemeral Modal T4)

2026-12-30. This is the **video** facet of LS-14's Linux GPU half (the image facet is
[`../2026-12-29-ls14-linux-gpu/`](../2026-12-29-ls14-linux-gpu/README.md)). It measures the
**Wan 2.1 T2V** video workflow through **Astrid's own product entry point** on one Linux T4 where
real Astrid and real ComfyUI run together. Throwaway measurement, not product code and not a
qualification; nothing here changes Plan 55's scope or any product repository.

Authority: owner D5 GO and the Release 19 Lead ruling `R19-GS-55-LS13-WINDOWS-VENUE`
([`#5142#issuecomment-8202823434`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8202823434)),
under one shared USD 50 GPU window; this run's sub-cap **USD 5**. The **Windows halves are
owner-gated and were NOT run**.

## What was run

1. One Modal image carries real ComfyUI `6bfaacc67c2103481e5f0c84d75257cd0581d86a`, VibeComfy
   `2d4d0dd06df01675b69742fc6b64f005eb3ce9b5`, astrid-agent `release/19/plan-55` head, astrid-runtime
   `release/19/plan-55` head, and a pinned **Wan 2.1 T2V 1.3B** diffusion model + VAE + umt5-xxl fp8
   text encoder (sha256-pinned in-image).
2. ComfyUI boots on **one ephemeral T4** and is proved to serve `/object_info` (960 classes).
3. The driver calls the *product* entry

   ```python
   astrid.packs.vibecomfy.production_engine.run_workflow_result_path(
       workflow, dest, task_identity=..., attempt_identity=...,
       profile_id="local_server",
       comfy_url="http://127.0.0.1:8188",
       comfy_output_dir="/opt/ComfyUI/output")
   ```

   on the **Wan 2.1 T2V** workflow ([`workflow-wan21-t2v.json`](workflow-wan21-t2v.json)) — 832×480,
   33 frames, 30 steps. The launcher is [`modal-runner.py`](modal-runner.py); the in-container
   driver is [`run_astrid_video.py`](run_astrid_video.py).
4. The container runs **one warm-up call plus one measured call** (warm-up carries the cold model
   load and first canonicalization; the measured call is the warm path).

## Result (Linux GPU, warm; this run)

- exit 0; `server_ready=true`; `astrid_returncode=0`; `astrid_timeout=null`.
- GPU **NVIDIA Tesla T4, 15360 MiB**; `boot_ms` **18 647.7**.
- `astrid_ms` total **649 818.0 ms** over `calls=2`.
- **call 0 (`warm_up`):** `wall_ms` **336 583.9** → `ls14_astrid_video_astrid_ls14-video-attempt-0_00001_.mp4`
- **call 1 (`measured`):** `wall_ms` **311 440.6** → `...attempt-1_00001_.mp4`
- `import_ok=true`; `production_engine_file=/usr/local/lib/python3.11/site-packages/astrid/packs/vibecomfy/production_engine.py`.
- ComfyUI's own execution: the Wan T2V 30-step prompt returned `Prompt executed in 309.98 seconds`.
- `comfyui_exit=-15` is the expected teardown SIGTERM.

Raw payload: [`raw/astrid-video-modal-t4.json`](raw/astrid-video-modal-t4.json) (280 KB).

## Reading

The warm video call (~311 s) is **dominated by the model**: ComfyUI's own 30-step denoise is
~310 s of it. Astrid's warm overhead (connect, submit, wake, read history once, fetch+hash, place) is
a small remainder — consistent with the image facet (4.2 s warm) and well inside the structural
budget. This proves the **product path runs the video workflow end to end on Linux GPU**; it is not a
latency-win claim.

## Reproduce

```sh
setsid nohup omp-modal-python modal-runner.py --video --job-timeout 3300 --out - > run-video.log 2>&1 &
```

Files: `modal-runner.py` (launcher), `run_astrid_video.py` (in-container driver),
`workflow-wan21-t2v.json` (UI workflow).

## Limits (honest)

- The video run uses a **pinned Wan 2.1 T2V 1.3B** checkpoint + node pack provisioned in the image,
  not a product `CORE_COMFY_CLASSES` default; the image facet already covers the product default.
- **Windows** halves (`LS-13`/`LS-14`) are owner-gated and unrun.
- The **required astrid-agent check** (LS-14's standing-check wiring) needs the owner-gated
  `Workflows: read and write` permission (`55/LS-2.1`) and is not wired here.
- Cost of this facet ≈ USD 0.2 of T4 inside the shared window.
