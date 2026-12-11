# Inputs — Release 17 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Board](items.md)

## Planning evidence

**Scope decision:** Accepted — formal sweep project, twelve recorded candidates plus the shipping issue audit, now in hardening; use the existing template and four rolling slots, held until Release 16 is done (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Prior art:** [Plan 112](../112-release-16-friction-sweep/plan.md) uses the [sweep template](../../templates/project/sweep/template.toml), [manager sweep procedure](../../agent/roles/manager/sweep.md) and [triage procedure](../../agent/shared/workstreams/triage.md).  [Triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md) records the inventory and prior partial fixes; reuse those paths and existing test fixtures.

**Approach:** One Codex-app manager, r17-p122-manager, under core-orchestrator, dispatches fresh ChatGPT task attempts using the lane's ChatGPT-chats workstream for the host, the sweep workstream for board/slots/escalation, and Iterate for each fix. At most four rolling slots, not a new batch or another product lane, subject to the lane/repository and shared CI caps. Manager keeps the canonical items.md board, proof kind and Kept choices, records each attempt and escalates N → X → S → high judgment as the run contract binds it, stops non-converging repairs and routes causes. Do not assign new repair ownership merely because a candidate is on the audit. Plan 124 remains independent and routes actual failures through triage.

**Challenge:** Reviewed — the Lead's issue-by-issue triage and owner-accepted routing distinguish existing plan ownership, causes and bounded fixes; see [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md). Reproduction and exact source identity remain to be checked at launch.

**Proof and limits:** Each eligible board row names a rebuildable behavior check and manager-set Kept decision before dispatch, run red on the current plan base before fixing; use the existing sweep-check runner and focused proof, review exact SHA/diff, then wider regression comparison after about four merges and before plan PR. Tests needing owner projects or native hardware require their applicable venue authority. GPU and paid work uses no-spend proof and records live-only evidence as unqualified-live in Plan 124. Unreproduced reports are not fixed or closed without proof. Existing branch/proof identities stay intact.

**Review rounds:** R at most 1 round on the integrated result; total review budget 1 round,  No intermediate review stop: the items are independent and reclassify if they require a contract change. Owner confirmed the declared limits on 3 Dec 2026 and pre-approved one additional round for this plan; the Lead may approve further rounds ([source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Run start:** Lane [core](../../releases/17/briefs/core.md): the brief records the owner's go, authority and limits. **Check-ins:** Every 30 min, at the core brief's staggered minutes; additions: none; until freeze and routing of remaining work.

**Readiness:** 2026-12-03 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:f709cffc41ccc120ee8f819acd616bf8f8808c2f474e7ab865817d98ea0ce186
## Owner decisions

- **2 Dec 2026 shipping cut:** Restore this sweep in hardening. Reconcile the [live shipping issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md). Prioritize installed rendering, preview, restart and recovery; verify old reports first and do not duplicate landed repairs. A current supported-path blocker must be fixed or the support claim explicitly withdrawn by the owner; ordinary non-harm friction may carry. Reuse SW-1 and existing review budget; SW-0a/b/c and SW-2 are the same setup/closeout pattern as Plan 112. Broader causes need separate bounded owner disposition. At open the orchestrator creates the actual manager session and board under the normal start-session procedure, binds actual routes and posts the standard launch. No launch, hardware use or spending is authorized here.

- **D1:** Does `down` have authority on the install type in [#2584](https://github.com/banodoco/astrid-dev/issues/2584)? Options: support it with an explicit authority contract, or give an already supported recovery. Recommend the supported recovery unless the owner authorizes the contract change; reproduce first.

- **Open — Vision roadmap interaction:** For [#3160](https://github.com/banodoco/astrid-dev/issues/3160) / #2811, should touch users be able to open roadmap details, and what should tests expect under touch emulation and hybrid capabilities? The [I13 receipt](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7460442053) preserves 14 failed and two timed-out IDs and the limits of the capability-gate evidence. Sense check and owner decision route the cause; Lead is naming the Vision/test owner. Coordinate App PR #372 and #323. No repair or retry is authorized by this question.

## Source identities

At launch record each affected repository, release base SHA, retained changes and exact test inputs. Destination: `release/17/plan-122` in astrid-dev and affected product repositories; not yet cut.

## References

[Issue triage](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md) and [core lane brief](../../releases/17/briefs/core.md).
