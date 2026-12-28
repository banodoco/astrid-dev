# Plan 148 (`148a` / conditional `148b`) — Card Check & Staged Readiness Gates

- **Date:** 2026-12-28
- **Recorded by:** `astrid-148a-manager` (writer of record on board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), hosted on idle Release 20 Lead capacity `i-018c5d1b1bf64e3c0` while `i-02872fef4cbfadba9` is stopped per Owner [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197))
- **Governing authority:** Owner rulings [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) (2026-12-27) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197) (2026-12-27)
- **Independent Pass-3 source:** [Pass 3 Codex Astra sense check](pass-3-148a-codex-astra-sense-check.md) (`aws/us.openai.gpt-6.3-astra`, bounded **HOLD** on committed `origin/main@d234195999e95decfec4900d369b3fee8558494a` / `eb669994`)
- **Branch isolation invariant:** All `148a` product branches are `project/148a-cloud-workspace` across `astrid-dev`, `astrid-agent`, `astrid-app`, and `astrid-runtime`, with **zero merges into any release branch** (`release/18/*`, `release/19/*`, `release/20/*`).

## Card dispositions

| Card | Route | Disposition | Staged gate / wait |
| --- | --- | --- | --- |
| **PC-1** | `N` | **EXECUTED (authorized synthetic preparation)** | Re-derived compatible 4-repo tuple (`project/148a-cloud-workspace`), live Plans 35/146 state classification, draft-envelope JSON schema, deterministic positive (`A0`+`B` + whole-workspace `A+B`) and isolated negative synthetic fixtures (`evidence/pc-1-baseline-and-fixtures.md`). Zero product-repo edits, zero release merges, zero spend. |
| **PC-3a** | `X` | **EXECUTED (authorized isolated preparation)** | Completed on isolated `project/148a-cloud-workspace` branches ([PC-3a proof](pc-3a-proof.md)): `astrid-runtime@4d84f0fcd9e2` (`workspace_adopt.py:46` external `key`/`key_path`, 69 passed) + `astrid-agent@afc4bfe06803` (`cloud_workspace.py` 298 LOC `<=300`, zero CAS store, `test_cloud_workspace` 8 passed, `test_timeline_export` 40 passed/1 deselected, `test_timeline_import` 22 passed/1 deselected, cross-repo patched-Runtime join green). Zero `door.py`/`client.ts` writes, zero release merges, zero real film, zero spend. |
| **PC-2** | `X` | **WAITING on `astrid-app#568` + `V3-2` venue/harness** | Held behind `PC-1` + `PC-3a`, landed `astrid-app#568` (`S35-LAND-R19`), reconciled Runtime pin, and named trusted HTTPS origin + Runtime launch + executable Linux Playwright command + isolated venue (`V3-2`). |
| **PC-3** | `X` | **WAITING on `PC-3a` + `PC-2` + Otto host-service boundary** | Integrates `PC-3a` + `PC-2` against a concrete consumable Otto host-service/tunnel interface (`banodoco/otto#646` boundary) and proves `snapshot_head == live_head` at the actual termination boundary (`V3-4`, `V3-5`). |
| **PC-4** | `N` | **WAITING — `owner_only`** | Separate Owner authorization required. No pre-stage, no dispatch, no KMS/IAM/bucket provisioning, no machine launch, no real films, and no spend under current authority. Also requires `V3-3` fixed numeric benchmark protocol before any measurement. |
| **PC-5** | `N` | **CONDITIONAL / INACTIVE** | Activates only on a valid, complete `PC-4` original-media benchmark failure (`p95 seek >= 500 ms`, playback stall beyond fixed threshold, or unresponsive chat). Otherwise skipped as no-op and deferred to R21 Rust. |
| **RS1** | `S` | **WAITING on `PC-4` + `PC-5` disposition** | At most 1 independent read-only execution review round (planning Pass 1–3 do not consume `RS1`). Reviewer writes no code or records. |
| **PC-6** | `N` | **WAITING on accepted `RS1`** | Accountable manager writes Plan 103 `NR-1` pre-freeze interface inputs + fixture pointers (batched to avoid `docs.yml` shard churn) and posts owner summary. Does not claim Durable-Format Freeze (remains HOLD on `130 AOT-FC` / `129`). |

## Pass-3 finding dispositions

- **V3-1 (BLOCKING — dispatch order & branch isolation):** Cleared in this startup PR (`plan.md`, `inputs.md`, `tasks.md` aligned to `PC-1 (N) ∥ Astra Pass-3 → PC-3a → PC-2 (waits on astrid-app#568) → PC-3 → PC-4 (owner_only)` and **zero merges into any release branch**).
- **V3-2 (BLOCKING for `PC-2`):** Retained as explicit `PC-2` wait (`astrid-app#568` + named HTTPS origin, Runtime flags, cert setup, Linux Playwright invocation, isolated venue).
- **V3-3 (BLOCKING for `PC-4`):** Retained as explicit `PC-4` pre-measurement gate alongside `owner_only` authority; `p95 seek < 500 ms` wording made consistent across `plan.md` and `tasks.md`.
- **V3-4 (BLOCKING — staged readiness):** All pre-`PC-3a` items cleared by this startup PR + `PC-1` evidence; `PC-2`, `PC-3`, and `PC-4` (`owner_only`) waits preserved verbatim.
- **V3-5 (NON-BLOCKING — whole-workspace `A+B` recovery):** Attached to `PC-3a` (synthetic) and `PC-3` (integrated) focused proofs and `RS1` inspection.
- **V3-6 (NON-BLOCKING — Plan 80 producer choice):** Recorded with live 2026-12-28 receipt in `evidence/pc-1-baseline-and-fixtures.md`.
- **V3-7 (NON-BLOCKING — draft envelope vs Durable-Format Freeze & Plan 130 `AOT-FC` direction):** Clarified in `plan.md`/`inputs.md`/`tasks.md` that `PC-1` produces draft synthetic fixtures only (never freezes the durable format); Plan 130 `AOT-FC`'s inverse `PC-1` wait is routed to Release 19/20 record cleanup so R20 mandatory scope stays non-gating on Plan 148.
