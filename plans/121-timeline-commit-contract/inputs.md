# Inputs — Timeline commit contract

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner chose “reconcile one set of authenticated evidence” in [#2603](https://github.com/banodoco/astrid-dev/issues/2603), then requested consideration as a release project; the Lead split Plan 63 at the repository seam (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Prior art:** [#2603](https://github.com/banodoco/astrid-dev/issues/2603), its [summary](evidence/2026-12-02-cause-2603-summary.md), [Plan 63 scope review](../63-dependable-saving/evidence/2026-12-02-scope-review.md), astrid-agent [#718](https://github.com/banodoco/astrid-agent/pull/718), `release/16/fix-2576` commits `f7e52b4ec` and `62aef4708`, and the [#2595](https://github.com/banodoco/astrid-dev/issues/2595) fix. The stopgaps do not prove the full contract or packaged parity.

**Approach:** Extend the existing provider boundary and outcome paths, reconciling authenticated native selections and explicit admissions with the executed base-to-final delta. Doing only the stopgaps leaves authoring-dependent evidence and inverse gaps; a new rule registry is larger than the accepted boundary fix.

**Challenge:** Reviewed — [#2603](https://github.com/banodoco/astrid-dev/issues/2603) compares the alternatives and recommends one authenticated evidence set; [Plan 63's scope review](../63-dependable-saving/evidence/2026-12-02-scope-review.md) challenges the saving scope. The Lead assigned the Agent/Runtime seam to this plan. Installed add-only cause remains unproven.

**Proof and limits:** Reconcile all introduced associations and consume explicit admissions; prove unrelated edits remain possible, terminal refusal and exact replay, inverse images and installed parity. Plan 63 retains the App sweep and cross-plan soak; #1246 is not automatically closed.

**Review rounds:** RS1 at most 1 round after DS-4 and CC-4 protects downstream work from outcome contract rework; R at most 1 round on the integrated result. Total at most 2 rounds, Lead-directed for this split. Owner confirmed the declared limits on 3 Dec 2026 and pre-approved one additional round for this plan; the Lead may approve further rounds ([source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits. Carried Release 17 → 18 into **Release 19 lane `fixes`** (owner-approved [#6098/8127783753](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753)). **Check-ins:** Every 30 min, at the fixes brief's staggered minutes; additions: none; until plan closes.

**Readiness:** 2026-12-03 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:e2d6573030d476bf6ed7239ee2763c3072273a7b237e521906f61b089ab5fcce
## Owner decisions

- **Undo speed:** Profile and fix Runtime history-read replay and pagination cost in Release 17, retaining integrity checks and reconciling with Plan 75 CC-2 ([undo-speed review](../63-dependable-saving/evidence/2026-12-02-undo-speed-review.md), owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

- **Timeline contract split:** The owner accepted reconciliation and requested consideration as a separate release project; the Lead placed it in hardening, split from Plan 63 (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

## Source identities

Before dispatch record actual Release 16 base and stopgap SHAs, dependency revisions, fixture hash and installed pair; land on `release/17/plan-121` in Agent and Runtime. Build from an R16 base containing Agent `ee2d63f6` (#720, incorporating #718, #2576 and #2595), coordinating Plan 80 IP-1 as the [brief](../../releases/17/briefs/core.md) specifies.

## References

[#2603](https://github.com/banodoco/astrid-dev/issues/2603) and [Plan 63](../63-dependable-saving/plan.md).
