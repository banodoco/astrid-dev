# Items — Release 16 friction sweep

**Standing task:** SW-1

Replace the example ID with the exact ID of the standing wave task in `tasks.md`. This file is the sweep's one board: each item's check, level and state live here, and nowhere else. Record the project's authority in `plan.md` and `inputs.md`.

## Intake

Name where items come from, for example an issue query, a release's `release:NN` label, or a friction log. Give the date and source revision of the triage that produced this board. Items join later only through the [triage workstream](../../agent/shared/workstreams/triage.md).

## Check rule

Every item has one **fixed-check**: a rebuildable command, render, message or doc probe.
- It must fail on the base before work starts; record that failure as the item's red.
- It must pass on the integrated branch before the item counts as fixed.
- It must not need the owner's projects, real GPUs or paid services. An item that does is marked `needs-gpu` or `needs-paid` and waits for an authorized run.
- A doc probe names its exact form: "a fresh `N` agent given only <doc> answers <question> / completes <step>".

## Waves

State the slot limit (normally four items in flight) and the order rule. Prefer, in this order:
- items that unblock others;
- items in the same cluster or file;
- items with the cheapest checks.

For each wave, record:
- its items;
- the base revision;
- the red results;
- the fixes;
- the green results on the integrated branch;
- the regression re-run of earlier waves' checks;
- what was reclassified.

No waves recorded. Do not record a planned wave as a result.

## Items

| ID | Issue | Symptom | Cluster | Level | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

**Level** is `normal`, `extra-hard` or `super-hard`. A super-hard item never runs in a wave; it becomes a cause.

**Route** follows the [run contract](../../agent/shared/run-contract.md#routing-and-bindings).

**State** is one of:
- `triaged`
- `red`
- `fixing`
- `fixed-on-branch`
- `verified`
- `landed`
- `closed`
- `reclassified`, followed by where the item went.

## Causes

Clusters whose items are symptoms of one deeper cause. They are not fixed item by item. Each row links a cause note (an `idea` issue), its symptom items, the parent idea in one sentence, its kind, and the route it is taking:
- a planned project;
- a gap reassessment;
- an owner decision;
- items released back into the sweep.

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| | | | | | |
