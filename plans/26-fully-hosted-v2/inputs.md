# Inputs — Fully hosted Astrid V2

[Plan](plan.md) · [Tasks](tasks.md) · [Release 22](../../releases/22.md)

## Planning evidence

**Scope decision:** Pending — the proposed browser journey needs owner acceptance. Next: review the Included plans PR and the four hosted decisions with the incoming Lead.

**Prior art:** [Plan 25](../25-cloud-assist-v1/tasks.md) covers local-custody execution and return. [Plan 148](../148-personal-cloud-workspaces/plan.md) forks a copy. [Plan 105](../105-one-local-cloud-runtime/tasks.md) supplies placement on the Plan 103 runtime. Neither a tunnel nor a hosted model establishes durable account storage.

**Approach:** Bind a hosted project and its media to one account-scoped authority. Use the same task and receipt contracts as local delegation. Start with a synthetic project in two isolated accounts. Keep local-only projects local until the creator chooses otherwise.

**Challenge:** Reviewed — [R22 independent scope findings and rehearsal](../../releases/22/evidence/scoping/preparation.md). Initial HOLD. Recheck the joined placement and recovery proof before approval.

**Proof and limits:** The [draft bar](../../releases/22/qualification.md) includes cross-device reopen, isolation, revocation, interruption, a clean offline restore, deletion and a measured cost cap. No hosted deployment, real data or provider authorization is inferred.

**Review rounds:** Proposed for owner acceptance — RS1 maximum 1 round. R maximum 2 rounds. Use independent reviewers. Confirm the limits before activation.

**Run start:** Lane [cloud-activation](../../releases/22/briefs/cloud-activation.md): the brief records the owner's go, authority and limits.

- **Check-ins:** [Lane schedule](../../releases/22/briefs/cloud-activation.md#check-ins). Parent every 15 minutes after launch until pause or closure. Worker schedule off. No timer for preparation.

See the [plan-specific review](evidence/r22-scope.md) for findings and proof owed.

## Owner decisions

Use [Waiting on the owner](../../releases/22.md#waiting-on-the-owner) for identity and access, database and object storage, tenancy and privacy, and spending. Record provider permissions, residency, retention, recovery owner, quota, incident response and deletion limits before use. Multi-user collaboration and automatic migration are outside scope. A live test requires explicit permission for its data and cost.

## Source identities

[Comparison and evidence](../../releases/22/evidence/scoping/preparation.md#source-comparison) give inspection references only. C26-01 pins the published Plan 25 receipts. C26-02 uses the accepted 103 interfaces and proposed role boundaries. C26-03 adds the reviewed LC-2 placement contract. C26-04 requires the landed 105 manifest and aligned App, Agent and Runtime. Before any authorized deployment pin the exact browser build, hosted configuration, policy, spend cap and rollback target. Record opaque identifiers only.
