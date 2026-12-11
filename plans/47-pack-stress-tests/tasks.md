# Tasks — Prove demanding frontend and backend packs

[Plan](plan.md) · [Inputs](inputs.md)

R18-0 is the first unit. Reconcile these cards against the locked scope and actual branch heads before any dispatch. Scope edits require a recorded ruling. Keep all unselected work out of this queue.

**Task ids:** R18-0, IP1, IP2, IP3, IP4, R.

**Critical path:** R18-0 → IP1 → IP2 → IP3 → IP4 → R.

**Test inventory:** Existing installed provider and transaction integrity tests named below. All portable tests and fixtures are new. Run from Agent after [setup](../../env/README.md).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R18-0 Pin inputs, reconcile the queue and identify any changed assumptions | N | none | astrid-dev `plans/47-pack-stress-tests/inputs.md` and `tasks.md`, source inspection only | In astrid-agent run `git rev-parse origin/release/18/main origin/release/18/plan-47`. Record both IDs, compare the affected symbols with the planning sources and check every selector. In Dev run `python3 scripts/astrid_dev.py check`. | [ ] waiting on scope, approved install route and lane go. Pin the installer and the public API version. |
| IP1 Establish a clean installer baseline and two versioned fixture repositories | N | R18-0 | Agent new `tests/fixtures/portable_generation/installed/` and `tests/core/extensions/test_portable_install.py`. Use the real transaction and separate temporary Git origins. | `bash scripts/worker-env/agent-pytest.sh tests/core/extensions/test_portable_install.py tests/core/extensions/test_installed_provider_host.py` proves metadata discovery imports no fixture code. Reject unsupported API, duplicate ID and escaping resource. No mutation on failed install. | [ ] |
| IP2 Exercise an independently authored installed engine and provider | N | IP1 | Only the new external fixture repositories and `tests/core/extensions/test_portable_author.py`. Register two distinct keys from differently named packs. Include an owned recipe alongside another engine on the same platform. | `bash scripts/worker-env/agent-pytest.sh tests/core/extensions/test_portable_author.py` resolves by qualified identity through SDK and worker. Verify the approved installed digest reaches the worker, the provider has no fake lease, unsupported combinations refuse and private imports are unnecessary. | [ ] waiting on landed Plan 32 F3 and Plan 12 W4 plus public reference. |
| IP3 Prove interrupted upgrade, disable, removal and rollback | X | IP2 | New `tests/core/pack/test_portable_rollback.py` and installed fixture versions. X for a job concurrent with activation and recovery. | `bash scripts/worker-env/agent-pytest.sh tests/core/pack/test_portable_rollback.py tests/core/pack/test_transaction_integrity.py` interrupts between stage and publish. Verify no partial activation or old job rebound, no billed fallback when disabled, unchanged media after removal and exact restoration after rollback. | [ ] |
| IP4 Repeat the author journey through the joined tool and pack selection | N | IP3 | Agent new `tests/integrations/test_portable_author_cpu.py` and fixture README. A fresh author gets the public docs and generated media only. Use PG17-4 without modifying it. | `bash scripts/worker-env/agent-pytest.sh tests/integrations/test_portable_author_cpu.py` exercises the public tool against approved installed resources and a stubbed Modal transport. Compare before and after pins and media. Record each undocumented step as a defect. Re-run after fixes. | [ ] waiting on landed Plan 17 PG17-4, Plan 133 M5 and Plan 12 W4. |
| R Final review of the integrated scope and remaining claims | S | IP4 | Read-only | One round under the [review workstream](../../agent/roles/manager/review.md). Log findings as R1.n with scope and proof. | rounds used: 0 of 1 |

The Agent branch contains fixtures, proof and author guidance only. The Qualifier records the installed replay on exact shipping packages, with rejected origins and unsupported routes classified. The [historical task outline](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests/tasks.md) remains out of the Release 18 queue.
