# Inputs — One local and cloud runtime

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — [Release 22](../../releases/22.md) proposes this plan under [cloud-activation](../../releases/22/briefs/cloud-activation.md). Next: the incoming Lead reconciles the evidence and asks the owner to accept or return the Included plans PR.

**Prior art:** Runtime remote_worker_activation.py, remote_worker_deployment.py, local_worker_composition.py, contract/README.md; Dev Plans 25/26/32/34/36/50 and F-005/F-006/F-008. See architecture. [Architecture proposal](../100-language-independent-foundation/architecture.md) records dated source observations, not live qualification.

**Approach:** Same core source and protocol with explicit role configuration; use existing remote worker/placement contracts, no separate hosted backend. A local CPU fixture plus isolated remote witness discriminates native parity before expensive infrastructure. Reject multi-master synchronization or new billing/product scope.

**Challenge:** Reviewed — [R22 source findings, Astra Max review and dispositions](../../releases/22/evidence/scoping/preparation.md). Check the verdict against the current proposal before approval.

**Proof and limits:** Completion in [plan.md](plan.md#completion) names positive and negative product evidence. Source checks and a current App baseline establish no product qualification. Refresh and record the selected release pins and fixtures before implementation. Verify them on the installed candidate before acceptance. No inference of GPU, platform or migration support from CPU or source inspection.

**Review rounds:** Proposed for owner acceptance — RS1 maximum 1 round. R maximum 2 rounds. Use independent reviewers. Confirm the limits before activation.

**Run start:** Lane [cloud-activation](../../releases/22/briefs/cloud-activation.md): the brief records the owner's go, authority and limits.

- **Check-ins:** [Lane schedule](../../releases/22/briefs/cloud-activation.md#check-ins). Parent every 15 minutes after launch until pause or closure. Worker schedule off. No timer for preparation.

See the [plan-specific review](evidence/r22-scope.md) for findings and proof owed.

## Owner decisions

- **D1 — Pending (26 November 2026):** Which existing cloud plans own each overlapping task; absorb the parity slice if a distinct independently useful scope cannot be defended.
- **D2 — Pending (26 November 2026):** Declared remote deployment target, role configuration and authority/custody model; no transparent sync or multi-master.
- **D3 — Pending (26 November 2026):** Supported provider/GPU witness and spending limits; no paid resources without explicit authorization.

## Source identities

Planning reference observations (not a run base): Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`, App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`, Dev `890f8acafa2cd5b5e0b68dbc2d1576e0f7856202`. See [Architecture proposal](../100-language-independent-foundation/architecture.md) for exact file links. Pin the integrated published/candidate tuple, retained work, actual dependencies and selected release branch bases before code; see the [R22 source comparison](../../releases/22/evidence/scoping/preparation.md#source-comparison). No product branches authorized.

## References

- [Architecture proposal](../100-language-independent-foundation/architecture.md) — common rationale, source findings, cross-project requirements, alternatives and sequencing.
- [LS-006](../../vision/gaps/LS-006-independent-creative-foundation.md) — independently assessable outcome and closure route.
- [Idea #2038](https://github.com/banodoco/astrid-dev/issues/2038) — owner direction and coordination reference.
- [Planning workstream](../../agent/shared/workstreams/plan.md) and [strategy](../../strategy.md).
