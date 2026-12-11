# Inputs — Real-GPU proof of generation

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested a populated Release 18 lane and independent Astra reviews on 11 Dec 2026. Confirm the bounded scope, sequencing and review limit before activation. Next: owner records the selected slice and any exceptions before dispatch.

**Prior art:** [PR #260](https://github.com/banodoco/astrid-dev/pull/260) closed without merging its first-run artifacts. The [handoff](handoff.md) records partial real attempts. The handoff records a final empty census and observed balance delta for that window. Reconcile missing cells and any residual spend attribution separately. The current [GPU workstream](../../agent/shared/workstreams/gpu-validate.md) is the baseline. Plan 132’s approved RTX 5090 timing round is separate. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/34-real-gpu-proof) retain the full original scope, decisions and outstanding work.

**Approach:** Add one supplement to the standing protocol. Independent control runs distinguish transport defects, engine defects and combinations that need special code. Use the same candidate, comparable job and unchanged selected artifacts across the relevant cells. Keep hosted services and hybrid render as separate Plan 25 evidence groups. They cannot establish machine or engine portability.

**Challenge:** Independent Astra planning review in [evidence](evidence/sense-check.md). Resolve any blocking findings before readiness.

**Proof and limits:** All task commands run offline in Dev. A validator can check completeness and invariants only. Live qualification, capacity, price, cleanup and creator-visible results need first-hand receipts from the Lead and Qualifier.

**Review rounds:** Pending — propose R (at most 1) for independence, coverage and unresolved claims. Planning critiques do not consume execution rounds.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

## Owner decisions

- D1 — Pending. Retain the original 9 November requirement for repeatable full validation. Treat the historic first-run allowance as historical only. Plan 34 never treats an earlier incomplete run as a passing gate.
- D2 — Pending. Before a live cell, record the owner-approved providers, regions, model and fixture, maximum cost, time limit, storage and data permissions, stop condition and cleanup owner. Use the stricter applicable limits. Without a hard bound or a safe path to cleanup, do not submit. No paid retries without remaining authority.
- D3 — Pending. Recommend making the three independent control and combination receipts mandatory for claiming interchangeability. Scope cuts remain with the owner and Lead.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Reconcile on the actual Release 18 base under R18-0. Record astrid-dev `release/18/main` and `release/18/plan-34` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch. None cut by this proposal.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
