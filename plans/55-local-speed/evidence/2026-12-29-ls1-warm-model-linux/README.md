# Plan 55 LS-1 — warm-model Linux floor (real ComfyUI on an ephemeral Modal T4)

2026-12-29. This is the **warm-model** case of LS-1 step (a): the one cell `tasks.md` recorded as
"LS-1 warm-model cells **waiting for GPU**". It is a throwaway measurement, not product code and not a
qualification. Nothing here changes Plan 55's scope, the D9 order, or any repository's product code.

Owner authority: D5 GO for the bounded GPU window over LS-1
([`#5142#issuecomment-8201574644`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8201574644)).
Hard cap for this run: about USD 2 of Modal spend. Estimated spend: **about USD 0.10** (roughly seven
minutes of T4 container time plus CPU-only image builds). No Modal app or GPU is left running — see
[Cleanup](#cleanup).

## What was run

1. A real ComfyUI (`6bfaacc67c2103481e5f0c84d75257cd0581d86a`, the pin Plan 133 M7 already uses) was
   built into a Modal image, booted on **one ephemeral T4**, and proved to serve `/object_info`
   (960 classes, `KSampler` present) and `/history`.
2. The server was warmed: one generation ran first, so the checkpoint was resident in VRAM before any
   measured job (warm-up line in the raw files).
3. A throwaway **resident script** ([`resident.py`](resident.py)) held **one HTTP connection**
   (`http.client.HTTPConnection`, HTTP/1.1 keep-alive) and **one websocket** for the whole session,
   filled a hand-prepared prompt ([`prompt.json`](prompt.json) — one seed slot and one private output
   prefix), submitted once, was **woken by push events, never by polling**, read `/history/{prompt_id}`
   exactly once, then fetched and sha256-hashed the output in a single streaming pass.
4. Two independent runs of **20 measured warm jobs** each (plus one warm-up job) on two separate T4
   containers: [`raw/run1.json`](raw/run1.json), [`raw/run2.json`](raw/run2.json). Every job succeeded,
   every job did exactly **one** history read, and the 40 outputs are 40 distinct files with distinct
   hashes (507 009 to 639 502 bytes).

The runner ([`modal-runner.py`](modal-runner.py)) starts and stops ComfyUI itself and releases the GPU
in a `finally` block; the Modal function has `gpu="T4", timeout=1500`, so the GPU is released on error
or on timeout too.

### Commands (from this directory)

```bash
omp-modal-python modal-runner.py --preflight-only                     # CPU-only image build check
omp-modal-python modal-runner.py --runs 20 --warmup 1 --out raw/run1.json
omp-modal-python modal-runner.py --runs 20 --warmup 1 --out raw/run2.json
```

## Revisions and machine

| Item | Value |
| --- | --- |
| astrid-dev base (`origin/main`) | `ad327785313e7e02e1a3031b7ceaad6d8a84bb3d` |
| astrid-dev evidence commit (this directory) | `f7b0fc90b87a1659ac7565632c695d228d7d0062` (all files above; the branch tip adds only this line) |
| ComfyUI | `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (reports `comfyui_version` 0.36.0) |
| Model | `Comfy-Org/stable-diffusion-1.5` → `v1-5-pruned-emaonly-fp16.safetensors`, repo revision `9cfd069101959ca3828bf9c04a4419870832b74f`, 2 132 696 762 bytes, sha256 `e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916` (verified in-image by `sha256sum -c`) |
| Python / torch | 3.11.12 / `2.9.1+cu126` |
| GPU | Tesla T4, 15 360 MiB, driver 620.70.10 (`nvidia-smi`) — reported by ComfyUI as `cuda:0 Tesla T4 : cudaMallocAsync`, 15 651 373 056 bytes VRAM |
| Modal app | `ls1-warm-model-linux`, ephemeral (`app.run()`), function `measure`, `gpu="T4", cpu=4, memory=8192, timeout=1500`, `max_containers=1` |
| Graph | SD 1.5, 512×512, KSampler `euler`/`normal`, 20 steps, cfg 8.0, batch 1 (7 nodes) |

Environment note (a real prerequisite, recorded because it costs a build): ComfyUI `6bfaacc6` imports
`comfy_kitchen`, which registers a custom op whose schema uses PEP 585 `list[int]`; torch 2.4.1 and
2.6.0 reject that at import time (`infer_schema: Parameter stride has unsupported type list[int]`).
torch >= 2.7 normalises annotations through `typing.get_origin`, so the image uses **2.9.1+cu126**
(its `libtorch_cuda.so` still carries `sm_75`, so a T4 runs it). The superseded failing boot of that
first image is kept as [`raw/bootdiag.json`](raw/bootdiag.json); ComfyUI additionally warns that the
optimised CUDA kernels want cu130+, which is why the happy path here is the eager backend.

## Phase definitions (exclusive, in milliseconds)

`wall` is the caller's own wall clock for one job: from just before the template is filled to the last
output byte hashed.

| Phase | From → to |
| --- | --- |
| `validation` | fill the hand-prepared prompt → the `/prompt` POST response (ComfyUI validated the graph and issued a prompt id) |
| `queue` | `/prompt` response → `execution_start` push |
| `execution` | `execution_start` push → `execution_success` push (ComfyUI's own GPU work; model load included in the warm-up job only) |
| `history-ready` | `execution_success` push → the post-commit push → exactly one `/history/{prompt_id}` read, parsed |
| `fetch+hash` | fetch each declared output from `/view` and sha256 it in one streaming pass |
| `unaccounted` | `wall` − (`validation` + `queue` + `execution` + `history-ready` + `fetch+hash`) |

`unaccounted` is the boundary/scheduling overhead of that partition; it is **0.0 ms** here (largest
absolute value over all 40 jobs: `4.5e-13` ms — floating point), so phases + remainder = wall exactly.

## The measured warm-model floor

Twenty measured warm jobs per run, plus one warm-up job. `median` is the median of the twenty.

| Phase (ms) | run 1 median | run 1 slowest | run 2 median | run 2 slowest | pooled n=40 median | pooled slowest |
| --- | --- | --- | --- | --- | --- | --- |
| `validation` | 1.267 | 2.927 | 1.233 | 1.792 | 1.233 | 2.927 |
| `queue` | 2.100 | 3.545 | 2.069 | 2.741 | 2.082 | 3.545 |
| `execution` (ComfyUI's own) | 3382.065 | 3455.604 | 3289.677 | 3727.253 | 3357.848 | 3727.253 |
| `history-ready` | 1.780 | 343.130 | 1.706 | 449.286 | 1.744 | 449.286 |
| `fetch+hash` | 3.587 | 7.437 | 3.381 | 14.041 | 3.546 | 14.041 |
| `unaccounted` | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| **`wall`** | **3426.034** | **3766.950** | **3323.004** | **3739.657** | **3391.275** | **3766.950** |

The plan's D1 number is caller overhead *outside* ComfyUI's own span, so the same jobs measured as
`wall − ComfyUI's own start-to-success span` (`comfy_span_ms` in the raw files, taken from ComfyUI's own
server timestamps on the two push events):

| Measure (ms) | run 1 | run 2 | pooled n=40 |
| --- | --- | --- | --- |
| caller overhead, median | 8.490 | 7.663 | **7.966** |
| caller overhead, slowest-in-20 | 350.539 | 455.657 | **455.657** |
| caller overhead, fastest | 6.055 | 5.971 | 5.971 |
| websocket delivery lag, `execution_start` (median / slowest) | 2.115 / 3.428 | 2.211 / 3.232 | 2.152 / 3.428 |
| websocket delivery lag, `execution_success` (median / slowest) | 1.066 / 1.556 | 1.001 / 435.091 | 1.033 / 435.091 |

Warm-up job (run 1; not part of the twenty): `execution` 7715.16 ms — it carries the checkpoint load —
`validation` 1.70, `queue` 3.00, `history-ready` 433.36, `fetch+hash` 6.23, `unaccounted` 0.00,
wall 8159.4 ms. Boot to a served `/object_info` + `/history`: 16 161 ms (run 1), 15 650 ms (run 2).

### The slow tail is ComfyUI's own periodic collection, not the transport

The `history-ready` tail is bimodal across both runs: **31 of 40** jobs are at or under **5.83 ms**,
and **9 of 40** are 50–449 ms, spaced roughly every ten seconds of wall time. In run 2 the same stall
landed on the `execution_success` websocket delivery (435 ms) instead of the next push.

Attribution ([inference] from the pinned source, quoted): `main.py::prompt_worker` keeps
`gc_collect_interval = 10.0` and, once per queue iteration, runs

```python
if need_gc:
    current_time = time.perf_counter()
    if (current_time - last_gc_collect) > gc_collect_interval:
        gc.collect()
        comfy.model_management.soft_empty_cache()
        last_gc_collect = current_time
```

between `q.task_done(...)` and the next prompt (`main.py:319, 357-410`). A `gc.collect()` over a
process holding an SD 1.5 model blocks the interpreter long enough to starve the websocket publish
loop. This is ComfyUI-side and outside Astrid's transport; it is why the tail — not the median — is the
number that matters for the floor.

## A wake-protocol fact this run established

ComfyUI `6bfaacc6` sends `execution_success` **before** it commits the history record, and only then
sends the post-commit `executing` push with `node: null` (`main.py::prompt_worker`: `e.execute(...)`
→ `q.task_done(...)`, which is what writes `/history` → `send_sync("executing", {"node": None, ...})`;
`execution.py` `add_message("execution_success", ...)` precedes both). A single history read right
after `execution_success` therefore races the commit — observed directly here: the first attempt of
this script failed with `/history has no record for <prompt_id>` after that push. The script now wakes
on the **post-commit** push and then reads history once, which never missed: 40/40 jobs found their
record on the first read (`history_reads: 1` for every job). Both events travel the same `messages`
queue, so the order on the wire is guaranteed by the server.

This is evidence for LS-5/LS-7's "woken by the history-ready event, then one history read": the
"history-ready" event is `executing{node:null}`, not `execution_success`.

## Which `plan.md` floor rows are wrong

Plan 55 `plan.md` §"The floor, and the targets" (Linux column; the estimates it says LS-1 measures):

| Floor row (plan.md) | Verdict | Measured |
| --- | --- | --- |
| Request and reply 0.2 to 2 ms | not separable in this script | subsumed in `validation` (1.016–2.927 ms together with the two rows below and ComfyUI's own validation) — not contradicted |
| Check the request, name the job 0.1 to 2 ms | not separable in this script | as above |
| Fill and check the template 0.2 to 5 ms | not separable in this script | as above |
| ComfyUI's own validation and queue wake-up 1 to 10 ms | **roughly right** | `queue` 1.461–3.545 ms; the `/prompt` round trip that carries ComfyUI's validation is 1.016–2.927 ms |
| Woken at completion, one history read 1 to 8 ms | **wrong as a bound, and wrong about the event** | median 1.744 ms (inside), but slowest-in-20 449.286 ms and 9/40 jobs ≥ 50 ms (ComfyUI's own ~10 s collection); the plan's "completion" push is emitted before the history commit, so the read must follow the post-commit push |
| Read, hash and store a one-megabyte output 1 to 8 ms | **right at the median, optimistic as a bound** | fetch+hash of a 0.507–0.640 MB PNG: median 3.546 ms (≈ 6 ms/MB), slowest 14.041 ms (≈ 22 ms/MB); `store` is not in this script (that is LS-1b) |
| Record and force to disk 1 to 15 ms | not measured here | LS-1b |
| **Already-connected caller, total 15 to 70 ms** | **wrong at both ends** | caller overhead (`wall − ComfyUI's own span`) median **7.966 ms**, fastest 5.971 ms — the 15 ms floor is about twice what Linux needs — and slowest **455.657 ms**, far past the 70 ms ceiling once ComfyUI's own collection is included |

Two further readings the plan should carry:

* The **D1 target** ("already connected, under 0.1 s, Linux") holds with room to spare on the median
  warm path measured here: 7.966 ms, of which the transport phases are `validation` 1.233 +
  `queue` 2.082 + `history-ready` 1.744 + `fetch+hash` 3.546 ms. The slowest-in-20 does **not** hold,
  by ~4.5×, and the excess is entirely ComfyUI's own ~10 s collection, not any phase Astrid owns —
  the plan's own rule ("Queue wait is reported separately and never subtracted silently") needs a
  sibling rule for ComfyUI's collection stall.
* The floor row for the wake cannot be met by "one history read after completion" as written; the
  wake must target the post-commit push (above), which is a protocol requirement, not a tolerance.

## Limits

* One GPU type (T4), one region/profile, two containers, one graph (SD 1.5 512×512), loopback
  transport inside the container.
* Only step (a): no Runtime create/claim/settle, no output store, no forced disk write, no
  one-megabyte image / large video, no one-and-two-caller comparison, no command-line start. Those are
  LS-1 step (b) and remain open, as does Windows.
* `store`, `record and force to disk`, and the four extra output hash passes in the keep list are not
  measured here; `fetch+hash` is one streaming pass over one output file.
* The `gc.collect()` attribution is [inference]: the timing signature (every ~10 s, ~1/3 of jobs in
  each run) matches `gc_collect_interval = 10.0` and the quoted code path, but the stall was not
  instrumented inside ComfyUI. A no-GC A/B diagnostic was started (`comfy-nogc.py`, kept for the
  record) and deliberately abandoned unfinished when the run's time-box closed; its aborted output is
  not part of this record.
* The warm-up job's 7.7 s `execution` is a cold checkpoint load on a T4; it is not a floor number.

## Modal hygiene

* Every run went through `omp-modal-python` (host-token Modal profile); no token is printed or stored
  here. The runner kills ComfyUI with `SIGTERM`/`SIGKILL` in `finally`, and `app.run()` tears the
  container down on return; the function's `timeout=1500` bounds a hung run.
* After the runs: `omp-modal container list` reports **no active containers**, and the ephemeral app
  `ls1-warm-model-linux` is stopped (`ap-HpbLBwMArUOe3a5P4C5llA`, stopped with `omp-modal app stop -y`).
* Spend: about **USD 0.10** of the about USD 2 cap — T4 container time (two full 20-job runs, one
  aborted diagnostic, three boot attempts, ~7 minutes) plus CPU-only image builds and CPU preflights.

## Files

| File | What it is |
| --- | --- |
| `resident.py` | the throwaway resident script (one HTTP connection, one websocket, per-phase timings) |
| `prompt.json` | the hand-prepared SD 1.5 graph the script fills (seed + private output prefix) |
| `modal-runner.py` | the throwaway Modal runner: image recipe, ComfyUI boot/stop, T4 function, CPU preflight |
| `comfy-nogc.py` | diagnostic wrapper used only by the unfinished no-GC A/B (not used for any number here) |
| `raw/run1.json`, `raw/run2.json` | raw container result: boot line, warm-up line, 20 job lines, summary, connection line per run |
| `raw/bootdiag.json` | the superseded first-image boot failure (torch 2.4.1 vs `comfy_kitchen`), kept as the build prerequisite above |
