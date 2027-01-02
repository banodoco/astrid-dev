#!/usr/bin/env python3
"""LS-1 step (b) in-container driver (Linux GPU): real Runtime create/claim/settle +
real output storage, driving a real ComfyUI on this container's T4.

Throwaway measurement, NOT product code. It:
  1. boots ComfyUI (already pinned in the image) and proves ``/object_info``;
  2. writes a throwaway one-action pack whose command runs a ComfyUI workflow;
  3. starts the *product* Runtime daemon (``runtime_protocol.daemon.RuntimeDaemon``);
  4. registers the *product* host (``GenericPackHost`` + ``RuntimeProtocolClient``);
  5. runs cells — warm-up, one caller, two callers — in Python-SDK and CLI start modes —
     ``--jobs-per-cell`` warm jobs each (default 20) and one report row per job;
  6. times the product create / claim / settle / storage / fetch+hash, plus the pack's own
     queue+execution, and reads the Runtime's own lifecycle event timestamps from its store;
  7. prints one JSON document carrying every job row plus median / slowest-in-N / fastest
     per phase per cell.

Two properties of this harness are load-bearing and are recorded per row:

* **Seeds.** ComfyUI serves a prompt whose graph it has already executed from its node
  cache (``Prompt executed in 0.00 seconds``). A fixed seed therefore makes every measured
  job a cache replay — which is what the 2026-12-31 rows' 1.8–6.0 s ``execution`` was,
  against the 306 s real Wan job in the same run's warm-up. Every caller now gets a fresh
  seed and the row records it.
* **Attribution.** With concurrent callers ``execution`` is a shared claim→settle span and
  summing it per caller drives ``unaccounted`` negative (2026-12-31: −3 155 / −2 888 ms).
  Every phase is reported as a per-caller share, so parts + ``unaccounted`` = ``wall`` for
  every cell. See :func:`cell_phases`.

Nothing here changes a product repository. The GPU is owned by the caller (Modal function);
this process only uses it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import signal
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

LS1B = Path("/opt/ls1b")
HOST_MARKS: list[dict] = []
_MARKS_LOCK = threading.Lock()

# Absolute wall-clock budget. The host's ``run(max_tasks=N)`` never returns while a task
# is failing (it keeps re-polling), so without a deadline a single bad cell would spin
# until the Modal function timed out and no report would be written at all.
DEADLINE: float | None = None
# No single cell may wait longer than this; one stuck cell must not eat the whole budget.
CELL_WAIT_CAP = 1200.0


def _remaining(default: float) -> float:
    """Seconds left before the run must return, never below 1s."""
    if DEADLINE is None:
        return default
    return max(1.0, DEADLINE - time.monotonic())


def _record(op: str, t_start: float, t_end: float, task_id: str | None) -> None:
    with _MARKS_LOCK:
        HOST_MARKS.append({"op": op, "t_start": t_start, "t_end": t_end, "task_id": task_id})


# ---------------------------------------------------------------- ComfyUI boot
def boot_comfy() -> dict:
    log = Path("/tmp/comfyui.log")
    proc = subprocess.Popen(
        [sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188"],
        cwd="/opt/ComfyUI", stdout=log.open("wb"), stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    report: dict = {"kind": "ls1b-comfy"}
    started = time.perf_counter()
    deadline = time.time() + 600
    while time.time() < deadline:
        if proc.poll() is not None:
            report["boot_error"] = f"ComfyUI exited {proc.returncode}"
            break
        try:
            with urllib.request.urlopen("http://127.0.0.1:8188/object_info", timeout=10) as resp:
                info = json.loads(resp.read())
            if "KSampler" in info:
                report["object_info_classes"] = len(info)
                report["ready"] = True
                break
        except (urllib.error.URLError, OSError, ValueError):
            time.sleep(0.5)
    report.setdefault("ready", False)
    report["boot_ms"] = (time.perf_counter() - started) * 1000.0
    report["gpu"] = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
        capture_output=True, text=True, check=False).stdout.strip()
    report["_proc"] = proc
    report["_log"] = log
    return report


# ---------------------------------------------------------------- pack authoring
# The pack's command script must live *inside* the selected pack root: the host's Python
# command route (astrid.core.pack.imports.pack_command_args) rejects an external script
# with "external command script is outside selected pack". It must also be import-clean:
# the pack loader runs astrid.pack_imports.check_pack_imports over every ``*.py`` under
# the pack root and quarantines a pack that imports a module outside its declared
# dependencies. The real runner (``/opt/ls1b/comfy_runner.py``) imports VibeComfy, a host
# runtime package this throwaway pack does not declare, so the pack ships a
# standard-library-only launcher that runs the staged runner as a program instead.
_PACK_LAUNCHER = '''#!/usr/bin/env python3
"""Pack command: run the image-staged ComfyUI runner (stdlib imports only).

The pack import policy scans every ``.py`` in the pack root, and the runner imports
VibeComfy -- a host runtime package this throwaway pack does not declare -- so the
runner is executed as a program rather than imported into the pack.
"""
import runpy
import sys

RUNNER = "/opt/ls1b/comfy_runner.py"
sys.argv = [RUNNER, *sys.argv[1:]]
runpy.run_path(RUNNER, run_name="__main__")
'''


def write_pack(root: Path, *, ext: str, artifact_type: str) -> Path:
    pack = root / "ls1b"
    actions = pack / "actions"
    actions.mkdir(parents=True, exist_ok=True)
    (actions / "comfy_runner.py").write_text(_PACK_LAUNCHER, encoding="utf-8")
    manifest = {
        "schema_version": 3,
        "id": "ls1b",
        "name": "LS-1b throwaway ComfyUI pack",
        "version": "1.0.0",
        # The v3 pack manifest must declare pack_api (major.minor) or the loader
        # quarantines the pack; 2.3 is astrid.pack_api.VERSION on this pin.
        "pack_api": "2.3",
        "status": "active",
        "domain": "media",
        "stability": "experimental",
        "support": "core",
        "visibility": "visible",
        "description": "Throwaway pack: run one ComfyUI workflow and publish its media.",
        "capabilities": [],
        "actions": {
            "run": {
                "description": "Run one ComfyUI workflow on the attached server.",
                "short_description": "Run ComfyUI workflow",
                "version": "1.0",
                "inputs": [{"name": "task_spec_json", "required": True, "type": "string"}],
                "invocation": {
                    "kind": "command",
                    "command": {
                        "argv": ["{python_exec}", "actions/comfy_runner.py",
                                 "{task_spec_json}", "{out}"],
                    },
                },
                # The Runtime managed-output contract carries a single direct-leaf
                # filename (astrid.core.execution.host_naming._runtime_output_filename);
                # a nested name outside its known namespaces is rejected, so the pack
                # publishes media/out.<ext> as a direct leaf out.<ext>.
                "outputs": [{
                    "name": "generated_media",
                    "type": "file",
                    "path_template": "{out}/out." + ext,
                    "artifact_type": artifact_type,
                }],
                "metadata": {
                    "resource_keys": ["gpu"],
                    "estimated_scratch_bytes": 4 * 1024 * 1024 * 1024,
                    "estimated_output_bytes": 256 * 1024 * 1024,
                },
            }
        },
    }
    import yaml  # noqa: PLC0415
    (pack / "pack.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    return pack


# ---------------------------------------------------------------- instrumentation
def instrument() -> None:
    from astrid.core.execution.generic_host import RuntimeProtocolClient

    orig_claim = RuntimeProtocolClient.claim_next

    def claim_next(self, **kwargs):
        t = time.perf_counter()
        result = orig_claim(self, **kwargs)
        tid = None
        try:
            tid = (result or {}).get("task_id") if isinstance(result, dict) else getattr(result, "task_id", None)
        except Exception:  # noqa: BLE001
            tid = None
        _record("claim", t, time.perf_counter(), tid)
        return result

    RuntimeProtocolClient.claim_next = claim_next

    orig_settle = RuntimeProtocolClient.settle

    def settle(self, task_id, lease_token, **kwargs):
        t = time.perf_counter()
        try:
            return orig_settle(self, task_id, lease_token, **kwargs)
        finally:
            _record("settle", t, time.perf_counter(), str(task_id))

    RuntimeProtocolClient.settle = settle


# ---------------------------------------------------------------- realm events
def read_runtime_events(daemon) -> list[dict]:
    try:
        rows = daemon.service.store.conn.execute(
            "SELECT task_id, kind, created_at FROM events ORDER BY id").fetchall()
    except Exception as exc:  # noqa: BLE001
        return [{"error": f"{type(exc).__name__}: {exc}"}]
    events = []
    for row in rows:
        try:
            events.append({"task_id": row["task_id"], "kind": row["kind"], "created_at": row["created_at"]})
        except Exception:  # noqa: BLE001
            events.append({"raw": list(row)})
    return events


# ---------------------------------------------------------------- one caller cell
def _spec(workflow: Path, *, prompt: str, ext: str, artifact_type: str) -> dict:
    """The task spec for one job, minus the per-caller ``seed`` that :func:`run_cell` adds."""
    return {
        "family": "ls1b.run",
        "params": {
            "workflow": str(workflow),
            "prompt": prompt,
            "ext": ext,
            "artifact_type": artifact_type,
            "timeout_s": 1800,
        },
        "output_policy": {"artifact_count": 1},
    }


def _with_seed(spec: dict, seed: int) -> dict:
    """A copy of *spec* whose ``params.seed`` is *seed*."""
    params = dict(spec.get("params") or {})
    params["seed"] = int(seed)
    return {**spec, "params": params}


def run_cell(*, label: str, job: int, mode: str, callers: int, endpoint: str, token: str,
             capability_id: str, capability_digest: str, spec: dict,
             storage_estimate: dict, driver_dir: Path, results: list,
             seeds: list[int]) -> None:
    """One measured job of one cell.

    ``mode`` is ``sdk`` (in-process) or ``cli`` (fresh interpreter); ``job`` is the job's
    index within the cell. ``seeds`` holds one seed per caller, and the caller count and
    the seeds are recorded on the row.
    """
    caller_specs = [_with_seed(spec, seed) for seed in seeds]
    cell: dict = {"label": label, "job": job, "mode": mode, "caller_count": callers,
                  "seeds": [int(s) for s in seeds], "callers": []}
    try:
        if mode == "sdk":
            from caller import run_call  # noqa: PLC0415  (throwaway caller module)
            threads = []
            outs: list[dict] = [None] * callers  # type: ignore[list-item]

            def _one(index: int) -> None:
                try:
                    outs[index] = run_call(
                        endpoint=endpoint, token=token, capability_id=capability_id,
                        capability_digest=capability_digest, project_slug="ls1b-sdk",
                        spec=caller_specs[index], storage_estimate=storage_estimate,
                        idempotency_key=f"{label}-{index}-{time.time_ns()}",
                        timeout_s=min(_remaining(1800), CELL_WAIT_CAP),
                    )
                except BaseException as exc:  # noqa: BLE001
                    import traceback
                    outs[index] = {"ok": False, "error": f"{type(exc).__name__}: {exc}",
                                   "traceback_tail": traceback.format_exc().splitlines()[-12:]}

            t0 = time.perf_counter()
            for index in range(callers):
                th = threading.Thread(target=_one, args=(index,), daemon=True)
                th.start()
                threads.append(th)
            join_by = time.monotonic() + min(_remaining(2400), CELL_WAIT_CAP)
            for th in threads:
                th.join(timeout=max(0.0, join_by - time.monotonic()))
            for index in range(callers):
                if outs[index] is None:
                    outs[index] = {"ok": False, "error": "caller did not finish before deadline"}
            cell["wall_ms"] = (time.perf_counter() - t0) * 1000.0
            cell["callers"] = outs
        else:
            procs = []
            t0 = time.perf_counter()
            for index in range(callers):
                start_wall = time.time()
                argv = [
                    sys.executable, str(driver_dir / "caller.py"),
                    "--endpoint", endpoint, "--token", token,
                    "--capability-id", capability_id, "--capability-digest", capability_digest,
                    "--project-slug", "ls1b-cli",
                    "--spec-json", json.dumps(caller_specs[index]),
                    "--storage-estimate-json", json.dumps(storage_estimate),
                    "--idempotency-key", f"{label}-{index}-{time.time_ns()}",
                    "--start-wall", repr(start_wall),
                    "--timeout-s", repr(min(_remaining(1800), CELL_WAIT_CAP)),
                ]
                # Popen has no ``capture_output`` kwarg (that is subprocess.run's); it
                # raised TypeError and killed every CLI cell. Pipe stdout/stderr directly.
                procs.append(subprocess.Popen(argv, stdout=subprocess.PIPE,
                                              stderr=subprocess.PIPE, text=True))
            parsed = []
            for proc in procs:
                try:
                    out, err = proc.communicate(timeout=min(_remaining(2400), CELL_WAIT_CAP))
                except subprocess.TimeoutExpired:
                    proc.kill()
                    out, err = proc.communicate()
                    out = out + "\n<caller exceeded the run deadline and was killed>"
                body = out.strip().splitlines()
                try:
                    if not body:
                        raise ValueError("caller emitted no stdout")
                    parsed.append(json.loads(body[-1]))
                except Exception:  # noqa: BLE001
                    parsed.append({"ok": False, "rc": proc.returncode, "stdout_tail": out[-2000:],
                                   "stderr_tail": err[-2000:]})
            cell["wall_ms"] = (time.perf_counter() - t0) * 1000.0
            cell["callers"] = parsed
    except BaseException as exc:  # noqa: BLE001
        import traceback
        cell["error"] = f"{type(exc).__name__}: {exc}"
        cell["traceback_tail"] = traceback.format_exc().splitlines()[-15:]
    if not isinstance(cell.get("callers"), list):
        cell["callers"] = []
    results.append(cell)


# ---------------------------------------------------------------- phase accounting
def cell_phases(cell: dict, host_marks: list[dict]) -> tuple[dict, list[dict]]:
    """Per-phase ms for one job of one cell, plus the per-task host breakdown.

    ``create`` / ``fetch+hash`` are caller-side (``WorkspaceClient.admit_task`` /
    ``get_object``); ``claim`` / ``settle`` are host-side RPC durations
    (``RuntimeProtocolClient``).  ``execution`` is the host-side interval between a claim
    completing and its settle starting, which brackets the pack command (ComfyUI submit +
    denoise + fetch).

    **Attribution (chosen 2027-01-02).** One row is one job: ``callers`` concurrent
    callers of one task each. ``execution`` is a claim→settle *span*, so summing spans over
    concurrent callers counts the same elapsed time once per caller and ``wall − sum`` goes
    negative — the 2026-12-31 two-caller rows reported ``unaccounted`` −3 155 / −2 888 ms.
    Every phase here is therefore reported as a **per-caller share**: the measured sum over
    the cell's callers/tasks divided by the caller count. ``wall`` is the job's own elapsed
    wall clock (for concurrent callers the group's elapsed wall, within a few ms of each
    caller's own). Divided that way the shared span becomes elapsed time again, so

        create + claim + execution + settle + fetch+hash + unaccounted == wall

    holds for every cell and ``unaccounted`` is the honest remainder (queue wait behind
    another caller's job, history polling, process start). For a one-caller cell the
    divisor is 1, so those numbers are unchanged in meaning.
    """
    raw_callers = cell.get("callers")
    callers = [c for c in raw_callers if isinstance(c, dict)] if isinstance(raw_callers, list) else []
    per_caller = float(max(1, len(callers)))
    create = sum(float((c.get("marks") or {}).get("create_ms") or 0.0) for c in callers)
    fetch = sum(float((c.get("marks") or {}).get("fetch_hash_ms") or 0.0) for c in callers)
    claims = {m.get("task_id"): m for m in host_marks if m.get("op") == "claim"}
    tasks: list[dict] = []
    claim = execution = settle = 0.0
    seen: set = set()
    for mark in host_marks:
        if mark.get("op") != "settle":
            continue
        cm = claims.get(mark.get("task_id"))
        claim_ms = (cm["t_end"] - cm["t_start"]) * 1000.0 if cm else None
        settle_ms = (mark["t_end"] - mark["t_start"]) * 1000.0
        exec_ms = (mark["t_start"] - cm["t_end"]) * 1000.0 if cm else None
        claim += claim_ms or 0.0
        settle += settle_ms
        execution += exec_ms or 0.0
        seen.add(mark.get("task_id"))
        tasks.append({"task_id": mark.get("task_id"), "claim_ms": claim_ms,
                      "execution_ms": exec_ms, "settle_ms": settle_ms})
    # A claim that never settled (failed/aborted task) still contributes its claim time.
    for tid, cm in claims.items():
        if tid not in seen:
            claim += (cm["t_end"] - cm["t_start"]) * 1000.0
            tasks.append({"task_id": tid, "claim_ms": (cm["t_end"] - cm["t_start"]) * 1000.0,
                          "execution_ms": None, "settle_ms": None})
    wall = float(cell.get("wall_ms") or 0.0)
    phases = {
        "create": round(create / per_caller, 3), "claim": round(claim / per_caller, 3),
        "execution": round(execution / per_caller, 3),
        "settle": round(settle / per_caller, 3),
        "fetch+hash": round(fetch / per_caller, 3), "wall": round(wall, 3),
    }
    # Taken from the rounded parts so the reported row is exactly additive at the precision
    # it is printed at.
    phases["unaccounted"] = round(phases["wall"] - sum(
        phases[phase] for phase in ("create", "claim", "execution", "settle", "fetch+hash")), 3)
    return phases, tasks


PHASES = ("create", "claim", "execution", "settle", "fetch+hash", "wall", "unaccounted")


def summarize_cells(rows: list[dict]) -> dict:
    """Median / slowest-in-N / fastest per phase per cell label, from the per-job rows.

    ``slowest`` is the slowest of the N jobs the label produced — the card's
    "slowest-in-twenty" when ``--jobs-per-cell 20``. ``jobs`` and
    ``distinct_output_digests`` make a short run or a cache-hit run visible instead of
    silently averaging it away.
    """
    grouped: dict = {}
    for row in rows:
        bucket = grouped.setdefault(row["label"], {"jobs": 0, "phases": {p: [] for p in PHASES},
                                                   "seeds": [], "digests": []})
        bucket["jobs"] += 1
        for phase in PHASES:
            value = (row.get("phases_ms") or {}).get(phase)
            if isinstance(value, (int, float)):
                bucket["phases"][phase].append(float(value))
        bucket["seeds"].extend(int(s) for s in (row.get("seeds") or []))
        bucket["digests"].extend(str(d) for d in (row.get("output_digests") or []) if d)
    summary: dict = {}
    for label, bucket in grouped.items():
        phases = {}
        for phase, values in bucket["phases"].items():
            if not values:
                continue
            ordered = sorted(values)
            phases[phase] = {"median": round(statistics.median(ordered), 3),
                             "slowest": round(ordered[-1], 3),
                             "fastest": round(ordered[0], 3),
                             "n": len(ordered)}
        summary[label] = {"jobs": bucket["jobs"], "phases_ms": phases,
                          "seeds": bucket["seeds"],
                          "distinct_output_digests": len(set(bucket["digests"]))}
    return summary


# ---------------------------------------------------------------- main
def select_pack_capture(pack_root: Path) -> tuple[str, object]:
    """Choose the host's pack-capture implementation the way the product does.

    ``GenericPackHost`` defaults to the Linux file-lease capture, which fails closed
    with ``cannot establish stable selected pack capture`` (EINVAL from ``F_SETLEASE``)
    on kernels that do not implement file leases. Modal containers run under gVisor
    (``4.19.0-gvisor``), where ``F_SETLEASE`` is EINVAL on *every* filesystem, so the
    default path can never admit a task there. Probe once on the pack's own filesystem
    and fall back to the product's own portable copy-and-authenticate capture, which
    is exactly the implementation a non-Linux host is given. The choice is recorded in
    the report so the measurement is unambiguous.
    """
    import fcntl
    from astrid.core.execution.generic_host import (  # noqa: PLC0415
        _portable_pack_capture, _select_pack_capture)

    probe_path = pack_root.parent / f".lease-probe-{os.getpid()}"
    try:
        probe_path.write_text("x")
        fd = os.open(str(probe_path), os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            fcntl.fcntl(fd, fcntl.F_SETLEASE, fcntl.F_RDLCK)
        finally:
            os.close(fd)
        return "lease", _select_pack_capture()
    except (OSError, ImportError):
        return "portable", _portable_pack_capture
    finally:
        try:
            probe_path.unlink()
        except OSError:
            pass


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--facet", choices=("image", "video"), required=True)
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--prompt", default="a red cube on a white table")
    ap.add_argument("--ext", default="png")
    ap.add_argument("--artifact-type", default="image/png")
    ap.add_argument("--out", default="/root/ls1b")
    ap.add_argument("--deadline-s", type=float, default=0.0,
                    help="return a JSON report before this many seconds elapse (0 = unbounded)")
    ap.add_argument("--jobs-per-cell", type=int, default=20,
                    help="warm jobs per cell; median/slowest-in-N is taken over these")
    ap.add_argument("--seed-base", type=int, default=0,
                    help=">0: reproducible seed sequence from here; 0 (default): fresh seeds")
    ap.add_argument("--cells", default="",
                    help="comma-separated cell labels to run (default: all four)")
    args = ap.parse_args()

    global DEADLINE
    if args.deadline_s > 0:
        DEADLINE = time.monotonic() + args.deadline_s

    jobs_per_cell = max(1, args.jobs_per_cell)
    report: dict = {"kind": "ls1b-step-b", "facet": args.facet, "argv": argv,
                    "deadline_s": args.deadline_s, "jobs_per_cell": jobs_per_cell,
                    "seed_base": args.seed_base}
    out_dir = Path(args.out)
    # ASTRID_RUNTIME_DATA_ROOT lives under here, and the product host refuses a
    # private attempt base whose ancestor chain is group/world-writable without a
    # sticky bit (2026-12-31 run: "private default attempt base refused at /tmp").
    # Keep the whole tree out of /tmp and owner-only.
    out_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(out_dir, 0o700)
    workflow = Path(args.workflow)
    driver_dir = Path(__file__).resolve().parent
    # Record which workflow (its bytes, not its path) produced these numbers: the media
    # size is a workflow parameter, so an output size is only interpretable beside it.
    report["workflow"] = {"path": str(workflow),
                          "sha256": hashlib.sha256(workflow.read_bytes()).hexdigest()}

    comfy = boot_comfy()
    proc = comfy.pop("_proc")
    log = comfy.pop("_log")
    report["comfy"] = comfy

    daemon = None
    host_threads: list[threading.Thread] = []
    try:
        if not comfy.get("ready"):
            report["error"] = "comfy_not_ready"
            return 3

        # Runtime daemon (product code) on a temp realm.
        sys.path.insert(0, "/opt/astrid-runtime")
        from runtime_protocol.daemon import RuntimeDaemon, WORKER_SCOPES  # noqa: PLC0415
        from runtime_protocol.store import RealmStore  # noqa: PLC0415

        realm = out_dir / "realm"
        support = out_dir / "support"
        support.mkdir(parents=True, exist_ok=True)
        support.chmod(0o700)
        if not realm.exists():
            RealmStore.initialize(realm).close()
        daemon = RuntimeDaemon(realm, support_root=support, display_name="LS1b").start()
        report["runtime_endpoint"] = daemon.endpoint

        from astrid_runtime_client import WorkspaceClient  # noqa: PLC0415
        from astrid.core.execution.generic_host import (  # noqa: PLC0415
            GenericPackHost, RuntimeProtocolClient)
        instrument()

        pack = write_pack(out_dir, ext=args.ext, artifact_type=args.artifact_type)
        # Keep the portable capture's private snapshots inside this run's scratch tree.
        os.environ.setdefault("ASTRID_RUNTIME_DATA_ROOT", str(out_dir / "astrid-data"))
        capture_kind, pack_capture = select_pack_capture(pack)
        report["pack_capture"] = capture_kind

        def executor_token(executor_id: str) -> str:
            token, _path = daemon.credentials.provision(executor_id, list(WORKER_SCOPES))
            return token

        # Probe discovers the capability id + digest.
        probe = GenericPackHost(pack_roots=[pack], pack_capture=pack_capture)
        record = probe.discover()[0]
        capability_id = record.id
        capability_digest = record.capability_digest
        report["capability_id"] = capability_id

        storage_estimate = {"scratch_bytes": 4 * 1024 * 1024 * 1024,
                            "output_bytes": 256 * 1024 * 1024}
        spec = _spec(workflow, prompt=args.prompt, ext=args.ext,
                     artifact_type=args.artifact_type)

        # Two serving hosts (product) so the two-caller cell is genuinely concurrent.
        hosts = []
        for index, executor_id in enumerate(("ls1b-host-1", "ls1b-host-2")):
            client = RuntimeProtocolClient(daemon.endpoint, executor_token(executor_id))
            host = GenericPackHost(pack_roots=[pack], client=client, executor_id=executor_id,
                                   max_concurrency=1, pack_capture=pack_capture)
            host.discover()
            host.preflight()
            host.register()
            hosts.append(host)
        report["hosts_registered"] = [h.executor_id for h in hosts]

        host_results: list = []

        def _serve(host, max_tasks):
            try:
                host_results.append(host.run(max_tasks=max_tasks))
            except BaseException as exc:  # noqa: BLE001
                import traceback
                host_results.append({"error": f"{type(exc).__name__}: {exc}",
                                     "traceback_tail": traceback.format_exc().splitlines()[-12:]})

        cells: list[dict] = []
        # Fresh seed per caller (or a reproducible sequence from --seed-base): with a fixed
        # seed ComfyUI serves every job of a cell from its node cache in ~0.00 s.
        seed_rng = (random.Random(args.seed_base) if args.seed_base > 0
                    else random.SystemRandom())

        # Warm-up: one full round-trip, not measured.
        with _MARKS_LOCK:
            HOST_MARKS.clear()
        th = threading.Thread(target=_serve, args=(hosts[0], 1), daemon=True)
        th.start()
        run_cell(label="warm-up", job=0, mode="sdk", callers=1, endpoint=daemon.endpoint,
                 token=daemon.token, capability_id=capability_id,
                 capability_digest=capability_digest, spec=spec,
                 storage_estimate=storage_estimate, driver_dir=driver_dir, results=cells,
                 seeds=[seed_rng.randrange(2**31)])
        th.join(timeout=min(_remaining(2400), CELL_WAIT_CAP))
        with _MARKS_LOCK:
            warm_marks = list(HOST_MARKS)
        report["warm_up"] = {"cell": cells[-1], "host": host_results[-1:], "host_marks": warm_marks}

        # Measured cells: `--jobs-per-cell` warm jobs per cell, one row per job, so the
        # report carries median and slowest-in-N per phase rather than one sample.
        plan = [
            ("one-caller-sdk", "sdk", 1, [hosts[0]]),
            ("one-caller-cli", "cli", 1, [hosts[0]]),
            ("two-caller-sdk", "sdk", 2, [hosts[0], hosts[1]]),
            ("two-caller-cli", "cli", 2, [hosts[0], hosts[1]]),
        ]
        # `--cells` runs a subset (2027-01-02: the two-caller video cells did not fit the
        # driver deadline, so a later run re-measures exactly them).
        wanted_cells = {name.strip() for name in args.cells.split(",") if name.strip()}
        if wanted_cells:
            plan = [cell for cell in plan if cell[0] in wanted_cells]
        report["cells"] = [cell[0] for cell in plan]
        measured: list[dict] = []
        report_cells: list[dict] = []
        for job in range(jobs_per_cell):
            for label, mode, callers, cell_hosts in plan:
                with _MARKS_LOCK:
                    HOST_MARKS.clear()
                served: list = []

                def _serve_many(hosts_used):
                    threads = [threading.Thread(target=lambda h=h: served.append(h.run(max_tasks=1)),
                                                daemon=True) for h in hosts_used]
                    for t in threads:
                        t.start()
                    join_by = time.monotonic() + min(_remaining(2400), CELL_WAIT_CAP)
                    for t in threads:
                        t.join(timeout=max(0.0, join_by - time.monotonic()))

                runner = threading.Thread(target=_serve_many, args=(cell_hosts,), daemon=True)
                runner.start()
                seeds = [seed_rng.randrange(2**31) for _ in range(callers)]
                run_cell(label=label, job=job, mode=mode, callers=callers,
                         endpoint=daemon.endpoint, token=daemon.token,
                         capability_id=capability_id, capability_digest=capability_digest,
                         spec=spec, storage_estimate=storage_estimate, driver_dir=driver_dir,
                         results=cells, seeds=seeds)
                runner.join(timeout=min(_remaining(2400), CELL_WAIT_CAP))
                with _MARKS_LOCK:
                    marks = list(HOST_MARKS)
                phases, tasks = cell_phases(cells[-1], marks)
                measured.append({"cell": cells[-1], "served": served, "host_marks": marks})
                report_cells.append({
                    "row": f"{label}#{job:02d}", "label": label, "job": job, "mode": mode,
                    "callers": callers, "seeds": seeds, "phases_ms": phases, "tasks": tasks,
                    # What cell_phases divided by: the shared claim→settle span, summed.
                    "phase_attribution": {
                        "callers": callers,
                        "execution_span_sum_ms": round(
                            sum(t["execution_ms"] or 0.0 for t in tasks), 3)},
                    "output_digests": [
                        out.get("declared_digest") or out.get("reexport_digest")
                        for caller in cells[-1].get("callers") or []
                        for out in (caller.get("outputs") or [])
                        if out.get("name") == "generated_media"],
                })
        report["measured"] = measured
        # The acceptance shape: per-phase timings that sum to wall, one row per job
        # (median / slowest-in-N per phase per cell in `summary`).
        report["cells"] = report_cells
        report["phases_ms"] = {row["row"]: row["phases_ms"] for row in report_cells}
        report["summary"] = summarize_cells(report_cells)
        report["runtime_events"] = read_runtime_events(daemon)

        # Hash the settled bytes we can still see on disk (bounded).
        report["media"] = [
            {"path": str(p), "bytes": p.stat().st_size,
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(out_dir.rglob("*"))
            if p.is_file() and p.stat().st_size <= 64 * 1024 * 1024
        ]
    except BaseException as exc:  # noqa: BLE001
        import traceback
        report["error"] = f"{type(exc).__name__}: {exc}"
        report["traceback_tail"] = traceback.format_exc().splitlines()[-25:]
    finally:
        if daemon is not None:
            try:
                daemon.stop()
            except BaseException:  # noqa: BLE001
                pass
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
        report["comfyui_exit"] = proc.returncode
        try:
            report["comfyui_log_tail"] = log.read_text(errors="replace").splitlines()[-25:]
        except Exception:  # noqa: BLE001
            pass

    text = json.dumps(report, indent=2, default=str)
    print(text, flush=True)
    (out_dir / "driver-report.json").write_text(text, encoding="utf-8")
    return 0 if "error" not in report else 4


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
