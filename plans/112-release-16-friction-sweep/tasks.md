# Tasks — Release 16 friction sweep

[Plan](plan.md) · [Inputs](inputs.md) · [Items](items.md)

**Task ids:** `SW-0a` to `SW-0c`, `SW-1`, then `SW-2`. **Critical path:** SW-0a → SW-1 → SW-2. SW-0b and SW-0c run beside it; SW-0b gates only the items in a cause's cluster. **Test inventory:** each board item names its own check. No suite-wide run is required beyond the release's existing gates.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| **SW-0a** File the missing issues: one `bug` or `observation` issue for each friction on the board that has none, with the board row's check | N | — | astrid-dev issues; [items.md](items.md) issue column | Every board item has an issue number | [ ] |
| **SW-0b** File the cause notes: one `idea` issue per row of the Causes table, with symptoms, parent idea, kind and options | N, with the advisor critiquing the options | — | astrid-dev issues; [items.md](items.md#causes) | Every cause row has a note link, and the advisor's critique is on each note | [ ] |
| **SW-0c** Re-triage the intake: run [Triage](../../agent/shared/workstreams/triage.md) on issues filed since the board was written, and recheck items marked `check: needs definition` | N | — | [items.md](items.md) | No item lacks a fixed-check; new issues have a disposition | [ ] |
| **SW-2** Close the later list before the plan PR: each entry becomes an issue in the next release, a follow-up plan, or a question for the owner at Release 16's go | N; the owner for discussion entries | SW-1 | astrid-dev issues and plans; [items.md](items.md#later) | Every Later entry has a disposition and a link | [ ] |
| **SW-1** Standing wave task: run the board in waves by the [sweep workstream](../../agent/roles/manager/sweep.md) until every item is `closed` or `reclassified` | N per item; X where the board says | SW-0a; items in a cause's cluster wait for SW-0b and the owner's choice | product repositories, by each item's fix area; landing through `release/16/plan-112` | Each wave's red and green results and its regression re-run, recorded in [items.md](items.md#waves) | [ ] |
