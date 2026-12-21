# Generation-speed 2×2 latency breakdown (Release 19, lane generation-speed)

[Lane brief](../briefs/generation-speed.md) · [Plan 132](../../../plans/132-faster-cloud-takes/plan.md) · [Plan 54](../../../plans/54-warm-latency/plan.md) · [Plan 55](../../../plans/55-local-speed/plan.md)

**What this is.** The lane's **first task** (owner go recorded 20 Dec 2026, [PR #5144](https://github.com/banodoco/astrid-dev/pull/5144); Astra finding 3): one unified **cold/warm × local/cloud** latency breakdown, assembled **read-only** from evidence that already exists on `main`, so the owner can accept the ranked bottleneck before any intervention starts. **$0 / CPU-only / no product writes / no new measurement.**

**How to read it.** Every phase is named with its measured share; an explicit `unaccounted` remainder is shown wherever the medians do not sum to the reported wall time. The ranking below is what Plan 132 / 54 / 55 must be sequenced against. Cells with **no current measurement** are listed under [Missing live cells](#missing-live-cells-owner-spend-go-required) — those are the only places a new (owner-authorized) run is needed.

## Sources (all existing, all on `main`)

| Tag | Measurement | Where |
| --- | --- | --- |
| **R0 cloud** | Warm remote **H3 video** take, 8 Dec 2026, install `f948327b3f89`, one RunPod RTX 5090, 45 takes of 3–5 s | [round 0](../../../plans/54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md) |
| **R13 cloud** | Warm remote **image** job, 14 Nov 2026, build `6a6ab6f4d`, RTX 5090 | [Plan 54 inputs](../../../plans/54-warm-latency/inputs.md#planning-evidence) |
| **R13 local-A** | Warm **Astrid-managed local** image job, 15 Nov 2026, candidate B `a639ff3f` | [Plan 54 inputs](../../../plans/54-warm-latency/inputs.md#planning-evidence) |
| **R13 local-B** | Warm **person's own ComfyUI**, 15 Nov 2026, tester head `9acb55b60`, stand-in engine that answers instantly | [Plan 54 inputs](../../../plans/54-warm-latency/inputs.md#planning-evidence) |

## The 2×2

| | **Local** | **Cloud (rented)** |
| --- | --- | --- |
| **Warm** | person's own ComfyUI **30.2 s** (image, R13 local-B) · Astrid-managed **153–156 s** (image, R13 local-A) | **292 s** H3 video (R0 cloud) · **242–261 s** image (R13 cloud) |
| **Cold** | **not measured** (no current local cold run — see [missing cells](#missing-live-cells-owner-spend-go-required)) | **~17–18 min** first take on a fresh machine (13 m 49 s measured, R13 cloud; round 0 fresh machine adds **≈580 s** setup + **≈150 s** first align) |

The four measured cells are not the same workload: R0 is a video take with a real GPU sample; R13 numbers are image jobs; R13 local-B runs against a **stand-in engine**, so its 0.6 s "execution" is the caller's overhead only, not a real generation.

## Phase breakdown — warm cloud, H3 video (R0; medians, p90 in brackets)

| Phase | Warm s | Cold s | What runs (every job) | Plan home |
| --- | ---: | ---: | --- | --- |
| `admit` | 99 (510) | 18 | Mostly **queue wait**; the host's own part is **≈10 s** (three RunPod REST calls, one lists all pods; a digest of the local source tree) | SP-7, SP-40 |
| `prep` | 12 (14) | 579 | A cold `engines status` on the pod (≈6 s) and the install receipt fetched | SP-19, SP-20 |
| `handoff` | 43 (62) | 40 | ≈12 small files (450 KB), each an upload + PUT + verify + GET + a separate `sha256sum` exec: ≈3.4 s and **76 requests** | SP-4 |
| `pod_start` | 18 (26) | 22 | Unpack the selection, a cold `astrid generate list --json`, an entry-check Python run, a cold `astrid generate` | SP-3 |
| `pod_prepare` | 14 (21) | 14 | H3 build hook: stage and load the workflow twice, a `runtime_inspect` subprocess, `judge_declarations` (not timed inside) | SP-3 |
| `align` | 15 (28) | 156 | pip bootstrap, node restore, `prepare --deps sync` (no change), doctor; verification runs **twice**; each step its own Python process | SP-18, SP-19, SP-22 |
| `run` | 36 (81) | 64 | The ComfyUI prompt: sampler ≈19 s (8 steps × 2.5 s/it), the rest moves a 26 GB text encoder and a 20 GB model in and out of VRAM | model time |
| `finalize` | 36 (65) | 37 | H3 lossless master; delivery verification **twice**; per-pixel mask-preservation check; five cold Python processes declare logs (up to 105 s on masked edits) | SP-14, SP-38 |
| `collect` | 94 (144) | 94 | Every file in `out/`: **69 files, 45 MB**, one of them the take, each in sequential 1 MiB base64 chunks — **109 requests**; then `engines status` again (≈10 s) | SP-4, SP-36 |
| `release` | 13 (16) | 13 | Reset the pod's runtime database and restart it; the task settles only after this | SP-6 |

**Sum check.** Warm medians excluding `admit` sum to **281 s** against the reported warm median of **292 s** → `unaccounted ≈ 11 s` (per-phase medians vs per-take medians, plus the 0–1 s `done_to_end`/`to_collect`/`tail` phases). Cold medians include machine setup and are coarse.

**Rented-path roll-up (warm):** the route only — `admit` liveness, `handoff`, `collect`, `release` — is **≈160 s**; the parts any placement pays — `pod_start`, `pod_prepare`, `align`, `finalize`, `prep`'s `engines status` — are **≈90 s**; the model is **36 s**. Transfer and repeated checks dominate; the GPU sample is **12 %** of the take.

## Phase breakdown — warm local

**Astrid-managed local, image (R13 local-A, `a639ff3f`):** wall **153 / 156 s** = preparation 16.0 / 15.3 + execution 64.9 / 66.4 + collection 31.2 / 31.8 + release 16.7 / 17.4 + **≈24 s outside every host phase** (`unaccounted ≈ 0.2 s`). Inside the machine's job (63.0 / 65.1 s): execute 12.0 / 12.8, engine reuse 1.6 / 1.8, model verification 0.14 / 0.21, collect 0.04, and **≈50 s in no named phase** — a second `unaccounted` block whose candidates (by elimination) are audits, node restore, dependency preparation, doctor and extra Python starts; **SP-1** must split it.

**Person's own ComfyUI, image (R13 local-B, `9acb55b60`):** warm job **30.2 s** (Release 12: 37.3 s), against a stand-in engine:

| Segment | s | Where the time is |
| --- | ---: | --- |
| command start → admission | 17.0 | three Python interpreters; pack scans; source identity (**184 git subprocesses**, 1.8 s) |
| admission → claim | 0.4 | — |
| claim → submit | 11.4 | workflow emission **run three times** (≈6.6 s in the command + ≈3.5 s in the task child); VibeComfy re-hashes loaded packs on each schema lookup (≥3.2 s); 52 ready workflows loaded every call (≈2.8 s); pack scans repeat in-process (1.4 + 1.6 + 1.0 + 4.2 s); `/object_info` fetched 1× by the command and 3× by the child |
| submit → complete | 0.6 | stand-in engine — **not** a real generation |
| complete → exit | 0.65 | — |

Sum 30.05 s vs 30.2 s reported → `unaccounted ≈ 0.15 s`. Here **94 % of the wall time is pre-submit overhead**, not execution.

## Ranked bottleneck (what every intervention is sequenced against)

1. **Cloud warm — transfer:** `collect` 94 s + `handoff` 43 s = **137 s (49 % of the warm take)**, plus `admit`'s ≈10 s host work. Transfer is the single largest cost. → **Plan 132** (R0 ranked items 1, 2, 7, 10, 11).
2. **Cloud warm — repeated checks:** `pod_start` + `pod_prepare` + `align` + `finalize` + `prep` ≈ **95 s (34 %)**, most of it re-verification that changed nothing on a warm lease. → **Plan 132** (items 3, 6, 9) then **Plan 54** resident execution.
3. **Local warm — repeated scans and emission (Astrid-managed):** collection 31 s + ≈24 s outside phases + ≈50 s unaccounted-inside-execution ≈ **105 s** on top of a 65 s execution. → **Plan 55** / **SP-1** meter.
4. **Local warm — pre-submit overhead (person's own ComfyUI):** **28.4 s of 30.2 s** is workflow emission, pack hashing/scans and source identity. → **Plan 55**.
5. **The model itself:** 36 s cloud, ≈19 s of it the sampler. Halving steps is a request setting, not an Astrid change.

This ranks **transfer first, then repeated checks/verification, then local scan-and-emit overhead** — i.e. it satisfies the brief's `Starts when` for Plan 132 ("after the latency breakdown ranks transfer and repeated-check costs highest").

## Missing live cells (owner spend/machine go required)

| Missing cell | Why it is missing | What a run would add |
| --- | --- | --- |
| **Local cold** | No current cold local run exists (13 m 49 s is the *rented* fresh-machine figure) | Install-to-first-take on a pinned local install |
| **Local warm, H3 video** | local-B measured image only; local-A image only | Confirms the local ranking holds for the video-size workload |
| **Re-measure on the rebased base** | R0/R13 ran on pre-R19 code; Plan 132 must be rebased R17→R19 **before** measuring | Before/after on the same instrument after each landing |
| **Real-engine local execution split** | local-B used a stand-in engine | Separates caller overhead from real ComfyUI execution |

All four require a **rented or local machine run**, which the brief and the Lead's Day-1 directive hold until the owner records the separate spend/machine go.

## Provenance and limits

- Assembled read-only from `main` at `2e49bab4`; no product repository was written, no machine claimed, no spend incurred.
- R0 is measured (median of 41 warm / 4 cold takes); R13 figures are measured per the inputs pack; the per-step seconds in the strategy note are estimates and are **not** used here.
- Per-phase medians do not necessarily sum to a per-take median; the `unaccounted` remainders make the gap explicit rather than hiding it.
- The custody chain is untouched by this artifact: it is analysis, not transport, and changes nothing in `astrid-agent`.

## Next step

1. **Owner:** accept this ranking (and, separately, authorize the spend/machine go for the four missing cells).
2. **Then:** Plan 132 rebases R17→R19 and starts its transfer wins against the ranked #1/#2 costs; Plan 54/55 stay on disjoint surfaces with **one shared execution/receipt contract** (Move D, `SP-0a`); Plan 146 rides offline/CPU as a pre-dispatch dependency (its `DP-1` gate — Plan 133 `M9` — is still open; see the lane board).
