# Plan 55 LS-14 — Linux GPU live proof (real Astrid + real ComfyUI on one ephemeral Modal T4)

2026-12-29. This is the **Linux half** of LS-14: the D1 targets measured on one Linux GPU where
**real Astrid and real ComfyUI run together**, for the **default image workflow**. It is a throwaway
measurement, not product code and not a qualification. Nothing here changes Plan 55's scope, the D9
order, or any repository's product code.

Authority: Release 19 Lead ruling `R19-GS-55-LS13-WINDOWS-VENUE`
([`#5142#issuecomment-8202823434`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8202823434))
and owner D5 GO, under one shared USD 50 GPU window. Spend cap for this run: **USD 5**. The
**Windows halves are explicitly owner-gated and were NOT run**.

Prior art reused: [`../2026-12-29-ls1-warm-model-linux/`](../2026-12-29-ls1-warm-model-linux/README.md)
(the ComfyUI-on-Modal-T4 image recipe and the phase definitions). LS-1 drove a *throwaway resident
script*; this run drives **Astrid's own local-server VibeComfy path** instead — the difference the
task asked for.

## What was run

1. One Modal image carries: real ComfyUI at the Plan 55 pin, **VibeComfy at the Plan 55 pin**, the
   **astrid-agent source at Plan 55's `release/19/plan-55` head** (`81d4f561f`, installed with its
   third-party requirements), **astrid-runtime at plan-55's head** (`acaf46fc`, on `PYTHONPATH` for
   `runtime_protocol`), and a pinned SD 1.5 checkpoint (`sha256sum -c` verified in-image).
2. ComfyUI boots on **one ephemeral T4** and is proved to serve `/object_info` (960 classes).
3. A driver calls the *product* entry

   ```python
   astrid.packs.vibecomfy.production_engine.run_workflow_result_path(
       workflow, dest, task_identity=..., attempt_identity=...,
       profile_id="local_server",
       comfy_url="http://127.0.0.1:8188",
       comfy_output_dir="/opt/ComfyUI/output")
   ```

   on the **default image workflow** — SD 1.5, 512×512, KSampler `euler`/`normal`, 20 steps,
   cfg 8.0 — in UI-workflow form ([`workflow-sd15.json`](workflow-sd15.json)). The runner is
   [`modal-runner.py`](modal-runner.py); the driver is [`run_astrid_image.py`](run_astrid_image.py).
4. Each Modal container runs **one warm-up call plus two measured calls**. The warm-up carries the
   cold checkpoint load and the first canonicalization; the two measured calls are the warm path
   (checkpoint resident; per LS-5/LS-15 the target's transport/session is retained).
5. The driver wraps `astrid.core.generation.backends.comfy_target.ComfyTargetClient` (the real
   transport Astrid uses) and reads back the run artifacts VibeComfy wrote
   (`.vibecomfy-runtime/out/runs/<run>/{metadata,completion,attempt}.json`). ComfyUI's own console
   prints its per-prompt execution time.

The runner starts and stops ComfyUI itself and releases the GPU in a `finally` block
(`gpu="T4"`, `timeout=1200`).

## Revision and machine identity

| Item | Value |
| --- | --- |
| astrid-agent | `release/19/plan-55` @ `81d4f561f6e862d305f95bd078e21e41871b2811` |
| astrid-runtime | `release/19/plan-55` @ `acaf46fc6079c2169b248793de328d424eb7ab5e` |
| VibeComfy pin | `2d4d0dd06df01675b69742fc6b64f005eb3ce9b5` |
| ComfyUI | `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (960 `/object_info` classes) |
| Model | `Comfy-Org/stable-diffusion-1.5` → `v1-5-pruned-emaonly-fp16.safetensors`, sha256 `e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916` (checked in-image by `sha256sum -c`) |
| Python / torch | 3.11 / `2.9.1+cu126` |
| GPU | Tesla T4, 15 360 MiB, driver 620.70.10 (`nvidia-smi`) |
| Modal app | `ls14-linux-gpu`, ephemeral (`app.run()`), function `measure`, `gpu="T4", cpu=4, memory=16384, timeout=1200`, `max_containers=1` |

## The measured run

**Every call succeeded and produced a distinct image.** Two containers were run. `wall` is the
caller's own wall clock around one `run_workflow_result_path` call.

### Run A — fixed seed (ComfyUI cache replays the second and third prompt)

An earlier container run (its raw client log was overwritten by Run B below; the values are as the
run printed them, and ComfyUI's own console lines are quoted from that run). The workflow kept seed `0`.

| Call | Role | wall (ms) | ComfyUI "Prompt executed in" |
| --- | --- | --- | --- |
| 0 | warm-up (cold load) | 24 875.3 | 7.48 s |
| 1 | measured | 1 055.3 | 0.07 s |
| 2 | measured | 1 244.3 | 0.06 s |

The 0.07 / 0.06 s ComfyUI times are **cache replays** (same seed → ComfyUI re-uses the node outputs);
the ~1.0–1.2 s walls are therefore *not* generation times. Kept because it is the evidence for the
cache fact below.

### Run B — randomised seed (genuine warm generation each call)

[`raw/run-randomised-seed.json`](raw/run-randomised-seed.json). The KSampler's `control_after_generate`
is `randomize`, so VibeComfy
binds a fresh seed per attempt (call 1: `input_binding.seed = 290763438`; call 2 distinct).

| Call | Role | wall (ms) | ComfyUI "Prompt executed in" |
| --- | --- | --- | --- |
| 0 | warm-up (cold load) | 25 057.6 | 3.14 s *(last console line; the cold load precedes it)* |
| 1 | **measured** | **4 182.0** | — |
| 2 | **measured** | **4 233.4** | 3.14 s |

### The D1 number and the breakdown actually observed

| Quantity | Value | How observed |
| --- | --- | --- |
| **Warm default-image wall via Astrid's real path** | **4 182 / 4 233 ms** (n = 2) | caller clock around the product call |
| ComfyUI's own execution (GPU work) | ~3 140 ms | ComfyUI's own console line `Prompt executed in 3.14 seconds` |
| `download_output` (fetch + sha256 of the 0.54 MB PNG) | ~67 ms | start of the wrapped transport op → call return (op began at 4 115 / 4 168 ms of a 4 182 / 4 233 ms wall) |
| Astrid + transport overhead outside ComfyUI's execution | ≈ 1 040 ms | wall − ComfyUI execution |
| Cold (warm-up) call | ~25 000 ms | caller clock (checkpoint load + first canonicalization) |

Image files were 0.50–0.54 MB PNGs with distinct sha256 per attempt; VibeComfy recorded the
per-attempt `filename_prefix` (`ls14_astrid_astrid_ls14-attempt-<n>`) and `queue_acceptance.status =
"accepted"` with a unique `prompt_id` per call.

**Phases not separately instrumented this run (honest limits).** The task's phase names
(`validation` / `queue` / `execution` / `history-ready` / `fetch+hash` + `unaccounted`) could not all
be cleanly separated from inside Astrid's product call: the observer websocket (a *second* client on
ComfyUI `/ws`) connected but received only `status` frames and no `execution_start` /
`execution_success` events, so ComfyUI's own server timestamps for the two measured prompts were not
captured (`comfy_histories` is empty in the raw file), and ComfyUI's `/history` is not read by the
product path. What is proven is the total warm wall, ComfyUI's own execution, and fetch+hash; the
`queue` and `history-ready` split stays an [INFERENCE] this run does not establish. A future run can
close it by having the observer send ComfyUI's `feature_flags` handshake (or by reading `/history`
after each call).

## Findings worth carrying

* **The real Astrid image path runs end-to-end on a Linux GPU against a real ComfyUI.** Six calls
  across the two containers above returned `ProductionRunResult` with a real PNG; 0 failures.
* **Two build-time prerequisites, recorded because each costs a rebuild:** (1) the agent needs the
  Runtime package — `runtime_protocol` (imported by `astrid.core.foundation.atomic_io`) is **not** in
  astrid-agent's own dependency closure; it comes from `banodoco/astrid-runtime`, so the runtime head
  must be on `PYTHONPATH` (the first run failed with `ModuleNotFoundError: No module named
  'runtime_protocol'` after importing the agent and reading ComfyUI's `/object_info`). (2) A Modal
  `add_local_dir` of a live checkout must be the **last** build step (or `copy=True`), and the source
  must be a frozen snapshot — a worktree another session is editing fails the build with "modified
  during build process". Neither is a Plan 55 defect; both are environment facts.
* **A fixed-seed default workflow is served from ComfyUI's cache in ~0.07 s.** Warm-path timing must
  use a randomised seed (or expect cache replays), or the number measures the cache, not the GPU.
* The warm default-image number here (**~4.2 s**) is *above* LS-1's throwaway transport floor
  (~3.4 s wall, ~8 ms caller overhead): the difference is ComfyUI's execution plus ~1.0 s of Astrid's
  own per-call work, which is the object of LS-4/LS-5/LS-8/LS-10. This run does not by itself show
  the fast-lane target is met; it shows the real path **executes** and gives the number to compare.

## Limits

* One GPU type (T4), one region/profile, two containers, one graph (SD 1.5 512×512), loopback
  transport inside the container.
* **Video was not run.** See `claims left:` below.
* **Windows was not run** (owner-gated).
* No Runtime create/claim/settle was exercised (the direct `comfy_url` route); no output store in a
  project; no command-line start; no cancellation or two-caller case.
* The `queue` / `history-ready` split was not captured (see above).
* The build is reproducible but slow (ComfyUI + torch + the agent's dependency closure + the 2 GB
  checkpoint).

## Modal hygiene

* Every run went through `omp-modal-python` (host-token Modal profile); **no token is printed or
  stored here**. The runner kills ComfyUI with `SIGTERM`/`SIGKILL` in `finally`, and `app.run()` tears
  the container down on return; the function's `timeout=1200` bounds a hung run.
* After the runs: `omp-modal container list` reports **no active containers**, and every `ls14-linux-gpu`
  app is **stopped**.
* Spend: **about USD 0.05–0.10** of the USD 5 cap — roughly four T4 containers (one 23 s boot + run,
  one aborted boot, two 16 s boot + run) plus CPU-only image builds. Well inside the window.

## Files

| File | What it is |
| --- | --- |
| `modal-runner.py` | the throwaway Modal runner: image recipe, ComfyUI boot/stop, T4 function, CPU preflight |
| `run_astrid_image.py` | the in-container driver: calls the product `run_workflow_result_path`, wraps the real transport, reads back artifacts |
| `workflow-sd15.json` | the default SD 1.5 image workflow (UI format) the driver feeds the product path |
| `raw/run-randomised-seed.json` | the raw container result for Run B (randomised seed, three calls, the observer, ComfyUI's console tail) — the primary record |
| `raw/run.log` | the last run's client log (build warnings, if any); Run A's client log was overwritten by Run B |

## `claims left:`

* **LS-14 video — not run.** The default **video** workflow needs a video checkpoint (e.g. a Wan 2.x /
  LTX text-to-video model, multiple GB) plus its ComfyUI node pack, neither of which is in this image;
  provisioning and debugging that inside this run's time box was not possible. The image proof above is
  complete on its own. Precise next step: add the selected video model + node pack to the image, give
  `run_astrid_image.py` the matching video workflow JSON, and rerun `modal-runner.py`.
* **LS-14 phase split (`queue` / `history-ready`)** — not captured this run (observer did not receive
  ComfyUI execution events); fix noted above.
* **LS-14 Windows half** — owner-gated; not run.
* **LS-14 as a required astrid-agent PR check and the CPU regression budget** — untouched here; this
  run is the live measurement only.
