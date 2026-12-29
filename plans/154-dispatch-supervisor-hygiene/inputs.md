# Inputs — Dispatcher and supervisor hygiene

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested build-ready project records and a holistic planning review on 29 December 2026. Next: the Initiative Lead records the dev-only route, named implementation manager and actual start authority. [Release 20](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8191960760) cannot staff this now.

**Prior art:** [#6612](https://github.com/banodoco/astrid-dev/pull/6612) consolidated the Chairman's three host concerns. [#6479](https://github.com/banodoco/astrid-dev/pull/6479) bounded overlong passes. [#6579](https://github.com/banodoco/astrid-dev/pull/6579) improved failed relay reporting. The [dispatcher](../../scripts/task_dispatch.py) already retains uncertain custody and limits proven-dead retries. The [overlap test](../../scripts/test_task_dispatch.py) deliberately admits another pass after the first releases admission.

**Approach:** Extend the existing dispatcher under its permit and custody checks. Use one recovery operation per attempt and reconcile its observable effects. Keep task status, worktree safety, process evidence and board ownership separate. Reuse [Otto recovery](https://github.com/banodoco/otto/blob/091db5db/otto/hosts/worker_recovery.py) only for matching semantics. Join Otto Pulse through a versioned redacted observation.

**Challenge:** Reviewed — the independent Astra Max critique found that a lifetime lane lock could starve an unrelated task and that a live reply differs from an exited attempt's restart. [The acceptance cases](tasks.md#integrated-proof) require a newly eligible sibling and separate proof of movement. A simultaneous parent report alone does not establish duplicate work.

**Proof and limits:** The silent-exit witness used fake time, simulated handoff files and the exact native waiter from [12b8939c](https://github.com/banodoco/astrid-dev/commit/12b8939c1bf90478115c1e25baa3a6696cb637c0). Exit at second 27 left 2,673 simulated seconds before the default 2,700-second timeout. The live exit cause and effective budget remain unverified. A failed relay with a written reply was rejected promptly. Empty exits and unclaimed expiry need separate tests.

**Review rounds:** Proposed RS1 maximum 1 round after DH-3a and DH-3c. R maximum 1 round on the integrated candidate. Record the agreed budget with start authority. Record one verdict and bounded remediation per stop under the [run contract](../../agent/shared/run-contract.md). A planning sense check does not consume an implementation stop.

**Run start:** Pending — no implementation, dispatch, spend or infrastructure change authorized by creation of these documents. Next: record manager, branch, exact revisions, limits and start decision.

**Check-ins:** Pending assignment. Report the affected holder, evidence, remaining authority and next check to the named manager. Use one anchored issue or board record for each unresolved mechanism.

## Owner decisions

- D1 — **Decided 29 December 2026:** Prepare the complete engineering plans including supervisor and cleanup work, recovery and the evidence handoff, GitHub efficiency and one holistic planning review. The request covers planning only.

## Planning history

The same independent Astra Max reviewer checked all six findings after revision on 29 December 2026 and accepted the engineering design for planning. Existing implementation review stops remain unused. This revision renumbers the original proposed Plan 153 to 154 because [draft #6333](https://github.com/banodoco/astrid-dev/pull/6333) already uses 153. The [original routing record](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8191820818) identifies this project by #6612. [Plan 152](../152-supabase-to-azure/plan.md) remains independent.

## Source identities

| Repository / ref | Exact commit | Role |
| --- | --- | --- |
| banodoco/astrid-dev main | `12b8939c1bf90478115c1e25baa3a6696cb637c0` | Dispatcher, handoffs, permit and readiness checks at planning time |

The original draft used [7ab24193](https://github.com/banodoco/astrid-dev/commit/7ab24193e600a06e14460b01dc32693849e4e706). Planning observations use Astrid Dev `12b8939c` with Otto `05ebd45e`. Capture the approved pin, catalogue, loaded interpreter, supervisor source location, ownership and revision before patching. The host script is unconfirmed. Escalate that portion through the Chairman if fleet-owned. Keep the worktree and log locations private.

## References

- [Host pin rollback](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8188487748) · [Disk hygiene](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8187579845) · [Host trace](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8190157448).
- [Silent author exit](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8189588306) · [Local archive](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192288154) · [Outstanding board holder](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192958876) · [Expiry before take](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8193206915).
- [Agent Green released its board holder](https://github.com/banodoco/astrid-dev/issues/4932#issuecomment-8192757130). [Local state still blocked admission](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194042760). [Archive and grant were later reported](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-8194351405), with admission deferred.
- [Portable Generation](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194043862) received a ruling to examine existing heads and recover six exited holders. An admitted reply cannot wake a departed one-shot process.
- [Otto project records](https://github.com/banodoco/otto/pull/1216) and [review registration](https://github.com/banodoco/otto/pull/1215) cover the matching [recovery contract and acceptance tests](https://github.com/banodoco/otto/blob/439399a51bee87223cf22a7acb94ad5d6acb7582/dev/projects/pulse-recovery/programme.md) and GitHub efficiency work. [Dispatcher runbook](../../docs/task-dispatch.md) · [Strategy](../../strategy.md).
