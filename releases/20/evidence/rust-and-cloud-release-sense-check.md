# Sense checks — Rust and cloud release strategy (Releases 20–22)

**Verdict:** the three-release split is accepted and staged as **Draft** records. Four independent DeepSeek scout audits, a dual Codex GPT-6.3 Astra sense-check (foundations and sequencing) and a Claude Opus 5.5 review all back the same shape: [Release 20](../../20.md) replaces the timeline engine and ships the native application, [Release 21](../../21.md) finishes the native headless runtime inside 0.3, and [Release 22](../../22.md) activates cloud on that runtime. Two findings changed the plan as first drafted — the native runtime was split out of Release 20, and Plan 18 was moved from Release 20 to Release 21. Two blocking foundation requirements are recorded inside the releases rather than deferred. This record grants no launch, branch, dispatch, migration, spend or publication authority: all three releases stay `Draft` and every lane stays `prepared` with `Go: Pending`.

The reviewers read the proposal against the plan set under the [sense-check procedure](../../../agent/shared/workstreams/sense-check.md); the planner checked each finding against the sources and recorded the dispositions in §4. Where a review is summarised rather than quoted, the summary is marked as recorded.

## 1. Inputs — four independent DeepSeek scout audits (`main`, 20 Dec 2026)

| Audit | What it establishes |
| --- | --- |
| **A. Molten, Rust and pending-project inventory** | The Rust work is a **proposed implementation choice, not a committed core**: `plans/100-language-independent-foundation/architecture.md` states the end state as "new modular native implementation behind existing contracts" and **rejects a big-bang Rust translation**. The native family is Plans 100 (contract/conformance), 101 (native application), 102 (timeline engine), 103 (workspace runtime, 80–180 eng-days), 104 (provider-independent agents), 105 (local/cloud, 0.4) and 106 (investigation). Gross allowance is ~180–390 engineering days across the family, all queued, unassigned, with no execution or spend authorized. |
| **B. Pending plans and ideas shortlist** | The native plans are **strictly sequential** — 106 → 100 → 102/101/103 → 104/105 — and milestone 0.3 targets Plans 36, 16, 24, 41, 57, 100, 101, 103, 104 and 106, while 0.4 targets Plans 26 and 105. Plan 26 needs Plan 25; Plan 43 (0.5) needs Plan 100 `NF-6`. Nothing in the family may start before Plan 106's read-only investigation is consumed. |
| **C. Rust rewrite and lane fit** | Card-level counts and hard dependencies: **R20** = Plan 102 rows `TE-2…TE-6c` (13 rows, `RS1` ← `TE-2`, deletions `TE-6a/6b/6c` ← `R`), Plan 130 rows `AOT-6a…AOT-7` (6 rows, gated on **`102 R`**), Plan 100 completion and Plan 101's engine-independent rows; **R21** = Plan 103 (needs 102's proven kernel), Plan 104 (`AG-4` ← `103`) and Plan 101's later rows. It also establishes that **no existing lane can host Plan 101**: Release 19's and Release 18's lanes all run full queues, adding a plan to a lane is owner-only, and the clean route is a **new `prepared` brief** in Release 20 (prepared lanes need no Run start and no opened release). |
| **D. Cloud path and lane fit** | Plan 25 is `2/6/1` on Release 18's page and its own blockers (provisional `C25-03` base, the 17 Runtime publication cases, `API1`/`RT1`/`RT2` waits) are real; Plan 105's `LC-3` depends on `103`, and Plan 26's `C26-01` depends on **accepted Plan 25 deliverables**. Both `105` and `26` are queued/unassigned with explicit no-implementation clauses, and milestone 0.4 names them together. It also records the CI requirements for a new release page: `release-documents`, `release-carry`, `strategy-consistency`, `generated-views`, `lane-briefs` and `active-plans-in-releases`, plus the two generated regions (`release-status`, `release-carry`) that `sync` must keep current. |

## 2. Codex GPT-6.3 Astra (`aws/us.openai.gpt-6.3-astra`), 20 Dec 2026

**Verdict on the first proposal (recorded summary):** the two-path structure is accepted — one Rust timeline path and one native-runtime path — and the cloud scope (`105 + 26`) is accepted together. Two modifications were required.

1. **ACCEPT — two paths, not one stacked queue.** The timeline engine and the native runtime are separate proof obligations, and each release should own one of them.
2. **MODIFY — Release 20 must not be trapped behind the workspace runtime.** Plan 103's 80–180 engineering days moved out of Release 20 into Release 21, so the atomic `102`/`130` cutover and Plan 101 ship on their own evidence. Adopted: [Release 20](../../20.md) carries Plans 100, 102, 130 and 101; [Release 21](../../21.md) carries 103 and 104.
3. **ACCEPT — cloud is Plans 105 + 26 in one release.** Adopted: [Release 22](../../22.md).
4. **HOLD — do not cram Plans 101 or 26 into the running Release 18/19 lanes.** Adopted: Plan 101 gets its own `prepared` Release 20 brief; Plan 26 waits for Release 22 and consumes Plan 25's published contracts.

**Astra #1 (foundations)** returned a blocking foundation finding and one reconciliation: (a) tool execution must be **independently terminable with a watchdog** rather than relying on the session's lifetime, and it is **re-verified through R20's native delivery (`101`) and R22's hosted isolation (`26`)**; (b) **Plan 100's revisioned-layout language must be reconciled with Move C**, so workspace layouts stay App-local and are not routed through the document envelope. Both are recorded in the release rulings and the lane briefs.

**Astra #2 (sequencing)** returned the release-splitting findings and the handoff guardrails: **Plan 100 completes in R20, not R19** (`NF-5` gates writer activation and `NF-6` proves the 0.3 extensibility claim; R19 freezes only `NF-1..NF-3` plus its review stop); **Plan 18 moves out of R20 into R21** because its Phase B alone is 25–40 engineering days; and three cross-release handoff guardrails — **R18 → R19** (parallel early start; no R20 scope lands in an R18/R19 branch), **R19 → R20** (atomic `130 + 102` cutover after R19 publishes, using the frozen `TE-1` rejection fixtures as the cross-engine oracle) and **R20 → R21 → R22** (each release hands the next a frozen interface, never an implementation to copy).

**Astra #1's blocking pre-freeze requirement inside R21/Plan 103:** before `103` freezes, define **tenant-scoped transactional storage, object-store, auth and realtime event-replay interfaces**, so Release 22's `105 + 26` ride directly on `103` instead of rewriting it. It also records the **ACP restart witness** for Plan 104 and reusing **`54 SP-0a`** as a Plan 32 conformance fixture across `103` and `105`.

## 3. Claude Opus 5.5 (fresh-eyes review), 20 Dec 2026

**Verdict: SPLIT.** One release cannot hold the timeline core, the native application, the runtime rewrite and cloud activation:

- **Split into R20** (Rust timeline core and the native application) **→ R21** (one native runtime) **→ R22** (cloud activation). Adopted exactly as staged.
- **Do not build the hosted backend twice.** A Python hosted stack later replaced by Rust is the failure mode to avoid; cloud is built on the Rust runtime and Plan 25's verified contracts, once. Adopted as a Release 22 ruling and in [cloud-activation](../../22/briefs/cloud-activation.md).
- **Do not build an Otto `ScopeGraph` card-slice primitive now.** Enforce the **one-active-release-per-plan rule** instead, and record an optional lane-brief `cards:` allowlist **only as a future trigger**. Adopted: no tooling change is made in this pull request; the rule is stated, and the `cards:` allowlist stays a recorded future option.
- **Standard for the records:** every staged release must read as prediction-safe — no Lead named, nothing opened, no lane launched.

## 4. Dispositions

| # | Finding | Source | Where it lands | State |
| --- | --- | --- | --- | --- |
| 1 | Split Plan 103 out of Release 20; R20 = 100 completion + atomic `102`/`130` + `101` | Astra (MODIFY) | [Release 20](../../20.md) Included plans and Rulings; [Release 21](../../21.md) scope | Adopted |
| 2 | Plan 18 moves R20 → R21, bounded Phase A, Phases B/C off the critical path | Astra #1 + #2 | [Release 20](../../20.md) Rulings; [Release 21](../../21.md) plans; [native-rust-runtime](../../21/briefs/native-rust-runtime.md) | Adopted |
| 3 | Complete Plan 100 in R20 (`NF-4 → NF-5 ∥ NF-6 → R`) | Astra #2 | [Release 20](../../20.md) Included plans (rows picked up from Release 19) | Adopted |
| 4 | Cloud is `105 + 26` in one release, built once on Rust | Astra (ACCEPT) + Opus | [Release 22](../../22.md) | Adopted |
| 5 | Do not add Plans 101/26 to running R18/R19 lanes; use a new `prepared` R20 brief | Astra (HOLD) + DeepSeek C/D | [rust-timeline-cutover](../briefs/rust-timeline-cutover.md) | Adopted |
| 6 | Independently terminable tool execution with a watchdog; re-verified via `101` and `26` | Astra #1 | [Release 20](../../20.md) Cut line and Rulings; both briefs | Adopted |
| 7 | Reconcile Plan 100's revisioned-layout language with Move C (layouts stay App-local) | Astra #1 | [Release 20](../../20.md) Rulings; [rust-timeline-cutover](../briefs/rust-timeline-cutover.md) | Adopted |
| 8 | Tenant-scoped storage, object-store, auth and realtime event-replay interfaces defined before `103` freezes | Astra #1 | [Release 21](../../21.md) Rulings and Cut line; [native-rust-runtime](../../21/briefs/native-rust-runtime.md) | Adopted |
| 9 | ACP restart witness for `104`; `54 SP-0a` reused as a Plan 32 conformance fixture across `103`/`105` | Astra #1 | [Release 21](../../21.md) Timeline; both briefs | Adopted |
| 10 | Three cross-release handoff guardrails (`R18→R19`, `R19→R20`, `R20→R21→R22`) | Astra #2 | [Release 20](../../20.md) Rulings; [Release 22](../../22.md) Rulings; both briefs | Adopted |
| 11 | No Otto `ScopeGraph` card-slice primitive; one-active-release-per-plan; optional `cards:` allowlist as a future trigger only | Opus 5.5 | Recorded in [Release 20](../../20.md) Rulings and §3 here; no tooling change in this PR | Adopted |
| 12 | No compatibility shim keeps a second writer; deletions through the retirement path | DeepSeek A + Astra | [Release 20](../../20.md) Cut line; [Release 21](../../21.md) | Adopted |

## 5. Record-grammar decisions made here

- **The R19 → R20 pickups use the repo's own notation.** Plans 100, 102 and 130 are still tabled by Release 19's running lane, so [Release 20](../../20.md) lists them as `(rows from Release 19: …)` — the form `scripts/release_carry.py` defines for rows picked up while the source release is still open. It is deliberately **not** a `(from Release 19, owner, 20 Dec 2026; continue …)` plan move, which would claim the whole plan and break `release-carry` and the release-home rule.
- **A plan belongs to one lane.** `checks._lane_briefs` refuses a plan in two active (`prepared`/`running`/`paused`) briefs, so [rust-timeline-cutover](../briefs/rust-timeline-cutover.md) records the Release 20 rows of Plans 100, 102 and 130 in prose and tables Plan 101 — the one plan this release owns outright while Release 19's lane runs. The Lead rewrites the table into one row per plan in the commit that marks the Release 19 lane done.
- **Nothing stages a launch.** No release names a Lead or an `Opened:` date, no lane leaves `prepared`/`Go: Pending`, and no plan `**Status:**` changes to `active`.

## 6. Verdict boundary

These reviews support `Draft` release pages and `prepared` lane briefs only. They authorize no orchestrator, worker, branch, dispatch, migration, hosted resource, spend or publication; every such decision stays with the owner. A later change to a handed-over interface reopens its consumer as a new decision rather than being worked around here.
