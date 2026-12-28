# Lane brief — Generation speed

**Lane:** generation-speed
**Releases:** 19
**State:** running — opened 20 Dec 2026 (owner go); 2×2 breakdown (#5153) accepted, $0 CPU-only product writes authorized (Plans 54/132/55/37, 80 IP-1/IP-2/IP-4, 146 DP-1/DP-2/DP-3)
**Go:** Owner go recorded 20 Dec 2026 (early-start parallel with Release 18) on a dedicated Release 19 AWS host; expanded 20 Dec 2026 ([#5142#issuecomment-7891378297](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7891378297)): owner accepts merged `#5153`'s 2×2 latency ranking (transfer 137s/49% → repeated checks 95s/34% → local scan/emit ~105s) and authorizes `$0` CPU-only product-write cards across **Plan 54**, **Plan 132** (R17→R19 rebase + CPU prep), and **Plan 55** (CPU cards) targeting `release/19/plan-54`, `release/19/plan-132`, and `release/19/plan-55`. Expanded 21 Dec 2026 ([#5142#issuecomment-7912713102](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7912713102)): unpause **Plan 37** (`generate-time-destination`) and authorize `$0` CPU-only product writes (`release/19/plan-37`) alongside **Plan 54** and **Plan 55** (keeping `Plan 54`/`55` priority on shared writers; if not ready at Release 19 freeze, move cleanly to the next release without pausing execution). Expanded 22 Dec 2026 ([#5140#issuecomment-7936947954](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936947954)): `$0` CPU-only product writes authorized for **Plan 80 (`IP-1`, `IP-2`, `IP-4`)** on `release/19/plan-80` and **Plan 146 (`DP-3`)** on `release/19/plan-146` (zero GPU spend; R18 keeps CI/merge priority; `Plan 54`/`55` retain priority on shared writers; clean carry if unfinished at freeze). Expanded 26 Dec 2026 ([#5140#issuecomment-8094598406](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8094598406), [#5142#issuecomment-8094607187](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8094607187)): `$0` CPU-only GO for **Plan 146 (`DP-1`, `DP-2`)** within existing capacity after verifying `133/M9` + `#830` and coordinating `placement.py` with Plan 37. Paid GPU / rented-machine live measurement runs remain HELD pending explicit clearance.
**Orchestrator:** `generation-speed-orchestrator` on the dedicated Release 19 AWS Lead host (owner appointment, 20 Dec 2026).
**Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md). Use `plan_judgment` for planning sense checks and `completion_reviewer` for final R.
**Board:** [#5142, `board: lane generation-speed`](https://github.com/banodoco/astrid-dev/issues/5142) · [Release 19 Lead board #5140](https://github.com/banodoco/astrid-dev/issues/5140)

## Lane North Star

- **North star:** Attack the milliseconds [#5153](https://github.com/banodoco/astrid-dev/pull/5153) measured — transfer 137 s (49%), repeated checks 95 s (34%), local scan/emit ~105 s — until a warm take's overhead is under 5 seconds, then under 0.5 seconds on a rented machine, and under a tenth of a second on a creator's own computer.
- **Proof it moved:** One instrumented warm take on a pinned local install and a pinned rented machine, as a 2×2 of cold/warm × local/cloud whose phases plus an explicit `unaccounted` remainder add up to the wall time, before and after each landing.
- **Not this lane:** A fourth independent speed patch on an unmeasured path, and paid GPU or rented-machine live measurement, which stay held.

## Outcome

When the model is already loaded, a generation returns in about the time the model takes: overhead under 5 seconds, then under 0.5 seconds on a rented machine, and under a tenth of a second on a creator's own computer for a caller that is already connected. Every result carries a timing breakdown whose parts add up to the wall time; a spent second is attributable. The lane is faster cloud takes ([Plan 132](../../../plans/132-faster-cloud-takes/plan.md)) plus the resident generation speed work ([Plan 54](../../../plans/54-warm-latency/plan.md) and [Plan 55](../../../plans/55-local-speed/plan.md)). It also carries the media and placement path: [Plan 37](../../../plans/37-generate-time-destination/plan.md) says where a generation goes in the request itself, and [Plan 80](../../../plans/80-use-media-in-place/plan.md) uses the creator's footage in place.

**First task, before any intervention.** Establish one latency breakdown for a warm take, reported as a 2×2 of **cold/warm × local/cloud**, from the same instrument on the same machine. The breakdown names each phase (transport, verification, engine start, model load, execution, output handling, reset) with its measured share and an explicit `unaccounted` remainder. Sequence every intervention against the bottleneck this breakdown ranks highest. Do not add a fourth independent speed patch on top of an unmeasured path (Astra finding 3).

**Acceptance journey.** On a pinned local install and a pinned rented machine, run one warm take on the same model and show the 2×2 breakdown before and after each landing, with the cold path no slower than it must be and the warm overhead inside the target. Reuse the [Plan 54 round 0](../../../plans/54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md) measurement as the starting point.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [132 Faster cloud takes](../../../plans/132-faster-cloud-takes/plan.md) | 19 | After the latency breakdown ranks transfer and repeated-check costs highest; rebase R17→R19 before measurement. Changes only how Astrid moves files and what it re-checks; no change to the agent on the machine, so no re-pin. | `banodoco/astrid-agent: release/19/plan-132`; `banodoco/astrid-dev: release/19/plan-132` |
| [54 Generation speed](../../../plans/54-warm-latency/plan.md) | 19 | After Plan 132 lands the transfer and re-check wins, or in parallel on disjoint surfaces. The resident process and sub-second targets change the agent on the machine and need a re-pin. Shares one execution and receipt contract with Plan 55 (Move D). | `banodoco/astrid-agent: release/19/plan-54`; `banodoco/astrid-runtime: release/19/plan-54`; `banodoco/VibeComfy: release/19/plan-54`; `banodoco/astrid-dev: release/19/plan-54` |
| [55 Local speed](../../../plans/55-local-speed/plan.md) | 19 | After Plan 54's **early** shared execution contract (`SP-0a`) exists; local reuses the same resident path with a different transport and shares one execution and receipt contract with Plan 54 (Move D), so it runs **in parallel** with Plan 54 rather than behind the late `SP-25`. | `banodoco/astrid-agent: release/19/plan-55`; `banodoco/astrid-runtime: release/19/plan-55`; `banodoco/VibeComfy: release/19/plan-55`; `banodoco/astrid-dev: release/19/plan-55` |
| [146 Deployment pin registry and dogfood gate](../../../plans/146-deployment-pin-registry-and-dogfood-gate/plan.md) | 19 | Needs Plan 133 `M7a` + `M9`, [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830) and [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241) on the Release 19 base; rides as an explicit pre-dispatch dependency (Move D), not a latency workstream, and runs offline on CPU independent of the latency breakdown. Coordinate `astrid/core/generation/placement.py` with Plan 37. | `banodoco/astrid-agent: release/19/plan-146`; `banodoco/VibeComfy: release/19/plan-146` |
| [37 Say where a generation goes, in the generate request](../../../plans/37-generate-time-destination/plan.md) | 19 | Mid-generation destination: the optional `destination` on the generate request (SDK and CLI) makes a result a variant, promotes it and places it on the timeline in one call. Feeds Plan 146 `DP-2` on `astrid/core/generation/placement.py`; coordinate that file's ownership with Plan 146 before dispatch. | `banodoco/astrid-agent: release/19/plan-37` |
| [80 Use media in place](../../../plans/80-use-media-in-place/plan.md) | 19 | The creator's footage is usable where it already lives: each file imports once, checked and placeable, with no unnecessary copies. Clone is phase 2 after the must-work and is cut first if time runs short. No Runtime change or pin move for the must-work. | `banodoco/astrid-agent: release/19/plan-80`; `banodoco/astrid-runtime: release/19/plan-80`; `banodoco/astrid-app: release/19/plan-80` |

The astrid-dev rows are provisional records destinations only. Planning PRs target main. Record actual repository paths and base SHAs in each plan before dispatch. Plan 132 preserves the full custody chain (manifest digest equality, per-file digest and size, `not_fetched` records, `terminal["machine"]`) and is rebased R17→R19 before any measurement. Plan 54 owns the resident process; Plan 55 reuses one path for local and remote and always measures; **Move D** gives both **one shared execution request, content-digest, receipt and lifecycle contract** — explicitly not a replayable Plan 100 document edit log — behind separate transports. Sequence each shared path through its Plan 132 candidate before the corresponding Plan 54/55 change. Plan 146 is the deployment pin registry and cold-start dogfood gate: it needs Plan 133 `M7a` + `M9`, `astrid-agent#830` and `VibeComfy#241` on the Release 19 base, rides as an explicit pre-dispatch dependency (not a latency workstream) and runs offline on CPU, and must coordinate `astrid/core/generation/placement.py` file ownership with Plan 37 before dispatch. Plans 37 and 80 sit in this lane as the media and placement path — Plan 37 feeds `146 DP-2` on `generation/placement.py`, and Plan 80 keeps the creator's footage in place — neither is a latency workstream of its own.

**Outside mandatory acceptance.** Plans 92 (resident host and thin client) and 62 (one manifest, one stack) are recorded as optional/Release 20 stretch. Plan 92 changes process topology and is not merely another speed patch; it starts only after the breakdown shows the topology, not the phases, is the bottleneck. Neither plan gates R19 acceptance unless it is independently demonstrated as a release blocker (Astra finding 5).

## Queue

- [132 fetch, upload, re-check and settlement tasks](../../../plans/132-faster-cloud-takes/tasks.md)
- [54 resident executor and target-overhead tasks](../../../plans/54-warm-latency/tasks.md)
- [55 local fast-lane and single-output tasks](../../../plans/55-local-speed/tasks.md)
- [146 deployment pin registry and dogfood-gate tasks](../../../plans/146-deployment-pin-registry-and-dogfood-gate/tasks.md)
- [37 generate-time destination rows](../../../plans/37-generate-time-destination/tasks.md)
- [80 media-in-place import rows](../../../plans/80-use-media-in-place/tasks.md)

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Before dispatch confirm the owner's go, the latency breakdown, review budget, plan readiness, run limits, actual base, branch availability and machine access. Open the board and post the checks including artifact hashes, product pins, the measured baseline and the recovery owner.
- **Board posting (R207 / Release 19 Lead ruling, 20 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any Otto board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one). Verified against pinned otto `otto.effects._board_binding()`.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start the breakdown task alone. Then overlap Plan 132 with Plan 54 only on disjoint surfaces; stagger changes to the same provider, manifest, lockfile or engine-runner path through the Plan 132 candidate first. One writer per shared function.
- **Proof.** Every result carries a timing breakdown whose parts sum to the wall time, with any remainder shown as `unaccounted`. Budget tests count remote operations, process starts, polls and hash passes on a warm job and fail over a budget. Prove the integrated candidate on the approved pinned install and rented machine; coordinate exclusive heavy runs and record workload, machine and revision.
- **Reviews.** Plan 132's RS1 protects the custody chain and the settlement/reset order; Plan 54's RS1 protects the control-plane/data-plane boundary and the money-safety facts; Plan 55's R covers the shared local/remote path. Reopen affected evidence on any changed pin. Planning checks do not replace these reviews.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). After delegation the orchestrator merges task branches into each plan branch, then opens the plan PR. The Lead lands in readiness order before any performance claim. No unreviewed staging branch lands to unblock a test.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, measured overhead against target, next join and any machine-wait risk | Lane closes or pauses |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for Plans 146, 37, 80, 132, 54 and 55; signs as `generation-speed-orchestrator` once the owner names it. Owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Deployer:** `generation-speed-deployer-manager`. Plans: 146, 37, 80, 132, 54, 55. At most 3 open writers and 3 new starts per tick. Maintain one heavy-run lock per machine. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and machine or cost gaps to the orchestrator. Use `board: lane generation-speed deployer` once opened. No plan managers.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only, including any paid or rented run.

- **Manager board, Plan 54:** https://github.com/banodoco/astrid-dev/issues/5185

- **Manager board, Plan 80:** https://github.com/banodoco/astrid-dev/issues/5202

- **Manager board, Plan 146:** https://github.com/banodoco/astrid-dev/issues/5205

- **Manager board, Plan 55:** https://github.com/banodoco/astrid-dev/issues/5428

- **Manager board, Plan 37:** https://github.com/banodoco/astrid-dev/issues/5535

## Standing rulings

- **One breakdown first & `$0` CPU-only product writes (owner, 20–22 Dec 2026, [#5142#issuecomment-7891378297](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7891378297), [#5142#issuecomment-7912713102](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7912713102), [#5140#issuecomment-7936947954](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936947954)).** Merged `#5153`'s 2×2 ranking is accepted and `$0` CPU-only product writes are authorized for Plans 54, 132 (R17→R19 rebase + CPU prep), 55, 37, **80 (`IP-1`, `IP-2`, `IP-4`)**, and **146 (`DP-3`)** on their `release/19/plan-*` branches (zero GPU spend; R18 keeps CI/merge priority; `Plan 54`/`55` retain priority on shared writers; clean carry to next release if unfinished at freeze); paid GPU/rented live measurements and `146/DP-1..2` (`133/M9` forward-merge) stay held.
- **AWS fleet direct execution (release-19-lead, 22 Dec 2026, #5140/7957383074):** On AWS fleet hosts where no local deployer timer or `generation-speed-deployer-manager` session runs, the fleet parent tick is the wake path and the orchestrator executes eligible `$0` CPU-only lane work directly (single-writer or bounded in-tick subagents, respecting the 3-writer cap and shared-file locks); do not wait for a separate deployer session or enable a local deployer timer without owner direction.
- **Cross-lane seams ratified (release-19-lead, 20 Dec 2026).** `astrid/core/generation/placement.py` follows `37 → 146 DP-2` single-writer order with the F-008 engine-neutral guard; `generation-speed` holds sole R19 write ownership of VibeComfy `runtime/*` on `release/19/plan-54` (coordinating `node_packs` with `plan-146` in-lane and forward-merging `release/19/main` when R18 Plans 32/34/133 land).
- **Plan 132 R17→R19 rebase re-scoped to `X` card; Plan 54 `SP-27` → `SP-0a` sequence (release-19-lead, 20 Dec 2026).** Do not merge or `rebase --onto` `release/18/plan-132` (`f7b2a7df`) wholesale onto `release/19/plan-132` (`895d7695`): R19 refactored `generic_host.py`/`machine.py` onto `machine_host.py` + `worker_document()`/`admission` and already supersedes CT-3 and CT-6 (`#5307`). Re-scope the R17→R19 port as a bounded `X` card re-deriving absent CT-2 (`not_fetched`), CT-5 (`attestation.py`), and CT-10 (`reuse_inputs`) on R19's admission architecture, verifying CT-1/CT-4/CT-7/CT-8/CT-9 parity against `895d7695` so no R17 gain is dropped. Execute Plan 54 `SP-27` (`N`, CLI start-up hygiene, keeping `placement.py` engine-neutral per F-008) immediately on `release/19/plan-54`, then sequence `SP-0a` (`S`, Move D shared execution/receipt contract) next so Wave 2 Plan 55 is not starved.
- **Custody is never traded for speed.** Every Plan 132 change keeps the manifest digest equality, per-file digest and size, `not_fetched` records and `terminal["machine"]`. Money safety is decided by the control plane, never recomputed on the job path.
- **Machine and spend are owner decisions.** A rented or paid run needs the owner's go and a recorded bound; a busy machine is a wait, never evidence.
- **Integration-marked focused proof trailers (release-19-lead, 22 Dec 2026, [#5142#issuecomment-7937557199](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7937557199)).** Any `astrid-agent` test file with `pytestmark = pytest.mark.integration` outside `.github/focused-proof.py`'s `OFFLINE_CPU_INTEGRATION_FILES` must list explicit `file.py::test_name` node selectors in its commit `Proof:` trailer so `focused-proof.py`'s `exact_node_marker_override` clears `-m 'not integration'`.
- **`R19-GS-PLAN54-RECORDS-SYNC` — keep `plans/54-warm-latency/tasks.md` synced on `main`:** Open one `tasks.md`-only records PR ticking every landed `release/19/plan-54` row (`SP-3/10/14/15/17/22` and any earlier unticked commits since `07e628ad`) with merged SHAs and focused proofs, and tick each subsequent landed card in the same tick with one `Proof:` trailer on task commits (release-19-lead, 25 Dec 2026, [#5142/8051099910](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8051099910)).

- **Move D — one shared execution and receipt contract (owner, 19 Dec 2026).** Plan 54 (rented: custody, reset, settlement, watchdog) and Plan 55 (local: fenced pack sessions, job-specific cancellation) are **not two resident-executor designs**. They implement **one shared execution request, content-digest, receipt and lifecycle contract** behind one door — explicitly **not** a replayable Plan 100 document edit log — while each keeps its **own transport implementation and qualification gate**. Canonical statement in [Release 19's Rulings](../../19.md#rulings).

- **Owner safety & UX guardrails — speed plans (owner, 22 Dec 2026, [#5142#issuecomment-7970494868](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7970494868)).** Binding on `generation-speed` from the converged Opus 5.6 + GPT-6.3 Astra audit of Plans 54/55/132. **(1) Model witness on the fast lane (`55`/`54`, `BLOCKING`):** bind cached verification to the resolved file identity, size and high-resolution mtime/ctime and re-verify on mismatch or unavailable metadata (test a same-name swap and an in-place edit; use immutable verified storage or fresh hashing where exact provenance demands byte identity). **(2) Zero-double-generation fallback (`55`/`54`, `BLOCKING`):** automatic fallback may resubmit **only** with positive evidence that nothing was queued; on partial branch acceptance, timeout or ambiguous ack, reconcile the existing submission and never blindly retry. **(3) End `54`/`55`/`132` custody collisions (`BLOCKING`):** close or narrow the moved `SP-4`/`SP-6`/`SP-7` rows in Plan 54, name one R19 branch in Plan 132, and verify every merged CT commit survives the `#951`/`#952` reverts. **(4) Pragmatic targets:** stop chasing `<100 ms` on Windows (measured floor `226 ms`); ship `<1 s` with an idle timeout and memory caps on resident sessions; include back-to-back takes in Plan 132 Round M to verify `CT-6`'s ~13 s reset wait; hold Plan 54 Phase 2 until Round M measures real wins.
- **`R19-GS-PLAN146-DP1-DP2-CPU-GO` — Plan 146 `DP-1`/`DP-2` `$0` CPU-only GO & `placement.py` clearance (owner + Lead, 26 Dec 2026, [#5140#issuecomment-8094598406](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8094598406), [#5142#issuecomment-8094807032](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8094807032)).** `133/M9` (`baked_object_info.py`, `object_info_sha256`, `cpu_import_failed`) and `astrid-agent#830` are verified on `release/19/main@d459c13cbc`; `--no-ff` forward-merge `release/19/main` into `release/19/plan-146` (`7b8e6e8e2`), then claim `DP-1` on `#5205`. Plan 37 touches 0 lines of `placement.py` (`R2.1`/`R2.2` touch `sdk/generation.py` and `sdk/results.py` only), clearing `DP-2` after `DP-1` under the F-008 engine-neutral guard.
- **`R19-GS-55-LS201-DROP-PARITY-DRIFT` — Keep `VibeComfy` `8182204ad3` only for `55/LS-20.1`; never absorb pre-existing main parity drift via repo-wide `--update` (Lead, 28 Dec 2026, [#5140#issuecomment-8135423741](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8135423741), [#5142#issuecomment-8135424548](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8135424548)).** Drop `33efda114c` (`+7036/-20611` on `canonical_parity_baseline.json`, absorbing 29 unrelated pre-existing `release/19/main` discrepancies alongside the 5 LS-20 templates). Merge `8182204ad3` directly onto `banodoco/VibeComfy:release/19/plan-55` via `git merge --no-ff` under `R19-PLAN-BRANCH-NO-FF-MERGE` (`#5142/8093977196`), update `LS-20.1` Progress, and track the 29 pre-existing parity discrepancies separately. Standing rule: never run repo-wide `--update` on a parity baseline fixture inside a scoped card to clear pre-existing main drift.


## Context

- Start from the [Plan 54 round 0 measurement](../../../plans/54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md) (about 290 s warm, GPU 36 s) and Plan 132's ranked list.
- [Plan 54](../../../plans/54-warm-latency/plan.md) states the target architecture; [Plan 132](../../../plans/132-faster-cloud-takes/plan.md) takes the changes that need no re-pin; [Plan 55](../../../plans/55-local-speed/plan.md) reuses one path for local and remote.
- Reuse the shared executor and engine seams with the portable-generation plans rather than inventing another runtime; bring a shared change through its owner first.
- Gemini 4 Neon records [Plan 82 stage 2](../../../plans/82-reuse-across-commands/plan.md) (the ~5.8 s local CLI stall split out of Plan 55) as a small high-ROI candidate; it stays optional/R20 with Plans 92 and 62 until the owner decides otherwise.
- [Plan 146](../../../plans/146-deployment-pin-registry-and-dogfood-gate/plan.md) is the Deployment Pin Registry, `CORE_COMFY_CLASSES` provenance and cold-start dogfood gate (owner, 19 Dec 2026, Opus 5.5 `R5 ACCEPT`). It is offline and CPU-only, runs independent of the latency breakdown, and shares `astrid/core/generation/placement.py` with Plan 37.

## Cut line and coordination

- **Never slips:** the single latency breakdown, the custody chain on every fetched or uploaded file, an honest `unaccounted` remainder, and a warm overhead inside the stated target on the pinned machines.
- **Slips first:** Plan 92's process-topology change, Plan 62's manifest switch, parallel downloads and staged next-job inputs, and broader migration. Report the resulting limitation and seek scope approval.
- **Other lanes:** agree file ownership with the timeline-integration and molten-workspace lanes and the holders of Plans 32, 34 and 133 before touching shared engine, provider or manifest seams. Coordinate exclusive heavy runs.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally; budget tests are a required check. Stagger integrated checks with other lanes and record the exact revision under test.

## Owner only

- Start, release bases, the latency breakdown's acceptance, machine access and paid or rented runs, spending bounds, support and review budgets, any live write or default change, rollback risk and publication. A local comparison grants no live rollout authority.

## Launch

The lane runs on the dedicated Release 19 AWS host with `generation-speed-orchestrator` (owner appointment, 20 Dec 2026). This section is the recovery pointer only; confirm the current scope and the latency breakdown before resuming.

```text
Follow the astrid-dev-orchestrator skill from the banodoco/astrid-dev checkout. Your brief is releases/19/briefs/generation-speed.md on banodoco/astrid-dev main. Verify the owner ruling, the single latency breakdown and the current activation record before starting, then sign as generation-speed-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 19` and the lane board once opened. Progress lives in the linked task tables.
