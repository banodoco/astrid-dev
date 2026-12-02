# Inputs — Release 17 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Board](items.md)

## Planning evidence

**Scope decision:** Accepted — eight recorded friction items, now in hardening, held until Release 16 is done (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Prior art:** [Triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md) records the inventory and prior partial fixes; reuse those paths and existing test fixtures.

**Approach:** A sweep of independently checked bounded fixes; contract changes return to triage rather than accumulating special cases.

**Challenge:** Reviewed — the Lead's issue-by-issue triage and owner-accepted routing distinguish existing plan ownership, causes and bounded fixes; see [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md). Reproduction and exact source identity remain to be checked at launch.

**Proof and limits:** Each board row names a rebuildable behavior check, run red before fixing; installed or live claims require separately authorized evidence.

**Review rounds:** R at most 1 round on the integrated result; total review budget 1 round, Lead recommendation pending owner confirmation. No intermediate review stop: the items are independent and reclassify if they require a contract change.

**Run start:** Lane [hardening](../../releases/17/briefs/hardening.md): the brief records the owner's go, authority and limits. **Check-ins:** Hourly, 60 min; additions: none; until freeze and routing of remaining work.

## Owner decisions

- **2 Dec 2026 shipping cut:** Restore this sweep in hardening. Reconcile the [live shipping issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md). Prioritize installed rendering, preview, restart and recovery; verify old reports first and do not duplicate landed repairs. A current supported-path blocker must be fixed or the support claim explicitly withdrawn by the owner; ordinary non-harm friction may carry. Reuse the existing SW-1 and review budget; broader causes need separate bounded owner disposition.

- **D1:** Does `down` have authority on the install type in [#2584](https://github.com/banodoco/astrid-dev/issues/2584)? Options: support it with an explicit authority contract, or give an already supported recovery. Recommend the supported recovery unless the owner authorizes the contract change; reproduce first.

## Source identities

At launch record each affected repository, release base SHA, retained changes and exact test inputs. Destination: `release/17/plan-122` in astrid-dev and affected product repositories; not yet cut.

## References

[Issue triage](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md) and [hardening lane brief](../../releases/17/briefs/hardening.md).
