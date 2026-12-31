# Inputs — A native authoritative workspace runtime

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — [Release 21](../../releases/21.md) proposes this plan under [native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md). Next: the incoming Lead reconciles the evidence and asks the owner to accept or return the Included plans PR.

**Prior art:** Runtime runtime_protocol/{service,store,backup,upgrade,daemon,platform,dirfd,door,local_worker,local_execution_supervisor}.py and astrid_runtime/bootstrap.py; source and sizes in shared architecture; current tests and Plan 100 corpus. Existing Plans 35,36,38,39,50,62,63,75. [Architecture proposal](../100-language-independent-foundation/architecture.md) records dated source observations, not live qualification.

**Approach:** Build modular native implementation behind versioned existing contract, progressively qualify slices against Python oracle. Retain SQLite/CAS and current data semantics where possible. Reject big-bang translation, independent dual writes, or a new database solely for language migration.

**Challenge:** Reviewed — [R21 source findings, Astra Max review and dispositions](../../releases/21/evidence/scoping/preparation.md). Check the verdict against the current proposal before approval.

**Proof and limits:** Completion in [plan.md](plan.md#completion) names positive and negative product evidence. Source checks and a current App baseline establish no product qualification. Refresh and record the selected release pins and fixtures before implementation. Verify them on the installed candidate before acceptance. No inference of GPU, platform or migration support from CPU or source inspection.

**Review rounds:** Proposed for owner acceptance — RS1 maximum 1 round. R maximum 2 rounds. Use independent reviewers. Confirm the limits before activation.

**Run start:** Lane [native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md): the brief records the owner's go, authority and limits.

- **Check-ins:** [Lane schedule](../../releases/21/briefs/native-rust-runtime.md#check-ins). Parent every 15 minutes after launch until pause or closure. Worker schedule off. No timer for preparation.

See the [plan-specific review](evidence/r21-scope.md) for findings and proof owed.

## Owner decisions

- **D1 — Pending (26 November 2026):** Crate/module boundaries, supported contract and migration floor, retained SQLite/CAS formats; select after reference inventory and security review.
- **D2 — Pending (26 November 2026):** Cutover, backup custody, rollback eligibility and supported data migration matrix; owner explicitly approves before changing a real installation.
- **D3 — Pending (26 November 2026):** Confirm the proposed R21 platform matrix and performance gates on the measured read-only slice.

## Source identities

Planning reference observations (not a run base): Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`, App `cc1d48f016fde55ad6b0609c619d8a4bcec56823`, Dev `890f8acafa2cd5b5e0b68dbc2d1576e0f7856202`. See [Architecture proposal](../100-language-independent-foundation/architecture.md) for exact file links. Pin the integrated published/candidate tuple, retained work, actual dependencies and selected release branch bases before code; see the [R21 source comparison](../../releases/21/evidence/scoping/preparation.md#source-comparison). No product branches authorized.

## References

- [Architecture proposal](../100-language-independent-foundation/architecture.md) — common rationale, source findings, cross-project requirements, alternatives and sequencing.
- [LS-006](../../vision/gaps/LS-006-independent-creative-foundation.md) — independently assessable outcome and closure route.
- [Idea #2038](https://github.com/banodoco/astrid-dev/issues/2038) — owner direction and coordination reference.
- [Planning workstream](../../agent/shared/workstreams/plan.md) and [strategy](../../strategy.md).
