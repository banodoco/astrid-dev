# Plan 55 LS-1 step (b), Linux — real Runtime create/claim/settle + real output storage over real ComfyUI (one ephemeral Modal T4)

2026-12-30. **IN FLIGHT at the time this README was written.** This is the Linux GPU half of
LS-1 **step (b)**: *"add the existing Runtime create, claim and settle and real output storage,
unchanged, and time each; one-megabyte image and a large video; one and two callers; Python and
native command-line start"* ([`../../tasks.md`](../../tasks.md), LS-1 row). Throwaway
measurement, **not product code**; nothing here changes Plan 55 scope or any product repository.

Authority: owner D5 GO and the Release 19 Lead ruling `R19-GS-55-LS13-WINDOWS-VENUE`
([`#5142#issuecomment-8202823434`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8202823434)),
inside one shared USD 50 GPU window; this run's sub-cap **USD 3**. Windows cells are owner-gated
and were **not** run.

## Why this is not LS-14

The LS-14 runs (`../2026-12-29-ls14-linux-gpu/`, `../2026-12-30-ls14-linux-video/`) used
`profile_id="local_server"` (`production_engine.run_workflow_result_path`) — the VibeComfy
local-server path — which **does not engage the Runtime lifecycle**. Step (b)'s unique addition is
the *product Runtime*: `create → claim → settle` as separate committed transactions with real
CAS output storage, each timed.

## What was built (files here)

| File | Role |
| --- | --- |
| `modal-runner.py` | Modal launcher. One image with all pins; `preflight` (CPU), `measure_image` (T4), `measure_video` (T4). `max_containers=1`; GPU released in `finally`. |
| `driver.py` | In-container driver: boots ComfyUI, starts the **product** `runtime_protocol.daemon.RuntimeDaemon`, registers the **product** `GenericPackHost` + `RuntimeProtocolClient`, writes the throwaway pack, runs the cells, times each phase, reads the Runtime's own lifecycle events, prints one JSON document. |
| `caller.py` | Throwaway caller over the product generated client `astrid_runtime_client.WorkspaceClient`: `admit_task` (**create**) → wait → `get_object` + hash (**fetch**). Runs both in-process ("Python SDK start") and as a fresh interpreter ("native command-line start"). |
| `comfy_runner.py` | The throwaway pack's command: converts the named UI workflow to ComfyUI **API** format (driven by the live server's `/object_info`, so widgets take their real input names) and POSTs it to the real ComfyUI, waits, fetches media, writes `media/out.<ext>` + `manifest.json`. |
| `workflow-sd15.json`, `workflow-wan21-t2v.json` | The image (SD 1.5) and video (Wan 2.1 T2V) UI workflows, reused from the LS-14 evidence dirs. |
| `launch.sh` | The detached launch chain (`preflight → image → video → image2`), with a credential probe and up-to-3 retries per step. |
| `raw/` | Verbatim container output: `image.json`, `video.json` (and copies of the logs) once the run completes. |

### Pins used (and one deliberate deviation)

| Component | Pin |
| --- | --- |
| ComfyUI | `6bfaacc67c2103481e5f0c84d75257cd0581d86a` |
| VibeComfy | `5ec3c25fb5641e12d2a2ca29dfd9915563ef4902` |
| astrid-agent | `release/19/plan-55` @ `4fb90c0ee02b4177810fc3b01e8c93bf3ee8eb4c` |
| astrid-runtime | `release/19/plan-55` @ **`e3abe421799b78b65800594d7ac1c266b172e768`** (see below) |
| SD 1.5 checkpoint | `v1-5-pruned-emaonly-fp16.safetensors` sha256 `e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916` |
| GPU | Modal T4, `max_containers=1`, released in `finally` |

**Deviation.** The task brief named astrid-runtime `acaf46fc6079c2169b248793de328d424eb7ab5e`. That
commit's vendored `astrid_runtime_client` has `SCHEMA_DIGEST = sha256:4a5842b9…`, while astrid-agent
`4fb90c0ee` vendors the client generated from runtime **`e3abe421`** (`runtime.lock.json`
`source_commit`), whose `SCHEMA_DIGEST = sha256:74f48b88…`. The product host refuses to register
its executor when the daemon and client schema digests disagree, so a working product pair requires
the runtime commit that matches the agent's vendored client: **`e3abe421`** (an ancestor of
`acaf46fc` on the same `release/19/plan-55` branch). See `modal-runner.py`'s `RUNTIME_COMMIT`
comment.

## Exact launch command(s)

```sh
cd /home/ec2-user/ls1b-scratch
setsid nohup ./launch.sh > chain.log 2>&1 &
# launch.sh execs all its output (appended) into chain.log, then runs, in order:
#   run_step preflight omp-modal-python modal-runner.py --preflight-only
#   run_step image    omp-modal-python modal-runner.py --facet image --out raw/image.json
#   run_step video    omp-modal-python modal-runner.py --facet video --out raw/video.json
#   run_step image2   omp-modal-python modal-runner.py --facet image --out raw/image2.json
# each run_step probes Modal credentials first and retries up to 3 times.
```

Scratch dir: `/home/ec2-user/ls1b-scratch`. All chain output is appended to `chain.log` there
(the per-facet `preflight.log`/`run-*.log` files are stale from the first launch attempt).
Evidence dir: this directory.

**Collect the JSON:** on completion, copy `raw/image.json`, `raw/video.json` and the three logs
into `raw/`:

```sh
cp /home/ec2-user/ls1b-scratch/{preflight,run-image,run-video,chain}.log \
   /home/ec2-user/ls1b-scratch/raw/{image.json,video.json} \
   /home/ec2-user/astrid/astrid-dev/plans/55-local-speed/evidence/2026-12-30-ls1-step-b-linux/raw/
```

## Per-phase timing table

**Not yet available — run in flight.** The driver prints per phase in ms:

- `create` — caller `WorkspaceClient.admit_task` (Runtime `POST /v1/tasks`).
- `claim` — host `RuntimeProtocolClient.claim_next` (Runtime `POST /v1/tasks/claim`).
- `execution` — the pack command between claim and settle (ComfyUI submit + denoise + fetch).
- `settle` — host `RuntimeProtocolClient.settle` (Runtime settle transaction; with
  `INLINE_SETTLEMENT_OUTPUTS` the staged bytes are stored inline — **storage**).
- `fetch+hash` — caller `get_object` + sha256 of the re-exported bytes.
- `wall` — caller wall clock; `unaccounted = wall − (create+claim+execution+settle+fetch)`.
- Runtime's own timestamps — `events` rows (`task.create`, `task.claimed`, `attempt.settle`,
  `task.succeeded`/`task.completed`, `task.progress`) read from the realm store.

Axes: **image** (SD 1.5) and **video** (Wan 2.1 T2V); **one caller** and **two callers**
(two serving hosts, so two Runtime tasks claim+settle concurrently); **Python SDK start**
(in-process caller) and **native command-line start** (fresh `python caller.py`, process-start
overhead recorded separately).

## Spend estimate

T4 ≈ USD 0.59/hr. Target < 15 min of T4 for the image facet and < 25 min for the video facet;
image/model download layers are content-addressed and largely reuse the LS-14 build cache. Estimated
**< USD 0.5** of T4 inside the shared window. **Sub-cap USD 3 is preserved by construction** — a
single T4, `max_containers=1`, bounded function timeouts, and no other paid resource.

## Limits (honest)

- **Throwaway.** The pack (`driver.py`'s `write_pack`) and `comfy_runner.py` are measurement
  scaffolding; the *Runtime lifecycle* (`admit_task` / `claim_next` / `settle`, real CAS storage)
  and the caller client are the product's, unchanged. The generation command is the GPU work.
- The two-caller cell runs **two serving hosts** (two `GenericPackHost`, one slot each) rather than
  one multi-slot host, so claim/settle are genuinely concurrent.
- "Native command-line start" is the product's **Python CLI** (`python caller.py`), not a compiled
  native binary (none exists in astrid-agent); the interpreter+import+connect cost is reported
  separately as `process_start_overhead_ms`.
- Windows cells are owner-gated and unrun.
- Nothing here is committed or pushed; files are left uncommitted for the orchestrator.

## Run log (2026-12-31)

| Time (UTC) | Event |
| --- | --- |
| 30 Dec 23:33 | Harness written; first detached chain launched (`chain.log.2339Z.bak`). |
| 30 Dec 23:39 | Chain died at its per-facet shell redirects (`run-image.log: Function not implemented`, a host `ENOSYS`); no GPU facet executed, ≈USD 0 spent. Launcher reworked to append to one log via `exec`. |
| 31 Dec 00:40–01:09 | Two harness defects fixed: `modal-runner.py`'s preflight probe imported `SCHEMA_DIGEST` from the wrong module (it lives in `astrid_runtime_client.contract_metadata`, `sha256:74f48b88…`), and the throwaway pack manifest was invalid (missing `pack_api`, stray `kind`). |
| 31 Dec 01:10 | Chain relaunched; `preflight` passed, but both facet steps exited 1 with the shared wrapper's `Modal compute credentials unavailable` (its `aws secretsmanager get-secret-value` for `omp/mycelial/providers` exceeded the wrapper's 30 s timeout). No GPU facet executed, ≈USD 0 spent (`chain.log.0110Z.bak`). |
| 31 Dec 01:27 | Relaunched with a credential probe and up-to-3 retries per step; `preflight` = `probe_rc 0` (daemon/client schema digest `sha256:74f48b88…` matched). Image facet then video facet on one ephemeral Modal T4, `max_containers=1`, GPU released in `finally`. |

The `Modal compute credentials unavailable` line is a transient fault in the shared provider-credential
wrapper (`omp-modal-python`), not a lane, harness or product failure: preflight in the same chain had
already fetched the same secret successfully, and three direct
`aws secretsmanager get-secret-value --secret-id omp/mycelial/providers` calls returned `ok` in ~1 s
each while the run was in flight. The launcher's probe/retry (in this directory's `launch.sh`) is the
workaround; the wrapper itself is shared machinery and was left untouched.

## Result — 2026-12-31 image facet: NO-RESULT (harness defect, ≈USD 0.32 of T4)

The 01:27Z image facet completed at 01:59Z (`raw/image.json`, 15,667 bytes) with **every cell
unserved** — no phase was measured.

`GenericPackHost` refused to start: the driver set `ASTRID_RUNTIME_DATA_ROOT` under `/tmp`
(`/tmp/ls1b-image/astrid-data`), and the product's own guard
(`astrid/core/execution/generic_host.py::_check_attempt_directory`) walks the base's ancestor
chain and refuses a base whose ancestor is group/world-writable without the sticky bit:

```text
HostError: private default attempt base refused at /tmp: group/world-writable ancestor
without sticky bit; repair ownership/permissions or remove the unsafe path before restarting
```

The Runtime admitted all four tasks (`task.admitted` events at 01:28:42Z and 01:48:42Z) but no host
ever claimed them, so `one-caller-sdk` waited out its 600 s client timeout (`wall 636 527 ms`) and
the later cells returned in ~1 s each. The product guard is behaving exactly as designed; the defect
is in this throwaway harness's choice of directory.

**Fix (applied in this directory).** `modal-runner.py` now runs the driver with `--out
/root/ls1b-<facet>` (was `/tmp/ls1b-<facet>`), and `driver.py` creates that tree `mode=0o700` and
`chmod 0700`s it, so neither the runtime data root nor any ancestor is group/world-writable.
`/root` is owner-only in the image, so the guard passes.

**Cost.** One T4 for ≈32 min ≈ USD 0.32 (image); the video facet was stopped at 02:00Z, ≈USD 0.01.
Both inside the ≈USD 3 per-run sub-cap and the shared USD 50 window.

**Not yet re-run.** A re-run with the fix needs ≈32 min (image) plus up to ≈50 min (video) of T4 and
is left to the next tick; no phase number in this file is claimed until it is collected.

| 31 Dec 02:27–02:59 | Re-run with the `/root` fix: `preflight` passed, image facet returned **NO-RESULT #2** (`raw/image.json`, 19,852 bytes) — see below. ≈USD 0.35 of T4. |

## Result — 2026-12-31 02:59Z image facet: NO-RESULT #2 (harness defect, ≈USD 0.35 of T4)

`raw/image.json` shows ComfyUI booted and served `/object_info` (960 classes, T4 up), but every cell
was unserved: `comfy_runner.py` POSTed the **UI/graph** workflow JSON (`last_node_id`/`nodes`/`links`)
verbatim to ComfyUI's API-format `/prompt`, which rejected it with `TypeError: argument of type 'int'
is not iterable`. No product phase number was claimed.

**Fix (applied in this directory).** `comfy_runner.py` now converts the UI document to ComfyUI **API**
format before POSTing, driven by the **live server's `/object_info`** schema
(`vibecomfy.ingest.normalize.normalize_to_api` with a `vibecomfy.schema.provider.TargetSchemaProvider`
built from that payload), so every widget — including those the newer ComfyUI frontend no longer lists
as node inputs — takes its real input name. A schema-less conversion would leave `EmptyLatentImage` as
`widget_0/1/2`, which ComfyUI rejects as missing required inputs, so the live schema is required.
Fallbacks: schema-less `normalize_to_api`, then ComfyUI's own converter. The result is reduced to
ComfyUI's exact API form `{id: {class_type, inputs}}`.

**CPU preflight guard.** `modal-runner.py`'s `preflight` now boots ComfyUI on CPU, runs the harness's
own `comfy_runner._to_api_graph` for **both** workflows, asserts each is a non-empty API graph with no
unnamed `widget_N` inputs, and has ComfyUI validate the converted image prompt via `/prompt` — so a
broken conversion fails on CPU before any GPU is spent. Preflight output (2026-12-31T03:37Z):
`conversion_rc 0`, `object_info_classes 960`, image 7 nodes / video 11 nodes, `unnamed_widget_inputs []`
for both, `prompt_accepted true`.

**Re-run.** Chain relaunched 2026-12-31T03:36Z (`launch.sh`, `preflight → image → video → image2`);
results are collected on the next tick.
