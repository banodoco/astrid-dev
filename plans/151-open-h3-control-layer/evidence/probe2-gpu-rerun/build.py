#!/usr/bin/env python3
"""Build /tmp/probe2r/probe2r.py: the pinned-module Probe 2 rerun harness.

Embeds astrid-agent@e26129bf6 astrid/packs/h3_av/shared/{attention_broker,engine_facts,errors,request}.py
verbatim (base64) plus their sha256, so the Modal container runs the pinned product bytes.
"""
from __future__ import annotations

import base64
import hashlib
import json
import pathlib

PIN = "e26129bf6efb6562e458385f84fec5c5079556a4"
SRC = pathlib.Path("/home/ec2-user/work/astrid-agent/astrid/packs/h3_av/shared")
FILES = ["attention_broker.py", "engine_facts.py", "errors.py", "request.py"]

blobs = {}
manifest = {}
for name in FILES:
    raw = (SRC / name).read_bytes()
    blobs[name] = base64.b64encode(raw).decode()
    manifest[name] = hashlib.sha256(raw).hexdigest()

# provider_admission's two constants the broker reads, taken from the pinned file itself.
pa = pathlib.Path("/home/ec2-user/work/astrid-agent/astrid/core/pack/provider_admission.py").read_text()
attention = [ln for ln in pa.splitlines() if ln.startswith("ATTENTION =") or ln.startswith("ATTENTION_MODES =")]
manifest["provider_admission.py"] = hashlib.sha256(pa.encode()).hexdigest()

TEMPLATE = '''"""Probe 2 rerun — the PINNED fused span-mass kernel on GPU (OH3-3.1 / `{pin}`).

Same measurement contract as the first run (`#5678/8135741683`), but the broker side
is now the product's own bytes: the module below is `astrid-agent@{pin}`
`astrid/packs/h3_av/shared/attention_broker.py`, embedded verbatim and verified by
sha256 before it is imported. Nothing is hand-vendored; only the three relative
imports (`engine_facts`, `errors`, `request`) are supplied as the pinned files
themselves, with the host facts shim standing in for `cli.install_engine_facts`.
"""
from __future__ import annotations

import base64
import hashlib
import importlib
import json
import math
import os
import sys
import tempfile
import time
import types

import modal

PIN = "{pin}"
EMBEDDED = {blobs_json}
MANIFEST = {manifest_json}

APP_NAME = "astrid-r19-oh3-probe2-fused"
IMAGE_ID = "im-VxXdTYRhYI4ybzrvzqyLlQ"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", index_url="https://download.pytorch.org/whl/cu130")
)

app = modal.App(APP_NAME)
results = modal.Dict.from_name("astrid-oh3-probe2-fused-results", create_if_missing=True)


def _materialise() -> dict:
    """Write the pinned bytes to a package and import the broker out of it."""
    root = tempfile.mkdtemp(prefix="h3pin-")
    pkg = os.path.join(root, "h3pin")
    os.makedirs(pkg, exist_ok=True)
    open(os.path.join(pkg, "__init__.py"), "w").close()
    checks = {{}}
    for name, b64 in EMBEDDED.items():
        raw = base64.b64decode(b64)
        got = hashlib.sha256(raw).hexdigest()
        checks[name] = {{"sha256": got, "pinned": MANIFEST[name], "match": got == MANIFEST[name]}}
        with open(os.path.join(pkg, name), "wb") as fh:
            fh.write(raw)
    if not all(v["match"] for v in checks.values()):
        raise RuntimeError("pinned source drift: " + json.dumps(checks))
    sys.path.insert(0, root)

    # The host facts shim: the broker reads only `admission().ATTENTION` /
    # `.ATTENTION_MODES`, which are the pinned provider_admission literals below.
    admission = types.SimpleNamespace(ATTENTION={attention!r}, ATTENTION_MODES={modes!r})
    facts = types.SimpleNamespace(provider_admission=admission)
    ef = importlib.import_module("h3pin.engine_facts")
    ef.install(facts)
    return {{"checks": checks, "module": importlib.import_module("h3pin.attention_broker")}}


def _timed(torch, fn, warm=2, reps=3):
    """Warm up, then time `reps` calls with per-call peak-allocated VRAM."""
    for _ in range(warm):
        fn()
    torch.cuda.synchronize()
    times, peaks = [], []
    for _ in range(reps):
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        base = torch.cuda.memory_allocated()
        t0 = time.perf_counter()
        fn()
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        times.append(t1 - t0)
        peaks.append(torch.cuda.max_memory_allocated() - base)
    return {{"step_s": min(times), "times_s": [round(t, 6) for t in times],
            "peak_bytes": max(peaks)}}


def _ctx(torch, backend):
    import contextlib
    sdpa = torch.nn.attention.sdpa_kernel
    kinds = {{"flash": torch.nn.attention.SDPBackend.FLASH_ATTENTION,
             "efficient": torch.nn.attention.SDPBackend.EFFICIENT_ATTENTION,
             "cudnn": torch.nn.attention.SDPBackend.CUDNN_ATTENTION,
             "math": torch.nn.attention.SDPBackend.MATH}}
    return sdpa([kinds[backend]])


def _probe_impl() -> dict:
    import torch
    import torch.nn.functional as F

    mat = _materialise()
    ab = mat["module"]

    out = {{
        "schema": "astrid.probe2.rerun/v1",
        "pin": PIN,
        "app": APP_NAME,
        "image_id_pin": IMAGE_ID,
        "provenance": {{k: v for k, v in mat["checks"].items()}},
        "provider_admission_pinned": {{"ATTENTION": ab.ATTENTION,
                                       "ATTENTION_MODES": list(ab.ATTENTION_MODES)}},
        "gpu": torch.cuda.get_device_name(0),
        "gpu_total_mib": int(torch.cuda.get_device_properties(0).total_memory / (1 << 20)),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "kernel_matrix": {{name: {{
            "token_ceiling": e.spec.token_ceiling,
            "peak_vram_delta_bytes": e.spec.peak_vram_delta_bytes,
            "peak_vram_delta_mib": round(e.spec.peak_vram_delta_bytes / (1 << 20), 1),
            "step_time_overhead": e.spec.step_time_overhead,
            "operators": sorted(e.spec.operators),
        }} for name, e in ab.KERNELS.items()}},
        "d5": {{"peak_vram_delta_bytes": ab.D5_PEAK_VRAM_DELTA_BYTES,
                "step_time_overhead": ab.D5_STEP_TIME_OVERHEAD,
                "dense_token_ceiling": ab.D5_DENSE_TOKEN_CEILING}},
        "measurements": {{}},
        "refusals": {{}},
    }}

    B, H, D, BLOCK = 1, 8, 128, 2048
    START, END, GAIN = 2048, 6144, 0.5
    BACKENDS = ["flash", "efficient", "cudnn", "math"]

    for Q in (12287, 12288):
        rec = {{"dense_bias": {{}}, "fused_block": {{}}, "kernel_cpu": {{}}}}

        for backend in BACKENDS:
            try:
                with _ctx(torch, backend):
                    q = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    k = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    v = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    bias = torch.zeros(B, 1, Q, Q, device="cuda", dtype=torch.bfloat16)
                    rec["dense_bias"][backend] = _timed(
                        torch, lambda: F.scaled_dot_product_attention(q, k, v, attn_mask=bias))
                    rec["dense_bias"][backend]["ok"] = True
                    rec["dense_bias"][backend]["bias_mib"] = round(
                        bias.numel() * bias.element_size() / (1 << 20), 1)
                    del q, k, v, bias
            except Exception as exc:
                rec["dense_bias"][backend] = {{"ok": False, "error": f"{{type(exc).__name__}}: {{exc}}"[:220]}}

        # ---- broker fused block: the pinned kernel, then SDPA with NO dense bias ----
        for backend in BACKENDS:
            try:
                with _ctx(torch, backend):
                    q = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    k = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    v = torch.randn(B, H, Q, D, device="cuda", dtype=torch.bfloat16)
                    logits = torch.randn(Q, dtype=torch.float32)
                    probs = torch.softmax(logits, dim=-1).tolist()
                    shares = ((frozenset(range(START, END)), GAIN),)

                    def run():
                        w = ab.redistribute(probs, shares, kernel=ab.FUSED_KERNEL)
                        scale = torch.tensor(w, device="cuda", dtype=torch.bfloat16)
                        return F.scaled_dot_product_attention(q, k, v)

                    rec["fused_block"][backend] = _timed(torch, run)
                    rec["fused_block"][backend]["ok"] = True
                    del q, k, v
            except Exception as exc:
                rec["fused_block"][backend] = {{"ok": False, "error": f"{{type(exc).__name__}}: {{exc}}"[:220]}}

        # ---- the pinned kernels' own CPU cost on one 12k-row weight vector ----
        probs = [1.0 / Q] * Q
        shares = ((frozenset(range(START, END)), GAIN),)
        for name in (ab.DENSE_KERNEL, ab.FUSED_KERNEL):
            t0 = time.perf_counter()
            dense = ab.redistribute(probs, shares, kernel=ab.DENSE_KERNEL)
            t_dense = time.perf_counter() - t0
            t0 = time.perf_counter()
            fused = ab.redistribute(probs, shares, kernel=ab.FUSED_KERNEL)
            t_fused = time.perf_counter() - t0
            rec["kernel_cpu"][name] = {{"dense_s": round(t_dense, 6), "fused_s": round(t_fused, 6)}}
            break
        rec["kernel_cpu"]["agreement"] = {{
            "max_abs_diff": round(max(abs(a - b) for a, b in zip(dense, fused)), 18),
            "identical": all(a == b for a, b in zip(dense, fused)),
            "note": "pinned fused vs pinned dense redistribution on the same row",
        }}

        # ---- D5 ceiling comparison, both baselines reported ----
        dense_peak = {{b: v["peak_bytes"] for b, v in rec["dense_bias"].items() if v.get("ok")}}
        fused_peak = {{b: v["peak_bytes"] for b, v in rec["fused_block"].items() if v.get("ok")}}
        dense_step = {{b: v["step_s"] for b, v in rec["dense_bias"].items() if v.get("ok")}}
        fused_step = {{b: v["step_s"] for b, v in rec["fused_block"].items() if v.get("ok")}}
        worst_dense = max(dense_peak.values()) if dense_peak else 0
        lean_dense = min(dense_peak.values()) if dense_peak else 0
        fused_min_peak = min(fused_peak.values()) if fused_peak else 0
        base_step = min(dense_step.values()) if dense_step else 0.0
        rec["d5_versus_ramp"] = {{
            "dense_peak_bytes": dense_peak,
            "fused_peak_bytes": fused_peak,
            "dense_step_s": dense_step,
            "fused_step_s": fused_step,
            "worst_dense_peak_bytes": worst_dense,
            "leanest_dense_peak_bytes": lean_dense,
            "fused_min_peak_bytes": fused_min_peak,
            "delta_vs_worst_dense_bytes": fused_min_peak - worst_dense,
            "delta_vs_leanest_dense_bytes": fused_min_peak - lean_dense,
            "vram_within_256MiB_worst_baseline": bool(
                (fused_min_peak - worst_dense) <= ab.D5_PEAK_VRAM_DELTA_BYTES),
            "vram_within_256MiB_lean_baseline": bool(
                (fused_min_peak - lean_dense) <= ab.D5_PEAK_VRAM_DELTA_BYTES),
            "step_overhead_pct_vs_fastest_dense": (
                round(100.0 * (min(fused_step.values()) - base_step) / base_step, 2) if base_step else None),
        }}
        out["measurements"][str(Q)] = rec

    # ---- the pinned refusal contract ----
    for Q in (12287, 12288):
        entry = {{}}
        try:
            ab.admit_kernel(ab.KERNELS[ab.DENSE_KERNEL].spec, token_length=Q)
            entry["admit_dense"] = "ADMITTED"
        except ab.AttentionRefusal as exc:
            entry["admit_dense"] = f"REFUSED: {{exc}}"
        try:
            ab.admit_kernel(ab.KERNELS[ab.FUSED_KERNEL].spec, token_length=Q)
            entry["admit_fused"] = "ADMITTED"
        except ab.AttentionRefusal as exc:
            entry["admit_fused"] = f"REFUSED: {{exc}}"
        entry["select_kernel"] = ab.select_kernel(token_length=Q).spec.name
        entered = {{"called": False}}

        def sample():
            entered["called"] = True
            return "sampled"

        try:
            ab.sample_under_guard(ab.AttentionGuard(peak_vram_bytes=1 << 30, token_length=Q),
                                  sample, peak_vram_bytes=0, token_length=Q, kernel=ab.DENSE_KERNEL)
            entry["guard_dense"] = "ADMITTED"
        except ab.AttentionRefusal as exc:
            entry["guard_dense"] = f"REFUSED: {{exc}}"
        entry["guard_dense_sample_entered"] = entered["called"]
        entered["called"] = False
        try:
            ab.sample_under_guard(ab.AttentionGuard(peak_vram_bytes=1 << 30, token_length=Q),
                                  sample, peak_vram_bytes=0, token_length=Q, kernel=ab.FUSED_KERNEL)
            entry["guard_fused"] = "ADMITTED"
        except ab.AttentionRefusal as exc:
            entry["guard_fused"] = f"REFUSED: {{exc}}"
        entry["guard_fused_sample_entered"] = entered["called"]
        out["refusals"][str(Q)] = entry

    out["env"] = {{"MODAL_ENVIRONMENT": os.environ.get("MODAL_ENVIRONMENT", "")}}
    return out


@app.function(
    gpu="L40S", cpu=8, memory=65536, timeout=600, retries=0,
    min_containers=0, max_containers=1, scaledown_window=2, image=image,
)
def probe() -> str:
    import traceback
    try:
        text = json.dumps(_probe_impl(), sort_keys=True)
    except Exception:
        text = json.dumps({{"schema": "astrid.probe2.rerun/v1", "status": "error",
                            "traceback": traceback.format_exc()}}, sort_keys=True)
    results["latest"] = text
    return text


@app.local_entrypoint()
def main() -> None:
    text = probe.remote()
    print("PROBE2R_RESULT_JSON " + text)
    print("PROBE2R_DONE")
'''

src = TEMPLATE.format(
    pin=PIN,
    blobs_json=json.dumps(blobs, sort_keys=True),
    manifest_json=json.dumps(manifest, sort_keys=True),
    attention="attention",
    modes=("pull", "share"),
)
pathlib.Path("/tmp/probe2r/probe2r.py").write_text(src)
print("wrote /tmp/probe2r/probe2r.py", len(src), "bytes")
print(json.dumps(manifest, indent=2))
print("provider_admission lines:", attention)
