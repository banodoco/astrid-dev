# Generation-speed pre-dispatch dependency readiness (Release 19, lane generation-speed)

[Lane brief](../briefs/generation-speed.md) · [Plan 132](../../../plans/132-faster-cloud-takes/plan.md) · [Plan 54](../../../plans/54-warm-latency/plan.md) · [Plan 55](../../../plans/55-local-speed/plan.md) · [Plan 146](../../../plans/146-deployment-pin-registry-and-dogfood-gate/plan.md) · [Plan 37](../../../plans/37-generate-time-destination/plan.md) · [Plan 80](../../../plans/80-use-media-in-place/plan.md)

**What this is.** The second half of the lane's Day-1 read-only set (owner go recorded 20 Dec 2026, [PR #5144](https://github.com/banodoco/astrid-dev/pull/5144)): the `146`/`37`/`80` **pre-dispatch dependency checks** and the `75`/`86` thresholds this lane must not regress. Companion to the 2×2 latency breakdown ([PR #5153](https://github.com/banodoco/astrid-dev/pull/5153)). **$0 / CPU-only / read-only / no product writes / no new measurement.** Every cell below was read with `gh api` and `git ls-remote` at 2026-12-20 07:35 UTC; nothing here starts a worker or claims a card.

## Product pins read (2026-12-20 07:35 UTC)

| Repository | `release/19/main` | `release/19/plan-*` branches |
| --- | --- | --- |
| `banodoco/astrid-agent` | `895d76957cac23c8628673cfc33094444d6bb571` | none cut |
| `banodoco/astrid-runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` | none cut |
| `banodoco/astrid-app` | `857acedc05305576a2d998579e697004e46068ee` | none cut |
| `banodoco/VibeComfy` | `d9cdf4dd753df61619ce420feb77793715e5018b` | none cut |

The lane's own `banodoco/astrid-dev: release/19/plan-132` (brief Branches column) is **not cut either**.

## Plan 146 — Deployment pin registry and dogfood gate: gate OPEN

Dispatch precondition ([tasks.md](../../../plans/146-deployment-pin-registry-and-dogfood-gate/tasks.md)): `DP-1` needs Plan 133 `M7a` + `M9` and [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830) landed on the Release 19 base; `DP-3` needs [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241).

| Precondition | State | Evidence |
| --- | --- | --- |
| astrid-agent **#830** | **present ✓** | merged to `release/18/main`, merge commit `bf14bd8b`; `compare/bf14bd8b...release/19/main` → `ahead_by 3, behind_by 0` (ancestor) |
| VibeComfy **#241** | **present ✓** | merge commit `d9cdf4dd` **==** VibeComfy `release/19/main` head |
| Plan 133 **`M7a`** | **not on the R19 base ✗** | tasks.md `[x] merged banodoco/astrid-agent#834 at 038cbf6a` (R154); `compare/038cbf6a...release/19/main` → **`diverged`** (`ahead_by 159, behind_by 3`) |
| Plan 133 **`M9`** | **unstarted ✗** | tasks.md `[ ] waiting on M7a and Lead/orchestrator scheduling`; `tests/packs/cloud_tools/test_sealed_object_info.py` is **404** on `release/19/main` |

**Effect.** `DP-1`'s gate is **OPEN**, so `DP-1`–`DP-3` stay held. Two separate gaps: (a) `M9` has never started; (b) `M7a`'s merge commit is not an ancestor of the R19 base, so even the "landed" half is not provable from `release/19/main` today. Plan 146 also carries a pre-dispatch instruction to coordinate `astrid/core/generation/placement.py` ownership with Plan 37 (`DP-2`) — see below.

## Plan 37 — Generate-time destination: held on owner scope decisions

Dispatch precondition ([tasks.md](../../../plans/37-generate-time-destination/tasks.md), [inputs.md](../../../plans/37-generate-time-destination/inputs.md)): the plan is a **draft**; nothing dispatches until the owner records the scope decision and decisions **D1–D9**, and the advisor critique runs.

- **Scope decision: Pending.** inputs.md records the owner's spoken direction (9 Nov 2026, paraphrased) but "there is no traceable record of that direction yet, and the design choices D1–D9 below are not yet agreed."
- **Advisor critique: Pending** — not yet briefed.
- **Stale base dependency.** G4's `Depends` cell names **`Plan 32 T6`**, and the base note says "G4 onwards start from the head with Plan 32 T6 landed". Plan 32's [task list](../../../plans/32-generation-placement-targets/tasks.md) is now `R18-0 … R18-6` (+ `R18-5.1/5.2`, `R18-6.1`), `RS1`, `F3`, `F3.1`, `R` — **there is no `T6` row**, so G4's dependency does not resolve as written. Reconcile before dispatch (confirm whether `T6` landed historically or was superseded by the R18 rewrite).
- **Review rounds: pending** (recommendation 2; 3 if `D7` adds the Runtime task `D7r`).
- `G1`/`G2`/`G3` are CPU-only and start "now, in parallel with Plan 32" — but only after the scope/D1–D9 record above.

**Effect.** No Plan 37 card is dispatchable. The blocker is an owner record (D1–D9 + scope), not a code dependency.

## Plan 80 — Use media in place: dependency met, activation pending

Critical path ([tasks.md](../../../plans/80-use-media-in-place/tasks.md)): **Plan 79 `LM-1` → `LM-3` → `IP-2` → `RS1` → `IP-3` → `IP-6` → `R`**; `IP-1` runs beside `IP-2`.

| Dependency | State | Evidence |
| --- | --- | --- |
| Plan 79 **`LM-1`** (Runtime streamed client + Agent pin) | **landed ✓** | astrid-runtime `release/main` `59a4bb28` ([Runtime #141](https://github.com/banodoco/astrid-runtime/pull/141)) |
| Plan 79 **`LM-2`** (Agent chunked hash/send) | **landed ✓** | merged at `5b740077` |
| Plan 79 **`LM-3`** (handle placement / catalog) | **landed ✓** | Agent plan-79 `93d24928`, tree `11a3f803` |

**Effect.** Plan 80's stated code dependency (`LM-1`–`LM-3`) is **satisfied**. The plan is `Status: queued`, so the remaining gate is **lane activation**, not a missing dependency. Two owner-bounded notes: `IP-6` (live proof) needs owner/orchestrator hardware (a Mac + Linux ext4); `RS1` (clone-route security review) is an `S` review row that runs after `IP-2`.

## `75` / `86` thresholds — cross-lane invariants this lane must not regress

[Plan 75](../../../plans/75-fast-saving/plan.md) (one acceptor; **300 ms median** accept on a long timeline) and [Plan 86](../../../plans/86-the-timeline-feels-fast/plan.md) (per-operation times for open/scrub/play/drag/save) belong to the **timeline-integration** lane; this lane owns **no card** for either. They reach this lane only as **constraints**: Plan 80's card text pins "Plan 75's commit timing", and the [Plan 106 disposition](r19-plan-readiness-and-106-disposition.md) makes Plan 86 `TF-3`/`TF-4` and the generation-speed breakdown the FI-7 acceptance gates. Recorded so no generation-speed change silently regresses them; no action here.

## Effect and next actor

Every line above is read-only; no worker, timer, machine or spend was used. **READY = 0** is unchanged: Plan 132's card `M` waits on the owner's spend go and the plan's board reconcile; Plans 54/55/146/37/80 require an active authorized plan. Owner/Lead unblock list (unchanged from the 06:35Z STATUS): accept the 2×2 ranking ([PR #5153](https://github.com/banodoco/astrid-dev/pull/5153)); record the spend/machine go for the four missing cells; merge [#5149](https://github.com/banodoco/astrid-dev/pull/5149); schedule Plan 133 `M9`; reconcile the Plan 132 owner/board.

Signed: `generation-speed-orchestrator` (release 19, lane `generation-speed`).
