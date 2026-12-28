# Probe 2 rerun (`151/OH3-3` E26 + `149/MOD-9a`) — the pinned fused span-mass kernel on GPU

**Lane:** open-h3 · **Release:** 19 · **Host:** `i-0f147bffe8386d24d` (`astrid-r19-open-h3`)
**Date:** 2026-12-28 · **Holder:** `open-h3-orchestrator` · **Pin:** `banodoco/astrid-agent@e26129bf6efb6562e458385f84fec5c5079556a4`
**Authority:** owner DECISION `astrid-dev#5678` comment 8137842179 (same single authorization as `#5140/8137837700`); original terms `#5678/8095506055`; venue/pin home `#5678/8134981925`.
**Tooling:** `~/.local/bin/omp-modal`; credentials injected per process from the managed secret `omp/mycelial/providers`; `MODAL_PROXY_TOKEN` unused; no token written to disk. Modal only, `$50` cumulative cap, no RunPod.

---

## 1. What this run answers

The first Probe 2 (`astrid-dev#5678/8135741683`, app `astrid-r19-oh3-probe2`) measured a **reference**
block-wise fp32 Python-loop span-mass kernel and breached the frozen D5 step ceiling (`+44%` vs `math`,
`+1116%` vs `cudnn`). Option (a) at the time held `151/OH3-3`'s GPU-admission claim honestly **unmet**
(`#5678/8135869069`). `151/OH3-3.1` then landed `e26129bf6`, which adds a **capability matrix** to the
broker's one `share` redistribution: the materialised dense `[B,H,Q,K]` path stays one entry, and a
`fused-span-mass` entry computes the same row from the resolved spans without ever building that bias.

This run measures **the pinned fused kernel**, not a hand-vendored copy, and re-runs the refusal contract.

## 2. Provenance — the pin's own bytes

The harness embeds `astrid-agent@e26129bf6` `astrid/packs/h3_av/shared/{attention_broker,engine_facts,errors,request}.py`
**verbatim** (base64) and re-checks each sha256 **inside the container before import**; only the three
relative imports are supplied, as the pinned files themselves, with a facts shim standing in for
`cli.install_engine_facts()`. `provider_admission.py` supplies `ATTENTION='attention'`,
`ATTENTION_MODES=('pull','share')`.

| file | sha256 (verified in-container) |
| --- | --- |
| `attention_broker.py` | `895eeee3004fcf00983ee9669c7011ca9bb8c55ee9723821b5945ca356835cad` |
| `engine_facts.py` | `6663e5540a849dfa68f2fb87f638b98d217df5d6b8b214db27bc17f5edcb4d71` |
| `errors.py` | `5216ddf1b67f41ca697edb6b733b47736816cda50effd016bf1292d6a441fd92` |
| `request.py` | `aa2d12d5320d9ec41d6a36b68cbb9772356502cd6c66212ebc6f96699531fbf5` |
| `provider_admission.py` | `b68fb18430b142793084b2b90d469619894b2195ff74e4f0dc2c2117a46d4122` |

Kernel matrix read from the pin: `fused-span-mass` declares `peak_vram_delta_bytes = 24 MiB`,
`step_time_overhead = 0.01`, `token_ceiling = 1 << 20`; `dense-bias` declares `256 MiB / 0.05 / 12_287`.
D5 budget: `D5_PEAK_VRAM_DELTA_BYTES = 256 MiB`, `D5_STEP_TIME_OVERHEAD = 0.05`,
`D5_DENSE_TOKEN_CEILING = 12_288`.

## 3. Run identification

| Item | Value |
| --- | --- |
| App | `astrid-r19-oh3-probe2-fused` |
| Run | `ap-I9EDxqONSYJpgPRlO1aPHx` — https://modal.com/apps/peteromallet/main/ap-I9EDxqONSYJpgPRlO1aPHx |
| Reader (CPU only, `$0`) | `ap-RiyDlwizKdK2Rcnj8fOUdX` |
| Image | `im-VxXdTYRhYI4ybzrvzqyLlQ` — `debian_slim` py3.12 + `torch==2.14.1+cu130` (cached from the first run) |
| Function | `probe`, `gpu="L40S"`, `cpu=8`, `memory=65536`, `timeout=600`, `retries=0`, `min_containers=0`, `max_containers=1`, `scaledown_window=2` |
| Command | `omp-modal run /tmp/probe2r/probe2r.py` |
| Environment read in-container | NVIDIA L40S, 45,508 MiB, torch `2.14.1+cu130`, CUDA `13.0` |

## 4. Measured results

### 4.1 Fused broker block vs standalone RAMP dense `[B,H,Q,K]` bias

`B=1, H=8, D=128`, bf16, share span `[2048, 6144)`, gain `0.5`; each backend warmed twice and timed over
three reps (minimum reported); per-call peak-allocated VRAM from `torch.cuda.max_memory_allocated()`.

| Q | baseline | RAMP peak | broker peak | Δ VRAM | RAMP step | broker step | Δ step |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12,287 | `cudnn` (leanest dense) | 25,166,848 B | 25,191,424 B | **+24,576 B (+24 KiB)** | 0.008307 s | 0.005662 s | **−31.85%** |
| 12,287 | `efficient` | 327,156,736 B | 25,191,424 B | −287.9 MiB | 0.009130 s | 0.008279 s | −9.32% |
| 12,287 | `math` (worst dense) | 11,073,061,376 B | 25,191,424 B | **−10.29 GiB** | 0.100583 s | 0.084570 s | −15.92% |
| 12,288 | `cudnn` | 25,166,848 B | 25,191,424 B | **+24,576 B** | 0.005574 s | 0.005616 s | **+0.75%** |
| 12,288 | `efficient` | 25,166,848 B | 25,191,424 B | +24,576 B | 0.006904 s | 0.007297 s | +5.69% |
| 12,288 | `math` | 11,073,061,376 B | 25,191,424 B | **−10.29 GiB** | 0.092437 s | 0.083555 s | −9.61% |

**Verdict against the frozen D5 budget.** Leanest-baseline VRAM delta **+24,576 B ≤ +256 MiB**; worst-baseline
delta **−11,047,869,952 B (−10.29 GiB)**. Fastest-arm step overhead at 12,288 **+0.75% ≤ +5%**; at 12,287
**−31.85%**. Both ceilings met.

### 4.2 Why the fused path wins structurally

Standalone RAMP's dense additive bias **excludes flash attention outright** — torch's own diagnostic in the
container log:

```
Flash attention kernel not used because:
Flash Attention does not support non-null attn_mask.
```
→ `RuntimeError: No available kernel. Aborting execution.` for the forced `flash` backend.

The broker's fused path never builds the bias, so it **does** run `flash` (0.005616 s at 12,288 — the
fastest arm in the table). The gain is not a tuning margin; it is the removal of the mask.

### 4.3 Refusal contract (pinned `admit_kernel` / `select_kernel` / `sample_under_guard`)

| Q | `admit_kernel(dense-bias)` | `select_kernel` | `sample_under_guard(kernel=dense-bias)` | sampling step entered | `sample_under_guard(kernel=fused-span-mass)` |
| --- | --- | --- | --- | --- | --- |
| 12,287 | ADMITTED | `dense-bias` | ADMITTED | yes | ADMITTED |
| 12,288 | **REFUSED** — *"the 'dense-bias' kernel serves at most 12287 tokens, not 12288"* | **`fused-span-mass`** | **REFUSED** | **`false`** | ADMITTED |

Dense attention bias at **≥ 12,288 tokens is refused before the sampling step is entered**, exactly as D5
and E04 require: the request is not absorbed, it moves to the fused kernel or is refused.

### 4.4 Agreement — no silent substitution

Pinned `_fused_redistribution` vs pinned `_dense_redistribution` on the same 12,288-row share:
**bit-identical at 12,287**; at 12,288 max abs diff **2.7e-20** (8,192 of 12,288 rows differ in the last
ulp — the harness field rounds to `0.0` at 1e-18). The pinned kernels' own CPU cost on the row:
`dense-bias` **0.002641 s** vs `fused-span-mass` **0.001993 s** (−24.5%).

## 5. Cost and teardown

| App | Charge (rolled up) |
| --- | --- |
| `ap-0nxGjc4PqdTN32OiAjNMyh` (`astrid-r19-oh3-probe2`, first run) | $0.01280183 |
| `ap-QaapgA2DZxKp7uDngs3Qbb` (`astrid-r19-oh3-probe2`, first run) | $0.00800157 |
| `ap-R050UvJCGcS0nQY6lig9JY` (`astrid-r19-oh3-probe2`, first run) | $0.00602080 |
| **rolled up so far** | **$0.026824** |

The rerun's two apps each ran under a minute and land in the next hourly billing bucket. Worst case against
the **$50 cumulative Modal cap ≤ $0.04 (≈0.08%)**. No RunPod, no paid retries, no other probes.

Teardown census after the run — `omp-modal app list -e main`: `astrid-r19-oh3-probe2-fused`
(`ap-I9EDxqONSYJpgPRlO1aPHx`) **stopped, 0 tasks**; `astrid-r19-oh3-probe2-read`
(`ap-RiyDlwizKdK2Rcnj8fOUdX`) **stopped, 0 tasks**. `omp-modal container list`: **0 active containers**.
No pre-existing app or the `astrid-r18-h3av-weights` volume was touched; `release/18/*` untouched.

## 6. Claims left (not proven here)

- **Not the installed product path.** One real attention block on real GPU at H3-real token lengths. The
  ComfyUI engine, the `h3_av` graph, the accepted-job payload and the `--placement modal` route were **not**
  exercised. RAMP's own kernel implementations (`sage`/`native`/`cudnn`, `WASasquatch/ramp-comfyui`) were not
  vendored; the baseline is the dense `[B,H,Q,K]` bias path, not RAMP's own fused kernels.
- **Baseline sensitivity.** The dense arm's 288 MiB bias was allocated *before* the timing window and so is
  **not charged** to the RAMP baseline. Charging it moves the broker further below the ceiling, so the
  `+24 KiB` reading is the worst case for the broker, not the flattering one. `efficient` at 12,288 reads
  `+5.69%`, just over the ceiling on that one backend pairing — the arm-minimum is `+0.75%`.
- **One GPU type, one region, one dtype (bf16), `B=1, H=8`.** Not a performance qualification.
- The rerun is **one additional run** under the owner's authorization; no further GPU spend is requested.

## 7. Files

| File | What |
| --- | --- |
| `probe2r-result.json` | verbatim result payload returned by the run (and stored in the Modal Dict) |
| `probe2r.py` | the harness as launched, with the pinned sources embedded |
| `build.py` | generator that extracts the pinned files and embeds them |
| `read-result.py` | CPU-only reader for the durable Modal Dict |
| `billing.json` | `omp-modal billing report --for today -r h --json` |
