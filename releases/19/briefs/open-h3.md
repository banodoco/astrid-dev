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
- **Board posting (R207 / Release 19 Lead ruling, 20 Dec 2026; canonical `[bot]` login, 29 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9[bot]"` before any Otto board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one).
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Keep one writer per shared artifact (`OH3-1` owns consolidating the single admission module; `MOD-5` extends the canonical contract; `MOD-2b` owns the generic `draft` lifecycle; `OH3-5` adds H3-specific isolation/diagnostics).
- **Proof.** Run focused CPU contract tests locally and via hosted `focused-proof.yml` on `astrid-agent` (`release/19/plan-149`, `release/19/plan-151`) and on `Steerable-Motion` pack PRs targeting `release/19/plan-149` / `release/19/plan-151`. Every evidence-only `task/**` branch carries **exactly one** `Proof: <selectors>` trailer naming the closest exercised `tests/**` suite, because hosted `focused-proof.yml` refuses a push that has none (release-19-lead, 23 Dec 2026, [#5678#issuecomment-8006319270](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8006319270)). Paid GPU probes (Probe 1 / Probe 2 / `MOD-11a` / `OH3-6`) follow recorded GPU budget and provider teardown hygiene.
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

- **Owner inclusion & zero-R18 boundary (owner, 22 Dec 2026, [#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)).** Plans 149 and 151 run in Release 19 on dedicated host `i-0f147bffe8386d24d` (`astrid-r19-open-h3`), against `release/19/plan-149` and `release/19/plan-151`. **Strictly zero PRs, merges, cards or reviews touch `release/18/*`.**
- **Freeze order & one writer per artifact (owner, 22 Dec 2026, [#5674](https://github.com/banodoco/astrid-dev/pull/5674), [#5676](https://github.com/banodoco/astrid-dev/pull/5676)).** `149-RS1` froze the generic resource expression against disposable adapter fixtures and is never gated by `151-RS1`; `151-RS1` consumed that frozen revision. `OH3-1` owns the single admission module; `MOD-5` extends the canonical contract; `MOD-2b` owns the generic `draft` lifecycle; `OH3-5` adds H3-specific isolation and diagnostics.
- **AWS fleet direct execution (release-19-lead, 22 Dec 2026).** No local deployer timer and no `open-h3-deployer-manager` session runs on this host: the fleet parent tick (`5400s` / 45m, Chairman `v25` `#5140/7966612863`) is the wake path, and the orchestrator executes eligible lane work directly — single-writer, or bounded in-tick subagents under the 3-writer cap with shared-file locks respected.
- **`R19-OPENH3-ACTIVE-RECONCILE` (release-19-lead, 24 Dec 2026, [#5140#issuecomment-8046980889](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8046980889)).** Both plans completed `RS1` (`rounds used: 1 of 1`; verdicts `#5816/8011489070`, `#5817/8025608222`) before `plan ready`/`plan claim` ran, which refuse only under `_dev_review_budget()`'s pre-execution `0 of 1` rule. Do not reset `RS1` or fabricate a retroactive Readiness checklist. The plans stand `Status: active`, `Owner: open-h3-orchestrator`, boards `#5816`/`#5817`; every owner GPU and loader gate is unchanged.
- **`R19-OPENH3-MODAL-ONLY-50-PROBE2` — Probe 2 ceilings and venue (owner + Lead, 26 Dec 2026, [#5678#issuecomment-8095506055](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095506055), [#5140#issuecomment-8095514537](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8095514537), [#5678#issuecomment-8095616278](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095616278)).** Refuse dense `[B,H,Q,K]` bias at `>= 12,288` tokens; peak VRAM delta `<= +256 MiB`; step-time overhead `<= +5%` versus standalone RAMP. **Modal only, `$50 USD` total** covering setup, idle time, storage, execution and cleanup; the RunPod route and credential request are retired with no fallback or extra run. Sole holder `open-h3-orchestrator` on `#5678`, returning run ID, results, total cost and teardown proof, under one durable exclusive claim across duplicate wakes, provider reconciliation, an enforceable all-in cost bound and cleanup — stay `$0` if any gate is unresolved. No DIAL, no Probe 1, no paid retries, no frozen R18 resources, no new permissions.
- **`R19-OPENH3-PROBE2-VENUE-AND-PIN-HOME` (release-19-lead, 28 Dec 2026, [#5140#issuecomment-8134981154](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8134981154), [#5678#issuecomment-8134981925](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8134981925)).** (1) `open-h3-orchestrator` on `i-0f147bffe8386d24d` remains sole holder and proof venue; Modal credentials reach a process only through `~/.local/bin/omp-modal` and `~/.local/bin/omp-modal-python` (from `omp/mycelial/providers`), never plain shell env, `~/.modal.toml` or `MODAL_PROXY_TOKEN` — verify `$0` `omp-modal container list` first and stop at `$0` on an IAM error. (2) `machine.py:DEPLOYMENT` stays **unset** on `release/19/plan-151` (operator-local, uncommitted scratch worktree per `ms3-live-run-spec.md` §1.1 and Plan 146 `astrid-agent#1138`); `task/151/OH3-3-probe2` (`a104f8a7`) stays unmerged and the 7 fail-closed assertions stay intact. (3) The single `$50` Probe 2 runs as `omp-modal run <scratch_probe2.py>`; a product-CLI quoting path uses `--inputs-json FILE`, not `--request` (`astrid/core/generation/cli.py:291-318`).
- **`R19-OPENH3-PROBE2-FUSED-D5-CLEARED` (release-19-lead, 28 Dec 2026, [#5140#issuecomment-8138465525](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8138465525)).** The fused span-mass `share` kernel meets BOTH frozen D5 ceilings: durable evidence `astrid-dev#6388` (merged `4816f5d5`), one Modal L40S run `ap-I9EDxqONSYJpgPRlO1aPHx` on pin `astrid-agent@e26129bf6e`, `$0.026824` worst case inside the `$50` cap, 0 containers left. `admit_kernel(dense-bias)` and `sample_under_guard(dense-bias)` refuse before sampling. `151/OH3-3`/`OH3-3.1` GPU-admission claim ADMISSIBLE; `151/OH3-4` upstream gate CLEARED; `151/OH3-6` technical prerequisite CLEARED, its live-GPU hold remaining. Supersedes `R19-OPENH3-PROBE2-OPTION-A-NO-WAIVER`; the report's §6 caveats stand. **The owner hold on live loader pins and the live GPU budget (`151/OH3-6`; `149/MOD-7/9a/9b/11a/11b`) REMAINS IN FORCE: zero additional GPU spend, zero RunPod and zero `release/18/*` without explicit `@peteromallet` go.**
- **`R19-OPENH3-D5-GPU-WINDOW-GO` (owner, 29 Dec 2026, [#5678#issuecomment-8201575056](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8201575056), addendum [#5678#issuecomment-8201605824](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8201605824)).** ONE `$50`-capped Modal window, **shared across `#5142` + `#5678`, not `$50` each**, covers `55/LS-1`/`LS-13`/`LS-14` and `open-h3`; it is logged once before start and closes at `$50`, with no widening. **Not granted:** the live-loader-pin hold (`149/MOD-7/9a/9b/11a/11b`, `151/OH3-4` installed half, `151/OH3-6`), the `workflows` permission and pod credentials.
- **`R19-OPENH3-SM17-DEPENDENCY-SCOPE` (release-19-lead, 29 Dec 2026, [#5678#issuecomment-8174536965](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8174536965)).** SM-17 / `R310.3` gates only the Dials-dependent slice (`149/MOD-7` → `MOD-9b` → `MOD-11b`, and the Dials arm of `151/OH3-6`); it stays on `steerable-motion`'s Plan 140/142 join path (`#4869`) and gates nothing else here.
- **`R19-OPENH3-HELD-ROWS-PARK-UNTIL-FREEZE` (release-19-lead, 31 Dec 2026, [#5140#issuecomment-8262413051](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8262413051)).** (1) The 7 owner-held live-loader rows (`149/MOD-7`, `MOD-9a`, `MOD-9b`, `MOD-11a`, `MOD-11b`; `151/OH3-4` installed half, `OH3-6`) and their dependent `R` rows are parked at `$0` through Release 19 freeze — zero dispatches, zero repeated nudges. (2) `149/MOD-5b` **never slips**. (3) The shared `$50` ledger stays visible on `#5142` + `#5678`. (4) Granting live-loader pins and venue inside R19, or moving the remainder to Release 20, is `@peteromallet`'s at freeze.
- **`R19-OPENH3-MOD5B-PIN-AND-BOUNDARY` (release-19-lead, 31 Dec 2026, [#5140#issuecomment-8263926811](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8263926811), [#5140#issuecomment-8263947859](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8263947859)).** Prerequisite `149/MOD-5b-agent`, cut from `astrid-agent:release/19/plan-151@d994bcc99f`, absorbs Steerable Motion's `conditioning_pair` (`9d6d4b2a`) and `projection` (`269fcbc70`) admission surfaces into `astrid/core/pack/provider_admission.py` — **DONE, landed at `04a2e864b9`, hosted `53041806358` success.** `149/MOD-5b` proves `Steerable-Motion` with `PYTHONPATH` pinned to that merged head (or `release/19/main` once `plan-151` lands), so one admission authority governs with zero feature deletion.
- **`R19-OPENH3-MOD5B-OPTION-A-KEEP-ORDER` (release-19-lead, 1 Jan 2027, [#5140#issuecomment-8270971017](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8270971017)).** `149/MOD-5b` stays a **separate card behind `157/LM-2` + `LM-4`**; folding it into `LM-4` is refused, because that would couple Plan 157's self-contained `$0` landing to Plan 151's unlanded `astrid-agent` branch for the same owner grant. `steerable-motion-orchestrator` sequences `LM-2` → `LM-4` on `Steerable-Motion/providers/contributions.py` the moment `@peteromallet`'s `#4869` `retry_after` grants land, and posts the writer-release handoff on `#5678`. Until that receipt this lane stays `$0` parked with zero dispatches.
- **`R19-OPENH3-MOD5B-ASSEMBLE-SNAPSHOT-SEAM` (release-19-lead, 1 Jan 2027).** Accept Part 1 of `149/MOD-5b` (`Steerable-Motion:task/149/MOD-5b@b602faaa`, 4/5 primitives retired, 52 passed, held on branch) and authorize `$0` CPU card `149/MOD-5b-agent-2` on `astrid-agent:release/19/plan-151@04a2e864b9` adding backwards-compatible `native_pack_id="h3_av"` + optional `operations` hook to `provider_admission.assemble_snapshot`, after which `MOD-5b` retires the remaining 219-line local copy. Keep `Steerable-Motion/pack.yaml` untouched and carry the host-coupled `astrid.core.pack.provider_admission` disclosure in `claims left:` for owner freeze sign-off.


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
