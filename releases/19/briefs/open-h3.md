# Lane brief — Open H3 control layer and composable signals

**Lane:** open-h3
**Releases:** 19
**State:** running — opened 22 Dec 2026 (owner go, [#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)); Plans 149 & 151 in Release 19, strictly zero Release 18 touch
**Go:** Owner go recorded 22 Dec 2026 ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)): add Plan 149 (`Composable Signals & Modulation`) and Plan 151 (`Open H3 Control Layer`) to Release 19 on dedicated EC2 host `astrid-r19-open-h3` (`i-0f147bffe8386d24d`, `t3.large`, `us-east-1`), and start `OH3-1`, `MOD-2 / 149-RS1` (consuming completed Wave-1 empirical findings in [#5476#issuecomment-7957812008](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7957812008)), and Probe 1 / Probe 2 in parallel on `release/19/plan-149` and `release/19/plan-151`, with strictly zero pull requests or merges into `release/18/*`.
**Orchestrator:** `open-h3-orchestrator` on dedicated Release 19 AWS host `astrid-r19-open-h3` (`i-0f147bffe8386d24d`; owner appointment, 22 Dec 2026).
**Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md). Use `plan_judgment` for `149-RS1` / `151-RS1` and `completion_reviewer` for final `R`.
**Board:** [#5678, `board: lane open-h3`](https://github.com/banodoco/astrid-dev/issues/5678) · [Release 19 Lead board #5140](https://github.com/banodoco/astrid-dev/issues/5140)

## Lane North Star

- **North star:** A community author adds or combines an H3 control mechanism or signal binding in ~15 lines of declarative YAML with zero core edits (*"Pulls add. One share per row. Holds accumulate. References pack once."*), while a creator drives independently authored controls from the same beat, curve or movement.
- **Proof it moved:** `149-RS1` frozen against disposable CPU adapter fixtures (including the four resource-contract probes `T31–T34`), `OH3-1` single admission + observed enforcement, Probe 1 & Probe 2 runtime verification, `MOD-11a` first live musical motion shot (Kent LoRA + colour), and the Plan 151 Two-Strangers elegance proof (`RefMod` + `Timed References`, then full stack with RAMP/Dials/Turbo).
- **Not this lane:** Any PR, merge, card or review touching `release/18/*` while Release 18 finishes its 4 targeted fixes and freezes; any private API kept beside a declarative primitive; paid GPU runs beyond explicit owner go/budget.

## Outcome

Deliver the host-neutral composable signal/target/binding contract ([Plan 149](../../../plans/149-composable-signals-and-modulation/plan.md)) and the Open H3 Control Layer ([Plan 151](../../../plans/151-open-h3-control-layer/plan.md)) in Release 19 without touching Release 18. `149-RS1` freezes the generic resource expression against disposable adapter fixtures — never gated by `151-RS1` — while `OH3-1` consolidates the single admission module with observed enforcement, `OH3-2` builds the Reference Occurrence Registry (`clip` socket, `RefMod` + `Timed References`, `hold` rule), `151-RS1` runs GPU Probe 2 against an agreed VRAM/latency budget, `OH3-3`/`OH3-4` ship the Attention Broker and delete RAMP's raw path, and `OH3-5`/`OH3-6` deliver the contributor kit and Two-Strangers elegance proof.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [149 Composable signals and modulation](../../../plans/149-composable-signals-and-modulation/plan.md) | 19 | Immediately on launch: `MOD-1`/`MOD-2` + the four cheap CPU resource-contract probes (`T31–T34`) consume completed Wave-1 findings ([#5476#issuecomment-7957812008](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7957812008)) and freeze `149-RS1` against disposable adapter fixtures (never gated by Plan 151); fastest path to first live musical motion shot is `MOD-11a` (Kent LoRA + colour). | `banodoco/astrid-agent: release/19/plan-149`; `banodoco/astrid-dev: release/19/plan-149`; `banodoco/Steerable-Motion: release/19/plan-149` |
| [151 Open H3 control layer](../../../plans/151-open-h3-control-layer/plan.md) | 19 | Immediately on launch in parallel with Plan 149: `OH3-1` trustworthy foundation (single admission module + observed enforcement starting from `C7`) and Probe 1 / Probe 2 preparation; `151-RS1` consumes frozen `149-RS1` and runs Probe 2 before `OH3-3` writes the broker. | `banodoco/astrid-agent: release/19/plan-151`; `banodoco/astrid-dev: release/19/plan-151`; `banodoco/Steerable-Motion: release/19/plan-151` |

The `astrid-dev` rows are provisional records destinations only. Planning PRs target `main`. `banodoco/astrid-agent` plan branches `release/19/plan-149` and `release/19/plan-151` are cut from `release/19/main` (`895d76957cac23c8628673cfc33094444d6bb571`); `banodoco/Steerable-Motion` pack branches `release/19/plan-149` and `release/19/plan-151` are cut from `release/18/main` (`0a9f98e5d621be274ddefa69f405a929ee8fd4a9`). **Strictly zero PRs or merges into `release/18/*`.**

## Queue

- [149 composable signals and modulation tasks](../../../plans/149-composable-signals-and-modulation/tasks.md)
- [151 open H3 control layer tasks](../../../plans/151-open-h3-control-layer/tasks.md)

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Verify the owner's go (`#5140/7965178534`), current `origin/main`, cut plan branches (`release/19/plan-149`, `release/19/plan-151`), and board `#5678`, then start `OH3-1` and `MOD-2 / 149-RS1` in parallel.
- **Board posting (R207 / Release 19 Lead ruling, 20 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any Otto board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one).
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Keep one writer per shared artifact (`OH3-1` owns consolidating the single admission module; `MOD-5` extends the canonical contract; `MOD-2b` owns the generic `draft` lifecycle; `OH3-5` adds H3-specific isolation/diagnostics).
- **Proof.** Run focused CPU contract tests locally and via hosted `focused-proof.yml` on `astrid-agent` (`release/19/plan-149`, `release/19/plan-151`) and on `Steerable-Motion` pack PRs targeting `release/19/plan-149` / `release/19/plan-151`. Paid GPU probes (Probe 1 / Probe 2 / `MOD-11a` / `OH3-6`) follow recorded GPU budget and provider teardown hygiene.
- **Reviews.** `149-RS1` (1 round, `S`) freezes the generic resource expression against disposable adapter fixtures (never gated by `151-RS1`); `151-RS1` (1 round, `S`) consumes frozen `149-RS1` and verifies Probe 2 before any broker code lands; final `R` (1 round, `S` per plan) verifies completion and enforced deletion of replaced raw paths.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The orchestrator merges task branches into `release/19/plan-149` and `release/19/plan-151` after green proof, then opens plan PRs into `release/19/main` for the Lead to certify and land. Never merge into `release/18/*`.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the two-depth schedule below.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Fast Pulse | `board_wake` + 60 min fallback cron | Silent on no-change pulses; delta-only STATUS (`<=10` lines) | Lane closes or pauses |

## Roles

- **Orchestrator:** accountable for Plans 149 and 151; signs as `open-h3-orchestrator` on `astrid-r19-open-h3` (`i-0f147bffe8386d24d`). Owns decisions, independent reviews, and final evidence packages; may merge tasks into each plan branch (`release/19/plan-149` and `release/19/plan-151`).
- **Deployer:** `open-h3-deployer-manager`. Plans: 149 and 151. At most 3 open writers and 3 new starts per tick. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and GPU budget gates to the orchestrator. No plan managers.
- **Pack-PR proof venue:** `Steerable-Motion`, proving on its own PR checks targeting `release/19/plan-149` and `release/19/plan-151` (strictly zero PRs into `release/18/*`). `Steerable-Motion` has no `focused-proof.yml` workflow; run focused tests in the isolated checkout on the exact head and record the proof receipt.
- **Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md).
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane ordering, `release/19/main` landings and qualification.
- **Owner:** retains the decisions under Owner only, including GPU budgets and publication.
- **Manager board, Plan 149:** https://github.com/banodoco/astrid-dev/issues/5816
- **Manager board, Plan 151:** https://github.com/banodoco/astrid-dev/issues/5817

## Standing rulings

- **Owner inclusion & zero-R18 boundary (owner, 22 Dec 2026, [#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)).** Plans 149 and 151 run in Release 19 on dedicated `t3.large` host `astrid-r19-open-h3` (`i-0f147bffe8386d24d`) targeting `release/19/plan-149` and `release/19/plan-151`. Strictly zero PRs, merges, cards or reviews touch `release/18/*`.
- **Freeze order & one writer per artifact (owner, 22 Dec 2026, [#5674](https://github.com/banodoco/astrid-dev/pull/5674), [#5676](https://github.com/banodoco/astrid-dev/pull/5676)).** `149-RS1` freezes the host-neutral generic resource expression against disposable adapter fixtures and is never gated by `151-RS1`; `151-RS1` consumes that frozen revision. `OH3-1` owns consolidating the single admission module; `MOD-5` extends the canonical contract; `MOD-2b` owns the generic `draft` lifecycle; `OH3-5` supplies H3-specific isolation/diagnostics.
- **AWS fleet direct execution (release-19-lead, 22 Dec 2026):** On AWS fleet hosts where no local deployer timer or `open-h3-deployer-manager` session runs, the fleet parent tick (`5400s / 45m` budget per Chairman `v25` `#5140/7966612863`) is the wake path and the orchestrator executes eligible lane work directly (single-writer or bounded in-tick subagents, respecting the 3-writer cap and shared-file locks).
- **R19-OH3-3-CPU-SPLIT & 149/MOD-8 Agent-half split (release-19-lead, 24 Dec 2026, [#5678#issuecomment-8032519190](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8032519190)):** `open-h3` is authorized (`$0` CPU-only) to land `149/MOD-8`'s Agent descriptor-discovery half in-lane (`astrid-agent#1050`, leaving the App inspector half for Plan 24 / `molten-workspace`) and to execute `151/OH3-3`'s CPU-only half now (RAMP `share`-operator migration & raw-path deletion in `Steerable-Motion:release/19/plan-151` + CPU Attention Broker algebra & parameterized VRAM-guard refusal fixtures); Probe 2, GPU runs (`MOD-9a`/`MOD-11a`/`OH3-6`) and final VRAM/latency ceiling confirmation remain held on `@peteromallet` ([#5140#issuecomment-8032524052](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8032524052)).
- **R19-OPENH3-MOD10-SDK-EXPORT, R19-OPENH3-PACK-ISOLATION & 151/OH3-4 CPU GO (release-19-lead, 24 Dec 2026, [#5678#issuecomment-8034055379](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8034055379)):** `open-h3` is authorized (`$0` CPU-only, strictly zero `release/18/*`, zero GPU spend) to (1) export `"signals"` in `astrid.sdk.__all__` (`astrid/sdk/__init__.py`) on `release/19/plan-149` so `149/MOD-10` scenario 1 self-clears its `deep_import` refusal with zero core edits in pack fixtures, (2) clear the 4 pre-existing `tests/packs/h3_av/test_no_astrid_imports.py` `provider_admission` import violations in `h3_av/shared/` on `release/19/plan-151`, and (3) execute `151/OH3-4`'s CPU-only adapter & fixture half (`tests/packs/h3_av/test_attention_terms.py`) on the landed `OH3-3` broker seam (`astrid-agent#1054 @ 2ed963a460`; duplicate `#1055` superseded/closed).
- **R19-OPENH3-OH3-5-FULL-CPU-GO (release-19-lead, 24 Dec 2026, [#5678#issuecomment-8035752377](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8035752377)):** `open-h3` is authorized (`$0` CPU-only, strictly zero `release/18/*`, zero GPU spend) to execute `151/OH3-5`'s full CPU contributor-kit slice on `release/19/plan-151` (public conformance runner with selector-resolution previews, diagnostic observer declared/observed/unexercised, and `pack from-node <repo>@<commit> <Class>`, `tests/core/pack/test_conformance_runner.py` / `E23`) after restoring the `extension_metadata=extension_metadata` regression from `astrid-agent#1059` in `astrid/core/generation/engine_facts.py`.
- **R19-OPENH3-ACTIVE-RECONCILE (release-19-lead, 24 Dec 2026, [#5140#issuecomment-8046980889](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8046980889)):** Plans 149 and 151 executed under owner go ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)) and completed `RS1` (`rounds used: 1 of 1`, verdicts `#5816/8011489070` and `#5817/8025608222`) before `plan ready` / `plan claim` ran; `plan ready` refuses only because `_dev_review_budget()` requires `0 of 1` on pre-execution queued plans. Do not reset `RS1` to `0 of 1` or fabricate a retroactive Readiness checklist. Both plans are reconciled directly to `Status: active`, `Owner: open-h3-orchestrator` with canonical plan boards `#5816` and `#5817` recorded above, unblocking `task ready --lane open-h3`, `task flow` and `task pulse`; all owner GPU/loader gates remain unchanged.
- **`R19-OPENH3-MODAL-ONLY-50-PROBE2` — Approved `151/OH3-3` ceilings & ONE shared `$50` Modal-only Probe 2 / `149/MOD-9a` (owner + Lead, 26 Dec 2026, [#5678#issuecomment-8095506055](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095506055), [#5140#issuecomment-8095514537](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8095514537), [#5678#issuecomment-8095616278](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095616278)):** Refuse dense `[B,H,Q,K]` bias at `>= 12,288` tokens; peak VRAM delta `<= +256 MiB` and step-time overhead `<= +5%` vs standalone RAMP; approve **Modal only, `$50 USD` total** (including setup, idle time, storage, execution and cleanup) for one Probe 2 shared by `151/OH3-3` and `149/MOD-9a` (RunPod route and credential request retired; no fallback or extra run). Sole holder `open-h3-orchestrator` on `#5678`; route through existing managed Modal L40S / `ck-attention` path, verify R19 pins and stock fixture, require one durable exclusive claim across duplicate wakes, provider reconciliation, enforceable all-in cost bound and cleanup (stay `$0` if any gate is unresolved), and return run ID, results, total cost and Modal teardown proof; no DIAL, Probe 1, paid retries, frozen R18 resources or new permissions.
- **`R19-OPENH3-PROBE2-PINS-AND-E26-HOME` — Freeze the Probe 2 pin triple and record `E26` + Gate 6 live teardown proof under `151/OH3-3` without reopening `151/RS1` (release-19-lead, 27 Dec 2026):** (1) Gate 1 frozen to the verified heads `banodoco/astrid-agent:release/19/plan-151@7e038dddb47c7d4a1e312c8a6f7356c5c6e60bc0` (tree `c346a8d8`), `banodoco/astrid-agent:release/19/plan-149@132580d204ca0fc54cdbcf83fc82ff7601a02a08` (tree `77c6e9c6`), `banodoco/Steerable-Motion:release/19/plan-151@8b79396f1f97e237ead7595dcb9d6cdf5d352b1b` (tree `2b237ef8`), and pinned `banodoco/astrid-runtime` `runtime.lock.json` `source_commit` `759fa41ed83e8004abd610966379a6e942902c29` (`lock_sha256` `4d7b694a…`). (2) Probe 2 / `E26` (`12,287`/`12,288` tokens across qualified backends, VRAM delta `<= +256 MiB`, step-time `<= +5%` vs standalone RAMP) and Gate 6 live Modal teardown proof land under `151/OH3-3` (cross-linked from `149/MOD-9a`) within the existing `$50` Modal-only grant (`#5140/8095514537`), keeping `151/RS1` closed at `1 of 1` (`R19-OPENH3-ACTIVE-RECONCILE`); sole holder `open-h3-orchestrator`, independently verified at `151/R` (`(c)`). Only `@peteromallet`'s 5 Modal deployment fields (`machine.py:71,75-78`) + 1 approved stock H3 `job_digest` (`prepare.py:577,1012`) remain before launch.
- **`R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME` — Probe 2 venue (`omp-modal`), operator-local `DEPLOYMENT` pin home, and `H3AvModalWorker` execution route (release-19-lead, 28 Dec 2026, [#5140#issuecomment-8134981154](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8134981154), [#5678#issuecomment-8134981925](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8134981925)):** (1) `open-h3-orchestrator` on `i-0f147bffe8386d24d` remains sole holder and proof venue; fleet EC2 hosts inject `MODAL_TOKEN_ID`/`MODAL_TOKEN_SECRET` per process via `~/.local/bin/omp-modal` and `~/.local/bin/omp-modal-python` (from `omp/mycelial/providers`), never via plain shell env, `~/.modal.toml`, or `MODAL_PROXY_TOKEN` — verify `$0` `omp-modal container list` first and stop at `$0` on IAM error. (2) `machine.py:DEPLOYMENT` stays **unset** on `release/19/plan-151` (operator-local / uncommitted scratch-worktree only per `ms3-live-run-spec.md` §1.1, `machine.py:62-66`, and Plan 146 `astrid-agent#1138` moving pins to `deployment_registry.active()`); leave `task/151/OH3-3-probe2` (`a104f8a7`) unmerged and keep the 7 fail-closed assertions intact. (3) Execute the single `$50` Modal-only Probe 2 (`151/OH3-3` E26 + `149/MOD-9a`) via `omp-modal run <scratch_probe2.py>` (`H3AvModalWorker` precedent `#5678/8095506055` §2, no `--approval-ref` minting required); if quoting via product CLI, the flag is `--inputs-json FILE` (not `--request`, `astrid/core/generation/cli.py:291-318`).

## Context

- [Plan 149](../../../plans/149-composable-signals-and-modulation/plan.md) and its [completed Wave-1 empirical findings (#5476#issuecomment-7957812008)](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7957812008).
- [Plan 151](../../../plans/151-open-h3-control-layer/plan.md) and its [real-code probe findings](../../../plans/151-open-h3-control-layer/inputs.md#real-code-probe-findings).
- Coordinate `astrid/core/pack/` and `astrid/packs/h3_av/` shared-file touches with `generation-speed` (`#5142`) and `molten-workspace` (`#5141`) before landing onto `release/19/main`.

## Cut line and coordination

- **Never slips:** honest admission enforcement (`OH3-1`), host-neutral generic resource expression (`149-RS1`), enforced deletion of replaced raw paths (`RAMP` raw attention write, duplicate `h3_av` admission copy), and strictly zero R18 disruption.
- **Slips first:** post-v1 gates (`Spectrum`, `Time-Warp`, `Chunk Plan`, `SelfLift-Avatar`), optional second-method stacking (`MOD-11b` if real Dials loader lags `MOD-11a`).
- **Other lanes:** agree shared-file ownership in `astrid-agent` with `generation-speed` and `molten-workspace` through `#5140` before overlapping edits; never touch `release/18/*`.
- **CI:** run narrow CPU tests locally; use `focused-proof.yml` on `astrid-agent` task branches; stagger full runs with the Lead.

## Owner only

- Release bases, GPU spend budgets beyond approved probes, support/review budget increases, live default changes, and publication.

## Launch

The lane runs on dedicated Release 19 AWS host `astrid-r19-open-h3` (`i-0f147bffe8386d24d`) with `open-h3-orchestrator` (owner appointment, 22 Dec 2026). This section is the recovery pointer only; confirm the current scope (`#5140/7965178534`) and Modal-only `$50` Probe 2 decision (`#5678/8095506055`, `#5140/8095514537`; no RunPod use) before resuming.

```text
Follow the astrid-dev-orchestrator skill from the banodoco/astrid-dev checkout. Your brief is releases/19/briefs/open-h3.md on banodoco/astrid-dev main. Verify the owner rulings (#5140#issuecomment-7965178534 and Modal-only $50 Probe 2 #5678#issuecomment-8095506055 / #5140#issuecomment-8095514537; no RunPod), the cut plan branches (release/19/plan-149, release/19/plan-151) and board #5678 before starting, then sign as open-h3-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 19` and board [#5678](https://github.com/banodoco/astrid-dev/issues/5678). Progress lives in the linked task tables.
