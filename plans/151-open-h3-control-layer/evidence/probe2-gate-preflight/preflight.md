# Probe 2 gate preflight

**Lane:** `open-h3` · **Release:** 19 · **Probe:** Probe 2 / `MOD-9a`
**Owner authorization:** `banodoco/astrid-dev#5140` comment `8095514537`, `banodoco/astrid-dev#5678` comment `8095506055`
**Sole holder:** `open-h3-orchestrator` on `#5678`
**Cost:** `$0 USD` — CPU-only, no GPU, no Modal/paid call, no RunPod, zero writes to any `release/18/*`.
**Recorded:** 2026-12-27 · machine manifest: [`pins.json`](pins.json)

This record collapses the standing pre-launch check ("waiting on verified R19 pins, approved stock fixture, durable
exclusive single claim, provider reconciliation, enforceable all-in cost bound and teardown proof") to the handful of
numbers a named owner still has to record and the two decisions the Lead has now made (`R19-OPENH3-PROBE2-PINS-AND-E26-HOME`, #5678/8130628117).

## Gates

| gate | state | evidence | owner of the remaining gap |
| --- | --- | --- | --- |
| 1. Verified R19 pins | FROZEN | Verified by fetch + `rev-parse` on 2026-12-27, all three present and equal to the batch's stated heads: `git -C /home/ec2-user/astrid/agent-work/astrid-agent fetch origin 'refs/heads/release/19/*:refs/remotes/origin/release/19/*'` then `git rev-parse origin/release/19/plan-151` → `7e038dddb47c7d4a1e312c8a6f7356c5c6e60bc0` (tree `c346a8d8068a2464b558ba3456e592a9eed0e3a8`) and `origin/release/19/plan-149` → `132580d204ca0fc54cdbcf83fc82ff7601a02a08` (tree `77c6e9c6cd8424a9f71ef865d0da55614d95d6df`); `git -C /home/ec2-user/astrid/agent-work/Steerable-Motion rev-parse origin/release/19/plan-151` → `8b79396f1f97e237ead7595dcb9d6cdf5d352b1b` (tree `2b237ef886dca455e4f290906d517e02d45f5b02`). Runtime pin `runtime.lock.json` `source_commit` = `759fa41ed83e8004abd610966379a6e942902c29` (`sha256` `4d7b694ab71ebf0425076cc8bd4182cf6f7de4b17718aef5d58412eb4a08fc89`). Recorded in [`pins.json`](pins.json) `checkouts`. | Release 19 Lead — review and freeze the pin triple as the probe's pin (decision (b) #1) |
| 2. Approved stock fixture | MISSING | No approved stock H3 job digest is recorded in the lane brief, `plans/151-open-h3-control-layer/tasks.md` (OH3-3), the pins, or that batch context. The host binds any admitted job by its sealed `job_digest` — computed at `astrid/packs/h3_av/shared/prepare.py:577` (`preparation["job_digest"] = stable_digest(...)`; also `:790`), re-verified at `astrid/packs/h3_av/shared/prepare.py:1012`, and carried into the sealed plan/authority at `astrid/packs/h3_av/shared/stages.py:298`, `astrid/packs/h3_av/shared/planner.py:159` and `astrid/packs/h3_av/extensions/vibecomfy.workflows/hooks.py:481` — but the concrete fixture digest itself is an owner input and is unset. The offline rejection of an unapproved deployment IS exercised (see gate 5). | Owner/Qualifier — name the approved stock H3 job and record its digest (minimum ask #3) |
| 3. Durable exclusive single claim | PREPARED | Claim mechanism present in code: `astrid/core/execution/machine_attempts.py:172-179` `reserve_submit` runs `INSERT INTO attempts(identity,runtime_attempt,approval,fence) VALUES(?,?,?,?) ON CONFLICT DO NOTHING`; the paid-call guard is `astrid/core/execution/machine_host.py:73-80` `_PaidCallJournal` ("one budget can fund only one host-admitted attempt, even across task retries"). Exercised offline: `tests/packs/cloud_tools/test_submit.py` (`test_intent_is_journaled_before_the_spawn_and_the_attempt_maps_to_the_call_id` :246, `test_lost_spawn_acknowledgement_is_never_resubmitted` :317) and `tests/packs/cloud_tools/test_recovery.py` (`test_another_owner_fence_or_approval_never_reaches_the_provider` :507). Real receipt: `117 passed, 2 warnings in 451.85s` (command + output below). | Qualifier — hold the durable claim across the live run (a probe output); no code gap found |
| 4. Provider reconciliation | PREPARED | Reconciler and reattach path present in code: `astrid/core/execution/reconciler.py:287-288` `ExecutionReconciler`, `astrid/core/execution/machine_attempts.py:503` `run_per_call` ("Submit once or reattach, then arbitrate cancellation versus verified publication"), pending-probe at `astrid/core/execution/machine_attempts.py:440` `paid_submission_pending`. Exercised offline: `tests/packs/cloud_tools/test_recovery.py` (`test_interrupt_after_the_call_id_is_durable_reattaches_by_id_and_publishes_once` :257, `test_a_result_is_downloaded_once_however_often_it_is_polled_or_fetched` :466). Real receipt: `117 passed, 2 warnings in 451.85s`. | Qualifier — verify reconciliation against the real provider on the live call (a probe output); no code gap found |
| 5. Enforceable all-in cost bound | MISSING | Mechanism is present and armed: `astrid/packs/cloud_tools/extensions/generation.machine/machine.py:216-226` `conservative_ceiling` sums `usd_micros_per_second × max_run_seconds + setup + storage + transfer`; `:229-246` `deployment_pricing` reports `priced=False` and a `None` ceiling while the price card is incomplete, never a `0`; `:465-469` raises `CostOverageError` when the ceiling exceeds the approval. The deployment pin itself is **unset**: `machine.py:71` `image_id: None` and `machine.py:75-78` `usd_micros_per_second/setup_usd_micros/storage_usd_micros/transfer_usd_micros: None`. Exercised offline, proving the unset state refuses: `tests/packs/cloud_tools/test_modal_worker.py:282` (`priced=False`, both ceilings `None`) and `:291` (a complete card yields the ceiling), `:314` (`CostOverageError`), `tests/packs/cloud_tools/test_submit.py:388` (`UnknownPriceError: modal deployment pin has no complete price card`). Real receipt: `117 passed, 2 warnings in 451.85s`. | Owner/Qualifier — record the Modal `image_id` and the four approved prices (minimum ask #1 and #2) |
| 6. Teardown proof | PARTIAL | The offline teardown/stop/never-resubmit paths are proven: `tests/packs/cloud_tools/test_recovery.py` (`test_a_confirmed_cancellation_stops_the_call_once_and_publishes_nothing` :378, `test_an_expired_call_is_reported_and_never_resubmitted` :323) and `tests/packs/cloud_tools/test_machine_lifetime.py` (`test_modal_call_stops_at_the_provider_deadline_after_the_client_is_killed` :156, `test_runpod_pod_stops_itself_after_the_declared_lifetime_without_the_client` :271). Real receipt: `117 passed, 2 warnings in 451.85s`. The **live** Modal teardown proof is by definition a Probe 2 output (run ID + teardown evidence) and cannot exist before the run. | Qualifier — return the live teardown proof after the single probe (a probe output) |

State key: **PREPARED** = mechanism exists and is exercised offline; **PARTIAL** = some evidence exists, one named step remains; **MISSING** = the value/artifact does not exist anywhere yet; **UNEXERCISED** = described but not run.

**Gate 1 FROZEN** and **`E26` / Probe 2 homed under `OH3-3`** by `R19-OPENH3-PROBE2-PINS-AND-E26-HOME` (`#5678/8130628117`, recorded in the brief via `#6331`). Gates 2 and 5 stay `MISSING` on the owner's 5 Modal fields + 1 stock `job_digest`; the probe stays `$0` until recorded.

## CPU receipts (gates 3–6)

Run in the pinned agent checkout `banodoco/astrid-agent` `release/19/plan-151` @ `7e038dddb47c7d4a1e312c8a6f7356c5c6e60bc0`, engine runtime `banodoco/astrid-runtime` @ `759fa41ed83e8004abd610966379a6e942902c29`.

The literal command named in the brief refuses on this host because the system interpreter has no `pytest`:

```
$ cd /home/ec2-user/astrid/agent-work/astrid-agent
$ python3 -m pytest -q tests/packs/cloud_tools/test_modal_worker.py tests/packs/cloud_tools/test_machine_lifetime.py tests/packs/cloud_tools/test_submit.py tests/packs/cloud_tools/test_recovery.py
/usr/bin/python3: No module named pytest
```

The repo's checked-in test venv `.venv-test` collects but cannot import the pinned `modal` SDK:

```
$ .venv-test/bin/python -m pytest -q ... (same four modules)
E   ModuleNotFoundError: No module named 'modal'   (during collection, tests/packs/cloud_tools/test_submit.py:17)
```

The working pinned environment (Python 3.13.18, `pytest 9.0.2`, `modal 1.7.0`) with the pinned runtime on `PYTHONPATH` runs the four focused modules and passes:

```
$ cd /home/ec2-user/astrid/agent-work/astrid-agent
$ PYTHONPATH="/home/ec2-user/astrid/agent-work/astrid-agent:/home/ec2-user/work/astrid-runtime" \
  ASTRID_RUNTIME_CHECKOUT=/home/ec2-user/work/astrid-runtime \
  ASTRID_RUNTIME_SOURCE_ROOT=/home/ec2-user/work/astrid-runtime \
  /home/ec2-user/work/rs1.3-agent.env/venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/packs/cloud_tools/test_modal_worker.py \
    tests/packs/cloud_tools/test_machine_lifetime.py \
    tests/packs/cloud_tools/test_submit.py \
    tests/packs/cloud_tools/test_recovery.py
........................................................................ [ 61%]
.............................................                            [100%]
=============================== warnings summary ===============================
tests/packs/cloud_tools/test_modal_worker.py::test_result_document_round_trips_through_publish_and_the_host_import
tests/packs/cloud_tools/test_modal_worker.py::test_a_refused_call_is_published_as_the_workers_own_message_with_no_pickle_noise
  /home/ec2-user/astrid/agent-work/astrid-agent/astrid/packs/cloud_tools/transport.py:350: RuntimeWarning: coroutine '_Client.close' was never awaited
    client.close()
    Enable tracemalloc to get traceback where the object was allocated.
    See https://docs.pytest.org/en/stable/how-to/capture-warnings.html#resource-warnings for more info.

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
117 passed, 2 warnings in 451.85s (0:07:31)
```

Per-module counts (117 total): `test_modal_worker.py` 32, `test_machine_lifetime.py` 30, `test_submit.py` 19, `test_recovery.py` 36. No test was edited, skipped, loosened or deleted. The two collection refusals above are recorded verbatim and are **not** the probe result; the probe result is the `117 passed` run in the pinned environment.

## Minimum ask to open the gate

A named owner must record exactly these values. Nothing below is synthesizable — an unrecorded value must stay unset and the probe must stay `$0`.

1. **Modal `image_id`** — the deployed image the worker runs. Recorded into `astrid/packs/cloud_tools/extensions/generation.machine/machine.py:71` (`DEPLOYMENT["image_id"]`), read back and checked against the live deployment at `machine.py:408` (`if shown != DEPLOYMENT["image_id"]: raise MachineRunError(...)`); the SDK transport is constructed from the same `DEPLOYMENT` at `machine.py:301`.
2. **Four price fields** in `DEPLOYMENT` (`astrid/packs/cloud_tools/extensions/generation.machine/machine.py`), by their real key names, currently `None` at `machine.py:75-78` and consumed by `conservative_ceiling` at `machine.py:219-220`:
   - `usd_micros_per_second` — `machine.py:75`
   - `setup_usd_micros` — `machine.py:76`
   - `storage_usd_micros` — `machine.py:77`
   - `transfer_usd_micros` — `machine.py:78`
   Once all four are set (with `gpu: L40S`, `max_run_seconds: 600`, `cache_volume: astrid-r18-h3av-weights` already pinned at `machine.py:72-74`), `deployment_pricing` reports `priced: true` with `conservative_ceiling_usd = (usd_micros_per_second × 600 + setup + storage + transfer) / 1e6` (`machine.py:229-246`); the operator procedure is `astrid/packs/cloud_tools/docs/SKILL.md:89-97`.
3. **Approved stock H3 job digest** — the sealed `job_digest` of the approved stock H3 job the probe uses as its control, computed at `astrid/packs/h3_av/shared/prepare.py:577` (`preparation["job_digest"] = stable_digest(...)`; the enclosing-builder form is `astrid/packs/h3_av/shared/prepare.py:790`), re-verified at `astrid/packs/h3_av/shared/prepare.py:1012`, and carried into the sealed plan and worker authority at `astrid/packs/h3_av/shared/stages.py:298`, `astrid/packs/h3_av/shared/planner.py:159` and `astrid/packs/h3_av/extensions/vibecomfy.workflows/hooks.py:481`. The digest is bound once and everything downstream is checked against it; recording it is what turns the probe's control arm from "a job we ran" into "the approved stock job". [INFERENCE] This is the host's job-identity digest chain for any admitted H3 job; the concrete approved fixture file is the owner's to name.

Engine-recipe pins already recorded and verified (no owner input needed) are in [`pins.json`](pins.json) `engine_recipe.pins`: comfy commit `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (`astrid/packs/runpod/pins.json:11`, `sha256` `26c6165a...`), comfy `==0.36.0` and torch `==2.10.0+cu130` (`astrid/packs/h3_av/shared/generation.py:972-973`), launch flags `["--use-ck-attention","--disable-comfy-compiler"]` (`astrid/packs/h3_av/shared/generation.py:974`).

## Lead decisions (resolved — `R19-OPENH3-PROBE2-PINS-AND-E26-HOME`, #5678/8130628117)

1. **Frozen pin triple (decision 1).** `banodoco/astrid-agent` `release/19/plan-151` = `7e038dddb47c7d4a1e312c8a6f7356c5c6e60bc0`, `release/19/plan-149` = `132580d204ca0fc54cdbcf83fc82ff7601a02a08` and `banodoco/Steerable-Motion` `release/19/plan-151` = `8b79396f1f97e237ead7595dcb9d6cdf5d352b1b` (plus runtime `759fa41ed83e8004abd610966379a6e942902c29`) are the exact revisions the single `$50` probe launches against. Gate 1 is **FROZEN**.
2. **`E26` / Probe 2 home (decision 2).** Probe 2 / `E26` and the Gate 6 live teardown proof are owned by `151/OH3-3`, cross-linked from `149/MOD-9a`, within the existing owner-authorized `$50` Modal-only grant (`#5140/8095514537`, `#5678/8095506055`). `151/RS1` is not reopened (`rounds used: 1 of 1` stays closed per `R19-OPENH3-ACTIVE-RECONCILE`). Sole holder for the Gate 6 live teardown proof is `open-h3-orchestrator`, independently verified at `151/R` item `(c)`.
