# Release 18 scoping: green, host, install/update/Pinokio, publication and moved-in rows

Date: 12 Dec 2026 · Reviewer: read-only scoping subagent (no code, branch or GitHub changes)
Sources: astrid-dev `caa7ca85`; Agent main `3bff5f53`, `release/17/main` `f7efe996`, `release/18/main` `fc7f5221`; Runtime main `958814ba`; App main `ee1c866a`; VibeComfy main `62e8b4aa`; Pinokio main `1e4c1e77`; GitHub Actions runs and boards #2426, #2427, #1826 and #2696 read on 12 Dec.

## CI today

No product repository has branch protection or required checks (`branches/main`: `protected:false`, no contexts). Every main is red:

| Repo | Last push run | Result |
| --- | --- | --- |
| Agent | CI 10 Dec, `3bff5f53` | 10 of 16 jobs fail. The unit shards fail about 777 tests with about 326 errors, and darwin fails 13. Lanes: integration 1–4 and opt-in fail. Roughly flat against 24 Nov (1,118 + 827). Shards run 46–120 minutes. |
| Agent `release/17/main` | last 100 runs | CI: 17 failures and 7 cancellations. Lanes: 17 failures and 6 cancellations. |
| Runtime | CI 6 Dec | 6 of 10 jobs fail. Unit: 109–121 failed and 367 errors per OS, flat against 508. Nightly red nightly. **9 quarantine entries in `tests/lanes.py` expire today (2026-12-12).** |
| App | Tests/E2E/Lanes 5 Dec | Vitest fails 2 of 21,655. All 6 E2E jobs fail, and the Lanes checkout and quick-journey jobs fail. |
| VibeComfy | ci 7 Dec | `test` and `browser-boot` fail, and nightly-runpod fails daily. |
| Pinokio | CI daily since 22 Nov | All 6 jobs fail. Unit fails only 3 tests (editor-manifest route). |

**Effect on the running R18 lanes:** small and indirect. Portable-generation proves with focused CPU checks and has no hosted runs; timeline-format runs in `teimlein`. The cost lands at integration: R17 landings need ordered by-ID baselines (the Agent #779 darwin hold cost the Lead and core hours), and R18 will pay it when the Lead merges 32, 12 and 133.

## Green lane

### Plan 39: Runtime and App main green
- **Promise:** a red Runtime or App check means a new regression (contributor-facing).
- **Done:** nothing. 0 of 60 rows; the R14 work was never merged.
- **Remaining:** must: GM-Q quarantine, re-measure, baselines, the v33-provider fixture cause (about 358 tests) and the App fake-Runtime routes (about 44); should: middle and tail by cause; later: nightly report and required-checks entries.
- **Collisions:** Runtime tests owned by 38, 121 and 63 (custody and commit), and App files touched by 79 and 87.
- **Size and liveness:** 64–78 engineering days; dormant; owner Unassigned. The numbers date from 24 Nov but the totals are unchanged.
- **Recommendation: BACK BURNER** to the 0.2 proof release, with one exception: the R17 Lead must handle today's Runtime quarantine expiry (GM-Q) under its existing "expiring quarantines" duty.

### Plan 91: Agent main green
- **Promise:** a red Agent check means a new regression.
- **Done:** AG-0 only (cut and re-measure, 24 Nov). Draft Agent #618 (AG-1 gate) is untouched since 24 Nov and based on release/15. R17 already uses `env/baseline-diff.py` by hand.
- **Remaining:** AG-1 and AG-2, the prune pass, 9 Wave A cards, 19 Wave B cards and the Wave C tail.
- **Collisions:** saving 121 owns the AG-A8, B7 and B10 selectors; 38 owns custody and host-spawn tests; the pruning rule needs 09/30 witnesses.
- **Size and liveness:** 55–72 engineering days; dormant. Mailbox #1826 last moved on 6 Dec (an inherited skip-policy failure from 122).
- **Recommendation: BACK BURNER** (0.2 release).

### Plan 50: recorded boundaries
- **Promise:** one CPU command names every known RunPod/Runtime boundary failure.
- **Done:** nothing (0 of 14 rows). **Remaining:** RB-1 to RB-13.
- **Collisions:** heavy overlap with portable-generation: Plan 32's RunPod settlement and worker, and Plan 34's offline evidence.
- **Size and liveness:** 4–5 days (RB-5 to RB-13 look larger). Dormant. "Waiting on" still cites Release 13 fixes, which is stale.
- **Recommendation: BACK BURNER.** Let Plan 34 or 32 pull single rows (RB-2 recordings, RB-4 fault matrix) only if their proof needs them.

**Owner decision:** recommended: green waits for the 0.2 proof release, after R17 closes and 38, 121 and 63 settle the shared tests; re-measure before launch; by-ID baselines and quarantine discipline stay Lead duties.

## Host lane

### Plan 13: execution host refactor
- **Promise:** the 18.8k-line `generic_host.py` is pinned and cannot grow. **Done:** R15 slice, 16 rows (Agent #488–#499). **Remaining:** two small follow-ups. Owner unassigned.

### Plan 83: execution host in modules
- **Promise:** host split into modules, behaviour unchanged. **Remaining:** EX-4 to EX-9, RS2 (about 28 days), dormant.
- **Collisions:** Plan 32 R18-1 to R18-5.1 hold `generic_host` machine-path symbols right now (#2427, 12 Dec); EX-8 follows 38.

**Recommendation for 13 and 83: BACK BURNER** until portable-generation lands 32 and 12 and R17 closes 38.

**Owner decision:** confirm host waits; drop cancelled Plan 11 from the lane row.

## Install, update and Pinokio

### Plan 10: Pinokio qualification
- **Promise:** Pinokio install, update and Stop survive kill-while-busy without losing work.
- **Done:** none.
- **Remaining:** must: paired recovery, the Linux kill witness, Linux hosted rows and Mac/Windows hosted rows.
- **Dependencies:** 38-02 and 38-03 (Runtime drafts #131 and #132 still in flight), and paired recovery with Plan 09.
- **Size and liveness:** 7–10 days; dormant.
- **Recommendation: BACK BURNER** to after R17. Bounded Lead fix: Pinokio's 3 failing unit tests.

### Plan 30: update everywhere
- **Promise:** Update now works on every supported setup, or says truthfully why it cannot.
- **Done:** none. The 38-08U overlap it waited on has merged (`76a7354d`).
- **Remaining:** must: UR-15 (Ubuntu 22.04 and Debian 12 users get "need systemd 254", `update_job.py:64`), truthful direction (cards B and C), and the Pinokio and fully-local proof.
- **Size:** 8–11 days must.
- **Recommendation: CUT-DOWN.** Take UR-15 and cards B and C only, with Plan 29's Settings and Fully rows folded in. User outcome: "Update now works on Ubuntu 22.04/Debian 12 and never says 'update' when you are ahead"; about 4–5 days; start after the R17 freeze (Plan 09 holds the installer files). UR-18a and b, LA-* and UR-16a go to the back burner with Plan 10.

### Plan 29 rows
- **Settings** (#1848) and **Fully** (`localUpdateBehind` still uses `!servedAppIsAncestor`): credited to Plan 30 cards B and C, so they go into that cut-down.
- **A** (silent downgrade): **LEAVE WITH R17 Plan 09**. Credit it there and do not redo it.

### Plan 20: zero-to-first-image
- **Promise:** one skill takes a person from the install line to a first image.
- **Done:** phase 1 and P2.1/2.2 shipped (the setup skill is on Agent main). Phase 4 local-first landed only on `int/20-phase4-r13`. **Remaining:** P1.5, P2.3 and P2.4 (App card), P3.*, and the open R4 majors (Pinokio install not detected, `defaults set` loses a pin).
- **Collisions:** Plan 32 S2 and Plan 94's no-ComfyUI setup (R17).
- **Liveness:** stale. The branches are 939 commits behind main and untouched since 14 Nov. The owner "Plan 20 manager" is stale.
- **Recommendation: BACK BURNER.** Reconcile with 94 and 32 after 32 lands.

### Plan 94 row 94-P: paid RunPod rental safety
- **Remaining:** the partial no-spend trace exists at `6d621e40`. It depends on Plans 36, 35 and 38-11/12/13.
- **Recommendation: BACK BURNER.** Paid rental stays disabled. Core keeps custody until R17 closes.

## Publication

### Plan 31 rows
- **Promise:** a release is one owner-approved immutable record that publishes the checked tuple, and users see versions.
- **Done:** O-1 partly; RL-0 and RL-1e partly.
- **Remaining:** all of O-2, RL-1b to RL-3 and RL-R/G (large).
- **Collision:** with the R17 publisher; R17 must publish on the existing path.
- **Liveness:** dormant. The owner, `dependable-orchestrator` (R16 brief), is stale.
- **Recommendation: BACK BURNER**, paired with green in the 0.2 release, where required checks and `release-contract` belong together.
- **Owner decision:** whether O-1 and O-2 (branch rules) should just be switched on by the owner now. That is a settings action, not a lane.

## Rows moved in that R17 lanes still run

### Plan 38 row 38-15: move 22 Agent pid-observation pairs onto the provider
- **Done:** none.
- **Collisions:** `custody_broker.py`, `process_group.py`, `engine_custody.py`, `packs/runpod/worker_process.py` and `host_bootstrap.py`. These overlap Plan 32's RunPod worker and host files, and Plan 83.
- **Recommendation: LEAVE WITH R17 core** until R17 closes, then **BACK BURNER** with host. It is internal, with no user outcome.

### Plan 90 rows RS1.5, WS-3, WS-12, WS-16, TR-1 and UP-1
- **Done:** drafts passed focused tests (1–5 Dec); WS-9 shipped in R17. **Remaining:** issuer/receiver, apply, receipts, grants, update/rollback.
- **Dependencies:** Plan 35's grant seam and Plan 32 F4.
- **Liveness:** dormant since 5 Dec. The owner is still R16 `dependable-orchestrator`.
- **Recommendation: BACK BURNER.** Real user outcome, but needs 35 and 36 first.

### Plan 125 EA-2 and EA-3
- **Done:** EA-2a to EA-2e and EA-3a are merged, but on **`release/17/plan-125`** (47 commits ahead of `release/17/main`, quiet since 10 Dec).
- **Remaining:** EA-2f, 2g, 2h (automatic preview: the user-visible half), EA-3b (owner venue), EA-3c and R.
- **Recommendation: LEAVE WITH the R17 dependable lane** until R17 closes, but **do not land `release/17/plan-125` into `release/17/main`.** At R17 close, R18 must re-home it to `release/18/plan-125`, cut from the R17 tip. After that: **BACK BURNER** in R18 unless the owner wants "the editor previews Python-rendered elements" as a user outcome. That would be about 3 CPU rows.

### Plan 128 RS1.3a and CR-9
- **Status:** terminal after 5 tries. A product-code fault in `remotion_runtime.py:1059` (custody env) also blocks R17 CR-10. The CR-9 proof workflow has failed 9 times on Agent main (10–11 Dec).
- **Recommendation: LEAVE WITH R17 dependable** for the CR-10 ordering decision. In R18 it needs one authorized product-code card (custody env, after 38). Otherwise **BACK BURNER**.
- **Owner decision:** either authorize that card in R17 or let CR-10 wait. Recommended: let CR-10 wait, and stop re-dispatching the CR-9 workflow.

### Plan 110: App demo primitive
- **Status:** done. The seams are on App main (`c8ad1d7`). Only recorded limits remain (sandbox clock, readiness proof, producer hold).
- **Recommendation: BACK BURNER / close.** It has no user outcome left for R18.

## Synthesis

1. **Green: no R18 lane now.** Red mains are not blocking portable-generation or timeline-format day to day. The full programme is about 120–150 engineering days and is contributor-facing, which breaks the smallest-R18 rule. It also collides with R17 core's test ownership. It belongs to the 0.2 "trustworthy green required checks" release with Plan 31. Until then: the Lead handles today's Runtime quarantine expiry and fixes Pinokio's 3 failing unit tests as bounded fixes, and the R18 Lead budgets ordered by-ID baselines for each release landing.
2. **Host waits.** Plan 32 is editing the same `generic_host` symbols today. Re-scope 83 after 32 and 12 land and 38 closes.
3. **Install, update and Pinokio in R18:** only the Plan 30 cut-down (UR-15 old systemd plus truthful direction, absorbing Plan 29's Settings and Fully rows), started after the R17 freeze. Everything else waits for 38-02/03, Plan 09's close and paid-route prerequisites: Plan 10, the rest of 30, 20, 94-P, 90 and 38-15.
4. **R17 hand-offs R18 must own:** re-home `release/17/plan-125` and `plan-128` R18 commits at R17 close; reassign the stale owners (90, 31, 20, 110); and remove Plan 11 from the host lane row.
