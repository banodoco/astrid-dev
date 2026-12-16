# Inputs — OpenShell everywhere

> **2 Dec 2026 six-project cut:** This implementation project is deferred to Release 18; the previous R17 design and decisions below are retained for later scoping, not launch authority.
>
> **12 Dec 2026:** Release 18 scope is locked in the [openshell lane](../../releases/18/briefs/openshell.md); see Owner decisions.

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — full OpenShell in two Release 17 projects, shipping what is done and moving the rest (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Prior art:** [Plan 15's review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md) identifies drivers, platforms and existing scripts at the reviewed revisions.

**Approach:** Extend the Linux preview in independently provable cards; retain the weaker GPU boundary and folder-share risk in user disclosures. Plan 94's needed dependability rows are now Release 17 hardening carry; OS-2 still depends on the exact proved engine pieces, not the date or an unproved pin.

**Challenge:** Reviewed — [scope review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md); the owner chose broader scope than its first-release recommendation. See also the [saving and OpenShell sense check and Lead disposition](../../releases/17/evidence/scoping/2026-12-02-sense-check-saving-openshell-astra.md).

**Proof and limits:** Each card proves its own supported environment and refusal or disclosure; Plan 15's 15-P proves the base.

**Review rounds:** At most 1 integrated review of the items that ship; security and platform boundaries need independent review.

**Run start:** Pending — out of Release 18 and not started; the owner cancelled the openshell lane before its go (12 Dec 2026), and its Release 18 [lane brief](../../releases/18/briefs/openshell.md) is retired. Nothing runs until a later release places the plan and its owner gives a go. Earlier scope and launch records are design history, not current authority.

## Owner decisions

- **Scope and cut:** Full OpenShell in Release 17, in two projects; ship what is done and move the rest (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Release 18 lane and cut-down:** lane option A, four lanes. Plan 123 runs cut down in a new `openshell` lane with Plan 15, beside portable-generation, timeline-format and a new `fixes` lane. Each item ships only when proven on a granted machine. If the release is at risk, cut OS-7 folder shares first, then OS-2 in-box engines, then Windows OS-5 and OS-6, then macOS OS-3 and OS-4, then GPU OS-1, and OS-9 and OS-8 last. The lane orchestrator first rewrites the cards to this scope as R18-0 (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Early start:** Release 18 opens now while Release 17 is unpublished. Land only into `release/18/main`, with Release 17's CI and machines first. Merge `release/17/main` forward at Release 17's publication and rerun the affected proofs (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Proof venue:** in the owner's words, "github actions". GitHub Actions hosted runners serve as the venue, with macOS and Windows hosted runners as witnesses where they suffice. The owner's NVIDIA box (OS-1), an attended run and a spend-capped cloud key are later owner decisions, not granted (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Owner only:** plan scope, money, machines beyond GitHub Actions' hosted runners, credentials and publication (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).

## Source identities

Record actual candidate repository refs and SHAs, Plan 15 proof and Plan 94 inputs before implementation; use `release/18/plan-123` in changed repositories.

## References

- [Plan 15 review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md).
- [Plan 80](../80-use-media-in-place/plan.md); [Plan 94](../94-dependable-environment-setup-and-recovery/plan.md).
