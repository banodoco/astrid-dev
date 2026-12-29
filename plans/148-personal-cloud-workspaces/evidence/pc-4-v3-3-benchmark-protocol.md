# Plan 148a — `PC-4` / Conditional `PC-5` Benchmark Protocol (`V3-3`, Proposed)

- **Status:** **PROPOSED — AWAITING OWNER GO (`@peteromallet`).** This document fixes the concrete numeric definitions required by independent Pass-3 finding `V3-3` ([Pass 3 sense check](pass-3-148a-codex-astra-sense-check.md#v3-3-blocking--the-benchmark-still-permits-different-verdicts-from-the-same-observations)) so `@peteromallet` can approve, adjust, or decline `PC-4` in one reply. **It grants zero spend, zero AWS/S3/KMS/IAM provisioning, zero machine launch, zero real-film authorization, and zero `PC-4` dispatch authority.**
- **Applies to:** `PC-4` Exit Test (b) (`148a`) and, if and only if triggered by a valid original-media failure, conditional `PC-5` repeat Exit Test (b) (`148b`).
- **Preconditions already satisfied (`$0` spend, zero release merges):** `PC-1` ([pc-1-baseline-and-fixtures.md](pc-1-baseline-and-fixtures.md)), `PC-3a` ([pc-3a-proof.md](pc-3a-proof.md)), `PC-2` ([pc-2-proof.md](pc-2-proof.md)), and `PC-3` ([pc-3-proof.md](pc-3-proof.md)) are complete on isolated `project/148a-cloud-workspace` branches.

## 1. Benchmark arms and adjudication rule

Three arms run against the exact same authorized real-film project (`A₁`) and scripted workload on the disposable AWS host:

1. **Original-media Arm 1 — AWS SSM port-forward** to `127.0.0.1:17341` (no proxy transcoding).
2. **Original-media Arm 2 — Tailscale or SSH port-forward** to `127.0.0.1:17341` (no proxy transcoding).
3. **Comparative Arm 3 — Hand-made 540p preview proxies** (comparative evidence only; **never** rescues a failing original-media arm).

**Single-arm all-criteria rule (`V3-3`):**
- `148a` **PASSES** (and `148b` / `PC-5` is skipped as no-op, deferring proxies to R21 Rust) **if and only if** at least one valid original-media arm (Arm 1 OR Arm 2) satisfies **all three** numeric criteria below in the same complete run. Metrics are **never** cherry-picked across arms.
- `148a` **FAILS** (activating conditional `148b` / `PC-5`) **if and only if** every executed original-media arm has a complete, valid measurement set and **none** satisfies all three criteria.
- **Invalid or incomplete measurements block adjudication** (never auto-trigger `148b` and never auto-pass `148a`).

## 2. Proposed numeric definitions (for Owner confirmation)

| Metric | Measurement boundary & method | Pass threshold (recommended default) | Recorded artifacts |
| --- | --- | --- | --- |
| **Seek latency (`p95`)** | 20 pre-seeded pseudo-random target timestamps across cuts during active session (`seed` fixed and logged before first run). **Start event:** `performance.now()` immediately before issuing the editor seek action (`video.currentTime = target`). **End event:** first painted video frame at `target` observed via `requestVideoFrameCallback` (fallback: `seeked` event + `requestAnimationFrame` paint timestamp; method logged). **Percentile:** nearest-rank `p95` over **all 20** observations: sort ascending `s[1..20]`, `p95 = s[ceil(0.95 * 20)] = s[19]`. Zero samples discarded. | `p95 < 500 ms` (`s[19] < 500 ms`), with `max = s[20]` and all 20 raw samples reported verbatim | All 20 `(target_s, latency_ms)` samples, `p50`, `p95`, `max`, bytes transferred |
| **60 s playback stalls** | Continuous 60.0 s real-time playback across timeline cuts after cold gallery open. **Stall event:** any uninterrupted `<video>` `waiting`→`playing` interval or inter-frame presentation gap `>= 250 ms` (measured via `requestVideoFrameCallback` frame-delta log + media `waiting`/`stalled` listeners) while `paused === false` and not seeking. | **`0` stalls** (`>= 250 ms`) over the full 60.0 s window | Frame-delta histogram, max inter-frame gap (`ms`), count and timestamps of any `waiting`/`stalled` events |
| **Concurrent agent chat responsiveness** | During the 60.0 s playback window, submit 3 scripted non-destructive agent edit/inspection prompts against Film `A₁` (at `t = 10 s`, `t = 25 s`, `t = 40 s`). **Start event:** prompt submit timestamp (`POST` dispatch). **Acknowledgement event:** first visible agent response / streaming acknowledgement rendered in the UI, and mutation receipt committed without inducing a playback stall (`>= 250 ms`). | **First visible acknowledgement `<= 5,000 ms`** for all 3 prompts, and **zero** induced playback stalls (`>= 250 ms`) | Per-prompt `(submit_ms, first_ack_ms, commit_ms)` and concurrent playback stall count |

## 3. Additional required `PC-4` measurements (logged, non-cherry-picked)

- **Cold gallery open time** (`ms` from navigation to first rendered gallery frame + ready media index).
- **Exit Test (a) kill-box cold restore:** wall-clock restore duration (`s`), total bytes transferred from S3 (`MiB`), before/after timeline head revision ID, per-asset original media SHA-256 diff table (`0` mismatches), history/undo/unselected-take fidelity check, clean-Mac external-key recovery check, and explicit missing-key + corrupted-bundle refusal transcripts.
- **Security-gate checklist (completed on synthetic inputs BEFORE any real film touches AWS/S3):** recorded trust boundary + client-side encryption wrapper over private SSE-KMS S3 + non-colocated keys + missing-protection refusal, `?door=` build flag and `17340–17349` whitelist, Origin/Host `403`, session binding + App identity fence, CSRF `415`, fresh actor provisioning, and tunnel auto-reconnect.

## 4. Owner decision items required before `PC-4` starts

1. **V3-3 benchmark protocol:** Accept the recommended defaults in §2 (`p95 = s[19] < 500 ms` across all 20 seeks; `0` playback stalls `>= 250 ms` over 60 s; `<= 5,000 ms` first visible chat ack during playback; single-arm all-criteria rule), or state overrides.
2. **Infrastructure & credentials (`owner_only`):** Confirm or defer the disposable AWS host + non-job Runtime host-service/tunnel route (`banodoco/otto#646` — currently deferred for R20 per `RM#22/8165268216` & `otto#174/8165505819`), private SSE-KMS S3 bucket + scoped IAM, non-colocated client-side key custody, spend cap, authorized real-film copy, and clean-Mac recovery venue.
3. **Timing choice:** Proceed to `PC-4` now (with items 1–2 authorized), or park `148a` cleanly at `PC-3` complete (`4/4` `$0` isolated cards done) until Release 19 publishes / `banodoco/otto#646` is authorized.
