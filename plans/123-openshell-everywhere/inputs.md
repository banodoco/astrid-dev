# Inputs — OpenShell everywhere

> **2 Dec 2026 six-project cut:** This implementation project is deferred to Release 18; the previous R17 design and decisions below are retained for later scoping, not launch authority.

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — full OpenShell in two Release 17 projects, shipping what is done and moving the rest (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Prior art:** [Plan 15's review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md) identifies drivers, platforms and existing scripts at the reviewed revisions.

**Approach:** Extend the Linux preview in independently provable cards; retain the weaker GPU boundary and folder-share risk in user disclosures. Plan 94's needed dependability rows are now Release 17 hardening carry; OS-2 still depends on the exact proved engine pieces, not the date or an unproved pin.

**Challenge:** Reviewed — [scope review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md); the owner chose broader scope than its first-release recommendation. See also the [saving and OpenShell sense check and Lead disposition](../../releases/17/evidence/scoping/2026-12-02-sense-check-saving-openshell-astra.md).

**Proof and limits:** Each card proves its own supported environment and refusal or disclosure; Plan 15's 15-P proves the base.

**Review rounds:** At most 1 integrated review of the items that ship; security and platform boundaries need independent review.

**Run start:** Pending — deferred to provisional Release 18 (owner, 2 Dec 2026); no new dispatch. Next: scope that release, reconcile the exact prior proof and existing branches, record its lane and owner launch. Earlier scope/launch records are design history, not current Release 17 authority.

## Owner decisions

- **Scope and cut:** Full OpenShell in Release 17, in two projects; ship what is done and move the rest (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

## Source identities

Record actual candidate repository refs and SHAs, Plan 15 proof and Plan 94 inputs before implementation; use `release/17/plan-123` in changed repositories.

## References

- [Plan 15 review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md).
- [Plan 80](../80-use-media-in-place/plan.md); [Plan 94](../94-dependable-environment-setup-and-recovery/plan.md).
