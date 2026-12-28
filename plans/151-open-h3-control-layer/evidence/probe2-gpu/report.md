# Probe 2 (`151/OH3-3` E26 + `149/MOD-9a`) — GPU probe scaffolding and first-launch receipt

**Lane:** open-h3 · **Release:** 19 · **Host:** `i-0f147bffe8386d24d` (`astrid-r19-open-h3`)
**Date:** 2026-12-28 · **Holder:** `open-h3-orchestrator`
**Authority:** `R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME` (`astrid-dev#5678` comment 8134981925) and the owner's six gate values (`astrid-dev#5678` comment 8133831913). Sole holder, Modal only, `$50` total, no RunPod.
**Spend this record:** **`$0`** — Modal creds resolve via `omp-modal` and no container was ever started (§3).

---

## 1. What E26 actually asks for (read off the frozen pin `7e038ddd`)

From `plans/151-open-h3-control-layer/tasks.md:104`:

> **E26** — One real attention block on GPU carrying pulls plus one `share` at **`12,287` and `12,288` tokens across every qualified backend** — `share` agrees across backends, there is **no silent multiplier fallback**, the attention path that actually ran is **counted**, and the block **restores cleanly after unpatch**.

Plus the owner's ceilings (`plans/151-open-h3-control-layer/inputs.md:47`, ruling D5): refuse dense `[B,H,Q,K]` bias at `>= 12,288` tokens; peak VRAM delta `<= +256 MiB` and step-time overhead `<= +5%` vs standalone RAMP.

### 1.1 The qualified backend set (corrected finding)

The frozen trees name **one** selected H3 backend, not a torch-SDPA list:

- Selected backend: ComfyUI `ModelAttentionBackend` node with `attention="comfy kitchen attention"` — `astrid-agent:astrid/packs/h3_av/shared/generation.py:2020`; launched `--use-ck-attention --disable-comfy-compiler` (`generation.py:974`).
- The **candidate** backend set for the matrix is RAMP's own fallback list — `["patch","corrected","sage","native","cudnn","efficient"]` then `"widened"` — `Steerable-Motion:subpacks/ramp/ramp_paths.py:404-417`.
- ⇒ Probe 2 must force/observe **RAMP's** path names, **not** `torch.nn.attention.SDPBackend`. A SDPA-backend sweep measures the wrong thing.

### 1.2 The `share` verb is over the **key** axis

`astrid/packs/h3_av/shared/attention_broker.py:352-392` (`compose`) moves mass on one softmax row over the **key** span `S`: `held = Σ_{j∈S} p_j`, `rest = Σ_{j∉S} p_j`, `other = (held + rest − g·held)/rest`, `p'_j = g·p_j (j∈S)` else `other·p_j`. Total mass is preserved (the `other` term is what makes it a *share*, not a scale) — so a plain multiplicative reference is wrong by construction and must not be used as the oracle.

### 1.3 The 12,288 refusal is a **contract**, not yet code

No `12288` predicate exists in `astrid-agent`. `AttentionGuard` (`attention_broker.py:395-441`) carries generic ceilings only; its placeholders are `DEFAULT_PEAK_VRAM_BYTES = 64 GiB` and `DEFAULT_TOKEN_LENGTH = 1 << 17 = 131072` (`attention_step.py:81-90`). The refusal lives at `inputs.md:47` (D5) and `tasks.md:83` (E04: "A combination that would need a dense `[B,H,Q,K]` bias — refuse before sampling, with the peak VRAM stated"). RAMP's fixture carries `SPARK_MIN_TOKENS = 12288` (`ramp_paths.py:33`), defined but unused.

---

## 2. Delivered this tick (`$0` CPU)

### 2.1 `validate_algebra.py` — PASS

A pure-Python proof that the block-wise **span-mass kernel** (no `[B,H,Q,K]` tensor) is *exact* against the broker's `compose` share rule:

```
block= 1  max_abs_diff=4.441e-16  OK
block= 2  max_abs_diff=4.441e-16  OK
block= 3  max_abs_diff=4.441e-16  OK
block= 5  max_abs_diff=4.441e-16  OK
block= 7  max_abs_diff=4.441e-16  OK
block=16  max_abs_diff=4.441e-16  OK

WORST max_abs_diff across block sizes = 4.441e-16
RESULT: PASS
```

fp64 round-off only, and **invariant under block size** — the online (flash-style) pass reproduces the broker algebra bit-for-bit with `O(B·H·Q·D) + O(B·H·block·D)` peak instead of `O(B·H·Q·K)`. This is the CPU half of E26's "`share` agrees … no silent multiplier fallback".

### 2.2 `probe2.py` — GPU probe, launched and **failed pre-spend**

Scratch Modal script (no product import, nothing committed to a product branch). First launch:

```
$ omp-modal run probe2.py
Traceback (most recent call last):
  File "/tmp/probe2/probe2.py", line 251, in <module>
    @app.function(
NameError: name 'app' is not defined
```

Local `NameError` before app construction → **no image build, no container, `$0`**. Fixed in place (the `app = modal.App(APP_NAME)` line had been lost from the draft).

### 2.3 Preflight receipt (`omp-modal` on `i-0f147bffe8386d24d`)

- `omp-modal container list` → **0 active containers**.
- `omp-modal app list -e main` → 7 apps; 3 `maple-v39-*` `stopped` (0 tasks), `astrid-cloud-tools` + `astrid-cloud-tools-ace-r18` `deployed`, `artcompute-p0-smoke`, `test-sandbox-check`. No orphan container.
- IAM resolves from secret `omp/mycelial/providers` per process; `MODAL_PROXY_TOKEN` unused; no token persisted.

---

## 3. Next tick (exact next step)

Relaunch with the corrected framing (backend = ck-attention + RAMP path list, one real H3 block from the pinned engine, dead-man `omp-modal app stop`, pre/post census). The single `$50` grant is untouched. `probe2.py` as committed is the SDPA-shape draft and **supersedes nothing**: the corrected script must (a) build the H3 block from the pinned engine/weights, (b) force each RAMP path and *count which ran*, (c) carry pulls + one `share` at `12,287` and `12,288`, (d) prove clean unpatch, (e) apply the D5 ceilings.
