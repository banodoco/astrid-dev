# Plan 133 Modal GPU smoke test (prepared, not run)

A standalone, one-off script. It deploys a throwaway Modal app, runs **one** small
H3_AV job on **one** L40S GPU, records timings, checks the returned media plays,
and always stops the app. It is not the Plan 133 provider path: no Astrid
provider code runs and no deployment pin changes.

## What it runs

| Item | Value |
| --- | --- |
| Job | The tiny H3 continuation request used by the RunPod-machine CPU test: astrid-agent `release/18/main` `0ad9e805e5e8`, `tests/fixtures/h3_cpu/request.v2.json`, sha256 `97cc2eef68e7b38c85d849847d5a0acc3fc5feae7dd139429a05f0f3a892f92f`. 57-frame 1024x576 blue source with a 440 Hz tone; 4 s asked, 3.75 s bound; 8 steps; seed 123456789 |
| Approved payload | `fixture/api_prompt.json` (sha256 `19e4241c607a29bbbfd1ffd75b4155939d79502b3dcb68ab4c0ca366ffa9594b`): the bound ComfyUI prompt from the ordinary H3 build (`entries.build_entry(find_entry("h3"))`, build commitment `sha256:4c328f513ce581bc2d8d69b7684933865f2277f133b472725f387f2fbd04a63a`), plus the conformed source it names, `fixture/ad9bb594b23eaa0e-source.mp4` (sha256 `ad9bb594…`). `prepare_fixture.py` rebuilds both; a rebuild on 2026-12-13 reproduced every digest |
| Models | Five pinned files from `packs/runpod/models.lock.json`, 55.44 GB: Ref2VA int8 (20.97 GB), Qwen3-VL 32B int8 text encoder (27.14 GB), video VAE int8 (2.81 GB), audio VAE (0.61 GB), Pika Flex Ref2VA turbo LoRA (3.91 GB). All public on Hugging Face (checked anonymously); each is verified against the lock's size and SHA-256 |
| Engine | ComfyUI `6bfaacc6`, ComfyUI-H3-Motion-Context-MultiRef `361624fb`, ComfyUI-VideoHelperSuite `4ee72c06`, Python 3.12, torch 2.10.0+cu130, the hash-pinned RunPod comfy lock (`requirements.linux-cu130.lock`, sha256 `e6e9f858…`) minus three source-only packages H3 does not use (`filter_lock.py`) |
| Worker | The Plan 133 M2 bundle (`transfer.py`, `worker.py`, `worker-manifest.json` from `bedc02ee3`): the run verifies the bundle against its manifest and runs inside `plan_job_paths` + `run_job`, so job files stay out of the model cache and a failed run leaves no partial output |
| GPU | L40S (48 GB): the cheapest Modal GPU with at least the 32 GB that H3 is proven on (RTX 5090). 24 GB cards (L4, A10) are cheaper per second but unproven for this 48 GB model set |

## Stages and hard limits

| Stage | Where | Hard limit | Resources |
| --- | --- | --- | --- |
| build | image build + `app.deploy`, bounded in the client | 2400 s | billed rate unverified, priced at $0.0002/s |
| probe | `gpu_probe`: nvidia-smi, torch CUDA, bf16 matmul, comfy_kitchen import | startup 420 s + timeout 300 s | L40S, 2 cores, 8 GiB |
| download | `download_models` into volume `astrid-p133-smoke-models`; skipped per file once verified | startup 300 s + timeout 2700 s | CPU only, 4 cores, 8 GiB |
| run | `run_h3`: ComfyUI in an M2 job dir, POST the prompt, return the media | startup 420 s + timeout 1800 s | L40S, 8 cores, 96 GiB |

Every function has `timeout=`, `retries=0`, `max_containers=1` and a 10 s scale-down
window. The script has a hard wall-clock cap (default 5400 s, at most 7200 s, `--max-wall`)
and a watchdog thread that stops the app and exits if the cap plus 120 s passes.

## Run it (in a session that has the Modal tokens)

Needs Python 3.11 to 3.13, `ffmpeg` and `ffprobe` on PATH, network to PyPI and Modal.

```sh
cd modal-smoke
python3 -m venv .venv && .venv/bin/pip install modal==1.7.0 pytest
.venv/bin/python -m pytest -q tests            # offline, must pass first
.venv/bin/python smoke.py run --dry-run        # offline, fake Modal layer, separate ledger
# MODAL_TOKEN_ID and MODAL_TOKEN_SECRET must already be in the environment.
.venv/bin/python smoke.py ledger               # total so far and whether an attempt is allowed
.venv/bin/python smoke.py run                  # one live attempt
```

The script refuses to start without `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET`
(it names the variables, never the values). `MODAL_PROXY_TOKEN` is another
service's key: the script removes it from its own environment before importing
Modal and never reads or forwards it. Do not set `MODAL_ENVIRONMENT` unless the
owner names one.

Output: a JSON summary on stdout, the full report in `out/<attempt>.report.json`
and the returned media in `out/<attempt>/`. Exit 0 only when the media plays.

**Expected wall time:** first attempt 35 to 60 minutes (image build 10 to 25 min,
probe 1 to 3 min, model download 10 to 20 min, run 6 to 15 min). A retry reuses
the cached image and the verified volume: about 10 to 20 minutes.

## Budget and the ledger

* Price table: `budget.py` header, from https://modal.com/pricing read on
  2026-12-13. L40S $0.000553/s; CPU $0.0000131/core/s; RAM $0.00000222/GiB/s;
  storage $0.09/GiB-month (1 TiB free); egress $0.04/GiB. No region is selected
  and preemption is left at its default, so no multiplier applies.
* Each stage costs client wall-clock seconds (spawn to result, which is never
  shorter than billed time) x (GPU + cores + GiB rate) x 1.25 safety. The image
  build is priced at a deliberately high unverified rate. Storage is charged as
  one day of the full volume per attempt.
* Worst case of one attempt (every stage at its cap): **$4.07**. Expected: about
  **$1.26** for the first attempt, **$0.98** for a retry (list price without the
  1.25 factor: about $0.82).
* Gate: an attempt starts only if `ledger total + $4.07 <= $15`. The stop line can
  be lowered (`MODAL_SMOKE_STOP_USD=5`) but never raised; the hard cap is $20.
  That admits at least 3 attempts if every one hits every cap, and about 9 at the
  expected cost.
* Ledger: `MODAL_SMOKE_LEDGER`, else `./modal-smoke-ledger.json` (dry runs:
  `modal-smoke-ledger.dry-run.json`). One row per attempt: attempt id, GPU, app
  name and id, Modal function-call ids, per-stage seconds, price per second and
  estimated USD, measurements, teardown result and outcome. The row is written
  **before** any spend with the worst case reserved; it is updated after every
  stage with atomic writes under a file lock. A row that never closed (the
  script was killed) keeps counting at its worst case and blocks new attempts.
  After checking the Modal dashboard (Usage / Billing), close it by hand:

  ```sh
  .venv/bin/python smoke.py ledger close <attempt-id> --actual-usd <dashboard figure> --outcome killed
  ```

  The ledger always counts the larger of the estimate and the dashboard figure.

## Teardown

The app is stopped in `finally`, from an `atexit` guard, on SIGINT/SIGTERM/SIGHUP
and by the watchdog; in-flight calls are cancelled with `terminate_containers=True`.
Modal 1.7.0 has no `modal app delete`: `modal app stop` permanently stops a
deployment and terminates its containers. If the script dies anyway (SIGKILL,
host loss):

```sh
.venv/bin/modal app list                                     # find astrid-p133-smoke-<attempt>
.venv/bin/modal app stop -y astrid-p133-smoke-<attempt-id>
.venv/bin/python smoke.py teardown                           # stops every app named in the ledger
.venv/bin/modal volume delete -y astrid-p133-smoke-models    # when no more attempts are wanted
```

`smoke.py run --delete-volume` also deletes the model volume at the end of the
attempt. Keeping it between attempts saves a 55 GB download and costs nothing
inside the free 1 TiB storage allowance.

## What it records

`measurements` in the report and the ledger row: image build and deploy seconds,
GPU name and driver from nvidia-smi, cold start of the probe and the run (container
start minus client spawn time; clocks are not synchronised exactly), model download
seconds and per-file seconds, run stage and function seconds, ComfyUI start seconds,
prompt seconds, peak VRAM, and the media check: ffprobe duration > 0, at least one
video and one audio stream, and a full `ffmpeg -f null` decode without errors.

## Limits of this smoke test

* It runs the compiled H3 graph directly in ComfyUI. The Astrid host, VibeComfy
  executor, H3 compose and delivery verification and managed import are not on
  this path; M5 covers those offline.
* ComfyUI gets `--disable-api-nodes`, an in-memory database and job-local
  input/output/temp/user directories in addition to the recipe flags.
* Model load time from the volume is inside `prompt_seconds`, not separated.
* The fixture's digests were produced with ffmpeg 6.1.1 (Ubuntu); `prepare_fixture.py`
  elsewhere may produce different bytes, which `smoke.py` refuses.

## Files

`smoke.py` (driver, CLI, dry run), `budget.py` (price table, guard, ledger),
`remote_app.py` (Modal image, volume and functions; imported only by the live path),
`fake_backend.py` (offline Modal stand-in), `filter_lock.py`, `prepare_fixture.py`,
`fixture/` (request, bound prompt, sources, provenance), `vendor/` (M2 bundle, locks,
pins), `tests/` (offline pytest).
