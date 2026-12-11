# Tasks — Real-GPU proof of generation

[Plan](plan.md) · [Inputs](inputs.md)

R18-0 is the first unit. Reconcile these cards against the locked scope and actual branch heads before any dispatch. Scope edits require a recorded ruling. Keep all unselected work out of this queue.

**Task ids:** R18-0, Q1, Q2, Q3, R.

**Critical path:** R18-0 → Q1 → Q2 → authorized live receipts → Q3 → R.

**Test inventory:** The supplement and its offline tests are new. Use the existing [workstream](../../agent/shared/workstreams/gpu-validate.md) unchanged and [R18 matrix](evidence/qualification.md) for the additional cells.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R18-0 Pin inputs, reconcile the queue and identify any changed assumptions | N | none | astrid-dev `plans/34-real-gpu-proof/inputs.md` and `tasks.md`, source inspection only | In astrid-dev run `git rev-parse origin/release/18/main origin/release/18/plan-34`. Record both IDs, compare the affected symbols with the planning sources and check every selector. In Dev run `python3 scripts/astrid_dev.py check`. | [ ] waiting on lane go for offline preparation only. Map the original evidence, read the first GPU record and reconcile the Plan 12 prerequisite. |
| Q1 Inventory the existing gate and map prior claims | N | R18-0 | Dev new `releases/18/evidence/generation/coverage.md` and this plan’s evidence index. Preserve the historical handoff. | Run `python3 scripts/astrid_dev.py check`. Compare R12-P1 and each G1–G5 claim to its source, mark every missing receipt and record how the current default inventory is derived. Use no GPU. | [ ] |
| Q2 Build an offline checker for the release supplement and its redacted receipts | N | Q1 | Dev new `releases/18/evidence/generation/{check_receipts.py,test_receipts.py,fixtures/}`. Local evidence checker only. | Run `python3 -m unittest discover -s releases/18/evidence/generation -p test_receipts.py`. Synthetic fixtures must reject missing cells, mismatched hashes, duplicate settlement, unknown spend, orphaned resources, skipped required cells and a changed pack between controls. | [ ] |
| Q3 Reconcile the actual candidate verdict and outstanding claims | N | Q2 | Dev `releases/18/evidence/generation/` dated receipt index. Read the Qualifier’s redacted records, never run paid work on the worker. | Run `python3 releases/18/evidence/generation/check_receipts.py releases/18/evidence/generation/candidate.json` then `python3 scripts/astrid_dev.py check`. Require every input receipt, including the standing gate, and link each failed or unrun cell to its disposition. A missing file or failed invariant blocks acceptance. | [ ] waiting on installed, authorized Qualifier receipts for the joined F3, W4, M5, PG17-4 and IP4 candidate. |
| R Final review of the integrated scope and remaining claims | S | Q3 | Read-only | One round under the [review workstream](../../agent/roles/manager/review.md). Log findings as R1.n with scope and proof. | rounds used: 0 of 1 |

All product and live trials are release work, distinct from the offline Dev cards. [Original R12-P1 and G1–G5 rows](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/34-real-gpu-proof/tasks.md) remain available for the standing GPU protocol. No old command or budget carries into this queue.
