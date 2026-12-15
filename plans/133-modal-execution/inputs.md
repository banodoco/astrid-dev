# Inputs — Run a generation job on Modal

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 12 Dec 2026 the owner opened all seven offline [lane](../../releases/18/briefs/portable-generation.md) builds and Release 18 product branches in Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([board #4080](https://github.com/banodoco/astrid-dev/issues/4080)). Build and test the Modal pack offline through M5. No GPU, paid use, deployment, external transfer or publication.

**Prior art:** [RunPod transport](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/runpod/remote_placement.py#L127-L166) couples a pod claim to file transfer. [Modal jobs](https://modal.com/docs/guide/job-queue) return a call ID. [FunctionCall](https://modal.com/docs/reference/modal.FunctionCall) supports cancellation. [Model volumes](https://modal.com/docs/guide/model-weights) let the worker reuse pinned weights. Recheck SDK semantics and pin the supported version at R18-0.

**Approach:** Use a separate `cloud_tools` pack contributing `modal` to `generation.machine`. This intentionally tests that contribution keys can differ from pack names. Keep the optional SDK import inside the admitted entry. Reuse the standard credential references and [Plan 132 transfer findings](../132-faster-cloud-takes/plan.md). Never import RunPod transport or assume a retained lease.

**Challenge:** Reviewed — [Independent Astra planning review](evidence/sense-check.md) accepted the corrected plan at [`9d3b708d`](https://github.com/banodoco/astrid-dev/blob/9d3b708d/plans/133-modal-execution/tasks.md). Recheck on the joined base.

**Proof and limits:** Offline provider doubles and a generated clip exercise the normal task boundary. Simulated responses cannot prove remote capacity, price, cancellation timing, output quality or warm performance. Preserve all [H3 build checks](https://github.com/banodoco/astrid-dev/issues/3819#issuecomment-7560455150).

**Review rounds:** Owner accepted the proposed limit on 12 Dec 2026. R (at most 1 round) by a fresh independent Astra Extra High reviewer after M5 covers lifecycle and cost controls. Planning critiques consume none.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:0fd254af456257f41105872fe92f2ebc9189dc0955b0aebf9e122455e76c38a3
## Owner decisions

The orchestrator adopted the following proposed bounds under the owner’s offline authorization. Live limits require separate approval.

- D1 — Require explicit selection of an operator-deployed, pinned worker. If the selected deployment or approved model cache is absent, give setup instructions before submission. No implicit deployment or provider substitution.
- D2 — Allow one job at a time for the first proof. Require a conservative cost ceiling including setup, storage and transfer or refuse to submit. Plan 34 records separate live consent. The former Plan 132 authorization does not transfer.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Agent `release/18/main` and `release/18/plan-133` were cut and verified on 12 Dec at `fc7f52217183ef595262af63df6bab43e8863234`. Recheck both before admission. Audit available sources on Dev main under R18-0 and reconcile again on the actual Agent base before M1 or M2. Record astrid-agent `release/18/main` and `release/18/plan-133` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch.

## R18-0 audit — 12 Dec 2026

Audited on Dev `25def457a5f5dbd701e3ad0c89436764342f8de9` against a fresh astrid-agent clone. `git rev-parse HEAD` in that clone returned astrid-agent `main` at `3bff5f5358fdf89ee5a331245042e56c48838b4e`, which is not the audit base. `git branch -r --list "origin/release/18/*"` listed `release/18/main`, `plan-12`, `plan-133`, `plan-17`, `plan-25`, `plan-32` and `plan-47`. Remote listing confirmed every one of those branches at `fc7f52217183ef595262af63df6bab43e8863234`. The approved base is an ancestor of the plan head because both are that SHA. Any M1 or M2 checkout must be placed at `fc7f5221` before its proof runs.

**Selectors.** These existing files exist at `fc7f5221` and keep the task proof commands valid: `tests/core/extensions/test_generation_machine_point.py`, `tests/packs/test_b2_integrated_closure.py`, `tests/packs/test_pack_layout_contract.py`, `tests/test_setup_skill_pack.py`, `tests/integrations/test_remote_machine_cpu.py` and `scripts/worker-env/agent-pytest.sh`. These files do not exist yet and their tasks create them: the four `tests/packs/cloud_tools/test_*.py` files and `tests/integrations/test_modal_generation_cpu.py`. There is no `astrid/packs/cloud_tools/` package at the pin.

**Symbols and changed assumptions.** The cited prior art checks out: `PodOps` starts at `astrid/packs/runpod/remote_placement.py:127` in the pinned tree. The `generation.machine` protocol at the pin is lease-shaped — `claim`, `start`, `poll`, `cancel`, `fetch`, `release` in `astrid/packs/generation/extensions/points/machine_protocol.py` — and no durable intent, fence or approval API exists in `placement.py` or `machine_run.py` at the pin. F3 has therefore not landed on `release/18/main`, so the M3 gate stands as written. M1 and M2 must keep their pack-local transport interface free of the lease shape. One planning sentence is now outdated: the release refs are cut, not uncut. No other task scope or proof changed under this audit.

**SDK pin — provisional, recheck at M3.** No `modal` dependency exists at the pin. PyPI listed `modal` 1.7.0 as the latest stable on 12 Dec 2026, with `requires_python >=3.11,<3.16`, which fits the project's `>=3.11`. Pre-releases `1.7.1.dev*` exist and must not be pinned. The docs reference confirms the `spawn` to `FunctionCall` poll and fetch shape, but M3 must recheck version and semantics against the installed pin, not against docs HEAD. Optional-dependency strategy follows repo precedent: heavy optionals stay out of core (commented `pyannote.audio`, dev-extra pinned `runpod-lifecycle`) or enter as a platform-gated core dependency like `runpod`. M3 records the chosen form with the Lead's pin ruling. The import stays inside the admitted entry either way. The worker environment script runs an isolated `<checkout>.env/venv` built by `agent-setup.sh`, so `modal` must be installed there before M3's intercepted SDK tests. M1, M2 and M5's offline transport need no `modal` install.

**M5 offline fixture · Lead approval, 15 Dec 2026.** On Agent `release/18/plan-133` at `6e9956a2acc1234bb05a5fa377fe2262860f897e` and `release/18/main` at `104514d22d08c4533f7c78c0736168b990ec87d8`, use the source-free H3 v2 request below. Recheck both tips and the fixture on the actual worker base. The exact UTF-8 bytes between the backticks, without a trailing newline, validate against `astrid/packs/h3_av/schemas/request.v2.json` (128 bytes, SHA-256 `c975062e4a4af5c1d4c19ad7c5850a471e2f5d0ff9cd742924f8c5738c01faa9`).

`{"version":2,"prompt":"A steady blue field with a soft tone.","duration":3,"media":[],"settings":{},"output":{"size":[608,352]}}`

For the offline result double, derive the synthetic blue field and tone from `tests/integrations/test_runpod_slot_path_cpu.py` with these settings. FFmpeg 7.1.5-0+deb13u1 produced two identical decodable 3 s H.264/AAC clips (72 video frames, SHA-256 `2063eceec1528c595b8c9fd3589b399b5fd060098146a115041bc78fe08f8d3f`).

```sh
ffmpeg -v error -f lavfi -i color=blue:s=608x352:r=24:d=3 -f lavfi -i sine=frequency=440:sample_rate=48000:duration=3 -c:v libx264 -threads:v 1 -pix_fmt yuv420p -c:a aac -fflags +bitexact -flags:v +bitexact -flags:a +bitexact tiny.mp4
```

Record the actual encoder and output digest for each environment. Encoder differences can change the bytes. Keep the approved request fixed. Verify the actual generated bytes across the transport, final spool and single import. Use the real H3 build digest and exercise the mismatch refusal. Neither fixture digest replaces that build digest, the provider digest or the M5 integration proof. No live authority.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)

**Provisional F3 base (13 Dec 2026).** M3 branches from and proves on release/18/plan-32 `ff216594b61ea4aac8f5e8a62e242e19ce00f5a6`, per the [Lead DECISION](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7671712401). Plan 32 F3 landing in `release/18/main` and pinned ancestry are landing conditions, not start conditions. After each of Plan 32 R1.6, R1.2, R1.4 and R1.10 lands, merge the new plan-32 head and rerun the focused proof. If an R1 fix changes the public facade, `machine_protocol.py` or the documented v3 contribution, stop and report to the Lead.

**Smoke-test design notes (13 Dec 2026).** An out-of-order standalone Modal smoke test (Plan 34 row MS1; astrid-agent branch `modal-smoke/r18`, `scripts/modal_smoke/h3_av_smoke.py`) ran one real 3 s text-to-audio-video generation on an L40S: playable 608x352 clip with audio, generation 64 s, total billed USD 0.14 ([Lead report](https://github.com/banodoco/astrid-dev/issues/4089#issuecomment-7672577627)). It is not the provider path and accepts no M row. M3, M4 and M5 carry these seven conditions, per the [Lead's instruction](https://github.com/banodoco/astrid-dev/issues/4080):
1. **SDK extra behind a proxy.** The client needs `modal[api-proxy-support]` where an HTTPS proxy sits in front of Modal. M3's dependency pin names that extra (`modal[api-proxy-support]==1.7.0`).
2. **Typed ComfyUI refusals.** Map ComfyUI validation refusals to typed errors, with a pre-GPU `/object_info` check so a bad graph is refused before any GPU time is billed.
3. **Weight cache by CPU download.** Fill the Volume weight cache with a CPU-only download function, never on a GPU. The smoke test's Volume `astrid-r18-h3av-weights` stays in place (owner, 13 Dec 2026: keep it) and costs nothing at today's rates. M3 reuses it as the H3 weight cache.
4. **Batching.** Batch calls to absorb the roughly 20 second cold start.
5. **Transfer bounds apply to inputs only.** Bound what is sent, not the fetched result.
6. **Per-attempt timeout.** A hard 10 minute timeout on every attempt.
7. **Cost from the billing report.** Read the settled cost from `modal billing report`, not from client wall clock.
8. **No machine runs forever (owner, 13 Dec 2026).** Every paid machine, on Modal, RunPod or any later provider, stops by itself even when Astrid crashes or loses its network. That takes two layers, built once in the `generation.machine` contract and implemented by each provider (task M6):
   - **A provider-side deadline that does not need the client.** Modal: every function and sandbox has a `timeout` no longer than the attempt deadline, `min_containers` 0 and no keep-warm. A deployed app is allowed, because D1 resolves the pinned function with `Function.from_name`, which finds only deployed apps, but only with `min_containers` 0, a bounded `max_containers`, `retries` 0 and a short `scaledown_window`, so a deployed app holds no machine while idle; `resolve()` refuses a deployment whose live settings say otherwise (amended by the Release 18 Lead, 13 Dec 2026, after the [MS3 spec](evidence/ms3-live-run-spec.md) found that "ephemeral apps only" contradicts D1; the earlier wording was the Lead's). RunPod: the pod's boot command arms its own termination (`runpodctl remove pod "$RUNPOD_POD_ID"` after the declared lifetime), as well as the client's `terminate_after_exec`.
   - **A reaper.** Every machine Astrid starts carries an Astrid tag and its job id. At Runtime start, and every 10 minutes while a machine job exists, the provider lists its tagged resources and stops any that no live job owns or that are past their lifetime plus a short grace. It never touches an untagged resource. Each stop leaves a receipt.
   Today RunPod has the client-side half only: `terminate_after_exec` and a manual `runpodctl find-orphans --terminate` (runpod-lifecycle `cli.py`, `discovery.py`). A crashed client leaves a pod running until someone sweeps.

