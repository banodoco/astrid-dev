"""Offline stand-in for the Modal layer, used by `smoke.py run --dry-run` and the tests.

It never imports modal and never opens a socket. Time is simulated with a fake
clock so a full attempt (build, probe, download, run) costs milliseconds, while
the budget guard and ledger see realistic durations.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any

# Simulated seconds for each stage (roughly the expected live values).
DURATIONS = {"deploy": 900.0, "gpu_probe": 90.0, "download_models": 900.0, "run_h3": 600.0}


class FakeClock:
    def __init__(self, start: float = 1_000_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeCall:
    def __init__(self, fn: str, args: tuple[Any, ...]) -> None:
        self.fn, self.args = fn, args
        self.object_id = "fc-fake-" + uuid.uuid4().hex[:12]


def tiny_av_mp4() -> bytes:
    """A real 1 s H.264 + AAC clip, so the dry run exercises the media check."""
    if shutil.which("ffmpeg") is None:
        return b""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "fake.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "testsrc2=size=256x144:rate=24:duration=1", "-f", "lavfi", "-i",
                        "sine=frequency=440:sample_rate=48000:duration=1", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)],
                       check=True, timeout=60)
        return out.read_bytes()


class FakeBackend:
    def __init__(self, clock: FakeClock, scenario: str = "pass",
                 durations: dict[str, float] | None = None) -> None:
        self.clock, self.scenario = clock, scenario
        self.durations = dict(DURATIONS, **(durations or {}))
        self.calls: list[dict[str, Any]] = []
        self.stopped: list[str] = []
        self.cancelled: list[str] = []
        self.deleted_volumes: list[str] = []
        self.deployed: list[str] = []

    def _log(self, op: str, **kw: Any) -> None:
        self.calls.append({"op": op, **kw})

    def deploy(self, app_name: str) -> str:
        self._log("deploy", app=app_name)
        self.clock.advance(self.durations["deploy"])
        if self.scenario == "deploy-fail":
            raise RuntimeError("fake image build failure")
        self.deployed.append(app_name)
        return "ap-fake-" + uuid.uuid4().hex[:10]

    def spawn(self, fn: str, *args: Any) -> FakeCall:
        call = FakeCall(fn, args)
        self._log("spawn", fn=fn, call=call.object_id)
        return call

    def wait(self, call: FakeCall, timeout: float) -> Any:
        self._log("wait", fn=call.fn, call=call.object_id, timeout=timeout)
        duration = self.durations[call.fn]
        if self.scenario == "hang" and call.fn == "run_h3":
            duration = 10 * timeout + 1
        if self.scenario == "interrupt" and call.fn == "download_models":
            self.clock.advance(30)
            raise KeyboardInterrupt("fake signal")
        if duration > timeout:
            self.clock.advance(timeout)
            raise TimeoutError(f"fake {call.fn} exceeded {timeout:.0f} s")
        self.clock.advance(duration)
        spawned_at = call.args[0]
        base = {"cold_start_seconds": 35.0, "function_started_at": spawned_at + 35.0,
                "seconds": duration - 35.0}
        if call.fn == "gpu_probe":
            ok = self.scenario != "probe-fail"
            return base | {"ok": ok, "nvidia_smi": {"name": "NVIDIA L40S", "driver": "620.70.10",
                                                    "memory_total_mib": 46068, "memory_used_mib": 0},
                           "torch": "2.10.0+cu130", "torch_cuda": "13.0", "cuda_available": ok,
                           "capability": [8, 9], "matmul_ok": ok, "comfy_kitchen": True}
        if call.fn == "download_models":
            return base | {"files": [{"dest": "fake", "bytes": 1, "cached": False, "seconds": 1.0}],
                           "total_bytes": 55440353160}
        if call.fn == "run_h3":
            if self.scenario == "run-fail":
                return base | {"ok": False, "error": "RuntimeError('fake prompt failure')", "outputs": [],
                               "nvidia_smi": {"name": "NVIDIA L40S"}}
            data = b"not a video" if self.scenario == "bad-media" else tiny_av_mp4()
            return base | {"ok": True, "comfy_start_seconds": 40.0, "prompt_seconds": 300.0,
                           "peak_vram_mib": 40000, "nvidia_smi": {"name": "NVIDIA L40S"},
                           "outputs": [{"name": "masked_av_extension_00001.mp4", "bytes": data,
                                        "sha256": hashlib.sha256(data).hexdigest()}]}
        raise AssertionError(call.fn)

    def cancel(self, call: FakeCall) -> None:
        self._log("cancel", call=call.object_id)
        self.cancelled.append(call.object_id)

    def stop_app(self, app_name: str) -> str:
        self._log("stop_app", app=app_name)
        self.stopped.append(app_name)
        return "stopped"

    def delete_volume(self, name: str) -> str:
        self._log("delete_volume", volume=name)
        self.deleted_volumes.append(name)
        return "deleted"
