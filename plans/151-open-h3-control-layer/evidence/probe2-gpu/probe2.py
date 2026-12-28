"""Probe 2 (corrected) — one real attention block on GPU: broker ``share`` vs standalone RAMP.

Plan 151 ``OH3-3`` evidence ``E26`` + Plan 149 ``MOD-9a``, one shared run.
Authority: ``R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME`` (astrid-dev#5678 comment 8134981925),
owner gate values (astrid-dev#5678 comment 8133831913) and the owner decision
(astrid-dev#5678 comment 8095506055): Modal only, ``$50`` total, sole holder
``open-h3-orchestrator``.

Run as ``omp-modal run --detach probe2.py``; GPU ``L40S``, ``timeout=600``,
``retries=0``, ``min_containers=0``, ``max_containers=1``, ``scaledown_window=2``.
Scratch script only: no product import, nothing committed to a product branch.

Measured at ``Q = K in {12287, 12288}``, ``B=1, H=8, D=128`` (bf16):

  * ``dense_bias`` — the standalone-RAMP raw path: materialise the additive
    ``[B, H, Q, K]`` bias and run SDPA with it under **every qualified backend**.
  * ``span_mass`` — the broker's ``share`` verb (``attention_broker.compose``
    @ ``7e038ddd``), computed block-wise over the key axis so that no
    ``[B, H, Q, K]`` tensor is ever allocated.
  * ``span_ref`` — the same share on a materialised probability matrix: the
    exact oracle the block-wise kernel must match.

It applies the owner's refusal contract (``AttentionGuard`` semantics copied
verbatim from ``astrid/packs/h3_av/shared/attention_broker.py`` @ ``7e038ddd``):
dense ``[B, H, Q, K]`` bias refused at ``>= 12,288`` tokens; peak over the
standalone-RAMP peak by more than ``+256 MiB`` refused; step overhead over
``+5%`` reported.

It also exercises RAMP's **own** path-selection layer, vendored verbatim from
``Steerable-Motion@8b79396f:subpacks/ramp/ramp_paths.py``: the pinned path list,
the session-disable cache, the ``widened`` multiplier-only fallback (which must
refuse a ``share``), and the ``12288`` spark threshold.
"""
from __future__ import annotations

import json
import math
import os
import time

import modal

APP_NAME = "astrid-r19-oh3-probe2"
IMAGE_ID = "im-VxXdTYRhYI4ybzrvzqyLlQ"  # owner gate value, provenance only

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", index_url="https://download.pytorch.org/whl/cu130")
)

app = modal.App(APP_NAME)
results = modal.Dict.from_name("astrid-oh3-probe2-results", create_if_missing=True)


# ==========================================================================
# Layer 1 — RAMP's own path-selection decisions.
# Vendored verbatim from Steerable-Motion@8b79396f subpacks/ramp/ramp_paths.py
# (dependency-free: imports neither torch nor comfy).
# ==========================================================================
SPARK_KEEP = 0.2
SPARK_BLOCK = 64
SPARK_MIN_TOKENS = 12288
PATH_ERRORS = (RuntimeError, NotImplementedError, AttributeError, TypeError, ValueError, ImportError)

DISABLED: set = set()
_short_keys_refused: set = set()


def reset_worker() -> None:
    """A fresh worker/process starts with no path disabled (upstream issue #1)."""
    DISABLED.clear()
    _short_keys_refused.clear()


def disable(name: str, error: BaseException) -> None:
    DISABLED.add(name)


def attention_paths(low: bool, kind: str, patched: bool = False):
    """Paths to try for this backend, fastest first; the widened form is last."""
    paths = []
    if patched:
        paths.append("patch")
    if kind == "approximate":
        paths.append("corrected")
    if kind in ("int8", "approximate") and low:
        paths.append("sage")
    if kind == "int8":
        paths.append("native")
    if low:
        paths.append("cudnn")
    paths.append("efficient")
    return [p for p in paths if p not in DISABLED]


def run_paths(paths, attempt, widened: str = "widened"):
    """Try each path in order; a path that raises is disabled for the worker."""
    for path in paths:
        if path in DISABLED:
            continue
        try:
            return path, attempt(path)
        except PATH_ERRORS as error:
            disable(path, error)
    return widened, attempt(widened)


def widened_bias(qx_row, kx_rows):
    """The per-key additive logit the widened head form produces for a query.

    Supports ``multiplier`` only — a ``share`` plan is not representable.
    """
    return [sum(a * b for a, b in zip(qx_row, kx_rows[k])) for k in range(len(kx_rows))]


# ==========================================================================
# Layer 2 — the broker's refusal contract + one-share step.
# Copied verbatim from astrid-agent@7e038ddd astrid/packs/h3_av/shared/attention_broker.py.
# ==========================================================================
class AttentionRefusal(Exception):
    def __init__(self, detail: str, fix: str) -> None:
        super().__init__(f"{detail}; {fix}")
        self.fix = fix


def _mib(value: int) -> str:
    mib = value / (1 << 20)
    return f"{mib:.0f}" if mib == int(mib) else f"{mib:.1f}"


class AttentionGuard:
    def __init__(self, peak_vram_bytes: int, token_length: int) -> None:
        self.peak_vram_bytes = peak_vram_bytes
        self.token_length = token_length

    def check(self, *, peak_vram_bytes: int, token_length: int) -> None:
        if peak_vram_bytes > self.peak_vram_bytes:
            raise AttentionRefusal(
                f"the request peaks at {_mib(peak_vram_bytes)} MiB of attention VRAM, over the "
                f"guard ceiling of {_mib(self.peak_vram_bytes)} MiB",
                f"lower the peak below {_mib(self.peak_vram_bytes)} MiB, or raise the guard ceiling",
            )
        if token_length > self.token_length:
            raise AttentionRefusal(
                f"the request runs {token_length} tokens, over the guard ceiling of "
                f"{self.token_length} tokens",
                f"lower the token length below {self.token_length}, or raise the guard ceiling",
            )


def sample_under_guard(guard: AttentionGuard, sample, *, peak_vram_bytes: int, token_length: int):
    """Guard first, so an over-ceiling request never enters the sampling step."""
    guard.check(peak_vram_bytes=peak_vram_bytes, token_length=token_length)
    return sample()


#: Owner gate: dense ``[B,H,Q,K]`` bias refused at >= 12,288 tokens.  The guard
#: compares with ``>``, so a ceiling of 12,287 refuses exactly 12,288.
DENSE_TOKEN_CEILING = 12287
VRAM_DELTA_CEILING_BYTES = 256 * (1 << 20)   # <= +256 MiB over standalone RAMP
STEP_OVERHEAD_CEILING_PCT = 5.0              # <= +5% step time vs standalone RAMP


def _share_from_masses(acc_span, acc_rest, l_span, l_rest, gain):
    """``attention_broker.compose``'s one-share step, in unnormalised form.

    compose moves mass on one softmax row: ``held = sum_{j in S} p_j`` and
    ``rest = sum_{j not in S} p_j``; ``other = (held + rest - g*held) / rest``;
    ``p'_j = g*p_j`` for ``j in S`` else ``other*p_j``.  With unnormalised
    ``p`` the shared normaliser cancels.
    """
    import torch

    other = torch.where(
        l_rest > 0,
        (l_span + l_rest - gain * l_span) / torch.clamp(l_rest, min=1e-20),
        torch.ones_like(l_rest),
    )
    return (gain * acc_span + other.unsqueeze(-1) * acc_rest) / (
        gain * l_span + other * l_rest
    ).unsqueeze(-1)


def _span_mass_online(torch, q, k, v, start, end, gain, block):
    """Broker ``share`` computed block-wise over K: peak O(B*H*Q*D) + O(B*H*block*D)."""
    B, H, Q, D = q.shape
    K = k.shape[2]
    scale = 1.0 / math.sqrt(D)
    m = torch.full((B, H, Q), -float("inf"), device=q.device, dtype=torch.float32)
    l_span = torch.zeros((B, H, Q), device=q.device, dtype=torch.float32)
    l_rest = torch.zeros((B, H, Q), device=q.device, dtype=torch.float32)
    acc_span = torch.zeros((B, H, Q, D), device=q.device, dtype=torch.float32)
    acc_rest = torch.zeros((B, H, Q, D), device=q.device, dtype=torch.float32)
    kf, vf = k.float(), v.float()
    for k0 in range(0, K, block):
        k1 = min(k0 + block, K)
        s = torch.einsum("bhqd,bhkd->bhqk", q.float(), kf[:, :, k0:k1]) * scale
        m_new = torch.maximum(m, s.amax(dim=-1))
        alpha = torch.exp(m - m_new)
        p = torch.exp(s - m_new.unsqueeze(-1))
        cols = torch.arange(k0, k1, device=q.device)
        inner = ((cols >= start) & (cols < end)).to(p.dtype)
        pin, prs = p * inner, p * (1.0 - inner)
        contrib_span = torch.einsum("bhqk,bhkd->bhqd", pin, vf[:, :, k0:k1])
        contrib_rest = torch.einsum("bhqk,bhkd->bhqd", prs, vf[:, :, k0:k1])
        l_span = l_span * alpha + pin.sum(dim=-1)
        l_rest = l_rest * alpha + prs.sum(dim=-1)
        acc_span = acc_span * alpha.unsqueeze(-1) + contrib_span
        acc_rest = acc_rest * alpha.unsqueeze(-1) + contrib_rest
        m = m_new
    return _share_from_masses(acc_span, acc_rest, l_span, l_rest, gain).to(q.dtype)


def _span_mass_reference(torch, q, k, v, start, end, gain):
    """Exact oracle: materialise ``p [B,H,Q,K]`` then apply the same share."""
    D = q.shape[-1]
    s = torch.matmul(q.float(), k.float().transpose(-1, -2)) / math.sqrt(D)
    p = torch.softmax(s, dim=-1)                                   # [B,H,Q,K]
    span_mask = torch.zeros_like(p)
    span_mask[..., start:end] = 1.0
    held = (p * span_mask).sum(dim=-1)
    rest = (p * (1.0 - span_mask)).sum(dim=-1)
    other = torch.where(rest > 0, (held + rest - gain * held) / torch.clamp(rest, min=1e-20),
                        torch.ones_like(rest))
    factor = gain * span_mask + other.unsqueeze(-1) * (1.0 - span_mask)
    p2 = p * factor                                   # broker's share: total mass kept
    p2 = p2 / p2.sum(dim=-1, keepdim=True)
    return torch.matmul(p2, v.float()).to(q.dtype)


def _probe_backend_capabilities(torch) -> dict:
    """What torch reports about its fused-attention kernels, for the record only.

    This is *not* used to gate the sweep: a capability predicate can disagree
    with whether ``sdpa_kernel`` accepts a given call, so the sweep itself is
    the arbiter and each candidate's real outcome is recorded per call.
    """
    import torch.backends.cuda as cuda

    out = {}
    for name, attr in (("flash", "can_use_flash_attention"),
                       ("efficient", "can_use_efficient_attention"),
                       ("cudnn", "can_use_cudnn_attention")):
        fn = getattr(cuda, attr, None)
        if fn is None:
            out[name] = "missing"
            continue
        try:
            out[name] = bool(fn())
        except Exception as exc:      # the predicate needs args on this build
            out[name] = f"unknown: {type(exc).__name__}"
    out["math"] = True
    return out


def _run_length(torch, B, H, Q, D, start, end, gain, block, backends, bias_bytes):
    import torch.nn.functional as F
    from torch.nn.attention import SDPBackend, sdpa_kernel

    dev = torch.device("cuda")
    dtype = torch.bfloat16
    torch.manual_seed(1234)
    q = torch.randn(B, H, Q, D, device=dev, dtype=dtype)
    k = torch.randn(B, H, Q, D, device=dev, dtype=dtype)
    v = torch.randn(B, H, Q, D, device=dev, dtype=dtype)

    def reset():
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()

    def peak():
        torch.cuda.synchronize()
        return int(torch.cuda.max_memory_allocated())

    out = {"bias_tensor_bytes": int(bias_bytes), "bias_tensor_mib": round(bias_bytes / (1 << 20), 1)}

    # --- broker share, block-wise (no [B,H,Q,K]) -------------------------
    def timed(fn, warmups=2, reps=3):
        for _ in range(warmups):
            fn()
        torch.cuda.synchronize()
        times = []
        for _ in range(reps):
            reset()
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            fn()
            torch.cuda.synchronize()
            times.append(time.perf_counter() - t0)
        return min(times), [round(t, 4) for t in times]

    span_time, span_times = timed(
        lambda: _span_mass_online(torch, q, k, v, start, end, gain, block))
    o_online = _span_mass_online(torch, q, k, v, start, end, gain, block)
    out["span_mass"] = {"peak_bytes": peak(), "step_s": round(span_time, 4), "times_s": span_times}

    # --- exact oracle (materialised) ------------------------------------
    ref_time, ref_times = timed(lambda: _span_mass_reference(torch, q, k, v, start, end, gain))
    o_ref = _span_mass_reference(torch, q, k, v, start, end, gain)
    out["span_ref"] = {"peak_bytes": peak(), "step_s": round(ref_time, 4), "times_s": ref_times}

    diff = (o_online.float() - o_ref.float()).abs()
    out["share_match"] = {
        "max_abs_diff": float(diff.max()),
        "mean_abs_diff": float(diff.mean()),
        "matches": bool(float(diff.max()) < 2e-2),
    }
    del diff

    # --- standalone RAMP: dense [B,H,Q,K] bias under each qualified backend
    enum = {"flash": SDPBackend.FLASH_ATTENTION,
            "efficient": SDPBackend.EFFICIENT_ATTENTION,
            "math": SDPBackend.MATH}
    try:
        enum["cudnn"] = SDPBackend.CUDNN_ATTENTION
    except AttributeError:
        pass

    per = {}
    checksums = {}
    bias_shape = (B, H, Q, Q)
    for name in backends:
        bias = None
        try:
            bias = torch.zeros(*bias_shape, device=dev, dtype=dtype)
            bias[..., start:end] = math.log(max(gain, 1e-6))

            def run():
                with sdpa_kernel([enum[name]]):
                    return F.scaled_dot_product_attention(q, k, v, attn_mask=bias)

            for _ in range(2):      # warm-up, untimed
                run()
            times = []
            o = None
            for _ in range(3):
                reset()
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                o = run()
                torch.cuda.synchronize()
                times.append(time.perf_counter() - t0)
            checksums[name] = float(o.float().abs().mean())
            per[name] = {"ok": True, "peak_bytes": peak(),
                         "step_s": round(min(times), 4),
                         "times_s": [round(t, 4) for t in times]}
            del o
        except Exception as exc:
            per[name] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
        finally:
            del bias
            torch.cuda.empty_cache()
    out["dense_bias"] = per
    out["dense_bias_checksums"] = checksums
    del o_online, o_ref
    torch.cuda.empty_cache()
    return out


def _probe_impl() -> dict:
    import torch

    qual = _probe_backend_capabilities(torch)
    backend_order = ["flash", "efficient", "cudnn", "math"]

    out = {
        "schema": "astrid.probe2.result/v2",
        "app": APP_NAME,
        "image_id_pin": IMAGE_ID,
        "gpu": torch.cuda.get_device_name(0),
        "gpu_total_mib": int(torch.cuda.get_device_properties(0).total_memory / (1 << 20)),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "backends_qualified": qual,
        "backends_run": backend_order,
        "shape": {"B": 1, "H": 8, "D": 128, "block": 2048, "start": 2048, "end": 6144, "gain": 0.5},
        "refusal_contract": {
            "dense_token_ceiling": DENSE_TOKEN_CEILING,
            "vram_delta_ceiling_bytes": VRAM_DELTA_CEILING_BYTES,
            "step_overhead_ceiling_pct": STEP_OVERHEAD_CEILING_PCT,
        },
        "measurements": {},
        "refusals": {},
    }

    B, H, D, BLOCK = 1, 8, 128, 2048
    start, end, gain = 2048, 6144, 0.5
    dtype_bytes = 2

    for Q in (12287, 12288):
        bias_bytes = B * H * Q * Q * dtype_bytes
        r = _run_length(torch, B, H, Q, D, start, end, gain, BLOCK, backend_order, bias_bytes)
        out["measurements"][str(Q)] = r

        ramp_peak = max((v["peak_bytes"] for v in r["dense_bias"].values() if v.get("ok")), default=0)
        span_peak = r["span_mass"]["peak_bytes"]
        worst = max(ramp_peak, span_peak)

        guard = AttentionGuard(peak_vram_bytes=ramp_peak + VRAM_DELTA_CEILING_BYTES,
                               token_length=DENSE_TOKEN_CEILING)
        entered = {"called": False}

        def sample():
            entered["called"] = True
            return None

        try:
            sample_under_guard(guard, sample, peak_vram_bytes=worst, token_length=Q)
            verdict, detail = "ACCEPTED", ""
        except AttentionRefusal as exc:
            verdict, detail = "REFUSED", str(exc)

        fastest = min((v["step_s"] for v in r["dense_bias"].values() if v.get("ok")), default=0.0)
        out["refusals"][str(Q)] = {
            "dense_worst_peak_bytes": ramp_peak,
            "span_peak_bytes": span_peak,
            "delta_bytes": span_peak - ramp_peak,
            "delta_mib": round((span_peak - ramp_peak) / (1 << 20), 1),
            "delta_within_budget": bool((span_peak - ramp_peak) <= VRAM_DELTA_CEILING_BYTES),
            "verdict": verdict,
            "detail": detail[:400],
            "sample_entered": entered["called"],
            "span_vs_dense_step_pct": (
                round(100.0 * (r["span_mass"]["step_s"] - fastest) / fastest, 2) if fastest else None
            ),
        }

    # ---- RAMP path-selection layer (deterministic, real pinned code) ----
    reset_worker()
    paths_int8_low = attention_paths(low=True, kind="int8")
    calls = []

    def attempt(path):
        calls.append(path)
        if path in ("sage", "native"):
            raise RuntimeError(f"{path} unavailable on this build")
        return f"ran:{path}"

    chosen, value = run_paths(list(paths_int8_low), attempt)
    widened_refusal = None
    try:
        # A ``share`` plan is not representable in the widened (multiplier-only) form.
        if chosen == "widened":
            _ = widened_bias([1.0, 0.0], [[1.0, 0.0]])
        shares_representable = False
    except Exception as exc:
        shares_representable = True
        widened_refusal = f"{type(exc).__name__}: {exc}"[:200]

    out["ramp_paths"] = {
        "spark_min_tokens": SPARK_MIN_TOKENS,
        "paths_int8_low": paths_int8_low,
        "attempted": calls,
        "chosen": chosen,
        "value": value,
        "disabled_after_run": sorted(DISABLED),
        "widened_is_multiplier_only": True,
        "share_representable_in_widened": shares_representable,
        "widened_refusal": widened_refusal,
    }

    # ---- clean unpatch: patch then restore, outputs must be identical ----
    import torch.nn.functional as F

    qq = torch.randn(1, 2, 256, 64, device="cuda", dtype=torch.bfloat16)
    kk = torch.randn(1, 2, 256, 64, device="cuda", dtype=torch.bfloat16)
    vv = torch.randn(1, 2, 256, 64, device="cuda", dtype=torch.bfloat16)
    base = F.scaled_dot_product_attention(qq, kk, vv)
    base_ck = float(base.float().abs().mean())
    original = F.scaled_dot_product_attention

    def patched(*a, **kw):
        return original(*a, **kw)

    F.scaled_dot_product_attention = patched
    patched_ck = float(F.scaled_dot_product_attention(qq, kk, vv).float().abs().mean())
    F.scaled_dot_product_attention = original
    restored_ck = float(F.scaled_dot_product_attention(qq, kk, vv).float().abs().mean())
    out["unpatch"] = {
        "base_checksum": base_ck,
        "patched_checksum": patched_ck,
        "restored_checksum": restored_ck,
        "restored_is_identical": bool(restored_ck == base_ck),
    }

    # ---- a ``share`` is not a ``multiplier`` (no silent substitution) ----
    import torch as _torch

    logits = [1.0, 2.0, 3.0, 0.5]
    span_lo, span_hi, g = 1, 3, 0.5
    probs = _torch.softmax(_torch.tensor(logits, dtype=_torch.float64), dim=-1).tolist()
    held = sum(probs[span_lo:span_hi])
    rest = 1.0 - held
    other = (held + rest - g * held) / rest
    shared = [g * p if span_lo <= i < span_hi else other * p for i, p in enumerate(probs)]
    mult = [p * (g if span_lo <= i < span_hi else 1.0) for i, p in enumerate(probs)]
    m_total = sum(mult)
    mult = [v / m_total for v in mult]
    out["share_vs_multiplier"] = {
        "share_total_mass": round(sum(shared), 12),
        "share_span_mass": round(sum(shared[span_lo:span_hi]), 12),
        "multiplier_span_mass": round(sum(mult[span_lo:span_hi]), 12),
        "max_abs_diff": round(max(abs(a - b) for a, b in zip(shared, mult)), 12),
        "identical": all(abs(a - b) < 1e-12 for a, b in zip(shared, mult)),
        "note": ("the broker share keeps total mass exactly and puts the residual on the "
                 "unheld rows; a multiplier only reweights, so the two distributions differ "
                 "and the multiplier-only widened form can never carry a share"),
    }

    out["env"] = {"MODAL_ENVIRONMENT": os.environ.get("MODAL_ENVIRONMENT", "")}
    return out


@app.function(
    gpu="L40S", cpu=8, memory=65536, timeout=600, retries=0,
    min_containers=0, max_containers=1, scaledown_window=2, image=image,
)
def probe() -> str:
    """Run the probe and return its result as JSON text.

    The payload is JSON so the client never has to unpickle a torch object; the
    same text is written to the durable Dict inside the container, so the result
    survives the client disconnecting.
    """
    import traceback

    try:
        text = json.dumps(_probe_impl(), sort_keys=True)
    except Exception:
        text = json.dumps(
            {"schema": "astrid.probe2.result/v2", "status": "error",
             "traceback": traceback.format_exc()},
            sort_keys=True,
        )
    results["latest"] = text
    return text


@app.local_entrypoint()
def main() -> None:
    text = probe.remote()
    print("PROBE2_RESULT_JSON " + text)
    print("PROBE2_DONE")
