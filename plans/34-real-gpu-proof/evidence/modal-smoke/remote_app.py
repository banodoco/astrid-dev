"""Modal app for the Plan 133 smoke test: image, model volume and three functions.

Imported only by the live path of smoke.py (never by the dry run or the tests),
and by Modal inside the containers. It imports nothing but the standard library
and `modal`, and it reads no credentials: the Modal client in the local process
authenticates from MODAL_TOKEN_ID / MODAL_TOKEN_SECRET on its own.

Image: Debian slim + Python 3.12, the RunPod comfy lock of astrid-agent
release/18/main (requirements.linux-cu130.lock, sha256 e6e9f858..., minus three
source-only packages H3 does not use, see filter_lock.py), ComfyUI and the two
custom nodes the H3 graph needs at the commits in packs/runpod/pins.json, and
the Plan 133 M2 worker bundle (transfer.py + worker.py at bedc02ee3).

Functions (every one has a hard `timeout=`, `retries=0`, one container max):
  gpu_probe       GPU, ~1 min: driver, CUDA, torch, comfy_kitchen. Fails fast
                  before any 55 GB download if the host cannot run cu130 wheels.
  download_models CPU only: the five pinned H3 files from Hugging Face into the
                  model volume, each checked against the lock's size and SHA-256.
  run_h3          GPU: ComfyUI at the pinned commit inside an M2 isolated job
                  directory, the approved bound H3 prompt, returns the media.
"""
from __future__ import annotations

import os
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor"

GPU = os.environ.get("MODAL_SMOKE_GPU", "L40S")
VOLUME_NAME = os.environ.get("MODAL_SMOKE_VOLUME", "astrid-p133-smoke-models")

# Hard per-function limits (seconds). smoke.py prices its worst case from these.
STARTUP_TIMEOUT = 420
PROBE_TIMEOUT = 300
DOWNLOAD_STARTUP_TIMEOUT = 300
DOWNLOAD_TIMEOUT = 2700
RUN_TIMEOUT = 1800
SCALEDOWN_WINDOW = 10
PROBE_RESOURCES = {"cpu": 2.0, "memory_mib": 8192}
DOWNLOAD_RESOURCES = {"cpu": 4.0, "memory_mib": 8192}
RUN_RESOURCES = {"cpu": 8.0, "memory_mib": 98304}

MODELS_ROOT = "/models"
JOBS_ROOT = "/jobs"
COMFY_ROOT = "/opt/ComfyUI"
M2_ROOT = "/opt/m2"

SOURCES = {  # packs/runpod/pins.json at astrid-agent release/18/main
    "comfyui": ("https://github.com/Comfy-Org/ComfyUI.git",
                "6bfaacc67c2103481e5f0c84d75257cd0581d86a", COMFY_ROOT),
    "h3-motion-context": ("https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef.git",
                          "361624fb406b63eb6694442eac6c895fc1533a70",
                          COMFY_ROOT + "/custom_nodes/ComfyUI-H3-Motion-Context-MultiRef"),
    "videohelpersuite": ("https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git",
                         "4ee72c065db22c9d96c2427954dc69e7b908444b",
                         COMFY_ROOT + "/custom_nodes/ComfyUI-VideoHelperSuite"),
}

# The five files the bound H3 prompt loads (packs/runpod/models.lock.json).
MODELS = (
    ("Comfy-Org/MiniMax-H3", "e5eb578a89295337b8ff433a035929ce0279e0b6",
     "diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors",
     "diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors", 20970379616,
     "9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779"),
    ("Comfy-Org/MiniMax-H3", "e5eb578a89295337b8ff433a035929ce0279e0b6",
     "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
     "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors", 27141342152,
     "bc2ced0fbea64757fa9acddccfc0b3f4819d1dcf1da6c124d690d368be283923"),
    ("Comfy-Org/MiniMax-H3", "e5eb578a89295337b8ff433a035929ce0279e0b6",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors",
     "vae/minimax_h3_video_vae_int8_convrot.safetensors", 2811065184,
     "52a2c8c73583c86e4f41cdcce3a6ad0ea562987bc0bf3d60a0cef5f5c8e60c0e"),
    ("Comfy-Org/MiniMax-H3", "e5eb578a89295337b8ff433a035929ce0279e0b6",
     "vae/minimax_h3_audio_vae_fp32.safetensors",
     "vae/minimax_h3_audio_vae_fp32.safetensors", 605254808,
     "8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48"),
    ("Pika-Labs/Pika-H3-Flex-Turbo-LoRA", "dcacd93a50f714ba1cd61c7ca2cc5f65e9a1ec60",
     "pika_h3_flex_turbo_8step_hd_ref2va.safetensors",
     "loras/pika_h3_flex_turbo_8step_hd_ref2va.safetensors", 3912311400,
     "dfe46d972408d1094053ff1f30c720bf16176ec334962009767ab0fff29e6de2"),
)
MODEL_BYTES = sum(m[4] for m in MODELS)

COMFY_ARGS = ["--listen", "127.0.0.1", "--port", "8188", "--use-ck-attention",
              "--disable-comfy-compiler", "--disable-auto-launch", "--disable-api-nodes",
              "--database-url", "sqlite:///:memory:"]


def _fetch_at(url: str, sha: str, dest: str) -> str:
    return (f"git init -q {dest} && git -C {dest} fetch -q --depth=1 {url} {sha} && "
            f"git -C {dest} checkout -q --detach FETCH_HEAD && "
            f"test \"$(git -C {dest} rev-parse HEAD)\" = {sha}")


image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "ffmpeg", "ca-certificates")
    .pip_install("uv==0.11.32")
    .add_local_file(VENDOR / "requirements.smoke.lock", "/opt/smoke/requirements.smoke.lock", copy=True)
    .run_commands(
        "uv pip install --system --break-system-packages --no-deps --require-hashes "
        "--python \"$(command -v python)\" -r /opt/smoke/requirements.smoke.lock")
    .run_commands(*[_fetch_at(url, sha, dest) for url, sha, dest in SOURCES.values()])
    .add_local_dir(VENDOR / "m2", M2_ROOT, copy=True)
    .env({"MODAL_SMOKE_GPU": GPU, "MODAL_SMOKE_VOLUME": VOLUME_NAME, "VIBECOMFY_HEADLESS": "1",
          "HF_HUB_DISABLE_TELEMETRY": "1", "PYTHONUNBUFFERED": "1"})
)

volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
app = modal.App("astrid-p133-smoke", image=image)


def _nvidia_smi() -> dict:
    import subprocess
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,memory.used",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=30)
        name, driver, total, used = [x.strip() for x in out.stdout.strip().splitlines()[0].split(",")]
        return {"name": name, "driver": driver, "memory_total_mib": int(total), "memory_used_mib": int(used)}
    except Exception as exc:  # noqa: BLE001 - recorded, not raised
        return {"error": repr(exc)[:300]}


@app.function(gpu=GPU, cpu=PROBE_RESOURCES["cpu"], memory=PROBE_RESOURCES["memory_mib"],
              timeout=PROBE_TIMEOUT, startup_timeout=STARTUP_TIMEOUT, retries=0,
              max_containers=1, scaledown_window=SCALEDOWN_WINDOW)
def gpu_probe(spawned_at: float) -> dict:
    import time
    started = time.time()
    result = {"function_started_at": started, "spawned_at": spawned_at,
              "cold_start_seconds": round(started - spawned_at, 3), "nvidia_smi": _nvidia_smi()}
    try:
        import torch
        result["torch"] = torch.__version__
        result["torch_cuda"] = torch.version.cuda
        result["cuda_available"] = bool(torch.cuda.is_available())
        if result["cuda_available"]:
            result["device"] = torch.cuda.get_device_name(0)
            result["capability"] = list(torch.cuda.get_device_capability(0))
            x = torch.randn(1024, 1024, device="cuda", dtype=torch.bfloat16)
            torch.cuda.synchronize()
            result["matmul_ok"] = bool(torch.isfinite((x @ x).float().sum()).item())
        import comfy_kitchen  # noqa: F401
        result["comfy_kitchen"] = True
    except Exception as exc:  # noqa: BLE001
        result["error"] = repr(exc)[:500]
    result["ok"] = bool(result.get("cuda_available") and result.get("matmul_ok")
                        and result.get("comfy_kitchen"))
    result["seconds"] = round(time.time() - started, 3)
    return result


@app.function(cpu=DOWNLOAD_RESOURCES["cpu"], memory=DOWNLOAD_RESOURCES["memory_mib"],
              timeout=DOWNLOAD_TIMEOUT, startup_timeout=DOWNLOAD_STARTUP_TIMEOUT, retries=0,
              max_containers=1, scaledown_window=SCALEDOWN_WINDOW, volumes={MODELS_ROOT: volume})
def download_models(spawned_at: float) -> dict:
    """Fetch each pinned file once; verify size and SHA-256 before it becomes visible."""
    import hashlib
    import shutil
    import time

    from huggingface_hub import hf_hub_download

    started = time.time()
    root = Path(MODELS_ROOT)
    partial_root = root / ".partial"
    files = []
    for repo, revision, path, dest, size, digest in MODELS:
        t0 = time.time()
        final = root / dest
        marker = final.with_name(final.name + ".sha256")
        if final.is_file() and final.stat().st_size == size and marker.is_file() \
                and marker.read_text().strip() == digest:
            files.append({"dest": dest, "bytes": size, "cached": True, "seconds": 0.0})
            continue
        shutil.rmtree(partial_root, ignore_errors=True)
        partial_root.mkdir(parents=True, exist_ok=True)
        local = Path(hf_hub_download(repo, path, revision=revision, local_dir=str(partial_root)))
        t_dl = time.time() - t0
        h = hashlib.sha256()
        with local.open("rb") as fh:
            for chunk in iter(lambda: fh.read(16 * 1024 * 1024), b""):
                h.update(chunk)
        got_size = local.stat().st_size
        if got_size != size or h.hexdigest() != digest:
            shutil.rmtree(partial_root, ignore_errors=True)
            raise RuntimeError(f"{dest}: size/digest mismatch (got {got_size} bytes)")
        final.parent.mkdir(parents=True, exist_ok=True)
        os.replace(local, final)
        marker.write_text(digest + "\n")
        shutil.rmtree(partial_root, ignore_errors=True)
        volume.commit()
        files.append({"dest": dest, "bytes": size, "cached": False,
                      "download_seconds": round(t_dl, 3), "seconds": round(time.time() - t0, 3)})
    return {"function_started_at": started, "cold_start_seconds": round(started - spawned_at, 3),
            "seconds": round(time.time() - started, 3), "files": files, "total_bytes": MODEL_BYTES}


@app.function(gpu=GPU, cpu=RUN_RESOURCES["cpu"], memory=RUN_RESOURCES["memory_mib"],
              timeout=RUN_TIMEOUT, startup_timeout=STARTUP_TIMEOUT, retries=0, max_containers=1,
              scaledown_window=SCALEDOWN_WINDOW, volumes={MODELS_ROOT: volume.with_mount_options(read_only=True)})
def run_h3(spawned_at: float, job_id: str, prompt_text: str, source_name: str,
           source_bytes: bytes, expected: dict) -> dict:
    """Run the approved bound H3 prompt once, inside an M2 isolated job directory."""
    import hashlib
    import json
    import shutil
    import subprocess
    import sys
    import threading
    import time
    import urllib.error
    import urllib.request
    import uuid

    started = time.time()
    deadline = started + RUN_TIMEOUT - 90  # leave time to return what we have
    report: dict = {"function_started_at": started, "cold_start_seconds": round(started - spawned_at, 3),
                    "nvidia_smi": _nvidia_smi()}

    # 1. The payload is the approved one.
    if hashlib.sha256(prompt_text.encode()).hexdigest() != expected["prompt_sha256"]:
        raise RuntimeError("prompt digest mismatch; refusing to run")
    if hashlib.sha256(source_bytes).hexdigest() != expected["source_sha256"]:
        raise RuntimeError("source digest mismatch; refusing to run")
    prompt = json.loads(prompt_text)

    # 2. The M2 worker bundle in the image matches its manifest.
    sys.path.insert(0, M2_ROOT)
    from astrid.packs.cloud_tools import worker as m2  # type: ignore[import-not-found]
    bundle_root = Path(M2_ROOT) / "astrid/packs/cloud_tools"
    manifest = m2.load_worker_manifest(bundle_root / "worker-manifest.json")
    m2.verify_worker_bundle(bundle_root, manifest, allow_extra=True)
    report["m2_bundle"] = {e.path: e.sha256 for e in manifest.files.entries}

    # 3. The model cache holds every file (size + verified marker; full hash was done on download).
    for _repo, _rev, _path, dest, size, digest in MODELS:
        f = Path(MODELS_ROOT) / dest
        marker = f.with_name(f.name + ".sha256")
        if not f.is_file() or f.stat().st_size != size or not marker.is_file() \
                or marker.read_text().strip() != digest:
            raise RuntimeError(f"model cache is missing or unverified: {dest}")

    peak = {"vram_mib": 0}
    stop_sampling = threading.Event()

    def sample_vram() -> None:
        while not stop_sampling.wait(2.0):
            used = _nvidia_smi().get("memory_used_mib")
            if isinstance(used, int):
                peak["vram_mib"] = max(peak["vram_mib"], used)

    def work(staging: Path, job_dir: Path) -> None:
        inp, out, tmp, user = (job_dir / n for n in ("input", "comfy-output", "temp", "user"))
        for d in (inp, out, tmp, user):
            d.mkdir(parents=True, exist_ok=True)
        (inp / source_name).write_bytes(source_bytes)
        log_path = job_dir / "comfy.log"
        cmd = [sys.executable, "main.py", *COMFY_ARGS, "--models-directory", MODELS_ROOT,
               "--input-directory", str(inp), "--output-directory", str(out),
               "--temp-directory", str(tmp), "--user-directory", str(user)]
        t0 = time.time()
        with log_path.open("wb") as log:
            proc = subprocess.Popen(cmd, cwd=COMFY_ROOT, stdout=log, stderr=subprocess.STDOUT)
            sampler = threading.Thread(target=sample_vram, daemon=True)
            sampler.start()
            try:
                base = "http://127.0.0.1:8188"

                def get(path: str):
                    with urllib.request.urlopen(base + path, timeout=30) as r:
                        return json.loads(r.read())

                while True:  # health, as the recipe: /system_stats within 180 s
                    if proc.poll() is not None:
                        raise RuntimeError(f"ComfyUI exited with {proc.returncode} during start")
                    try:
                        get("/system_stats")
                        break
                    except Exception:  # noqa: BLE001
                        if time.time() - t0 > 180:
                            raise RuntimeError("ComfyUI did not become healthy in 180 s")
                        time.sleep(1)
                report["comfy_start_seconds"] = round(time.time() - t0, 3)
                info = get("/object_info")
                missing = sorted({n["class_type"] for n in prompt.values()} - set(info))
                if missing:
                    raise RuntimeError(f"ComfyUI lacks node classes: {missing}")
                body = json.dumps({"prompt": prompt, "client_id": uuid.uuid4().hex}).encode()
                req = urllib.request.Request(base + "/prompt", data=body,
                                             headers={"Content-Type": "application/json"})
                t1 = time.time()
                try:
                    with urllib.request.urlopen(req, timeout=60) as r:
                        queued = json.loads(r.read())
                except urllib.error.HTTPError as exc:
                    raise RuntimeError(f"prompt refused: {exc.read()[:2000]!r}") from exc
                prompt_id = queued["prompt_id"]
                report["prompt_id"] = prompt_id
                while True:
                    if proc.poll() is not None:
                        raise RuntimeError(f"ComfyUI exited with {proc.returncode} during the prompt")
                    if time.time() > deadline:
                        raise RuntimeError("prompt did not finish before the function deadline")
                    entry = get(f"/history/{prompt_id}").get(prompt_id)
                    if entry:  # ComfyUI adds a history entry only once the prompt has ended
                        break
                    time.sleep(2)
                status = entry.get("status") or {}
                report["prompt_seconds"] = round(time.time() - t1, 3)
                report["prompt_status"] = {k: status.get(k) for k in ("status_str", "completed")}
                report["prompt_messages"] = json.dumps(status.get("messages"), default=str)[:6000]
                if not (status.get("completed") and status.get("status_str") == "success"):
                    raise RuntimeError(f"prompt failed: {report['prompt_messages'][:3000]}")
            finally:
                stop_sampling.set()
                proc.terminate()
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                report["comfy_log_tail"] = log_path.read_text(errors="replace").splitlines()[-200:]
        produced = sorted(p for p in out.rglob("*") if p.suffix.lower() in (".mp4", ".mkv", ".mov", ".webm"))
        if not produced:
            raise RuntimeError("the prompt finished but wrote no video file")
        for p in produced:
            shutil.copyfile(p, staging / p.name)

    job_paths = m2.plan_job_paths(Path(JOBS_ROOT), Path(MODELS_ROOT), job_id)
    outputs = []
    try:
        output_dir = m2.run_job(job_paths, work)
        total = 0
        for p in sorted(output_dir.iterdir()):
            data = p.read_bytes()
            total += len(data)
            if total > 400 * 1024 * 1024:
                raise RuntimeError("outputs exceed the 400 MiB return bound")
            outputs.append({"name": p.name, "bytes": data, "sha256": hashlib.sha256(data).hexdigest()})
        report["ok"] = True
    except Exception as exc:  # noqa: BLE001 - returned so the client records it with the timings
        report["ok"] = False
        report["error"] = repr(exc)[:4000]
    report["outputs"] = outputs
    report["peak_vram_mib"] = peak["vram_mib"]
    report["seconds"] = round(time.time() - started, 3)
    return report
