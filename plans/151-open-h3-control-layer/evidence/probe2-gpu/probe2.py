"""Probe 2 — one real H3 attention block: span-mass kernel vs dense-bias kernel.

Plan 151 ``OH3-3`` evidence ``E26`` + Plan 149 ``MOD-9a``, one shared run.
Authority: ``R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME`` (astrid-dev#5678 comment 8134981925)
and the owner's six gate values (astrid-dev#5678 comment 8133831913).

Run as ``omp-modal run probe2.py`` — gpu L40S, timeout 600, retries 0,
min_containers 0, max_containers 1, scaledown_window 2.  Scratch script only:
no product code is imported and nothing is committed to a product branch.

Measured at Q = K in {12287, 12288}:

  * ``dense_bias``  — the standalone-RAMP raw path: materialise the additive
    ``[B, H, Q, K]`` bias (what ``optimized_attention_override`` writes) and run
    SDPA with it under every qualified backend.
  * ``span_mass``   — the host broker's ``share`` verb (``attention_broker.compose``
    @ ``7e038ddd``), computed block-wise over the key axis so that no
    ``[B, H, Q, K]`` tensor is ever allocated.
  * ``span_ref``    — the same share applied on a materialised probability matrix,
    used only as the exact oracle the block-wise kernel must match.

and applies the owner's refusal contract (``AttentionGuard`` semantics copied
verbatim from ``astrid/packs/h3_av/shared/attention_broker.py`` @ ``7e038ddd``):
dense ``[B, H, Q, K]`` bias refused at ``>= 12,288`` tokens; any request whose
peak exceeds the standalone-RAMP peak by more than 256 MiB refused.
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


# --------------------------------------------------------------------------
# The owner's refusal contract, copied verbatim from the frozen product module
# astrid/packs/h3_av/shared/attention_broker.py @ release/19/plan-151 7e038ddd.
# --------------------------------------------------------------------------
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


def _qualified(torch) -> dict:
    """Which SDPA backends this GPU qualifies, asked of torch itself."""
    import torch.backends.cuda as cuda

    def ask(fn, *a):
        try:
            return bool(fn(*a))
        except Exception:
            return False

    return {
        "flash": ask(cuda.can_use_flash_attention),
        "efficient": ask(cuda.can_use_efficient_attention),
        "cudnn": ask(getattr(cuda, "can_use_cudnn_attention", lambda: False)),
        "math": True,
    }


def _share_from_masses(acc_span, acc_rest, l_span, l_rest, gain):
    """``attention_broker.compose``'s one-share step, in unnormalised form.

    compose moves mass on one softmax row: ``held = sum_{j in S} p_j`` and
    ``rest = sum_{j not in S} p_j``; ``other = (held + rest - g*held) / rest``;
    ``p'_j = g*p_j`` for ``j in S`` else ``other*p_j``.  With unnormalised
    ``p`` the shared normaliser cancels, so ``out = (g*A_S + other*A_R) / (g*l_S + other*l_R)``
    where ``A`` are the span/rest value accumulators.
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
    import torch.nn.functional as F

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

def _run_length(torch, B, H, Q, D, start, end, gain, block, backends):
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

    out = {}

    reset()
    t0 = time.perf_counter()
    o_online = _span_mass_online(torch, q, k, v, start, end, gain, block)
    torch.cuda.synchronize()
    out["span_mass"] = {"peak_bytes": peak(), "step_s": time.perf_counter() - t0}

    reset()
    t0 = time.perf_counter()
    o_ref = _span_mass_reference(torch, q, k, v, start, end, gain)
    torch.cuda.synchronize()
    out["span_ref"] = {"peak_bytes": peak(), "step_s": time.perf_counter() - t0}

    diff = (o_online.float() - o_ref.float()).abs()
    out["share_match"] = {
        "max_abs_diff": float(diff.max()),
        "mean_abs_diff": float(diff.mean()),
        "matches": float(diff.max()) < 2e-2,
    }

    enum = {"flash": SDPBackend.FLASH_ATTENTION,
            "efficient": SDPBackend.EFFICIENT_ATTENTION,
            "math": SDPBackend.MATH}
    try:
        enum["cudnn"] = SDPBackend.CUDNN_ATTENTION
    except AttributeError:
        pass

    bias = torch.zeros(B, H, Q, Q, device=dev, dtype=dtype)
    bias[..., start:end] = math.log(max(gain, 1e-6))
    per = {}
    for name in backends:
        try:
            reset()
            t0 = time.perf_counter()
            with sdpa_kernel([enum[name]]):
                o = F.scaled_dot_product_attention(q, k, v, attn_mask=bias)
            torch.cuda.synchronize()
            per[name] = {"ok": True, "peak_bytes": peak(),
                         "step_s": time.perf_counter() - t0,
                         "checksum": float(o.float().abs().mean())}
        except Exception as exc:
            per[name] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
    out["dense_bias"] = per
    out["dense_bias_tensor_bytes"] = int(bias.numel() * bias.element_size())
    del bias, o_online, o_ref
    torch.cuda.empty_cache()
    return out


@app.function(
    gpu="L40S", cpu=8, memory=65536, timeout=600, retries=0,
    min_containers=0, max_containers=1, scaledown_window=2, image=image,
)
def probe() -> dict:
    import torch

    qual = _qualified(torch)
    backend_order = [n for n in ("flash", "efficient", "cudnn", "math") if qual.get(n)]
    out = {
        "schema": "astrid.probe2.result/v1",
        "app": APP_NAME,
        "image_id_pin": IMAGE_ID,
        "gpu": torch.cuda.get_device_name(0),
        "gpu_total_mib": int(torch.cuda.get_device_properties(0).total_memory / (1 << 20)),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "backends_qualified": qual,
        "backends_run": backend_order,
        "refusal_contract": {
            "dense_token_ceiling": DENSE_TOKEN_CEILING,
            "vram_delta_ceiling_bytes": VRAM_DELTA_CEILING_BYTES,
            "step_overhead_ceiling_pct": STEP_OVERHEAD_CEILING_PCT,
        },
        "span": {"start": 2048, "end": 6144, "gain": 0.5, "block": 2048},
        "measurements": {},
        "refusals": {},
    }

    B, H, D, BLOCK = 1, 2, 128, 2048
    start, end, gain = 2048, 6144, 0.5

    for Q in (12287, 12288):
        r = _run_length(torch, B, H, Q, D, start, end, gain, BLOCK, backend_order)
        out["measurements"][str(Q)] = r

        ramp_peak = r["span_mass"]["peak_bytes"]
        dense_peaks = [v["peak_bytes"] for v in r["dense_bias"].values() if v.get("ok")]
        worst = max(dense_peaks or [0])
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
            "dense_worst_peak_bytes": worst,
            "ramp_peak_bytes": ramp_peak,
            "delta_bytes": worst - ramp_peak,
            "delta_mib": round((worst - ramp_peak) / (1 << 20), 1),
            "verdict": verdict,
            "detail": detail[:400],
            "sample_entered": entered["called"],
            "span_vs_dense_step_pct": (
                round(100.0 * (r["span_mass"]["step_s"] - fastest) / fastest, 2) if fastest else None
            ),
        }

    out["env"] = {"MODAL_ENVIRONMENT": os.environ.get("MODAL_ENVIRONMENT", "")}
    return out


if __name__ == "__main__":
    print("PROBE2_RESULT_JSON " + json.dumps(probe.remote(), sort_keys=True))
