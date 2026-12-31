# Inputs — Extensible timeline editing

[Plan](plan.md) · [Tasks](tasks.md) · [User outcomes](statements.md)

## Planning evidence

**Scope decision:** Pending — [Release 21](../../releases/21.md) proposes Phase A only. Next: the Lead confirms the installed gates and asks the owner to accept the scope.

**Prior art:** [Scope review](evidence/2026-12-02-scope-review.md), [one-path review](evidence/2026-12-02-one-path-review.md), Plan 63 commit contract and the existing pack registry and frame provider.

**Approach:** Contribute a client-side command to the registry and reuse the published commit contract. Keep the App and Runtime unchanged by this plan. Block A2 if the acceptance guard cannot enforce both revision and publication.

**Challenge:** Reviewed — [R21 source findings and rehearsal](../../releases/21/evidence/scoping/preparation.md). The trial exposed conflicting scope, paths and stale-head behavior. Check convergence before acceptance.

**Proof and limits:** Require A4 on Linux CPU against the real Runtime and a replay on the integrated candidate. [Completion](plan.md#completion) includes a stale batch and disjoint function retry. A source comparison gives no installed or cross-platform credit.

**Review rounds:** Proposed for owner acceptance — RS1 maximum 1 round. R maximum 1 round. Use independent reviewers. Confirm the limits before activation.

**Run start:** Lane [native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md): the brief records the owner's go, authority and limits.

- **Check-ins:** [Lane schedule](../../releases/21/briefs/native-rust-runtime.md#check-ins). Parent every 15 minutes after launch until pause or closure. Worker schedule off. No timer for preparation.

See the [plan-specific review](evidence/r21-scope.md) for findings and proof owed.

## Owner decisions

The design decisions below explain Phase A. The R21 release page governs placement and start. The [full decision log and deferred designs](https://github.com/banodoco/astrid-dev/blob/b0ff7534e9c47cb4a0f51588792b57bbefedae4a/plans/18-timeline-editing/inputs.md#owner-decisions) preserve the earlier options and evidence.

- **R17-1:** Client-side pack ops now; server-run ops with their own data and rules only when a real extension needs them (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **R17-2:** Cut D8 unit renames from Release 17: "I'm happy to cut the renaming" (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **Prior scheduling decision R17-3:** Saving lane, parallel start with Plan 121; Phase A slips after Plan 80’s Mac clone phase: "I'm happy to do parallel starts if that works" (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **R17-4:** Batch frames in Release 17: "the batch approach should just be as elegant as possible, and we should basically be able to like let people use the existing machinery in whatever way they can ... give them like simple templates" (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **R17-5:** Pack ops load from all registry scopes including project packs; code loads only when an op runs: "5 sounds good" (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).


## Source identities

Use the [inspection references](../../releases/21/evidence/scoping/preparation.md#source-comparison). At R21-0 record the R20 engine, Agent pack and R21 fixture. Match [Plan 121](../121-timeline-commit-contract/tasks.md) DS-4, CC-4/4b and RS1 for decoder, wire and writer identity. Require CC-13-14 for the inverse, PC-1 for installed parity and a disposition of blocking review findings. Cross-check [Plan 63](../63-dependable-saving/tasks.md) CC-4 and CC-13/14 as consumers. Stop only the consumer of a missing input.
