# Inputs — Real-GPU proof of generation

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — owner, 12 Dec 2026, [lane go](../../releases/18/briefs/portable-generation.md) and [board #4080](https://github.com/banodoco/astrid-dev/issues/4080). Start R18-0 alone on Dev main after the dispatcher lands. Q1 and Q2 follow verified acceptance. Keep Q3 on hold for real authorised receipts. No product branches, live trials or paid use.

**Prior art:** [PR #260](https://github.com/banodoco/astrid-dev/pull/260) closed without merging its first-run artifacts. The [handoff](handoff.md) records partial real attempts. The handoff records a final empty census and observed balance delta for that window. Reconcile missing cells and any residual spend attribution separately. The current [GPU workstream](../../agent/shared/workstreams/gpu-validate.md) is the baseline. Plan 132’s approved RTX 5090 timing round is separate. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/34-real-gpu-proof) retain the full original scope, decisions and outstanding work.

**Approach:** Add one supplement to the standing protocol. Independent control runs distinguish transport defects, engine defects and combinations that need special code. Use the same candidate, comparable job and unchanged selected artifacts across the relevant cells. Keep hosted services and hybrid render as separate Plan 25 evidence groups. They cannot establish machine or engine portability.

**Challenge:** Reviewed — Independent Astra [review at 91b9f00d](https://github.com/banodoco/astrid-dev/blob/91b9f00dbe73b5a95e562b9441c6d92a02e383f1/plans/34-real-gpu-proof/evidence/sense-check.md) accepted the corrected plan.

**Proof and limits:** All task commands run offline in Dev. A validator can check completeness and invariants only. Live qualification, capacity, price, cleanup and creator-visible results need first-hand receipts from the Lead and Qualifier.

**Review rounds:** Owner approved R (at most 1 round) on 12 December 2026. A fresh independent Astra Extra High reviewer checks the final result. Planning critiques consume none.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:8d94492395cbbcd7248fff555f21e89a52fec00536066f2f5355409d5fb93dff
## Owner decisions

- D1 — Confirmed. Retain the original 9 November requirement for repeatable full validation. Treat the historic first-run allowance as historical only. Plan 34 never treats an earlier incomplete run as a passing gate.
- D2 — No live authority. Before a live cell, record the owner-approved providers, regions, model and fixture, maximum cost, time limit, storage and data permissions, stop condition and cleanup owner. Use the stricter applicable limits. Without a hard bound or a safe path to cleanup, do not submit. No paid retries without remaining authority.
- D3 — Retain full qualification. Make the three independent control and combination receipts mandatory for claiming interchangeability. Scope cuts remain with the owner and Lead.

## Source identities

[Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. are historical references. Pin the actual Dev main base and current records proof. Treat absent product or plan refs as uncut. This offline slice uses a Dev records PR to main.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
