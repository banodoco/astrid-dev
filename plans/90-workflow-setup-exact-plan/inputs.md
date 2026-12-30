# Inputs — Workflow set-up: one exact plan and one approval

> **Draft reconciliation:** The dated Release 16 proposal below supersedes conflicting historical scope or dependency wording for review only. Existing statuses, decisions and delivery authority remain the historical record until the owner accepts a change.

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — this follow-up is in Release 17 (D1, by its placement). (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)) This is the original scope of [Plan 56](../56-workflow-setup/plan.md), accepted 15 November 2026 (D1–D3) and extended on 23 November 2026 with the exact-plan approval the owner described in [issue 1731](https://github.com/banodoco/astrid-dev/issues/1731); Plan 56 took the 90/10 for Release 15 and this plan is its follow-up. The owner agreed the numbering on 23 November 2026.

**Prior art:** Plan 56's [inputs](../56-workflow-setup/inputs.md#planning-evidence) (code readings of 15–16 and 23 November 2026, the lookup, version and consent findings). Plan 35 owns where user choices live; Plan 32 owns the manifest and F4.

**Approach:** One plan function and digest over Plan 56's approval record; reuse `fetch-models`, `align` and the controlled installer. Alternatives: only the 90/10 (no exact-plan approval, no reusable trust); a per-user trust store first (little value before the plan exists).

**Challenge:** Reviewed — critique recorded in [Plan 56's inputs](../56-workflow-setup/inputs.md): Codex Astra reviewed the 80/20 on 23 November 2026 (critique recorded in Plan 56's inputs). Accepted: terminal approval is a speed bump; one immutable approval record; reusable trust deferred to Plan 35; conflicting pins refused; first-use hashing reduced to saving the download receipt.

**Proof and limits:** Completion is in [plan.md](plan.md#completion). Estimates are inferred.

**Review rounds:** Agreed under the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7299326401) (1 December 2026). One RS1 contract review after WS-2 and up to two final integrated rounds. The first reviews the integrated result. The second runs only to verify fixes from the first.

**WS-16 review extension:** The [Release 17 Lead approved one additional formal R round](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7726435992), limited to integrated WS-16 approval binding, its F4 dependency and necessary typing and test-fixture corrections. Trigger: record this scope and reconcile the retained X delivery against the existing WS-16 row, then independently review the exact integrated plan and release tree with Astra high and separate Ember support. Budget exhausted. [Manual round 1 of 1 returned HOLD](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7727519208) on 15 December 2026. All seven findings block acceptance. RS1 remains 1/1 and the earlier R remains 2/2. No new worker, replay, acceptance or release write follows from this record.

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits. Carried Release 16 → 17 → 18 into **Release 19 lane `fixes`** (owner-approved [#6098/8127783753](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753)); the original Release 16 start still binds the carried rows (owner, 1 Dec 2026: "Get it queued ASAP … via chatgpt"; [#2086 7297204069](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297204069), [7297267289](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297267289)). One Codex manager; ChatGPT task chats for workers.

## Owner decisions

- **D1 Release.** **Decided (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)): this follow-up is in Release 17.
- **D2 Reusable trust.** **Decided (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** it does not wait for all of Plan 35.

## Open Release 17 custody decisions

[RS1.5 receiving report](evidence/rs1-5-custody-receiving-design.md) remains paper evidence. The [Lead's ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7332582068) accepts managed-only ordinary realm restore detection while the independent witness survives. Whole-host rollback or total witness loss needs explicit recovery. Automatic admission and resume stay closed.

- **Open — issuer enrollment.** Decide whether Release 17 includes the typed Agent admission issuer, how its authority is isolated, and which enrollment and recovery paths are in scope. Plan 90 owns the admission/consumer design.
- **Open — typed storage and restore hooks.** Resolve the shared [Plan 35 decisions](../35-one-home-for-user-state/inputs.md#open-release-17-custody-decisions) before implementation. Plan 35 receives Runtime/restore alongside S35-4b. The dependable orchestrator owns the Plan 35/TR-1 grant-write boundary.
- Independent security review uses the next declared Plan 35 or Plan 90 stop in the owner's review order. Grant-dependent writes stay fail-closed pending proof. The Release 17 Lead owns carrying these decisions; scope follows the owner.

## Source identities

Planning read: as in [Plan 56](../56-workflow-setup/inputs.md#source-identities). Code work: `release/<NN>/plan-90` from each repository's `release/<NN>/main` for the release D1 picks, recorded at run start.

## References

- [Plan 56](../56-workflow-setup/plan.md) and its [inputs](../56-workflow-setup/inputs.md)
- [Issue 1731](https://github.com/banodoco/astrid-dev/issues/1731)

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

Preserve P56 D1/D6/D7/D8/D12 and reconcile current sources and the proposed P35 grant revoke/restore seam. Full donor mapping and proof joins are in tasks.md; consent is not a new human-authentication service.

**D-SYN-3 — accepted as written (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** preserve the existing P56 D7 terminal consent rule and accepted D1/D6/D8/D12. Bind plan and apply to exact source, target, writes and current grant; restore or revoke decisions require the P35 seam. No claim of new human authentication or authorization for unspecified targets.
