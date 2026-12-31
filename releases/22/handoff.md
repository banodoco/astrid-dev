# Release 22 · Lead and orchestrator handoff

[Release](../22.md) · [Lane](briefs/cloud-activation.md) · [Evidence](evidence/scoping/preparation.md) · [Draft qualification](qualification.md)

## Lead

The [appointment](https://github.com/banodoco/astrid-dev/issues/6897#issuecomment-8264403453) covers preparation. Check for an incumbent before starting another session. [The initiative lead](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8264401138) requested a dedicated host. An appointment alone gives no proof of a working session, scheduler or controller.

**First assessment for the appointed Lead** · one reply, no recurring assignment. Compare the linked proposal against the main records even if the PR is still open.

> Name this chat r22-lead. As the appointed release-22-lead for scope preparation, open astrid-dev-leader at “Taking this role” with releases/22.md on banodoco/astrid-dev main. Read #6897, #6899 and the linked scope PR. Compare the Plan 25 custody trace, the 105 manifest and the pilot policy against the actual sources. Give one recommendation covering 105, 26, the four pilot choices below and the first missing 103 receipt. Return your host-verified ID, evidence, holds and next permitted action on #6897 to the initiative lead. This is a one-time read-only review. Do not start a timer, dispatcher, branch, deployment, paid service, data transfer or product change.

1. Start on [#6897](https://github.com/banodoco/astrid-dev/issues/6897) with [Taking this role](../../agent/roles/leader.md#taking-this-role) and [Prepare a release](../../agent/shared/workstreams/scope-release.md). Confirm the appointment, working copy, board history, last handled message IDs and open questions. Reuse the board. Verify the host separately and flag any competing claim to [#5476](https://github.com/banodoco/astrid-dev/issues/5476).
2. Reconcile the [source comparison](evidence/scoping/preparation.md#source-comparison), latest merges, carried work and issues. Check the [prior release](../21.md) against what actually ships. Return findings and the owner decision in the first report. The initiative lead verifies receipt. Record verified identity on the master page through an authorized records PR. No first report means no confirmed coverage.
3. After scope acceptance, own the opening checklist, Day-0 protections, bases, shared CI reservations, review limits, qualification appointment and landing order. Keep the owner’s approval for opening and each launch separate. A later operational shift needs verified custody, its own schedule and immediate STATUS per the [Lead check-in](../../agent/roles/leader/run-a-lead-check-in.md).

### Read-only work before R19 publishes

| Deliverable now | Producer and first consumer | Evidence needed to go further |
| --- | --- | --- |
| Map local authority, delegated worker and remote authority as separate roles. List destination, artifact digest, grant, lease, watchdog, receipt and cleanup. | 105 → 26 managed execution | NF-3/5, public launch interface, signed 103 build and the accepted LC-2 manifest and RS1. |
| Trace a local project, admitted attempt, inputs, return, retry and stop through Plan 25. Mark the data that must remain local. | 26 → account and media design | Actual R19 publication and Plan 25 receipts. CPU mocks cannot establish hosted persistence. |
| Map a revision to a tenant, immutable media objects, revocable grants and an event cursor. Return examples of access after revocation and stale-cursor replay to [R21](https://github.com/banodoco/astrid-dev/issues/6896). | 26 → 103 interface review | Each negative case denied in the shared core. Preserve one writer and one settlement record. |

### Pilot recommendation

Offer these four choices together. The owner has selected no service. The decisions cover the pilot only.

1. **Identity.** Use a managed OpenID Connect issuer with invitation-only test accounts, short-lived sessions and server-side revocation. Exchange credentials for scoped job grants. Never place service credentials in the client or receipts.
2. **Storage.** Use a managed PostgreSQL database for tenant transactions and event cursors, plus private encrypted S3-compatible objects in the same approved region. Use the 103 interfaces and verify byte ranges, hashes and recovery before accepting this design. Keep key custody separate from backups.
3. **Tenancy and privacy.** Start with two isolated synthetic accounts, one workspace per account, no sharing, no real film or automatic import. Enforce server-side ownership on metadata, media, jobs and replay. Propose a 24-hour test window with cleanup on exit and backup expiry within seven days. The Lead names the recovery owner, confirms region, legal review and deletion evidence before service use.
4. **Cost.** Set an aggregate **$0 paid-service ceiling** during preparation. Use offline cost fixtures. Before any hosted test quote compute, storage, transfer and retries together. Obtain a separate explicit cap, expiry, provider and stop owner. Reserve before submission, deny above cap, reconcile once after lost replies and verify shutdown. The 148a funding question supplies no budget here.

## Orchestrator

[#6899](https://github.com/banodoco/astrid-dev/issues/6899) is prepared. No session, permit or schedule is assigned. The [orientation](briefs/cloud-activation.md#launch) ends in a reply. The Lead checks the [recipient board](../../agent/shared/workstreams/start-session.md#prepare-the-recipients-board), current main and skills, active claims, dispatcher, controller and host before handing over. The owner names the holder and personally sends the eventual operational launch. The Lead records its host-verified ID, assignment, first result and wake receipt.

**After authority is recorded**, use `r22-cloud-activation-orchestrator` as the thread and `cloud-activation-orchestrator` as the board signature. Read [Taking this role](../../agent/roles/orchestrator.md#taking-this-role) and the [dispatcher lane procedure](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md). Confirm the release is open, lane running, Go linked on main, plans active, R22-0 packets reconciled, plan boards linked, pinned heads current and reviewer limits confirmed. Reply on the receiving issue with the original ID. Keep board cursors, use the Lead board for shared blocks and report evidence back to the lane.

- **First action.** Confirm the parent check-in and report STATUS with the actual next UTC wake and stops. Check `python3 scripts/astrid_dev.py release status 22 --cards` and `task ready` against active claims. The independent starting set is LC-1 and C26-01. A blocked prerequisite holds only the affected work. Record a named obstacle and the next check if none is eligible.
- **Dispatcher.** Only after separate activation, verify a named session, approved host, exclusive state directory, current brief hash, grants, expiry, cancellation and ceilings. Record `managed_profile` as `modal-v1`, an approved `deepseek_ceiling` and the enabled dispatch setting on main. Check the [bindings and ledger](../../docs/task-dispatch.md#managed-projects), ordinary N pass, native parent X/S pass and independent Astra high review. The parent announces supervision. Do not infer execution from a preview or an acknowledgement.
- **First delivery.** Follow the [supervised first pass](../../docs/task-dispatch.md#prepare-a-supervised-first-pass) for one eligible card. Verify its worker identity, proof and result, then admit disjoint work under the recorded limits. Verify the worker schedule independently from the parent wake. Report a missed pass, repeated failure or lost authority with card, holder, last receipt, next check and repair owner. Stop affected starts and reconcile live holders before retry.
- **Landing.** Integrate tested tasks on their plan. Record exact commits, immutable proof and remaining claims. The Lead merges reviewed plans in lane order and owns the joined release. The Qualifier verifies the frozen candidate independently.

With a closed gate, a one-time assessment ends at the report. An authorized transfer needs the [verified handover](../../agent/shared/workstreams/start-session.md#give-the-handover-an-owner) and a checked message for that actual recipient. Preserve a healthy wake. Only on failure or misdelivery arrange a named manual UTC check until repaired or expired. No read-only assessment creates a shift.
