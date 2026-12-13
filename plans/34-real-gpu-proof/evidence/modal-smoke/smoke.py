#!/usr/bin/env python3
"""Plan 133 one-off Modal GPU smoke test: one tiny H3_AV job on one GPU.

STANDALONE. Not the Plan 133 provider path: no Astrid provider code, no change
to any deployment pin. It deploys a throwaway Modal app (remote_app.py), runs
one approved H3_AV prompt on one GPU, records timings, checks the returned media
plays, and always stops the app. The model volume is kept for retries unless
--delete-volume is given (it is inside Modal's free storage allowance).

    python smoke.py run [--gpu L40S] [--max-wall 5400] [--delete-volume]
    python smoke.py run --dry-run          # offline: fake Modal layer, real guard + ledger
    python smoke.py ledger                 # show the ledger and the remaining budget
    python smoke.py ledger close ATTEMPT --actual-usd X --outcome TEXT
    python smoke.py teardown [--app NAME] [--volume]   # stop app(s) by hand

BUDGET (see budget.py for the price table, source and date): total spend over
all attempts is capped at USD 20 and the script stops at USD 15. An attempt is
refused unless ledger total + that attempt's worst case <= USD 15. The ledger is
MODAL_SMOKE_LEDGER or ./modal-smoke-ledger.json (dry runs use a separate file).

FIXTURE (H3_AV): astrid-agent release/18/main 0ad9e805e5e85b0a5341516dca82b86dbe88c9c7,
tests/fixtures/h3_cpu/request.v2.json (sha256 97cc2eef68e7b38c85d849847d5a0acc3fc5feae7dd139429a05f0f3a892f92f),
the RunPod-machine H3 continuation request (57-frame 1024x576 source, 4 s asked,
3.75 s bound, 8 steps, seed 123456789), compiled with the ordinary H3 build by
prepare_fixture.py into fixture/api_prompt.json (sha256 19e4241c...) plus the
conformed source it names (sha256 ad9bb594...). Build commitment
sha256:4c328f513ce581bc2d8d69b7684933865f2277f133b472725f387f2fbd04a63a.

CREDENTIALS: reads MODAL_TOKEN_ID and MODAL_TOKEN_SECRET only through the Modal
client, refuses to start without them, and never prints their values.
MODAL_PROXY_TOKEN belongs to another service: it is removed from this process's
environment before Modal is imported and is never read or forwarded.
"""
from __future__ import annotations

import argparse
import atexit
import datetime as _dt
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import budget  # noqa: E402
from budget import AttemptPlan, BudgetRefused, Ledger, Resources, Stage  # noqa: E402

# Must match remote_app.py (kept here so the dry run never imports modal).
DEFAULT_GPU = "L40S"
STARTUP_TIMEOUT = 420
PROBE_TIMEOUT = 300
DOWNLOAD_STARTUP_TIMEOUT = 300
DOWNLOAD_TIMEOUT = 2700
RUN_TIMEOUT = 1800
SCALEDOWN_WINDOW = 10
BUILD_CAP = 2400
DEFAULT_MAX_WALL = 5400
MAX_WALL_LIMIT = 7200
WATCHDOG_GRACE = 120
MODEL_STORAGE_GIB = 56.0      # 55,440,353,160 bytes = 51.6 GiB, rounded up
EGRESS_CAP_GIB = 0.5
DEFAULT_VOLUME = "astrid-p133-smoke-models"

FIXTURE = {  # path relative to HERE -> sha256
    "fixture/request.v2.json": "97cc2eef68e7b38c85d849847d5a0acc3fc5feae7dd139429a05f0f3a892f92f",
    "fixture/api_prompt.json": "19e4241c607a29bbbfd1ffd75b4155939d79502b3dcb68ab4c0ca366ffa9594b",
    "fixture/ad9bb594b23eaa0e-source.mp4": "ad9bb594b23eaa0e8a64f2a45e0ae1debe3eed1cce35507e0423758de92b06b5",
    "fixture/raw-source.mp4": "15d35ab27d790529c4c3a7e5480f00807232063287b0cd8ede802292869582f6",
    "vendor/requirements.linux-cu130.lock": "e6e9f858e082845ba799172149c6db40a18ab0e648ac704960ea4322d422ab7e",
    "vendor/requirements.smoke.lock": "6c819cb25d865ea524cb1987189652902c59d7203449bfde925235049ee9092a",
    "vendor/models.lock.json": "e35d5189557b8fe09b54a218b69666a74c678182ea31344245726581130595ff",
    "vendor/pins.json": "e676c639e0454479d4c561e1f17bb247075718b418bd37449d833682ba3ee9b0",
}
SOURCE_NAME = "ad9bb594b23eaa0e-source.mp4"
M2_DIR = HERE / "vendor/m2/astrid/packs/cloud_tools"
M2_COMMIT = "bedc02ee32a7440b39049ec9966fc60356838374"


# ----------------------------------------------------------------------------
# Plan and preflight
# ----------------------------------------------------------------------------
def attempt_plan(gpu: str) -> AttemptPlan:
    probe = Resources(gpu=gpu, cpu_cores=2, memory_gib=8)
    download = Resources(gpu=None, cpu_cores=4, memory_gib=8)
    run = Resources(gpu=gpu, cpu_cores=8, memory_gib=96)
    return AttemptPlan(
        stages=(
            Stage("build", BUILD_CAP, budget.UNVERIFIED_BUILD_RATE),
            Stage("probe", STARTUP_TIMEOUT + PROBE_TIMEOUT + SCALEDOWN_WINDOW, probe.usd_per_second()),
            Stage("download", DOWNLOAD_STARTUP_TIMEOUT + DOWNLOAD_TIMEOUT + SCALEDOWN_WINDOW,
                  download.usd_per_second()),
            Stage("run", STARTUP_TIMEOUT + RUN_TIMEOUT + SCALEDOWN_WINDOW, run.usd_per_second()),
        ),
        storage_gib=MODEL_STORAGE_GIB,
        egress_cap_gib=EGRESS_CAP_GIB,
    )


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preflight_local() -> dict[str, Any]:
    """Free, offline checks. Anything wrong here stops before a cent is spent."""
    problems = []
    for rel, digest in FIXTURE.items():
        p = HERE / rel
        if not p.is_file():
            problems.append(f"missing {rel}")
        elif _sha(p) != digest:
            problems.append(f"digest drift in {rel}")
    if (HERE / "vendor/requirements.smoke.lock").is_file():
        sys.path.insert(0, str(HERE))
        from filter_lock import filter_lock
        derived = filter_lock((HERE / "vendor/requirements.linux-cu130.lock").read_text(encoding="utf-8"))
        if derived != (HERE / "vendor/requirements.smoke.lock").read_text(encoding="utf-8"):
            problems.append("requirements.smoke.lock is not filter_lock(requirements.linux-cu130.lock)")
    manifest_path = M2_DIR / "worker-manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest.get("files", []):
            f = M2_DIR / entry["path"]
            if not f.is_file() or f.stat().st_size != entry["size"] or _sha(f) != entry["sha256"]:
                problems.append(f"M2 bundle drift: {entry['path']}")
    else:
        problems.append("missing M2 worker-manifest.json")
    for tool in ("ffprobe", "ffmpeg"):
        if shutil.which(tool) is None:
            problems.append(f"{tool} not on PATH (needed to check the returned media)")
    if problems:
        raise SystemExit("preflight refused: " + "; ".join(problems))
    prompt_text = (HERE / "fixture/api_prompt.json").read_text(encoding="utf-8")
    return {"prompt_text": prompt_text,
            "source_bytes": (HERE / "fixture" / SOURCE_NAME).read_bytes(),
            "expected": {"prompt_sha256": FIXTURE["fixture/api_prompt.json"],
                         "source_sha256": FIXTURE["fixture/" + SOURCE_NAME]}}


def require_credentials() -> None:
    missing = [n for n in ("MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET") if not os.environ.get(n)]
    if missing:
        raise SystemExit("refusing to start: set " + " and ".join(missing) + " in the environment")
    # Another service's key: never used, never forwarded to Modal or subprocesses.
    os.environ.pop("MODAL_PROXY_TOKEN", None)


# ----------------------------------------------------------------------------
# Media check (local, free)
# ----------------------------------------------------------------------------
def check_media(path: Path) -> dict[str, Any]:
    """duration > 0, at least one video and one audio stream, and a clean full decode."""
    result: dict[str, Any] = {"file": path.name, "bytes": path.stat().st_size, "plays": False}
    try:
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration:stream=codec_type,codec_name,width,height,nb_frames,"
                                "sample_rate,channels,duration", "-of", "json", str(path)],
                               capture_output=True, text=True, timeout=60)
        info = json.loads(probe.stdout or "{}")
        streams = info.get("streams", [])
        duration = float(info.get("format", {}).get("duration") or 0.0)
        decode = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "null", "-"],
                                capture_output=True, text=True, timeout=300)
        result.update({
            "duration_seconds": duration,
            "video_streams": [s for s in streams if s.get("codec_type") == "video"],
            "audio_streams": [s for s in streams if s.get("codec_type") == "audio"],
            "decode_exit": decode.returncode, "decode_errors": decode.stderr.strip()[-2000:],
        })
        result["plays"] = bool(duration > 0 and result["video_streams"] and result["audio_streams"]
                               and decode.returncode == 0 and not decode.stderr.strip())
    except Exception as exc:  # noqa: BLE001
        result["error"] = repr(exc)[:500]
    return result


# ----------------------------------------------------------------------------
# Backends
# ----------------------------------------------------------------------------
class Call(Protocol):
    object_id: str


class Backend(Protocol):
    def deploy(self, app_name: str) -> str: ...
    def spawn(self, fn: str, *args: Any) -> Call: ...
    def wait(self, call: Call, timeout: float) -> Any: ...
    def cancel(self, call: Call) -> None: ...
    def stop_app(self, app_name: str) -> str: ...
    def delete_volume(self, name: str) -> str: ...


class ModalBackend:
    """The only code that talks to Modal. Imported lazily; never used by --dry-run."""

    def __init__(self, gpu: str, volume: str) -> None:
        os.environ["MODAL_SMOKE_GPU"] = gpu
        os.environ["MODAL_SMOKE_VOLUME"] = volume
        import modal  # noqa: F401  (after credentials were checked)
        import remote_app
        self.modal = modal
        self.remote = remote_app
        self.app_name: str | None = None
        if remote_app.GPU != gpu or remote_app.VOLUME_NAME != volume:
            raise SystemExit("remote_app was imported with different GPU/volume settings")

    def deploy(self, app_name: str) -> str:
        self.app_name = app_name
        with self.modal.enable_output():  # stream the image build log (no credentials in it)
            self.remote.app.deploy(name=app_name)
        return self.remote.app.app_id or ""

    def spawn(self, fn: str, *args: Any) -> Any:
        assert self.app_name
        return self.modal.Function.from_name(self.app_name, fn).spawn(*args)

    def wait(self, call: Any, timeout: float) -> Any:
        return call.get(timeout=max(1.0, timeout))

    def cancel(self, call: Any) -> None:
        call.cancel(terminate_containers=True)

    def stop_app(self, app_name: str) -> str:
        try:
            found = self.modal.App.lookup(app_name)
        except self.modal.exception.NotFoundError:
            return "not-found"
        found.stop()
        return "stopped"

    def delete_volume(self, name: str) -> str:
        self.modal.Volume.objects.delete(name, allow_missing=True)
        return "deleted"


def cli_stop(app_name: str) -> str:
    """Last-resort stop through the CLI (used by the watchdog thread)."""
    env = {k: v for k, v in os.environ.items() if k != "MODAL_PROXY_TOKEN"}
    modal_cli = shutil.which("modal") or str(Path(sys.executable).with_name("modal"))
    try:
        r = subprocess.run([modal_cli, "app", "stop", "-y", app_name], env=env,
                           capture_output=True, text=True, timeout=120)
        return f"cli-exit-{r.returncode}"
    except Exception as exc:  # noqa: BLE001
        return f"cli-error:{type(exc).__name__}"


# ----------------------------------------------------------------------------
# Orchestration
# ----------------------------------------------------------------------------
class WallClockExceeded(RuntimeError):
    pass


@dataclass
class Options:
    gpu: str = DEFAULT_GPU
    max_wall: float = DEFAULT_MAX_WALL
    delete_volume: bool = False
    volume: str = DEFAULT_VOLUME
    out_dir: Path = HERE / "out"
    install_signal_handlers: bool = True


class Attempt:
    def __init__(self, backend: Backend, ledger: Ledger, opts: Options, payload: dict[str, Any],
                 clock: Callable[[], float] = time.monotonic, wall: Callable[[], float] = time.time,
                 cli_stopper: Callable[[str], str] = cli_stop) -> None:
        self.backend, self.ledger, self.opts, self.payload = backend, ledger, opts, payload
        self.clock, self.wall, self.cli_stopper = clock, wall, cli_stopper
        self.plan = attempt_plan(opts.gpu)
        stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%d%H%M%S")
        self.attempt_id = f"a{stamp}-{uuid.uuid4().hex[:6]}"
        self.app_name = f"astrid-p133-smoke-{self.attempt_id}"
        self.inflight: list[Any] = []
        self.teardown_done = threading.Event()
        self.teardown_lock = threading.Lock()
        self.deadline = 0.0
        self.report: dict[str, Any] = {"attempt_id": self.attempt_id, "app_name": self.app_name,
                                       "gpu_requested": opts.gpu}

    # -- guards ----------------------------------------------------------
    def remaining(self) -> float:
        left = self.deadline - self.clock()
        if left <= 0:
            raise WallClockExceeded(f"script wall-clock cap of {self.opts.max_wall:.0f} s reached")
        return left

    def teardown(self, reason: str) -> dict[str, Any]:
        with self.teardown_lock:
            if self.teardown_done.is_set():
                return self.report.get("teardown", {})
            result: dict[str, Any] = {"reason": reason, "cancelled": []}
            for call in list(self.inflight):
                try:
                    self.backend.cancel(call)
                    result["cancelled"].append(getattr(call, "object_id", "?"))
                except Exception as exc:  # noqa: BLE001
                    result.setdefault("cancel_errors", []).append(type(exc).__name__)
            try:
                result["app"] = self.backend.stop_app(self.app_name)
            except Exception as exc:  # noqa: BLE001
                result["app_error"] = type(exc).__name__
                result["app"] = self.cli_stopper(self.app_name)
            if self.opts.delete_volume:
                try:
                    result["volume"] = self.backend.delete_volume(self.opts.volume)
                except Exception as exc:  # noqa: BLE001
                    result["volume_error"] = type(exc).__name__
            self.report["teardown"] = result
            self.teardown_done.set()
            return result

    def _watchdog(self) -> None:
        while not self.teardown_done.wait(5.0):
            if self.clock() > self.deadline + WATCHDOG_GRACE:
                sys.stderr.write("watchdog: wall-clock cap plus grace passed; stopping the app\n")
                try:
                    self.teardown("watchdog")
                finally:
                    sys.stderr.write(f"ledger row {self.attempt_id} stays open (counted at worst case); "
                                     "close it with the dashboard figure\n")
                    os._exit(4)

    # -- stages ----------------------------------------------------------
    def stage(self, name: str, remaining_after: tuple[str, ...], fn: Callable[[], Any]) -> Any:
        rest = tuple(self.plan.stage(n) for n in remaining_after)
        self.ledger.stage_allowed(self.attempt_id, (self.plan.stage(name),) + rest, self.plan.fixed_usd)
        self.remaining()
        t0 = self.clock()
        outcome, run_id = "error", None
        try:
            value, run_id = fn()
            outcome = "ok"
            return value
        finally:
            seconds = self.clock() - t0
            self.report.setdefault("stage_seconds", {})[name] = round(seconds, 3)
            self.ledger.record_stage(self.attempt_id, self.plan.stage(name), seconds,
                                     run_id=run_id, outcome=outcome)

    def remote(self, fn: str, cap: float, *args: Any) -> tuple[Any, str]:
        call = self.backend.spawn(fn, self.wall(), *args)
        self.inflight.append(call)
        run_id = getattr(call, "object_id", "")
        self.ledger.update(self.attempt_id, run_id=run_id)
        try:
            value = self.backend.wait(call, min(cap, self.remaining()))
        except BaseException:
            # Timed out, interrupted or failed: make sure the remote call cannot keep billing.
            try:
                self.backend.cancel(call)
            except Exception:  # noqa: BLE001 - teardown stops the whole app anyway
                pass
            raise
        finally:
            self.inflight.remove(call)
        return value, run_id

    def bounded(self, fn: Callable[[], Any], cap: float) -> Any:
        """Run a blocking client call (the image build + deploy) under a hard time limit."""
        box: dict[str, Any] = {}

        def target() -> None:
            try:
                box["value"] = fn()
            except BaseException as exc:  # noqa: BLE001
                box["error"] = exc

        worker = threading.Thread(target=target, daemon=True)
        worker.start()
        worker.join(min(cap, self.remaining()))
        if worker.is_alive():
            raise TimeoutError(f"build/deploy exceeded its {min(cap, self.remaining()):.0f} s limit")
        if "error" in box:
            raise box["error"]
        return box["value"]

    def run(self) -> dict[str, Any]:
        self.ledger.reserve(self.attempt_id, self.plan, gpu=self.opts.gpu, app_name=self.app_name)
        self.deadline = self.clock() + self.opts.max_wall
        atexit.register(self.teardown, "atexit")
        previous = {}
        if self.opts.install_signal_handlers and threading.current_thread() is threading.main_thread():
            def _raise(signum, _frame):
                raise KeyboardInterrupt(f"signal {signum}")
            for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                previous[sig] = signal.signal(sig, _raise)
        threading.Thread(target=self._watchdog, daemon=True).start()
        outcome, egress = "error", 0.0
        try:
            def build():
                return self.bounded(lambda: self.backend.deploy(self.app_name), BUILD_CAP), None
            app_id = self.stage("build", ("probe", "download", "run"), build)
            self.ledger.update(self.attempt_id, app_id=app_id)
            self.report["app_id"] = app_id
            self.report["image_build_and_deploy_seconds"] = self.report["stage_seconds"]["build"]

            probe = self.stage("probe", ("download", "run"),
                               lambda: self.remote("gpu_probe", STARTUP_TIMEOUT + PROBE_TIMEOUT))
            self.report["probe"] = probe
            if not probe.get("ok"):
                raise RuntimeError(f"GPU probe failed: {json.dumps(probe)[:1000]}")

            dl = self.stage("download", ("run",),
                            lambda: self.remote("download_models",
                                                DOWNLOAD_STARTUP_TIMEOUT + DOWNLOAD_TIMEOUT))
            self.report["download"] = dl

            run = self.stage("run", (), lambda: self.remote(
                "run_h3", STARTUP_TIMEOUT + RUN_TIMEOUT, self.attempt_id, self.payload["prompt_text"],
                SOURCE_NAME, self.payload["source_bytes"], self.payload["expected"]))
            outputs = run.pop("outputs", []) if isinstance(run, dict) else []
            self.report["run"] = run
            out_dir = self.opts.out_dir / self.attempt_id
            out_dir.mkdir(parents=True, exist_ok=True)
            checks = []
            for item in outputs:
                data = item["bytes"]
                egress += len(data) / 2**30
                if hashlib.sha256(data).hexdigest() != item["sha256"]:
                    checks.append({"file": item["name"], "plays": False, "error": "digest mismatch in transit"})
                    continue
                target = out_dir / Path(item["name"]).name
                target.write_bytes(data)
                checks.append(check_media(target) | {"sha256": item["sha256"]})
            self.report["media"] = checks
            if not run.get("ok"):
                outcome = "run-failed"
            elif checks and all(c.get("plays") for c in checks):
                outcome = "pass"
            else:
                outcome = "media-failed"
        except BudgetRefused as exc:
            outcome = "budget-stop"
            self.report["error"] = str(exc)
        except WallClockExceeded as exc:
            outcome = "wall-clock-cap"
            self.report["error"] = str(exc)
        except KeyboardInterrupt as exc:
            outcome = "interrupted"
            self.report["error"] = str(exc) or "interrupted"
        except Exception as exc:  # noqa: BLE001
            outcome = f"error:{type(exc).__name__}"
            if self.clock() >= self.deadline:
                outcome = "wall-clock-cap"
            self.report["error"] = repr(exc)[:2000]
        finally:
            td = self.teardown("finally")
            self.ledger.update(self.attempt_id, teardown=td, measurements=measurements(self.report))
            row = self.ledger.close(self.attempt_id, outcome, plan=self.plan, egress_gib=egress)
            for sig, handler in previous.items():
                signal.signal(sig, handler)
        self.report["outcome"] = outcome
        self.report["attempt_estimated_usd"] = row["estimated_usd"]
        self.report["ledger_total_usd"] = self.ledger.total_usd()
        self.report["stop_usd"] = budget.stop_usd()
        return self.report



def measurements(r: dict[str, Any]) -> dict[str, Any]:
    m: dict[str, Any] = {}
    m["image_build_and_deploy_seconds"] = r.get("stage_seconds", {}).get("build")
    probe, run, dl = r.get("probe") or {}, r.get("run") or {}, r.get("download") or {}
    m["gpu_type"] = (run.get("nvidia_smi") or probe.get("nvidia_smi") or {}).get("name")
    m["driver"] = (probe.get("nvidia_smi") or {}).get("driver")
    m["cold_start_seconds_probe"] = probe.get("cold_start_seconds")
    m["cold_start_seconds_run"] = run.get("cold_start_seconds")
    m["model_download_seconds"] = dl.get("seconds")
    m["model_download_cached_files"] = sum(1 for f in dl.get("files", []) if f.get("cached"))
    m["run_stage_seconds"] = r.get("stage_seconds", {}).get("run")
    m["run_function_seconds"] = run.get("seconds")
    m["comfy_start_seconds"] = run.get("comfy_start_seconds")
    m["prompt_seconds"] = run.get("prompt_seconds")
    m["peak_vram_mib"] = run.get("peak_vram_mib")
    m["media_plays"] = [c.get("plays") for c in r.get("media", [])]
    return m


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def _print(obj: Any) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True, default=str))


def cmd_run(args: argparse.Namespace) -> int:
    if args.gpu not in budget.GPU_USD_PER_SECOND:
        raise SystemExit(f"--gpu must be one of {sorted(budget.GPU_USD_PER_SECOND)}")
    if not (60 <= args.max_wall <= MAX_WALL_LIMIT):
        raise SystemExit(f"--max-wall must be between 60 and {MAX_WALL_LIMIT} seconds")
    opts = Options(gpu=args.gpu, max_wall=args.max_wall, delete_volume=args.delete_volume,
                   volume=args.volume, out_dir=Path(args.out))
    if args.dry_run:
        from fake_backend import FakeBackend, FakeClock
        ledger = Ledger(Path(args.ledger) if args.ledger else HERE / "modal-smoke-ledger.dry-run.json")
        clock = FakeClock()
        backend = FakeBackend(clock, scenario=args.scenario)
        payload = preflight_local()
        report = Attempt(backend, ledger, opts, payload, clock=clock, wall=clock,
                         cli_stopper=lambda name: "fake-cli").run()
        report["dry_run"] = True
        report["fake_calls"] = backend.calls
    else:
        require_credentials()
        ledger = Ledger(Path(args.ledger) if args.ledger else None)
        payload = preflight_local()
        plan = attempt_plan(args.gpu)
        print(f"ledger {ledger.path}: total ${ledger.total_usd():.2f}; this attempt's worst case "
              f"${plan.worst_case_usd:.2f}; stop line ${budget.stop_usd():.2f}", file=sys.stderr)
        backend = ModalBackend(args.gpu, args.volume)
        report = Attempt(backend, ledger, opts, payload).run()
    report_path = Path(args.out) / f"{report['attempt_id']}.report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    _print({k: report.get(k) for k in ("attempt_id", "app_name", "app_id", "outcome", "error",
                                       "attempt_estimated_usd", "ledger_total_usd", "stop_usd",
                                       "teardown")} | {"measurements": measurements(report),
                                                       "report": str(report_path)})
    return 0 if report["outcome"] == "pass" else 1


def cmd_ledger(args: argparse.Namespace) -> int:
    ledger = Ledger(Path(args.ledger) if args.ledger else None)
    if args.action == "close":
        if not args.attempt or args.actual_usd is None:
            raise SystemExit("ledger close needs ATTEMPT and --actual-usd (from the Modal dashboard)")
        _print(ledger.close(args.attempt, args.outcome or "closed-by-operator", actual_usd=args.actual_usd))
        return 0
    data = ledger.load()
    plan = attempt_plan(args.gpu)
    total = ledger.total_usd(data)
    _print({"ledger": str(ledger.path), "total_usd": total, "stop_usd": budget.stop_usd(),
            "hard_cap_usd": budget.HARD_CAP_USD, "next_attempt_worst_case_usd": plan.worst_case_usd,
            "next_attempt_allowed": total + plan.worst_case_usd <= budget.stop_usd(),
            "open_attempts": [r["attempt_id"] for r in data["attempts"] if not r.get("closed")],
            "attempts": [{k: r.get(k) for k in ("attempt_id", "gpu", "app_name", "app_id", "outcome",
                                                "estimated_usd", "actual_usd", "reserved_usd", "closed")}
                         for r in data["attempts"]]})
    return 0


def cmd_teardown(args: argparse.Namespace) -> int:
    require_credentials()
    ledger = Ledger(Path(args.ledger) if args.ledger else None)
    names = [args.app] if args.app else [r["app_name"] for r in ledger.load()["attempts"]]
    backend = ModalBackend(DEFAULT_GPU, args.volume)
    result = {}
    for name in names:
        try:
            result[name] = backend.stop_app(name)
        except Exception as exc:  # noqa: BLE001
            result[name] = f"error:{type(exc).__name__}; " + cli_stop(name)
    if args.volume_delete:
        result["volume:" + args.volume] = backend.delete_volume(args.volume)
    _print(result)
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--ledger", help=f"ledger path (default ${budget.LEDGER_ENV} or ./{budget.DEFAULT_LEDGER})")
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="run one attempt")
    r.add_argument("--gpu", default=DEFAULT_GPU)
    r.add_argument("--max-wall", type=float, default=DEFAULT_MAX_WALL, help="hard wall-clock cap, seconds")
    r.add_argument("--delete-volume", action="store_true", help="also delete the model volume at teardown")
    r.add_argument("--volume", default=DEFAULT_VOLUME)
    r.add_argument("--out", default=str(HERE / "out"))
    r.add_argument("--dry-run", action="store_true", help="offline: fake Modal layer, real guard and ledger")
    r.add_argument("--scenario", default="pass", help="dry run only: pass, probe-fail, run-fail, hang, "
                   "deploy-fail, bad-media, interrupt")
    r.set_defaults(func=cmd_run)
    lg = sub.add_parser("ledger", help="show or close ledger rows")
    lg.add_argument("action", nargs="?", default="show", choices=("show", "close"))
    lg.add_argument("attempt", nargs="?")
    lg.add_argument("--actual-usd", type=float)
    lg.add_argument("--outcome")
    lg.add_argument("--gpu", default=DEFAULT_GPU)
    lg.set_defaults(func=cmd_ledger)
    td = sub.add_parser("teardown", help="stop smoke apps by hand (all ledger apps by default)")
    td.add_argument("--app")
    td.add_argument("--volume", default=DEFAULT_VOLUME)
    td.add_argument("--volume-delete", action="store_true", help="also delete the model volume")
    td.set_defaults(func=cmd_teardown)
    args = p.parse_args(argv)
    try:
        return args.func(args)
    except BudgetRefused as exc:
        print(f"budget guard: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
