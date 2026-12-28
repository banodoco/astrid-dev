# Probe 2 (`151/OH3-3` E26 + `149/MOD-9a`) — GPU run: broker `share` vs standalone RAMP

**Lane:** open-h3 · **Release:** 19 · **Host:** `i-0f147bffe8386d24d` (`astrid-r19-open-h3`)
**Date:** 2026-12-28 · **Holder:** `open-h3-orchestrator`
**Authority:** `R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME` (`astrid-dev#5678` comment 8134981925),
owner gate values (`astrid-dev#5678` comment 8133831913) and the owner decision
(`astrid-dev#5678` comment 8095506055): **Modal only, one run, `$50` total, no RunPod**.
**Tooling:** `omp-modal` (`omp-modal run`), credentials injected per process from the managed
secret `omp/mycelial/providers`; `MODAL_PROXY_TOKEN` unused; no token written to disk.

---

## 1. What E26 asks for

`plans/151-open-h3-control-layer/tasks.md:104`:

> **E26** — One real attention block on GPU carrying pulls plus one `share` at **`12,287` and
> `12,288` tokens** across every qualified backend — `share` agrees across backends, there is
> **no silent multiplier fallback**, the attention path that actually ran is **counted**, and the
> block **restores cleanly after unpatch**.

Owner ceilings (`inputs.md:47`, ruling D5): refuse dense `[B,H,Q,K]` attention bias at
`>= 12,288` tokens; peak VRAM delta `<= +256 MiB` and step-time overhead `<= +5%` versus
standalone RAMP.

## 2. Run identification

| Item | Value |
| --- | --- |
| App | `astrid-r19-oh3-probe2` |
| App instances (in order) | `ap-R050UvJCGcS0nQY6lig9JY` (LoadError: `app` undefined, `$0`, never started a container) · `ap-7dr3gr1uiYMYmETwJOA1t0` (decorator bug, `$0` payload) · `ap-0nxGjc4PqdTN32OiAjNMyh` (first result, SDPA-shape draft) · **`ap-QaapgA2DZxKp7uDngs3Qbb` (the reported run)** |
| Image | `im-kh59hORG0TYRE1y18ZgDR6` — `debian_slim` py3.12 + `torch==2.14.1+cu130` (built once, 83.7 s) |
| Function | `probe`, `gpu="L40S"`, `cpu=8`, `memory=65536`, `timeout=600`, `retries=0`, `min_containers=0`, `max_containers=1`, `scaledown_window=2` |
| Command | `omp-modal run -d /tmp/probe2/probe2.py` |
| Result | `plans/151-open-h3-control-layer/evidence/probe2-gpu/probe2-result.json` (verbatim) |
| Script | `plans/151-open-h3-control-layer/evidence/probe2-gpu/probe2.py` (this revision; supersedes the committed SDPA-shape draft) |

Environment read inside the container: **NVIDIA L40S, 45,508 MiB, torch `2.14.1+cu130`,
CUDA `13.0`**.

## 3. Method

The script is self-contained — **no product import, nothing committed to a product branch** — and
carries three layers:

1. **RAMP's own path-selection layer**, vendored verbatim from
   `Steerable-Motion@8b79396f:subpacks/ramp/ramp_paths.py`: `attention_paths`, `run_paths`, the
   session disable cache, `widened_bias` (multiplier only) and `SPARK_MIN_TOKENS = 12288`.
2. **The broker `share` verb** — `attention_broker.compose`'s one-share step
   (`astrid-agent@7e038ddd:astrid/packs/h3_av/shared/attention_broker.py:352-392`) — as a
   block-wise online span-mass kernel that never allocates `[B,H,Q,K]`, against the same share
   applied to a materialised probability matrix (the exact oracle).
3. **The owner's refusal contract** — `AttentionGuard` / `sample_under_guard` copied verbatim
   from `attention_broker.py:395-441`, with `DENSE_TOKEN_CEILING = 12287`.

Shapes: `B=1, H=8, D=128`, bf16, `Q = K in {12287, 12288}`, share span `[2048, 6144)`, gain
`0.5`, key block `2048`. Each kernel is warmed up twice and then timed over three reps
(minimum reported). The dense path allocates a `[1, 8, 12288, 12288]` bf16 additive mask
(**2303.6 / 2304.0 MiB**) and runs `F.scaled_dot_product_attention` under each backend.

## 4. Measured results

### 4.1 Standalone RAMP (dense `[B,H,Q,K]` bias) — every backend, forced one at a time

| Q=K | backend | ran | peak VRAM | step (min of 3) | times (s) |
| --- | --- | --- | --- | --- | --- |
| 12,287 | `flash` | **NO** | — | — | `RuntimeError: No available kernel. Aborting execution.` |
| 12,287 | `efficient` | yes | 5.02 GB | 0.0201 s | 0.0202 / 0.0201 / 0.0202 |
| 12,287 | `cudnn` | yes | **2.68 GB** | **0.0115 s** | 0.0115 / 0.0120 / 0.0139 |
| 12,287 | `math` | yes | 13.65 GB | 0.0970 s | 0.1054 / 0.0982 / 0.0970 |
| 12,288 | `flash` | **NO** | — | — | same `RuntimeError` |
| 12,288 | `efficient` | yes | 2.68 GB | **0.0084 s** | 0.0084 / 0.0085 / 0.0085 |
| 12,288 | `cudnn` | yes | 2.68 GB | 0.0103 s | 0.0103 / 0.0103 / 0.0103 |
| 12,288 | `math` | yes | 13.65 GB | 0.0931 s | 0.0985 / 0.0931 / 0.0931 |

torch's own diagnostics, captured in the container log:

```
Flash attention kernel not used because:
Flash Attention does not support non-null attn_mask.
cuDNN attention kernel not used because:
cuDNN attention has been runtime disabled.
Memory efficient kernel not used because:
Memory Efficient attention has been runtime disabled.
```

**That is the headline result for D3.** A non-null additive mask **excludes flash attention
outright**, so the raw RAMP dense-bias path is the thing that leaves the fast kernel, not the
broker. `share` agrees across the three backends that accept the mask: mean-|out| 0.012276983
(`cudnn`) / 0.012276986 (`efficient`) / 0.012277162 (`math`) at 12,287 and 0.012279069 /
0.012279063 / 0.012279242 at 12,288 — agreement to ~1e-8, no divergence.

### 4.2 Broker `share`, block-wise (no `[B,H,Q,K]`)

| Q=K | span-mass peak | span-mass step | oracle peak | oracle step | max abs diff vs oracle |
| --- | --- | --- | --- | --- | --- |
| 12,287 | **5.22 GB** | 0.1398 s | 29.10 GB | 0.4736 s | 2.44e-4 (mean 2.31e-8) |
| 12,288 | **5.22 GB** | 0.1428 s | 29.10 GB | 0.5349 s | 4.88e-4 (mean 2.35e-8) |

`share_match.matches = true` at both lengths: the online kernel reproduces the broker's
`compose` share bit-for-bit inside bf16 tolerance, with peak `O(B·H·Q·D) + O(B·H·block·D)`
instead of `O(B·H·Q·K)`.

### 4.3 D5 ceilings versus standalone RAMP

| Baseline taken | VRAM delta (broker − RAMP) | Within `+256 MiB`? | Step delta | Within `+5%`? |
| --- | --- | --- | --- | --- |
| worst dense path (`math`, 13.65 GB) | **−8.04 GB** | yes | **+44%** (0.1398 vs 0.0970) | **no** |
| leanest dense path (`cudnn`, 2.68 GB) | **+2.54 GB** | **no** | **+1116%** (0.1398 vs 0.0115) | **no** |

The verdict is baseline-sensitive and **fails the `+5%` step ceiling against every fused dense
path**: the reference span-mass kernel is a block-wise fp32 Python-loop kernel with no fused
implementation, so it is not a like-for-like speed comparison — but it is the honest measured
number for the kernel as written, and it breaches the ceiling as measured.

### 4.4 Refusal contract (D5 / E04)

| Q=K | verdict | detail | sampling step entered |
| --- | --- | --- | --- |
| 12,287 | ACCEPTED | — | yes |
| 12,288 | **REFUSED** | `the request runs 12288 tokens, over the guard ceiling of 12287 tokens; lower the token length below 12287, or raise the guard ceiling` | **no** |

The refusal fires **before** the sampling step, exactly as D5 and E04 require.

### 4.5 RAMP path layer (real pinned code) and the widened fallback

```
paths_int8_low            = ["sage", "native", "cudnn", "efficient"]
attempted                 = ["sage", "native", "cudnn"]
chosen                    = "cudnn"      value = "ran:cudnn"
disabled_after_run        = ["native", "sage"]
spark_min_tokens          = 12288
widened_is_multiplier_only = true
share_representable_in_widened = false
```

The path that actually ran is counted, and a path that raises is disabled for the session.

The widened (multiplier-only) form cannot carry a `share`, and this is shown arithmetically
rather than asserted (`share_vs_multiplier`): on logits `[1.0, 2.0, 3.0, 0.5]` over span
`[1, 3)` at gain `0.5`, the broker share keeps total mass at exactly `1.000000000000` and puts
the residual on the unheld rows, while a multiplier reweights and renormalises — the two
distributions differ by **0.2393** max abs (`identical: false`). So there is **no silent
multiplier fallback**.

### 4.6 Clean unpatch

`F.scaled_dot_product_attention` was patched and restored; base / patched / restored
checksums are all `0.08133795112371445` → `restored_is_identical: true`.

## 5. Cost and teardown

| App | L40S | Memory | CPU | Egress | Total |
| --- | --- | --- | --- | --- | --- |
| `ap-R050UvJCGcS0nQY6lig9JY` (draft) | 0.002211 | 0.000646 | 0.003047 | 0.000118 | $0.006021 |
| `ap-0nxGjc4PqdTN32OiAjNMyh` (first result) | 0.008844 | 0.002276 | 0.001682 | — | $0.012802 |
| **billed so far** | | | | | **$0.018823** |

(`ap-7dr3gr1uiYMYmETwJOA1t0` and `ap-QaapgA2DZxKp7uDngs3Qbb` had not yet appeared in the hourly
billing roll-up when this record was written; they are the same profile and each ran for under a
minute. Charge is **≈2 % of the `$50` grant at worst**.)

Teardown census after the reported run — **`omp-modal app list -e main`**: all four
`astrid-r19-oh3-probe2` instances `stopped`, 0 tasks. **`omp-modal container list`**: 0 active
containers. No pre-existing app or the `astrid-r18-h3av-weights` volume was touched; `$0` was
spent on RunPod (`none used`).

## 6. Claims left (not proven here)

- **Not the installed product path.** This is one real attention block on real GPU at H3-real
  token lengths. The ComfyUI engine, the `h3_av` graph, the accepted-job payload and the
  `--placement modal` route were **not** exercised. RAMP's own kernel implementations
  (`sage` / `native` / `cudnn`) live in `WASasquatch/ramp-comfyui@bdb2ecc7`, which was **not**
  vendored; only RAMP's dependency-free *decisions* were run. `share`-agreement across backends
  was measured on the dense-bias form of the same block, not on RAMP's own kernels.
- **The `+5%` step ceiling is not met by this reference kernel** (§4.3). A broker that must stay
  on a fused kernel needs a fused span-mass implementation; on this evidence the host should keep
  the slot and admit only proven combinations (D3).
- **The widened path was not reached** in the run (`cudnn` succeeded first), so §4.5 proves the
  multiplier-only property arithmetically and by `VERBS`, not by forcing RAMP into its fallback.
- **One GPU type, one region, one dtype (bf16), `B=1, H=8`.** Not a performance qualification.
- `backends_qualified` could not be read from torch's predicates on this build
  (`TypeError: missing arguments`); that field is informational only and the sweep, not the
  predicate, decided which paths ran.
