#!/usr/bin/env python3
"""LS-1 step (b), Linux: real Runtime create/claim/settle + real output storage over a real
ComfyUI, on one ephemeral Modal T4.

Throwaway measurement runner, NOT product code. Builds one image carrying the Plan 55 pins,
boots ComfyUI on one T4, then runs the in-container driver (``driver.py``) which drives the
*product* Runtime daemon + GenericPackHost + generated caller client, and times create /
claim / settle / storage / fetch+hash separately. The GPU is released when the function
returns; ``finally`` kills ComfyUI and Modal tears the container down on return or timeout.

Run:  setsid nohup omp-modal-python modal-runner.py --facet image --out - > run-image.log 2>&1 &

``--jobs-per-cell N`` sets how many warm jobs each cell runs (default image 20, video 2);
the driver reports one row per job plus median / slowest-in-N / fastest per phase, and the
CPU-only preflight proves the per-job seed can be set before any GPU is spent.
"""
from __future__ import annotations

import argparse
import json
import os

import modal

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT_SRC = os.path.join(HERE, "agent-src")  # astrid-agent release/19/plan-55 @ 4fb90c0ee

# Pins (Plan 55 evidence set).
COMFYUI_COMMIT = "6bfaacc67c2103481e5f0c84d75257cd0581d86a"
VIBECOMFY_COMMIT = "5ec3c25fb5641e12d2a2ca29dfd9915563ef4902"
# astrid-agent 4fb90c0ee vendors astrid_runtime_client generated from runtime e3abe421
# (runtime.lock.json: source_commit e3abe421). Its SCHEMA_DIGEST (74f48b88) matches the
# daemon at e3abe421; the runtime pin named in the task brief (acaf46fc, SCHEMA_DIGEST
# 4a5842b9) is an *ancestor* of e3abe421 on release/19/plan-55 and would fail the host's
# schema-digest registration against this agent client. We therefore pin e3abe421.
RUNTIME_COMMIT = "e3abe421799b78b65800594d7ac1c266b172e768"

MODEL_REPO = "Comfy-Org/stable-diffusion-1.5"
MODEL_FILE = "v1-5-pruned-emaonly-fp16.safetensors"
MODEL_SHA256 = "e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916"
MODEL_URL = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{MODEL_FILE}"

WAN_REPO = "Comfy-Org/Wan_2.1_ComfyUI_repackaged"
WAN_REVISION = "ddc3310a3aea914622253a6ef0f14b114ef62f3d"
WAN_FILES = {
    "diffusion_models/wan2.1_t2v_1.3B_fp16.safetensors":
        "be531024cd9018cb5b48c40cfbb6a6191645b1c792eb8bf4f8c1c6e10f924dc5",
    "vae/wan_2.1_vae.safetensors":
        "2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b",
    "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors":
        "c3355d30191f1f066b26d93fba017ae9809dce6c627dda5f6a66eaa651204f68",
}
_WAN_BASE = f"https://huggingface.co/{WAN_REPO}/resolve/{WAN_REVISION}/split_files"

# CPU-only proof (run by preflight) that a UI workflow actually converts to a
# ComfyUI API graph inside the built image. Boots ComfyUI on CPU so its live
# /object_info schema names every widget, runs the harness's OWN conversion
# function (comfy_runner._to_api_graph) for both workflows, asserts each is a
# non-empty API graph with no unnamed widget_N inputs, and has ComfyUI validate
# the converted image prompt via /prompt. Any failure here means a GPU facet
# would fail the same way, so it is caught before any GPU is spent.
_CONVERSION_CHECK = r'''
import importlib.util, json, os, subprocess, sys, time, urllib.request

COMFY = "http://127.0.0.1:8188"
os.environ["COMFY_URL"] = COMFY


def _get(path):
    with urllib.request.urlopen(COMFY + path, timeout=30) as resp:
        return resp.read()


def _post(path, payload):
    req = urllib.request.Request(COMFY + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


log = open("/tmp/preflight-comfyui.log", "wb")
server = subprocess.Popen(
    [sys.executable, "/opt/ComfyUI/main.py", "--cpu", "--listen", "127.0.0.1", "--port", "8188"],
    stdout=log, stderr=subprocess.STDOUT,
)
try:
    info = None
    deadline = time.time() + 300
    while time.time() < deadline:
        if server.poll() is not None:
            raise SystemExit("ComfyUI exited rc=%s\n%s"
                             % (server.returncode, open("/tmp/preflight-comfyui.log").read()[-2000:]))
        try:
            info = json.loads(_get("/object_info"))
            break
        except Exception:
            time.sleep(2)
    assert info, "ComfyUI /object_info never became ready"

    spec = importlib.util.spec_from_file_location("ls1b_comfy_runner", "/opt/ls1b/comfy_runner.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)

    summary = {"object_info_classes": len(info)}
    prompts = {}
    for name, path in (("image", "/opt/ls1b/workflow-sd15.json"),
                       ("video", "/opt/ls1b/workflow-wan21-t2v.json")):
        doc = json.loads(open(path, encoding="utf-8").read())
        api = runner._to_api_graph(doc)
        assert isinstance(api, dict) and api, name + ": empty API graph"
        for nid, node in api.items():
            assert set(node) == {"class_type", "inputs"}, (name, nid, sorted(node))
            assert isinstance(node["inputs"], dict), (name, nid)
        leaks = sorted({key for n in api.values() for key in n["inputs"] if key.startswith("widget_")})
        assert not leaks, name + ": unnamed widget inputs " + str(leaks)
        classes = sorted({n["class_type"] for n in api.values()})
        summary[name] = {"nodes": len(api), "sample_class_types": classes[:6],
                         "unnamed_widget_inputs": leaks}
        prompts[name] = api

    # The measured jobs are only real generations if the per-caller seed lands on a node:
    # ComfyUI serves a graph it has already executed from its node cache, and the
    # 2026-12-31 run's every "measured" cell was such a replay ("Prompt executed in 0.00
    # seconds") against a 306 s real Wan job in the same run's warm-up. Prove on CPU that
    # ``_apply_overrides`` can set a seed in BOTH converted workflows before any GPU runs.
    for name, api in prompts.items():
        runner._apply_overrides(api, {"prompt": "a red cube on a white table", "seed": 424242})
        seed_values = [node["inputs"]["seed"] for node in api.values()
                       if isinstance(node.get("inputs"), dict) and "seed" in node["inputs"]]
        assert 424242 in seed_values, name + ": converted workflow has no settable seed input"
        summary[name]["seed_inputs"] = sorted({str(value) for value in seed_values})

    reply = _post("/prompt", {"prompt": prompts["image"], "client_id": "ls1b-preflight"})
    assert reply.get("prompt_id"), reply
    summary["prompt_accepted"] = True
    print(json.dumps(summary))
finally:
    server.terminate()
    try:
        server.wait(timeout=15)
    except Exception:
        server.kill()
'''

# CPU-only proof (run by preflight) that the throwaway pack the GPU facets author is
# ADMITTED by the product loader inside the built image. The facets run driver.py,
# which writes the pack with driver.write_pack and discovers it with
# GenericPackHost(...).discover(); a pack the loader quarantines yields an empty
# discover() and the facet dies with "IndexError: tuple index out of range". This
# probe reproduces that admission on CPU and prints BOTH the discovered capability
# ids/digests AND the loader's per-manifest error for anything skipped.
_DISCOVERY_CHECK = r'''
import json, os, sys
from pathlib import Path

sys.path.insert(0, "/opt/astrid-runtime")
sys.path.insert(0, "/opt/ls1b")
import driver  # noqa: E402  (the facet's own pack authoring + capture selection)

report = {}
root = Path("/root/ls1b-preflight")
root.mkdir(parents=True, exist_ok=True)
os.chmod(root, 0o700)
os.environ.setdefault("ASTRID_RUNTIME_DATA_ROOT", str(root / "astrid-data"))

pack = driver.write_pack(root, ext="png", artifact_type="image/png")
report["pack_dir"] = str(pack)
report["pack_files"] = sorted(path.relative_to(pack).as_posix() for path in pack.rglob("*"))

from astrid.core.pack.loader import scan_pack_roots  # noqa: E402
from astrid.core.execution.generic_host import (  # noqa: E402
    GenericPackHost, component_load_failures,
)

scan = scan_pack_roots((pack,))
report["scan_pack_ids"] = [p.id for p in scan.packs]
report["scan_quarantined"] = [
    {"pack_id": q.pack_id, "pack_dir": str(q.pack_dir), "error": q.error,
     "import_violations": [
         {"path": v.path, "line": v.line, "module": v.module, "code": v.code, "fix": v.fix}
         for v in getattr(q, "import_violations", ())]}
    for q in scan.quarantined
]
report["component_load_failures"] = component_load_failures([pack])

capture_kind, capture = driver.select_pack_capture(pack)
report["pack_capture"] = capture_kind
host = GenericPackHost(pack_roots=[pack], pack_capture=capture)
records = host.discover()
report["discovered_ids"] = [r.id for r in records]
report["capability_digests"] = {r.id: r.capability_digest for r in records}
report["admitted"] = bool(records)
print(json.dumps(report, indent=2, default=str))
'''

_common = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "curl", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install(
        "torch==2.9.1", "torchvision==0.24.1", "torchaudio==2.9.1",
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
        "git init -q /opt/VibeComfy && cd /opt/VibeComfy && "
        "git remote add origin https://github.com/banodoco/VibeComfy.git && "
        f"git fetch -q --depth 1 origin {VIBECOMFY_COMMIT} && git checkout -q FETCH_HEAD && "
        "git rev-parse HEAD > /opt/vibecomfy-revision.txt",
        "git init -q /opt/astrid-runtime && cd /opt/astrid-runtime && "
        "git remote add origin https://github.com/banodoco/astrid-runtime.git && "
        f"git fetch -q --depth 1 origin {RUNTIME_COMMIT} && git checkout -q FETCH_HEAD && "
        "git rev-parse HEAD > /opt/astrid-runtime-revision.txt",
    )
    .add_local_dir(AGENT_SRC, "/root/astrid-agent", copy=True,
                   ignore=["**/.git/**", "**/__pycache__/**", "**/*.pyc", "**/*.pyo"])
    .run_commands("pip install -q /root/astrid-agent")
)

_WAN_LAYER = (
    "mkdir -p /opt/ComfyUI/models/diffusion_models /opt/ComfyUI/models/text_encoders "
    "/opt/ComfyUI/models/vae && "
    + " && ".join(
        f"curl -sSL -o /opt/ComfyUI/models/{rel} {_WAN_BASE}/{rel}" for rel in WAN_FILES
    )
    + " && cd / && printf '%s\\n' "
    + " ".join(f"'{sha}  /opt/ComfyUI/models/{rel}'" for rel, sha in WAN_FILES.items())
    + " | sha256sum -c -"
)

image = (
    _common
    .add_local_file(os.path.join(HERE, "driver.py"), "/opt/ls1b/driver.py", copy=True)
    .add_local_file(os.path.join(HERE, "caller.py"), "/opt/ls1b/caller.py", copy=True)
    .add_local_file(os.path.join(HERE, "comfy_runner.py"), "/opt/ls1b/comfy_runner.py", copy=True)
    .add_local_file(os.path.join(HERE, "workflow-sd15.json"), "/opt/ls1b/workflow-sd15.json", copy=True)
    # Both workflows are staged here (not just the image one) so the CPU preflight
    # can prove the UI->API conversion for BOTH inside the built image.
    .add_local_file(os.path.join(HERE, "workflow-wan21-t2v.json"),
                    "/opt/ls1b/workflow-wan21-t2v.json", copy=True)
)

video_image = (
    _common
    .run_commands(_WAN_LAYER)
    .add_local_file(os.path.join(HERE, "driver.py"), "/opt/ls1b/driver.py", copy=True)
    .add_local_file(os.path.join(HERE, "caller.py"), "/opt/ls1b/caller.py", copy=True)
    .add_local_file(os.path.join(HERE, "comfy_runner.py"), "/opt/ls1b/comfy_runner.py", copy=True)
    .add_local_file(os.path.join(HERE, "workflow-wan21-t2v.json"), "/opt/ls1b/workflow-wan21-t2v.json",
                    copy=True)
)

app = modal.App("ls1b-step-b")


@app.function(image=image, timeout=1200, cpu=2.0)
def preflight() -> str:
    """CPU-only: build the image and prove the product imports inside it."""
    import subprocess
    import sys
    import traceback
    from pathlib import Path
    report: dict = {}
    try:
        probe = subprocess.run(
            [sys.executable, "-c",
             "import astrid, sys; sys.path.insert(0,'/opt/astrid-runtime');"
             "from astrid_runtime_client.contract_metadata import SCHEMA_DIGEST;"
             "import runtime_protocol.daemon as d;"
             "from astrid.core.execution.generic_host import GenericPackHost, RuntimeProtocolClient;"
             "print('ok', astrid.__file__, SCHEMA_DIGEST, list(d.WORKER_SCOPES)[:2])"],
            capture_output=True, text=True,
        )
        report["probe_rc"] = probe.returncode
        report["probe_stdout"] = probe.stdout.strip()
        report["probe_stderr_tail"] = probe.stderr.strip().splitlines()[-25:]
        report["comfyui_revision"] = Path("/opt/comfyui-revision.txt").read_text().strip()
        report["vibecomfy_revision"] = Path("/opt/vibecomfy-revision.txt").read_text().strip()
        report["astrid_runtime_revision"] = Path("/opt/astrid-runtime-revision.txt").read_text().strip()
        # CPU-only conversion proof: the harness POSTs a UI workflow to ComfyUI's
        # /prompt, which only accepts API-format graphs, so the UI->API conversion
        # MUST work inside the built image. Prove it here (no GPU) for BOTH
        # workflows before any GPU facet runs, so a broken conversion can never
        # burn GPU time again.
        conv = subprocess.run([sys.executable, "-c", _CONVERSION_CHECK],
                              capture_output=True, text=True)
        report["conversion_rc"] = conv.returncode
        report["conversion"] = conv.stdout.strip()
        report["conversion_stderr_tail"] = conv.stderr.strip().splitlines()[-25:]
        # CPU-only admission proof: the throwaway pack the facets author must be
        # admitted by the loader, or every facet dies with an empty discover().
        disc = subprocess.run([sys.executable, "-c", _DISCOVERY_CHECK],
                              capture_output=True, text=True)
        report["discovery_rc"] = disc.returncode
        report["discovery"] = disc.stdout.strip()
        report["discovery_stderr_tail"] = disc.stderr.strip().splitlines()[-25:]
    except BaseException:  # noqa: BLE001
        report["error"] = traceback.format_exc()
    text = json.dumps(report, indent=2)
    print(text, flush=True)
    return text


def _run(facet: str, workflow: str, prompt: str, ext: str, artifact_type: str,
         timeout_s: float, jobs_per_cell: int, cells: str = "") -> str:
    import subprocess
    import sys
    argv = [sys.executable, "/opt/ls1b/driver.py", "--facet", facet, "--workflow", workflow,
            "--prompt", prompt, "--ext", ext, "--artifact-type", artifact_type,
            "--out", f"/root/ls1b-{facet}",
            # One row per job, so the report yields median and slowest-in-N per phase.
            "--jobs-per-cell", str(max(1, int(jobs_per_cell))),
            # Empty = every cell; a subset re-measures cells a deadline cut earlier.
            "--cells", cells,
            # Return a real report well before this function's own timeout; the host's
            # run loop never returns while a task is failing, so an unbounded driver
            # would be killed with no JSON at all.
            "--deadline-s", str(max(60.0, timeout_s - 240.0))]
    env = {**os.environ, "COMFY_URL": "http://127.0.0.1:8188"}
    try:
        run = subprocess.run(argv, capture_output=True, text=True, timeout=timeout_s, env=env)
        return run.stdout
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or b""
        return json.dumps({"error": "driver_timeout", "timeout_s": timeout_s,
                           "stdout_tail": (out.decode("utf-8", "replace") if isinstance(out, bytes) else out)[-4000:]})


@app.function(image=image, gpu="T4", cpu=4.0, memory=16384, timeout=2400, retries=0, max_containers=1)
def measure_image(prompt: str = "a red cube on a white table", timeout_s: float = 2100.0,
                  jobs_per_cell: int = 20, cells: str = "") -> str:
    return _run("image", "/opt/ls1b/workflow-sd15.json", prompt, "png", "image/png", timeout_s,
                jobs_per_cell, cells)


# A real Wan 2.1 T2V job at 832x480x33/30 steps is ~310 s of T4 (ComfyUI's own
# "Prompt executed in 306.35 seconds" in the 2026-12-31 run's warm-up), so the video
# facet's wall clock is what bounds its job count: warm-up + 4 cells x n x 310 s. The
# timeout is a ceiling (only wall clock actually used is billed) and is set to hold n=3
# with margin; n=20 per cell would be ~6.9 h (~USD 4.1) — over the ~USD 3 per-run sub-cap.
@app.function(image=video_image, gpu="T4", cpu=4.0, memory=16384, timeout=4800, retries=0, max_containers=1)
def measure_video(prompt: str = "a red cube on a white table", timeout_s: float = 4400.0,
                  jobs_per_cell: int = 2, cells: str = "") -> str:
    return _run("video", "/opt/ls1b/workflow-wan21-t2v.json", prompt, "mp4", "video/mp4", timeout_s,
                jobs_per_cell, cells)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--facet", choices=("image", "video"), default="image")
    ap.add_argument("--out", default="-")
    ap.add_argument("--preflight-only", action="store_true")
    ap.add_argument("--timeout", type=float, default=None)
    ap.add_argument("--jobs-per-cell", type=int, default=None,
                    help="warm jobs per cell (default: image 20, video 2)")
    ap.add_argument("--cells", default="",
                    help="comma-separated cell labels to run (default: all four)")
    args = ap.parse_args()

    with app.run():
        if args.preflight_only:
            print(preflight.remote())
            raise SystemExit(0)
        if args.facet == "video":
            payload = measure_video.remote(timeout_s=args.timeout or 4400.0,
                                           jobs_per_cell=args.jobs_per_cell or 2,
                                           cells=args.cells)
        else:
            payload = measure_image.remote(timeout_s=args.timeout or 2100.0,
                                           jobs_per_cell=args.jobs_per_cell or 20,
                                           cells=args.cells)

    if args.out == "-":
        print(payload)
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(payload if payload.endswith("\n") else payload + "\n")
        print(json.dumps({"wrote": args.out, "bytes": len(payload)}))
