# Plan 55 LS-1 step (b), Linux — real Runtime create/claim/settle + real output storage over real ComfyUI (one ephemeral Modal T4)

Started 2026-12-30; **image facet re-measured with a fixed harness on 2027-01-02 and passing** (see
[Result — 2027-01-02 image facet](#result--2027-01-02t0530z-chain-image-facet-pass-20-warm-jobs-per-cell);
the 2026-12-31 rows below are superseded for the image and carry two harness defects). This is the
Linux GPU half of LS-1 **step (b)**: *"add the existing Runtime create, claim and settle and real
output storage, unchanged, and time each; one-megabyte image and a large video; one and two callers;
Python and native command-line start"* ([`../../tasks.md`](../../tasks.md), LS-1 row). Throwaway
measurement, **not product code**; nothing here changes Plan 55 scope or any product repository. The
**large-video two-caller** and **Windows** cells are still open.

Authority: owner D5 GO and the Release 19 Lead ruling `R19-GS-55-LS13-WINDOWS-VENUE`
([`#5142#issuecomment-8202823434`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8202823434)),
inside one shared USD 50 GPU window; this run's sub-cap **USD 3**. Windows cells are owner-gated
and were **not** run.

## 2027-01-02 harness fix — two defects in the 2026-12-31 rows

The rows collected on 2026-12-31 (this directory's first version, records
[#6783](https://github.com/banodoco/astrid-dev/pull/6783)) were measured with two harness defects,
both fixed in the files now here:

- **Fixed seed → ComfyUI node-cache replay.** ComfyUI serves a prompt whose graph it has already
  executed from its node cache (`Prompt executed in 0.00 seconds`), so a fixed seed made every
  measured job a cache replay — which is what the 1.8–6.0 s `execution` figures were, against the
  306 s real Wan job in the same run's warm-up. Every caller now gets a fresh seed and the row
  records it.
- **Two-caller attribution → negative `unaccounted`.** `execution` is a shared claim→settle span, so
  summing it per caller counted the same elapsed time once per caller and drove `unaccounted` to
  −3 155 / −2 888 ms. `driver.py`'s `cell_phases()` now reports every phase as a **per-caller share**
  of the shared span, so

  `create + claim + execution + settle + fetch+hash + unaccounted == wall`

  holds for one **and** two callers; `summarise()` reports median / slowest-in-N / fastest per phase
  per cell (the card's "slowest-in-twenty" at `--jobs-per-cell 20`).

`launch.sh` also no longer probes credentials through `/dev/null`: it returns `ENOSYS` inside the
detached chain, which is exactly the path `omp-modal` uses for its Secrets Manager read
(`subprocess.DEVNULL`), so the probe *and* the wrapper both reported "Modal compute credentials
unavailable" without ever calling AWS — the 04:36Z chain died that way on all three facets.

A full re-run (`launch.sh`: `preflight → image (20/cell) → video (n=2) → image2 (20/cell)`) was
relaunched on this host at **2027-01-02T05:30:43Z** (`pid=3515523`; credential probe ok on attempt 1;
preflight GREEN, `exit=0`). **Its image facet passed and is collected here** —
`raw/image.2027-01-02T0530Z.json`, tables in
[Result — 2027-01-02 image facet](#result--2027-01-02t0530z-chain-image-facet-pass-20-warm-jobs-per-cell).

The chain's **video and image2 steps never measured a cell.** They died on the host `ENOSYS`: once the
session that had launched the chain exited, *every* file open in the surviving detached process
returned "Function not implemented" — the same fault that killed the 30 Dec chain at its per-facet
redirects, here reaching `modal-runner.py`'s `open(args.out, "w")` and `launch.sh`'s own probe
redirect. Nothing was billed for either step. The video facet was relaunched separately (run log). The
**2026-12-31 video numbers below remain the only video numbers in this directory** and carry the two
defects above; this fix landed as [#7029](https://github.com/banodoco/astrid-dev/pull/7029).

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

**Collect the JSON:** copy the run's report and chain log into `raw/` under the run's UTC stamp, e.g.

```sh
cp /home/ec2-user/ls1b-scratch/chain.log \
   /home/ec2-user/ls1b-scratch/raw/image.json \
   /home/ec2-user/astrid/astrid-dev/plans/55-local-speed/evidence/2026-12-30-ls1-step-b-linux/raw/  # then rename with the run stamp
```

Collected so far: `raw/image.2027-01-02T0530Z.json` + `raw/chain.2027-01-02T0530Z.log` (2027-01-02
image facet); `raw/{image,image2,video}.json` + `raw/chain.log`/`chain.0227Z.log` (2026-12-31 runs).

## Per-phase timing table

**The 2027-01-02T05:30Z image facet's measured medians are in its result section below.** The driver
prints per phase in ms:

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
image/model download layers are content-addressed and largely reuse the LS-14 build cache. **Sub-cap
USD 3 is preserved by construction** — a single T4, `max_containers=1`, bounded function timeouts, and
no other paid resource.

**Measured so far (2027-01-02):** image facet 20 jobs/cell, ≈21.5 min of one T4 ≈ **USD 0.21**. The
2026-12-31 runs are ≈USD 0.2 (PASS run) plus ≈USD 0.32 + ≈USD 0.35 + ≈USD 0.05 of NO-RESULT attempts,
all inside the window.

## Limits (honest)

- **Throwaway.** The pack (`driver.py`'s `write_pack`) and `comfy_runner.py` are measurement
  scaffolding; the *Runtime lifecycle* (`admit_task` / `claim_next` / `settle`, real CAS storage)
  and the caller client are the product's, unchanged. The generation command is the GPU work.
- The two-caller cell runs **two serving hosts** (two `GenericPackHost`, one slot each) rather than
  one multi-slot host, so claim/settle are genuinely concurrent.
- "Native command-line start" is the product's **Python CLI** (`python caller.py`), not a compiled
  native binary (none exists in astrid-agent); the interpreter+import+connect cost is reported
  separately per caller as `import_ms` + `handshake_ms` + `project_ms` in the report's `marks`.
- Windows cells are owner-gated and unrun.
- Records only: these files are committed to `banodoco/astrid-dev` (the measurement scaffolding) and
  to no product repository. The `raw/*.json` in this directory are the run reports the numbers above
  are taken from.

## Run log

| Time (UTC) | Event |
| --- | --- |
| 30 Dec 23:33 | Harness written; first detached chain launched (`chain.log.2339Z.bak`). |
| 30 Dec 23:39 | Chain died at its per-facet shell redirects (`run-image.log: Function not implemented`, a host `ENOSYS`); no GPU facet executed, ≈USD 0 spent. Launcher reworked to append to one log via `exec`. |
| 31 Dec 00:40–01:09 | Two harness defects fixed: `modal-runner.py`'s preflight probe imported `SCHEMA_DIGEST` from the wrong module (it lives in `astrid_runtime_client.contract_metadata`, `sha256:74f48b88…`), and the throwaway pack manifest was invalid (missing `pack_api`, stray `kind`). |
| 31 Dec 01:10 | Chain relaunched; `preflight` passed, but both facet steps exited 1 with the shared wrapper's `Modal compute credentials unavailable` (its `aws secretsmanager get-secret-value` for `omp/mycelial/providers` exceeded the wrapper's 30 s timeout). No GPU facet executed, ≈USD 0 spent (`chain.log.0110Z.bak`). |
| 31 Dec 01:27 | Relaunched with a credential probe and up-to-3 retries per step; `preflight` = `probe_rc 0` (daemon/client schema digest `sha256:74f48b88…` matched). Image facet then video facet on one ephemeral Modal T4, `max_containers=1`, GPU released in `finally`. |
| 2 Jan 04:36Z | Chain launched with the fixed harness; it died on the credential probe (`/dev/null` returning `ENOSYS` inside it) before any facet ran. Probe redirected to a file instead. |
| 2 Jan 05:30:43Z | Chain relaunched (`pid=3515523`); preflight GREEN, **image facet PASS** (80 rows, collected here), then video/image2 killed by the host `ENOSYS` on file open once the launching session exited. ≈USD 0.21 of T4. |
| 2 Jan 06:28:56Z | Video facet relaunched on its own (`chain-video.log`, `raw/video-r19.json`), `--jobs-per-cell 1 --timeout 1320`: warm-up + the one-caller cells, then the driver's own deadline returns the report as designed; n=1 because the real Wan job is ~310 s/cell. |
| 2 Jan 06:32:44Z | The recurring `ENOSYS` stopped being a workaround and became a probe: a detached process now reports fd-write / shell-open / python-open every 20 s on this host, with a [TOOL-FAULT post](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8300896049) naming the diagnosis and its falsifier. |
| 2 Jan 06:47:16Z | Video chain exited 0: **one-caller cells measured** (`execution` ≈300 s each, additive, real outputs), **two-caller cells cut by the 1 080 s deadline**; collected here. ≈USD 0.18. |

The `Modal compute credentials unavailable` line is a transient fault in the shared provider-credential
wrapper (`omp-modal-python`), not a lane, harness or product failure: preflight in the same chain had
already fetched the same secret successfully, and three direct
`aws secretsmanager get-secret-value --secret-id omp/mycelial/providers` calls returned `ok` in ~1 s
each while the run was in flight. The launcher's probe/retry (in this directory's `launch.sh`) is the
workaround; the wrapper itself is shared machinery and was left untouched.

## Result — 2027-01-02T05:30Z chain: image facet (PASS, 20 warm jobs per cell)

Source: `raw/image.2027-01-02T0530Z.json` (2 703 690 B,
`sha256:6eb86b73c5a4464b1c9b10fe4dc84dd597713d7e2b76650b80559323bdc5d4d6`), raw chain log
`raw/chain.2027-01-02T0530Z.log`. One ephemeral Modal T4 (`Tesla T4, 15360 MiB, 620.70.10`; driver
`boot_ms` 16 257), ComfyUI `6bfaacc6`, 960 `object_info` classes, `capability_id ls1b.run`,
`pack_capture portable`, `max_containers=1`. **121 product-Runtime tasks** (1 unmeasured warm-up +
4 cells × 20 jobs; the two-caller cells run 2 tasks per job), every one
`task.admitted` → `task.claimed` → `task.completed`, first at 05:32:12.773Z, last at 05:53:07.140Z.

**Milliseconds — median (slowest-in-20) per phase per cell.**

| cell | n | wall | create | claim | execution | settle | fetch+hash | unaccounted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| one-caller-sdk | 20 | 10 409 (11 163) | 16 (28) | 15 (22) | 10 259 (11 024) | 68 (86) | 21 (30) | 26 (37) |
| one-caller-cli | 20 | 10 843 (11 481) | 10 (168) | 15 (26) | 10 398 (10 978) | 64 (117) | 18 (28) | 337 (389) |
| two-caller-sdk | 20 | 19 897 (20 868) | 48 (73) | 49 (61) | 15 218 (16 072) | 69 (109) | 22 (34) | 4 484 (4 672) |
| two-caller-cli | 20 | 20 374 (21 072) | 36 (51) | 48 (63) | 15 566 (16 244) | 67 (83) | 19 (24) | 4 645 (4 866) |

**Additivity, verified over all 80 rows.** `create + claim + execution + settle + fetch+hash +
unaccounted == wall` holds with a residual below 1 ms in every row, and **no row has a negative
`unaccounted`** — the 2026-12-31 two-caller defect (−3 155 / −2 888 ms) is gone.

**Attribution convention, stated plainly.** In a multi-caller row every phase is the sum over the
cell's callers/tasks *divided by the caller count* (`driver.py::cell_phases`) and `wall` is the job
group's elapsed wall clock, so the row is additive by construction. It is **not** a claim that each
concurrent caller spent the mean. Concretely, `two-caller-sdk#00`: task A's claim→settle span was
10 498 ms and task B's 19 363 ms (B queued behind A), the reported `execution` is their mean
14 931 ms, and the ≈4 497 ms remainder is the group's elapsed time outside that mean — B's queue wait,
history polling, caller start. That is the number the card asked for; it is now positive instead of
impossible.

**Read this honestly.**

- **Every job is a real generation.** The cells carry 20 / 20 / 40 / 40 **distinct** output digests
  (120 distinct seeds), so no row is a ComfyUI node-cache replay — which is what the 2026-12-31
  1.8–6.0 s `execution` figures were.
- **The Runtime transactions are milliseconds; execution dominates.** Median `create` 10–48 ms,
  `claim` 15–49 ms, `settle` 64–69 ms, `fetch+hash` 18–22 ms against ~10.3 s of real SD 1.5 execution
  per caller. **The existing Runtime steps fit the budget**, and on this evidence LS-7's second half
  (admission and claim in one step, output published in one pass) is **not** needed; that read is
  recorded on the LS-1 row of `tasks.md`, and the video/Windows cells stay open.
- **Two callers serialise on ComfyUI's queue.** Per-caller `wall` rises from ~10.4 s to ~19.9–20.4 s
  while the shared execution (mean over the two tasks) is ~14.9–15.6 s.
- **Python SDK start vs native command-line start.** The fresh-interpreter cells pay for their start in
  the caller's own marks. Per-field medians, in-process SDK → fresh CLI: `import_ms` 0.007 → 101.7,
  `handshake_ms` 6.7 → 92.9, `project_ms` 6.6 → 57.6 at one caller (sum of the three medians
  252.3 ms; the median of the *per-caller sums* is 261.9 ms — the two differ because a median of sums
  is not the sum of medians), and 0.007 → 106.9 / 15.3 → 9.5 / 19.3 → 9.3 at two callers. So caller
  start rises 13.3 ms → 261.9 ms at one caller (≈249 ms more). It shows up as the CLI cell's
  `unaccounted` median being ≈311 ms (one caller) and ≈161 ms (two callers) above the SDK cell's.
  Same order as the 2026-12-31 ≈348 ms reading.
- **Warm-up (unmeasured, 1 caller):** handshake 8.1 ms, project 9.6 ms, `create` 69.8 ms, wait
  14 394.2 ms (cold model load), `fetch+hash` 36.8 ms; `generated_media` **1 209 506 B** (≥ the card's
  one-megabyte image), `declared_digest == reexport_digest`, `match: true`.

**Cost.** ≈21.5 min of one T4 (16 s boot + 1 254 s admitted→completed + teardown) ≈ **USD 0.21**,
inside the ≈USD 3 per-run sub-cap and the shared USD 50 window. No video or image2 GPU time was billed
in this chain.

### What this run fills in the plan's time ledger

[The time ledger](../../inputs.md#the-time-ledger) is a 30.2 s warm job on a person's own ComfyUI and
owns exclusive per-line times (LS-2's job). This harness measures the **Runtime** segments with ComfyUI
local to the host, so it fills the Runtime lines and nothing else:

| Ledger line | Ledger says | This run |
| --- | --- | --- |
| **Admission to claim** | 0.4 s today; "a few ms" left, removed by LS-7 | `create` 10–48 ms **+** `claim` 15–49 ms = **25–97 ms** (medians). The "a few ms" is confirmed with a number on the local-Runtime path, and LS-7's second half is not needed for it |
| Output passes, storage, record, preview, delivery | "not split out"; 5–50 ms left after LS-6/LS-7 | **`settle` 64–69 ms median (117 ms slowest-in-20)** — the product settle transaction carrying inline output storage — plus `fetch+hash` 18–22 ms. So the post-removal estimate is optimistic on the storage half; carry the number into LS-6/LS-7. No preview or delivery line exists here to compare |
| Interpreter, imports, connect process | "about 3.4 s"; 25–150 ms from the command line after LS-10 | Not comparable: these are **this throwaway caller's** start for the fresh-interpreter cells — per-field medians `import` 101.7 ms, `handshake` 92.9 ms, `project` 57.6 ms (sum 252.3 ms; median of the per-caller sums 261.9 ms) — not the product CLI's. The product target is untouched |
| Completion poll, result poll | up to 1 s each | Not filled: the harness never splits its own wait into polling intervals; the caller's `wait_ms` (≈10.3 s one caller) is dominated by execution |
| ComfyUI node list and submit validation; managed-engine preparation; forced flushes | not measured | **Still unmeasured** — LS-2 on the stand-in and on a real ComfyUI, and the Windows cells |

## Result — 2027-01-02T17:33Z run: two-caller video cell re-measured alone with a deadline above warm-up plus two jobs — **both callers completed**

Source: `raw/video-two-caller-sdk.20270102T1733Z.json` (74 385 B,
`sha256:51432a959838c17cc947b7f0391e2538af371f536c9936a9b29506ee9f5422a0`), raw chain log
`raw/chain-video-two-caller-sdk.20270102T1733Z.log`. One ephemeral Modal T4, ComfyUI `6bfaacc6`
(boot 16 156 ms, 960 `/object_info` classes, its own `Prompt executed in 303.63 seconds` for the
warm-up), **the real Wan 2.1 T2V workflow**, launched
`--facet video --jobs-per-cell 1 --cells two-caller-sdk --timeout 1800` so the driver's own
**1 560 s deadline** sits above warm-up plus two jobs. Same throwaway harness as the 16:30Z run; no
product file changed.

| cell | n | wall | create | claim | execution | settle | fetch+hash | unaccounted | output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| warm-up (unmeasured) | 1 | 311 982 | — | — | — | — | — | — | completed (`7127457b`) |
| two-caller-sdk | **2 of 2** | 609 610 | 43.8 | 50.0 | 457 449 | 18.3 | 13.3 | +152 036 | caller A 30 051 B, caller B 20 002 B, both `declared_digest == reexport_digest` |

**Read this honestly.**

- **Both callers completed, and the Runtime's own events agree.** 3 `task.admitted` / 3
  `task.claimed` / 3 `task.completed` / 3 `task.progress`: the warm-up (`7127457b`) and both warm
  callers (`8c87fae5`, `ebbe1c48`), which waited 609 540 ms and 305 660 ms. Distinct seeds
  (`304047810`, `56478120`) and `distinct_output_digests: 2` mean neither call is a ComfyUI cache
  replay, and both outputs re-exported to the digest the job declared.
- **The per-caller share is additive:** `create` + `claim` + `execution` + `settle` + `fetch+hash` +
  `unaccounted` = `wall` (457 573 + 152 036 = 609 610). `execution` is the one shared claim→settle
  span of the cell, reported once and never summed across callers.
- **What the deadline has to cover:** warm-up (model load + one real job) 312 s, then two warm jobs of
  ≈305 s each against one shared ComfyUI queue — 922 s used of the 1 560 s deadline, 1 050 s at the
  433 s/job the same T4 showed in the 16:30Z run. The 16:30Z run's 1 260 s deadline was short by one
  job; 1 560 s is the first deadline measured to fit both.
- The card's "one and two callers" for a **large video is now measured on Linux** (`2 of 2`). The
  Windows half of LS-1 and LS-13/LS-14 stays open and venue-gated.

**Cost:** 16.1 min wall of one T4 + 16.2 s boot ≈ **USD 0.16**, inside the ≈USD 3 per-run sub-cap and
the shared USD 50 window. This tick's total ≈ **USD 0.16**.

## Result — 2027-01-02T16:30Z run: two-caller video cell re-measured alone (`--cells two-caller-sdk`) — one call completed, the second cut by the deadline

Source: `raw/video-two-caller-sdk.20270102T1630Z.json` (55 662 B,
`sha256:b5434e73e48a90b2afad1f5811ec595c0710c90151dd909a5b872d21a233111e`), raw chain log
`raw/chain-video-two-caller-sdk.20270102T1630Z.log`. One ephemeral Modal T4, ComfyUI `6bfaacc6`
(boot 22 796 ms, 960 `/object_info` classes), **the real Wan 2.1 T2V workflow**, launched
`--jobs-per-cell 1 --cells two-caller-sdk --timeout 1500` so the driver's own **1 260 s deadline**
returns a report inside the host's measurement window. `driver.py` and `modal-runner.py` gained
`--cells <label,…>` for exactly this re-measurement (empty = all four cells, unchanged).

| cell | n | wall | create | claim | execution | settle | fetch+hash | unaccounted | output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| warm-up (unmeasured) | 1 | — | — | — | — | — | — | — | completed (`61278ee1`) |
| two-caller-sdk | **1 of 2** | 788 480 | 17.5 | 44.2 | 216 767 | 7.9 | 5.5 | +571 639 | 84 304 B, `declared_digest == reexport_digest`, `match: true` |

**Read this honestly.**

- **The cell is not clean, so it is used for no claim.** The Runtime's own events name 3
  `task.admitted` / 3 `task.claimed` / 3 `task.progress` but only **2 `task.completed`** — the warm-up
  (`61278ee1`) and caller 1 (`5e46549e`, `wait_ms` 433 634). Caller 2 (`60ae2239`) was claimed and
  progressing when the deadline stopped the run, so the cell has **one of its two warm jobs**; its wall
  and `unaccounted` include a caller still waiting for the engine. The card's "one and two callers" for
  a large video therefore **stays open**, as does Windows.
- **Why one cell does not fit:** this T4 ran a single real Wan 2.1 job in **433.6 s** (against 300–310 s
  in the 06:28Z run), and both callers share one ComfyUI queue, so warm-up + 2 jobs ≈ 1 176 s against a
  1 260 s deadline — the margin is inside the job-to-job variance, and at n=2 per cell it is ≈67 min
  (the 06:28Z reading). A clean two-caller large-video cell needs a deadline above the warm-up plus two
  jobs, or a cheaper workflow.
- The completed call still shows the product Runtime's own phases in the tens of milliseconds on the
  two-caller path, the same shape as the one-caller cells and the image facet.

**Cost:** ≈21 min of one T4 + 22.8 s boot ≈ **USD 0.21**, inside the ≈USD 3 per-run sub-cap and the
shared USD 50 window. This tick's total ≈ **USD 0.21**.

## Result — 2027-01-02T06:28Z chain: video facet (one-caller cells measured; two-caller cut by the deadline)

Source: `raw/video.2027-01-02T0628Z.json` (88 196 B,
`sha256:9127ebd7b059275ccdc7d4f2d293aadc306303b74f74f8a38fca04918c99cb05`), raw chain log
`raw/chain-video.2027-01-02T0628Z.log`. One ephemeral Modal T4, ComfyUI `6bfaacc6` (boot 19 648 ms),
**the real Wan 2.1 T2V workflow** (832×480×33, 30 steps), launched `--jobs-per-cell 1 --timeout 1320`
so the driver's own **1 080 s deadline** returns a report before the function timeout. **n=1 per cell**
because one real job is ≈300 s of T4: at n=2 the four cells alone would be ≈67 min and ≈USD 0.7,
outside a run that must fit the host's measurement window.

| cell | n | wall | create | claim | execution | settle | fetch+hash | unaccounted | output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| warm-up (unmeasured) | 1 | 306 079 | 71.6 | — | — | — | 19.1 | — | `generated_media` 155 926 B |
| one-caller-sdk | 1 | 299 943 | 15.8 | 16.7 | **299 842** | 22.4 | 19.2 | +27.4 | 134 371 B, digest match |
| one-caller-cli | 1 | 300 498 | 8.4 | 15.3 | **300 039** | 27.3 | 17.2 | +391.4 | 290 350 B, digest match |
| two-caller-sdk | 0 | 146 257 | 0 | 41.3 | 0 | 0 | 0 | +146 216 | **none — cut by the deadline** |
| two-caller-cli | 0 | 1 209 | 3.9 | 0 | 0 | 0 | 0 | +1 205 | **none — cut by the deadline** |

**Read this honestly.**

- A real Wan 2.1 T2V job is **≈300 s of T4 inside ComfyUI**, and the product Runtime's own phases are
  again milliseconds (`create` 8–16 ms, `claim` 15–17 ms, `settle` 22–27 ms, `fetch+hash` 17–19 ms) —
  the same shape as the image facet, on a job 30× longer. `unaccounted` is +27 ms (SDK) and +391 ms
  (CLI); the CLI's is its own start (`import` 113.7 + `handshake` 119.4 + `project` 78.2 = 311.3 ms).
- Both one-caller outputs are real video with `declared_digest == reexport_digest` and `match: true`,
  and their digests differ from each other (fresh seed per caller).
- **The two-caller video cells are not measured.** The driver's deadline cut them: both callers of
  `two-caller-sdk#00` were still `running` at the deadline and `two-caller-cli#00` never started. Their
  rows are additive only because every phase is 0, so they are **used for no claim**; the card's
  "one and two callers" for a large video stays open, as does Windows.
- Runtime events agree with that reading: 7 `task.admitted`, 5 `task.claimed`, 5 `task.progress`,
  3 `task.completed` (warm-up + the two one-caller cells) between 06:29:41Z and 06:47:14Z.

**Cost:** ≈17.6 min of one T4 + 19.6 s boot ≈ **USD 0.18**. This tick's two runs together ≈ **USD 0.39**,
inside the ≈USD 3 per-run sub-cap and the shared USD 50 window.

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
results are collected on the next tick. That chain then failed **before any cell ran** — see
NO-RESULT #3 below — a *third* harness defect (pack discovery), now fixed.

## Result — 2026-12-31 03:44Z run: per-phase Runtime breakdown (PASS)

Chain `2026-12-31T03:44:34Z` (`preflight → image → video → image2`) exited 0 and every facet produced a
real report (`capability_id: ls1b.run`, `pack_capture: portable`, T4, `object_info_classes: 960`;
outputs digest-matched `match: true`). Image and image2 agree (`raw/image.json` ≡ `raw/image2.json`).

**Per-phase, milliseconds** (product Runtime `create → claim → execution → settle → fetch+hash`; `wall`
is caller entry → reply; `unaccounted = wall − Σphases`):

| facet | cell | wall | create | claim | execution | settle | fetch+hash | unaccounted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| image | one-caller-sdk | 1973 | 10.2 | 17.4 | 1833.2 | 51.6 | 28.5 | +31.8 |
| image | one-caller-cli | 2347 | 7.6 | 16.0 | 1895.0 | 52.0 | 28.3 | +348.0 |
| image | two-caller-sdk | 3411 | 105.4 | 120.6 | 6049.5 | 206.1 | 84.4 | −3155.5 |
| image | two-caller-cli | 3511 | 70.9 | 130.0 | 5699.6 | 213.9 | 284.1 | −2887.7 |
| video | one-caller-sdk | 2015 | 20.8 | 14.9 | 1786.8 | 126.2 | 25.2 | +40.7 |
| video | one-caller-cli | 2262 | 7.7 | 14.3 | 1852.4 | 23.8 | 16.3 | +347.9 |
| video | two-caller-sdk | 2870 | 83.2 | 95.1 | 4859.8 | 377.6 | 77.9 | −2623.9 |
| video | two-caller-cli | 3456 | 71.5 | 101.7 | 5868.4 | 158.1 | 68.3 | −2811.6 |

**Read this honestly.**
- The **one-caller** cells are a sound breakdown: the Runtime transactions are tens of milliseconds
  (`create` 8–21 ms, `claim` 14–17 ms, `settle` 24–126 ms, `fetch+hash` 16–29 ms) and execution on the
  T4 dominates. The **native command-line start** costs ≈**348 ms** more wall than the Python SDK start
  for the same work — that is LS-1's "Python vs native command-line start" number.
- The **two-caller** cells are **not additive**: `execution` (4.9–6.0 s) exceeds the per-caller `wall`
  (2.9–3.5 s), so `unaccounted` is negative. The execution span is the shared job span seen by both
  concurrent callers and is counted whole under each, while `wall` is per-caller; the attribution is
  wrong, not the work. Treat the two-caller numbers as *not yet a valid breakdown*; they need one
  shared execution span plus per-caller wall (a follow-up harness fix), and are not used for any claim.
- Media: image PNG `540 485 B sha256:bd0f8ae01ddd…` (identical across image and image2);
  video MP4 `65 296 B sha256:69403c2f858a…`.

**Cost.** ≈USD 0.2 of T4 for this run (image ≈40 s + video ≈60 s + image2 ≈40 s + boots), inside the
≈USD 3 per-run sub-cap and the shared USD 50 window.

## Result — 2026-12-31 03:36Z run: NO-RESULT #3 (harness defect, pack not admitted, ≈USD 0.05 of T4)

Every facet exited 0 but its report was an error document: `IndexError: tuple index out of range` at
`driver.py:457 record = probe.discover()[0]` — `GenericPackHost.discover()` returned an empty tuple, so
**no cell ran**. ComfyUI itself was fine (960 classes, T4 up, boot≈21 s).

**Cause.** The v3 pack loader runs a **static import policy** over every `.py` under the pack root
(`astrid/pack_imports.check_pack_imports`). The conversion fix had added `vibecomfy`/`comfy` imports to
`comfy_runner.py`, which `write_pack` copied *into* the pack root, so the pack was quarantined:

```text
ls1b: Pack imports code outside its declared public dependencies.
  actions/comfy_runner.py:62  vibecomfy.schema.provider             [undeclared_python]
  actions/comfy_runner.py:90  vibecomfy.ingest.normalize            [undeclared_python]
  actions/comfy_runner.py:108 comfy.component_model.workflow_convert [undeclared_python]
```

Declaring them in `dependencies.python_requirements` is not a fix: the loader validates those against
the interpreter's installed *distributions*, and VibeComfy/ComfyUI are git checkouts on `sys.path`, not
installed distributions — so declaring them swaps `undeclared_python` for `missing_python`. (Bundled
packs are excluded from this scan; external packs are not.)

**Fix (applied in this directory).** `driver.write_pack` no longer copies the runner into the pack;
it writes an **stdlib-only launcher** `actions/comfy_runner.py`:

```python
import runpy, sys
RUNNER = "/opt/ls1b/comfy_runner.py"
sys.argv = [RUNNER, *sys.argv[1:]]
runpy.run_path(RUNNER, run_name="__main__")
```

The image-staged `/opt/ls1b/comfy_runner.py` (the VibeComfy conversion + ComfyUI submit/fetch/write) is
unchanged. `modal-runner.py`'s `preflight` now also runs a **CPU discovery probe** (`_DISCOVERY_CHECK`:
`write_pack` + `scan_pack_roots` + `component_load_failures` + `discover()`) and requires a non-empty
`ls1b.run` capability before any GPU facet — preflight output 2026-12-31T03:44Z: `discovery_rc 0`,
`scan_quarantined []`, `component_load_failures []`, `discovered_ids ["ls1b.run"]`, `admitted true`.
