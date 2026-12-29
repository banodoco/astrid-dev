# Tasks — Dispatcher and supervisor hygiene

[Plan](plan.md) · [Inputs](inputs.md)

This file is the manager's master document ([manager](../../agent/roles/manager.md)): each Progress cell is current state plus ids. Before dispatch every task needs its input, deliverable, dependencies, a [suitable route](../../agent/shared/workstreams/assess-task-difficulty.md), and focused proof given as the exact command a worker runs.

**Task ids:** prefix `DH`. **Critical path:** DH-1, DH-2, DH-3, DH-4, RS1, R. **Test inventory:** `scripts/test_task_dispatch.py`, `scripts/test_dispatch_workers.py`, `scripts/test_dispatch_proof.py`, and the supervisor's own test module once DH-1 names it.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| DH-1 Locate and pin the homes: the exact host supervisor script that performs the pin self-heal and skips the checkout refresh, its owner and revision, and the dispatcher entry points in scripts/task_dispatch.py | N | — | read-only; astrid-dev | A source-identity note under this plan's evidence directory naming each script, its path on a live dispatch host, its revision, and whether astrid-dev or the fleet owns it | [ ] |
| DH-2 Monotonic pin guard: the supervisor self-heal reads the checkout the pass will run from or refuses to move the installed otto-pinned pin backwards | X | DH-1 | astrid-dev supervisor script (or Chairman-routed if fleet-owned) plus its tests | The focused case beside the supervisor tests, driven with a checkout whose otto.toml pin is behind the installed pin, asserting the installed pin is unchanged; run for that module | [ ] |
| DH-3 Single-dispatcher fence and stale-RUNNING recovery: a second concurrent pass against a held lane is refused, and a receipt left RUNNING by a non-zero exit is cleared or reconciled | X | DH-1 | scripts/task_dispatch.py and scripts/test_task_dispatch.py | The focused cases in scripts/test_task_dispatch.py for the second-pass refusal and for receipt cleanup after a non-zero exit | [ ] |
| DH-4 Periodic disk hygiene: per-card basetemp directories and worktrees/*.env are pruned on a schedule with a recorded safety bound | N | DH-1 | scripts/task_dispatch.py and its tests | The focused case in scripts/test_task_dispatch.py for the prune selection, its bound and what it refuses to delete | [ ] |
| RS1 Review stop after DH-2, DH-3 and DH-4 | S | DH-2, DH-3, DH-4 | read-only | The [review workstream](../../agent/roles/manager/review.md), on the integrated result; findings become rows RS1.<n> | [ ] |
| R Review rounds (at most 1) | S | all other tasks | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md), run by the plan's manager; findings become rows R<round>.<n> | rounds used: 0 of 1 |

A card's route sets model and effort only; reviews are the RS and R rows. DH-2 to DH-4 are small, independent edits and may run in parallel once DH-1 has named the homes; DH-2's target repository depends on DH-1's ownership finding.
