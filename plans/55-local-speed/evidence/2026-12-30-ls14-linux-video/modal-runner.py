#!/usr/bin/env python3
"""LS-14 Linux GPU live proof: real Astrid + real ComfyUI on one ephemeral Modal T4.

Throwaway runner (NOT product code). It builds an image carrying ComfyUI at the
Plan 55 pin, VibeComfy at the Plan 55 pin, the astrid-agent source at Plan 55's
``release/19/plan-55`` head, and a pinned SD 1.5 checkpoint; boots ComfyUI on one
T4; then drives Astrid's own local-server VibeComfy path
(``production_engine.run_workflow_result_path``) against that server.

The GPU is released when the function returns: ``finally`` kills ComfyUI and
Modal tears the container down on return or on the function timeout.

Run:  omp-modal-python modal-runner.py --out raw/astrid-image.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import modal

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT_SRC = "/tmp/ls14-agent"  # frozen snapshot of astrid-agent release/19/plan-55 @ 81d4f561f

COMFYUI_COMMIT = "6bfaacc67c2103481e5f0c84d75257cd0581d86a"
VIBECOMFY_COMMIT = "2d4d0dd06df01675b69742fc6b64f005eb3ce9b5"
RUNTIME_COMMIT = "acaf46fc6079c2169b248793de328d424eb7ab5e"  # astrid-runtime release/19/plan-55
RUNTIME_SRC = "/home/ec2-user/astrid/wt-ls7a"
MODEL_REPO = "Comfy-Org/stable-diffusion-1.5"
MODEL_FILE = "v1-5-pruned-emaonly-fp16.safetensors"
MODEL_SHA256 = "e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916"
MODEL_URL = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{MODEL_FILE}"

# --- LS-14 video half: Wan 2.1 T2V 1.3B (ComfyUI *core* nodes only; VibeComfy's own
# canonical corpus entry 05_wan_t2v.py records custom_nodes: [] for exactly this triple).
# HF repo revision is pinned and every file is sha256-checked in-image, as for SD 1.5.
WAN_REPO = "Comfy-Org/Wan_2.1_ComfyUI_repackaged"
WAN_REVISION = "ddc3310a3aea914622253a6ef0f14b114ef62f3d"
WAN_DIFFUSION_FILE = "wan2.1_t2v_1.3B_fp16.safetensors"
WAN_DIFFUSION_SHA256 = "be531024cd9018cb5b48c40cfbb6a6191645b1c792eb8bf4f8c1c6e10f924dc5"
WAN_VAE_FILE = "wan_2.1_vae.safetensors"
WAN_VAE_SHA256 = "2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b"
WAN_CLIP_FILE = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
WAN_CLIP_SHA256 = "c3355d30191f1f066b26d93fba017ae9809dce6c627dda5f6a66eaa651204f68"
_WAN_BASE = f"https://huggingface.co/{WAN_REPO}/resolve/{WAN_REVISION}/split_files"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "curl", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install(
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
    .run_commands(
        "git init -q /opt/VibeComfy && cd /opt/VibeComfy && "
        "git remote add origin https://github.com/banodoco/VibeComfy.git && "
        f"git fetch -q --depth 1 origin {VIBECOMFY_COMMIT} && git checkout -q FETCH_HEAD && "
        "git rev-parse HEAD > /opt/vibecomfy-revision.txt",
    )
    .run_commands(
        "git init -q /opt/astrid-runtime && cd /opt/astrid-runtime && "
        "git remote add origin https://github.com/banodoco/astrid-runtime.git && "
        f"git fetch -q --depth 1 origin {RUNTIME_COMMIT} && git checkout -q FETCH_HEAD && "
        "git rev-parse HEAD > /opt/astrid-runtime-revision.txt",
    )
    .add_local_dir(
        AGENT_SRC,
        "/root/astrid-agent",
        copy=True,
        ignore=["**/.venv/**", "**/__pycache__/**", "**/.git/**", "**/*.pyc", "**/*.pyo"],
    )
    .run_commands("pip install -q /root/astrid-agent")
    # copy=True: Modal forbids build steps after add_local_*, and the Wan layers below are
    # build steps (the same constraint the image half recorded).
    .add_local_file(os.path.join(HERE, "run_astrid_image.py"), "/opt/ls14/run_astrid_image.py", copy=True)
    .add_local_file(os.path.join(HERE, "workflow-sd15.json"), "/opt/ls14/workflow-sd15.json", copy=True)
    .run_commands(
        "mkdir -p /opt/ComfyUI/models/diffusion_models /opt/ComfyUI/models/text_encoders "
        "/opt/ComfyUI/models/vae && "
        f"curl -sSL -o /opt/ComfyUI/models/diffusion_models/{WAN_DIFFUSION_FILE} "
        f"{_WAN_BASE}/diffusion_models/{WAN_DIFFUSION_FILE} && "
        f"curl -sSL -o /opt/ComfyUI/models/vae/{WAN_VAE_FILE} {_WAN_BASE}/vae/{WAN_VAE_FILE} && "
        f"curl -sSL -o /opt/ComfyUI/models/text_encoders/{WAN_CLIP_FILE} "
        f"{_WAN_BASE}/text_encoders/{WAN_CLIP_FILE} && "
        f"cd / && printf '%s\\n' "
        f"'{WAN_DIFFUSION_SHA256}  /opt/ComfyUI/models/diffusion_models/{WAN_DIFFUSION_FILE}' "
        f"'{WAN_VAE_SHA256}  /opt/ComfyUI/models/vae/{WAN_VAE_FILE}' "
        f"'{WAN_CLIP_SHA256}  /opt/ComfyUI/models/text_encoders/{WAN_CLIP_FILE}' | sha256sum -c -",
    )
    .add_local_file(os.path.join(HERE, "run_astrid_video.py"), "/opt/ls14/run_astrid_video.py", copy=True)
    .add_local_file(os.path.join(HERE, "workflow-wan21-t2v.json"), "/opt/ls14/workflow-wan21-t2v.json", copy=True)
)

app = modal.App("ls14-linux-gpu")


@app.function(image=image, timeout=900, cpu=2.0)
def preflight() -> str:
    """CPU-only: build the image and prove the real Astrid import inside it."""
    import subprocess
    import traceback
    from pathlib import Path

    report: dict = {}
    try:
        import astrid  # noqa: F401
        report["astrid_module"] = Path(astrid.__file__).as_posix()
        probe = subprocess.run(
            [sys.executable, "-c",
             "from astrid.packs.vibecomfy import production_engine, local_server_engine;"
             "import vibecomfy;print('astrid-path-import-ok', production_engine.__file__)"],
            capture_output=True, text=True,
            env={**os.environ,
                 "PYTHONPATH": "/opt/VibeComfy:/opt/astrid-runtime",
                 "ASTRID_INTERNAL_INVOCATION": "1", "VIBECOMFY_HEADLESS": "1"},
        )
        report["probe_rc"] = probe.returncode
        report["probe_stdout"] = probe.stdout.strip()
        report["probe_stderr_tail"] = probe.stderr.strip().splitlines()[-20:]
        report["comfyui_revision"] = Path("/opt/comfyui-revision.txt").read_text().strip()
        report["vibecomfy_revision"] = Path("/opt/vibecomfy-revision.txt").read_text().strip()
    except BaseException:  # noqa: BLE001
        report["error"] = traceback.format_exc()
    text = json.dumps(report, indent=2)
    print(text, flush=True)
    return text


def _run_container_job(workflow_path: str, driver_path: str, calls: int, out_dir: str,
                       job_timeout: float) -> str:
    """Boot ComfyUI on this container's GPU and drive Astrid's product path on one workflow."""
    import signal
    import subprocess
    import time
    import urllib.error
    import urllib.request
    from pathlib import Path

    comfy_log = Path("/tmp/comfyui.log")
    proc = subprocess.Popen(
        [sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188"],
        cwd="/opt/ComfyUI",
        stdout=comfy_log.open("wb"),
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    result: dict = {"kind": "ls14-modal-run"}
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
        result["workflow"] = workflow_path
        result["calls"] = calls
        result["boot_ms"] = (time.perf_counter() - boot_started) * 1000.0
        result["gpu"] = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, check=False,
        ).stdout.strip()
        result["comfyui_revision"] = Path("/opt/comfyui-revision.txt").read_text().strip()
        result["vibecomfy_revision"] = Path("/opt/vibecomfy-revision.txt").read_text().strip()

        if ready:
            env = {
                **os.environ,
                "PYTHONPATH": "/opt/VibeComfy:/opt/astrid-runtime",
                "ASTRID_INTERNAL_INVOCATION": "1",
                "VIBECOMFY_HEADLESS": "1",
                "COMFY_URL": "http://127.0.0.1:8188",
                "COMFY_OUTPUT_DIR": "/opt/ComfyUI/output",
                "WORKFLOW_PATH": workflow_path,
                "OUT_DIR": out_dir,
                "CALLS": str(calls),
            }
            started = time.perf_counter()
            try:
                run = subprocess.run(
                    [sys.executable, driver_path],
                    capture_output=True, text=True, timeout=job_timeout, env=env,
                )
                result["astrid_ms"] = (time.perf_counter() - started) * 1000.0
                result["astrid_returncode"] = run.returncode
                result["astrid_stdout"] = run.stdout
                result["astrid_stderr_tail"] = run.stderr.splitlines()[-40:]
            except subprocess.TimeoutExpired as exc:
                # Honest partial: never fabricate numbers, record the box that was hit and
                # whatever the driver had already written to stdout (its JSON prints once, at
                # the end, so this is usually empty) plus ComfyUI's own log in `finally`.
                result["astrid_timeout"] = True
                result["astrid_timeout_s"] = job_timeout
                result["astrid_ms"] = (time.perf_counter() - started) * 1000.0
                result["astrid_returncode"] = None
                out = exc.stdout or ""
                result["astrid_stdout"] = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
                result["astrid_stderr_tail"] = []
    finally:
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
            result["comfyui_log_tail"] = comfy_log.read_text(errors="replace").splitlines()[-30:]
    return json.dumps(result)


@app.function(image=image, gpu="T4", cpu=4.0, memory=16384, timeout=1200, retries=0, max_containers=1)
def measure(job_timeout: float = 600.0) -> str:
    """The recorded SD 1.5 image measurement (unchanged)."""
    return _run_container_job(
        "/opt/ls14/workflow-sd15.json", "/opt/ls14/run_astrid_image.py", 3,
        "/tmp/ls14-attempt/outputs", job_timeout,
    )


@app.function(image=image, gpu="T4", cpu=4.0, memory=16384, timeout=3900, retries=0, max_containers=1)
def measure_video(job_timeout: float = 3300.0) -> str:
    """LS-14 video half: Wan 2.1 T2V 1.3B through the same product entry point.

    832x480, 33 frames, 30 steps on a T4 is minutes per call (plus a ~9 GB first-call model
    load), so the box must be far above the 600 s that killed the first detached attempt.
    """
    return _run_container_job(
        "/opt/ls14/workflow-wan21-t2v.json", "/opt/ls14/run_astrid_video.py", 2,
        "/tmp/ls14-video-attempt/outputs", job_timeout,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="-")
    ap.add_argument("--job-timeout", type=float, default=600.0)
    ap.add_argument("--preflight-only", action="store_true")
    ap.add_argument("--video", action="store_true", help="run the Wan 2.1 T2V 1.3B video job")
    args = ap.parse_args()

    with app.run():
        if args.preflight_only:
            print(preflight.remote())
            raise SystemExit(0)
        if args.video:
            payload = json.loads(measure_video.remote(args.job_timeout))
        else:
            payload = json.loads(measure.remote(args.job_timeout))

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
            "astrid_returncode": payload.get("astrid_returncode"),
            "gpu": payload.get("gpu"),
        }, indent=2))
