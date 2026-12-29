#!/usr/bin/env python3
"""LS-1 warm-model Linux floor: stand up real ComfyUI on one ephemeral Modal T4.

Throwaway runner (NOT product code). It builds an image with ComfyUI at a pinned
commit and a pinned SD 1.5 checkpoint, boots ComfyUI on one T4, warms the model,
runs the throwaway resident script (resident.py) inside the same container, and
returns its raw JSONL plus the model/GPU/revision provenance.

Run:  omp-modal-python modal-runner.py --runs 20 --out raw/run1.json
The GPU is released when the function returns; the finally block kills ComfyUI
and Modal tears the container down on return or timeout, whichever comes first.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import modal

HERE = os.path.dirname(os.path.abspath(__file__))

COMFYUI_COMMIT = "6bfaacc67c2103481e5f0c84d75257cd0581d86a"  # Plan 133 M7's ComfyUI pin
MODEL_REPO = "Comfy-Org/stable-diffusion-1.5"
MODEL_FILE = "v1-5-pruned-emaonly-fp16.safetensors"
MODEL_SHA256 = "e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916"
MODEL_URL = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{MODEL_FILE}"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "curl", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install(
        # ComfyUI 6bfaacc6's comfy_kitchen needs PEP 585 (list[int]) custom-op
        # schema inference; torch >= 2.7 normalises via typing.get_origin.
        # cu126 keeps sm_75 cubins, so a T4 runs it (checked in libtorch_cuda.so).
        "torch==2.9.1",
        "torchvision==0.24.1",
        "torchaudio==2.9.1",
        index_url="https://download.pytorch.org/whl/cu126",
    )
    .run_commands(
        "git init -q /opt/ComfyUI && cd /opt/ComfyUI && "
        "git remote add origin https://github.com/comfyanonymous/ComfyUI && "
        f"git fetch -q --depth 1 origin {COMFYUI_COMMIT} && git checkout -q FETCH_HEAD && "
        "git rev-parse HEAD > /opt/comfyui-revision.txt",
        "cd /opt/ComfyUI && pip install -q -r requirements.txt && pip install -q websocket-client",
        "mkdir -p /opt/ComfyUI/models/checkpoints",
        f"curl -sSL -o /opt/ComfyUI/models/checkpoints/{MODEL_FILE} {MODEL_URL}",
        f"cd / && echo '{MODEL_SHA256}  /opt/ComfyUI/models/checkpoints/{MODEL_FILE}' | sha256sum -c -",
    )
    .add_local_file(os.path.join(HERE, "resident.py"), "/opt/ls1/resident.py")
    .add_local_file(os.path.join(HERE, "prompt.json"), "/opt/ls1/prompt.json")
    .add_local_file(os.path.join(HERE, "comfy-nogc.py"), "/opt/ls1/comfy-nogc.py")
)

app = modal.App("ls1-warm-model-linux")


@app.function(image=image, timeout=900, cpu=2.0)
def preflight() -> str:
    """CPU-only: build the image and prove it without spending any GPU time."""
    import hashlib
    import subprocess
    import traceback
    from pathlib import Path

    def sha256(path: str) -> str:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()

    report: dict = {}
    try:
        import torch

        report["torch"] = str(torch.__version__)
        report["cuda_build"] = str(torch.version.cuda)
        report["comfyui_revision"] = Path("/opt/comfyui-revision.txt").read_text().strip()
        report["main_py_present"] = Path("/opt/ComfyUI/main.py").is_file()
        report["model_bytes"] = os.path.getsize(f"/opt/ComfyUI/models/checkpoints/{MODEL_FILE}")
        report["model_sha256"] = sha256(f"/opt/ComfyUI/models/checkpoints/{MODEL_FILE}")
        report["expected_sha256"] = MODEL_SHA256
        report["websocket_client"] = subprocess.run(
            [sys.executable, "-c", "import websocket; print(websocket.__version__)"],
            capture_output=True, text=True,
        ).stdout.strip()
        probe = subprocess.run(
            [sys.executable, "-c", "import comfy.utils; print('imported-comfy-utils')"],
            cwd="/opt/ComfyUI", capture_output=True, text=True,
        )
        report["comfyui_import_rc"] = probe.returncode
        report["comfyui_import_stdout"] = probe.stdout.strip()
        report["comfyui_import_stderr_tail"] = probe.stderr.strip().splitlines()[-12:]
    except BaseException:  # noqa: BLE001  - report, never pickle an exception across
        report["error"] = traceback.format_exc()
    text = json.dumps(report, indent=2)
    print(text, flush=True)
    return text


@app.function(
    image=image,
    gpu="T4",
    cpu=4.0,
    memory=8192,
    timeout=1500,
    retries=0,
    max_containers=1,
)
def measure(runs: int, warmup: int, job_timeout: float, variant: str = "real") -> str:
    import signal
    import subprocess
    import time
    import urllib.error
    import urllib.request
    from pathlib import Path

    comfy_log = Path("/tmp/comfyui.log")
    server_cmd = (
        [sys.executable, "/opt/ls1/comfy-nogc.py"]
        if variant == "nogc"
        else [sys.executable, "main.py"]
    )
    proc = subprocess.Popen(
        [*server_cmd, "--listen", "127.0.0.1", "--port", "8188"],
        cwd="/opt/ComfyUI",
        stdout=comfy_log.open("wb"),
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    result: dict = {"kind": "modal-run", "server_variant": variant}
    try:
        def get(path: str) -> bytes:
            with urllib.request.urlopen(f"http://127.0.0.1:8188{path}", timeout=10) as resp:
                return resp.read()

        boot_started = time.perf_counter()
        ready = False
        deadline = time.time() + 420
        while time.time() < deadline:
            if proc.poll() is not None:
                result["boot_error"] = f"ComfyUI exited during boot with {proc.returncode}"
                break
            try:
                info = json.loads(get("/object_info"))
                if "KSampler" in info:
                    ready = True
                    result["object_info_classes"] = len(info)
                    break
            except (urllib.error.URLError, OSError, ValueError):
                time.sleep(0.5)
        result["server_ready"] = ready
        result["boot_ms"] = (time.perf_counter() - boot_started) * 1000.0
        if not ready:
            result.setdefault("boot_error", "ComfyUI did not serve /object_info with KSampler in 420 s")

        result["gpu"] = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        result["comfyui_revision"] = Path("/opt/comfyui-revision.txt").read_text().strip()

        if ready:
            started = time.perf_counter()
            run = subprocess.run(
                [sys.executable, "/opt/ls1/resident.py", "--runs", str(runs),
                 "--warmup", str(warmup), "--job-timeout", str(job_timeout)],
                capture_output=True, text=True, timeout=job_timeout * (runs + warmup + 2),
            )
            result["resident_ms"] = (time.perf_counter() - started) * 1000.0
            result["resident_returncode"] = run.returncode
            result["resident_stdout"] = [ln for ln in run.stdout.splitlines() if ln.strip()]
            result["resident_stderr_tail"] = run.stderr.splitlines()[-40:]
            print("\n".join(result["resident_stdout"]), flush=True)
    finally:
        # Release the GPU in every path: stop ComfyUI, then Modal drops the container.
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                proc.wait(timeout=10)
        except ProcessLookupError:
            pass
        finally:
            result["comfyui_exit"] = proc.returncode
            tail = comfy_log.read_text(errors="replace").splitlines()
            result["comfyui_log_tail"] = tail[-40:]
    # Return JSON text: never pickle container objects across the boundary.
    return json.dumps(result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--job-timeout", type=float, default=300.0)
    ap.add_argument("--out", default="-")
    ap.add_argument("--preflight-only", action="store_true")
    ap.add_argument("--variant", default="real", choices=["real", "nogc"],
                    help="real = unmodified ComfyUI; nogc = diagnostic A/B")
    args = ap.parse_args()

    with app.run():
        if args.preflight_only:
            print(preflight.remote())
            raise SystemExit(0)
        payload = json.loads(
            measure.remote(args.runs, args.warmup, args.job_timeout, args.variant)
        )

    text = json.dumps(payload, indent=2)
    if args.out == "-":
        print(text)
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        print(json.dumps({
            "wrote": args.out,
            "server_ready": payload.get("server_ready"),
            "resident_returncode": payload.get("resident_returncode"),
            "comfyui_revision": payload.get("comfyui_revision"),
            "gpu": payload.get("gpu"),
    }, indent=2))
