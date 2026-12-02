# Inputs — Release 17 qualification

[Plan](plan.md) · [Tasks](tasks.md) · [Checks](checks.md)

## Planning evidence

**Scope decision:** Accepted — owner, 2 Dec 2026, requested Release 17 achieve the actual 0.1 dependability milestone and agreed to restore generation reliability, bounded sweep and independent integrated qualification. [Release 17](../../releases/17.md) and [issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md) record the scope.

**Prior art:** [Plan 115](../115-release-16-qualification/checks.md), [qualification workstream](../../agent/shared/workstreams/release-qualification.md) and [qualification template](../../templates/project/qualification/template.toml).

**Approach:** Reuse the installed proof and by-ID regression comparison; name supported OS/installation/engine routes before freeze, record failures and unqualified routes explicitly, require correct end-to-end output and recovery. No extra product lane, no parallel harness where an existing one works.

**Challenge:** Not needed — the owner-approved recommendation identified a gap in real generation qualification, whole-product proof and task recovery; individual current failure causes require reproduction on the installed base before edits. Independent Qualifier assesses the integrated candidate.

**Proof and limits:** No product proof has run for this plan; no final Release 16 baseline yet. No machine, GPU or paid authority. Use the existing check/receipt format and separate owner decisions for support reductions.

**Review rounds:** Reuse existing qualification workstream; independent review for any new harness unit per the workstream, scoped before dispatch; no new product review budget granted.


**Run start:** Pending — no run authorized. Next: Lead records the exact source, accountable Qualifier session, board, route bindings, authority, check-ins and allowed proof venues at launch after Release 16 Final and owner go.

## Owner decisions

- **D1:** Release 17 is the intended 0.1 milestone. Retain six implementation projects in two product lanes and independent qualification; no new lane launch before Release 16 completion and owner go.
- **Pending:** agree precise OS/install/engine/GPU matrix, test machines, budget and any named unadvertised route; no inference that hardware is qualified, no spending without explicit approval.

- **D2 — Six-project cut (owner, 2 Dec 2026):** qualification remains independent; retain the six implementation projects only. No new OpenShell or extended in-place/command surface promised. The support matrix remains an explicit owner decision: narrower direct route qualification does not silently withdraw existing support, and no broken advertised path ships without a disposition. Reuse the R16 publisher and prior journey witnesses; missing prerequisites are reported for a bounded owner decision.

## Source identities

At launch record Release 16 served manifest and exact repository SHAs, all candidate SHAs, previous-release by-ID baselines and machine details. No release branch has been cut by this scope change.

## References

[Release 17](../../releases/17.md) · [Plan 115](../115-release-16-qualification/plan.md) · [Plan 94](../94-dependable-environment-setup-and-recovery/plan.md) · [Plan 122](../122-release-17-friction-sweep/plan.md).
