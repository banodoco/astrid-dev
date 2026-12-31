# Tasks — A native authoritative workspace runtime

**R21-0.** After scope acceptance, the [native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md) orchestrator rewrites these cards against the locked scope before dispatch. Pin product heads, exact file allowances, inputs, tests, routes and review limits. [Run start](inputs.md#planning-evidence) remains pending.

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** NR-1 onward. **Critical path:** NR-1 → RS1 → NR-2 → NR-3 and NR-4 in parallel → NR-5 after NR-3 → NR-6 (joins both) → NR-7 → NR-8 → R. **Test inventory:** Runtime tests/test_a5_runtime_conformance.py, test_runtime_e2e.py, test_runtime_upgrade.py, test_portable_lifecycle.py, test_native_custody.py, platform/filesystem, backup/restore, task/lease, commit/crash tests and Plan 100 corpus. Re-inventory unit vs black-box before dispatch.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| NR-1 Map authority and define four tenant interfaces | X | Plan 100 | Runtime contract, storage, backup and auth inventory, Plan 100 NF-5 and 130 AOT-FC vectors | Versioned transaction, object, access and replay contracts with denial, revocation and resume tests for 105/26. Map private launch imports to public replacements. Reconcile [148 fixtures](../148-personal-cloud-workspaces/plan.md#interfaces-and-deferred-work) against the frozen inputs when available. | [ ] |
| RS1 Review design before implementation (at most 1 round) | S | NR-1 | read-only | Independently check all four contracts against the hosted journey, one-writer ownership, tenant boundaries, negative cases and retirement map with 105/26 consumers. | [ ] rounds used: 0 of 1 |
| NR-2 Build native read-only vertical slice | X | RS1 | Rust contract, API, store/CAS and auth crates | Native headless read/health and unauthorized refusal against copied fixture; no writer coexistence. | [ ] |
| NR-3 Implement durable workspace writes and history | X | NR-2 | Rust storage/event/idempotency/backup crates | Atomic state writes, revision/receipt, backup/restore and crash tests match reference. | [ ] |
| NR-4 Implement task and process/worker authority | X | NR-2 | Rust execution/custody/task/auth modules | Lease/fence/cancel/retry; native handle proof, independent watchdog termination, SP-0a receipts, and denied scope/duplicate settlement cases. | [ ] |
| NR-5 Integrate native timeline and clients | X | NR-3, Plan 102 | Rust commit coordinator, public API and adapters | Same command corpus and authoritative events/undo, no client DB writes. | [ ] |
| NR-6 Prove safe migration and rollback | X | NR-3, NR-4, NR-5 | Migration/controller adapter and isolated candidate roots | Realistic data copy hashes, interrupted switch, refused concurrent owner and schema downgrade, safe recovery. | [ ] |
| NR-7 Integrated parity and qualified cutover proposal | X | NR-6, Plan 101 | Native distribution and supported product journeys | Reference and candidate on isolated copies, full platform matrix, performance, migration and rollback. Obtain independent parity evidence before requesting owner permission for retirement. | [ ] |
| NR-8 Retire Python workspace authority on the candidate | X | NR-7, owner approval of retirement | Runtime entry points, daemon, store, backup, upgrade and Agent callers | Prove only the native writer starts. Reinstall and rerun conflict, crash and recovery cases. Preserve client tools and rollback. No live migration. | [ ] |
| R Review rounds (at most 2 rounds, pending owner acceptance) | S | NR-8 | read-only | Review exact integrated candidate, claims, tests, limits and retained authority per [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries); findings become bounded rows. | [ ] rounds used: 0 of 2 |

Do not start product work, choose a release branch, rent hardware or migrate live user data from this outline. Reuse existing owner plans and do not weaken tests. Scope overlaps and exact proof commands must be resolved at review before dispatch.
