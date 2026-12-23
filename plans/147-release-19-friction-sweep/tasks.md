# Tasks — Release 19 friction sweep

[Plan](plan.md) · [Inputs](inputs.md) · [Board](items.md)

**Task ids:** SW-0a, SW-0c, SW-1, SW-2, R. **Critical path:** SW-0a → SW-0c → SW-1 → SW-2 → R. **Test inventory:** each eligible row in [items.md](items.md) names its own `$0` CPU fixed-check before dispatch; record the post-`#866` `release/19/main` baseline failure set before `SW-1`. Routes follow the [run contract](../../agent/shared/run-contract.md#routing-and-bindings); most cards are `N`.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| SW-0a Intake refresh and post-`#866` baseline | N | `astrid-agent#866` forward-merge landing `#873` on `release/19/main` | Confirm `#5332` (+ `#1392`), `#5333`, and any additional `release:19` friction carries against post-`#866` `release/19/main`; record exact base SHA and pre-existing failure set in `items.md` | Base SHA, query, and verified rows recorded in `items.md`; `python3 scripts/astrid_dev.py check` passes | [ ] waiting on `astrid-agent#866` forward-merge landing `#873` on `release/19/main` |
| SW-0c Make checks dispatchable | N | SW-0a | For each eligible row in `items.md`, record the exact `$0` CPU command, base SHA, expected red and green, route, and `Kept` rule | Every eligible row has a rebuildable disposable red-to-green check with zero GPU or paid calls | [ ] waiting on SW-0a |
| SW-1 Standing wave task: run the sweep board | N per item, X/S only by escalation | SW-0c | [Sweep workstream](../../agent/roles/manager/sweep.md) and [Iterate](../../agent/shared/workstreams/iterate.md) on `release/19/plan-147`: bounded `$0` CPU-only fixes, one `task/147/<id>` branch per attempt, read-only over timeline (no R20 writer-seam edits); stop dispatching at Release 19 freeze | Red on post-`#866` base then green on candidate via hosted `$0` CPU CI; attempt records kept in `items.md` | [ ] waiting on SW-0c |
| SW-2 Close Later at the freeze | N | SW-1 | Route each unfinished row, cause, and Later entry by [follow-up](../../agent/shared/workstreams/follow-up.md); record final comparison against `release/19/main` | No orphaned row or unexplained Later entry; `items.md` current | [ ] waiting on SW-1 |
| R Review rounds (at most 1 round) | S | SW-2 | Read-only integrated review of `release/19/plan-147` | One round under [review](../../agent/roles/manager/review.md); findings become `R1.<n>` rows below | [ ] rounds used: 0 of 1 |
