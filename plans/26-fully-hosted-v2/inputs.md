# Inputs — Fully hosted Astrid V2

[Plan](plan.md) · [Tasks](tasks.md) · [Release 22](../../releases/22.md)

## Planning evidence

**Scope decision:** Pending — the proposed browser journey needs owner acceptance. Next: review the Included plans PR and the four hosted decisions with the incoming Lead.

**Prior art:** [Plan 25](../25-cloud-assist-v1/tasks.md) covers local-custody execution and return. [Plan 148](../148-personal-cloud-workspaces/plan.md) forks a copy. [Plan 105](../105-one-local-cloud-runtime/tasks.md) supplies placement on the Plan 103 runtime. Neither a tunnel nor a hosted model establishes durable account storage.

**Approach:** Bind a hosted project and its media to one account-scoped authority. Use the same task and receipt contracts as local delegation. Start with a synthetic project in two isolated accounts. Keep local-only projects local until the creator chooses otherwise.

**Challenge:** Reviewed — [R22 independent scope findings and rehearsal](../../releases/22/evidence/scoping/preparation.md). Initial HOLD. Recheck the joined placement and recovery proof before approval.

**Proof and limits:** The [draft bar](../../releases/22/qualification.md) includes cross-device reopen, isolation, revocation, interruption, a clean offline restore, deletion and a measured cost cap. No hosted deployment, real data or provider authorization is inferred.

**Review rounds:** Propose at most one independent RS1 on policy and two final R rounds. Confirm the bounds with the owner.

**Run start:** Pending — [cloud-activation](../../releases/22/briefs/cloud-activation.md). Next: the appointed orchestrator verifies the recorded opening, launch, approved bounds and pins before dispatch.

See the [plan-specific review](evidence/r22-scope.md) for findings and proof owed.

## Owner decisions

Use [Waiting on the owner](../../releases/22.md#waiting-on-the-owner) for identity and access, database and object storage, tenancy and privacy, and spending. Record provider permissions, residency, retention, recovery owner, quota, incident response and deletion limits before use. Multi-user collaboration and automatic migration are outside scope. A live test requires explicit permission for its data and cost.

## Source identities

[Comparison and evidence](../../releases/22/evidence/scoping/preparation.md#source-comparison) give inspection references only. Pin the published R21 core and interface versions, 105 role manifest, Plan 25 receipts, browser build, hosted configuration and rollback target at admission. Record opaque identifiers only.
