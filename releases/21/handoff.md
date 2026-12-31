# Release 21 · Lead and orchestrator handoff

[Release](../21.md) · [Lane](briefs/native-rust-runtime.md) · [Evidence](evidence/scoping/preparation.md) · [Draft qualification](qualification.md)

## Lead

The [appointment](https://github.com/banodoco/astrid-dev/issues/6896#issuecomment-8264402611) covers preparation. Check for an incumbent before starting another session. [The initiative lead](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8264401138) requested a dedicated host. An appointment alone gives no proof of a working session, scheduler or controller.

**First assessment for the appointed Lead** · one reply, no recurring assignment. Compare the linked proposal against the main records even if the PR is still open.

> Name this chat r21-lead. As the appointed release-21-lead for scope preparation, open astrid-dev-leader at “Taking this role” with releases/21.md on banodoco/astrid-dev main. Read #6896, #6898 and the linked scope PR. Compare the four interfaces, the provider restart boundary and the pack acceptance guard against the actual sources. Give one scope recommendation covering 103, 104 and 18 Phase A, the order of native authority retirement and the first missing R20 receipt. Return your host-verified ID, evidence, holds and next permitted action on #6896 to the initiative lead. This is a one-time read-only review. Do not start a timer, dispatcher, branch, deployment, paid service, data transfer or product change.

1. Start on [#6896](https://github.com/banodoco/astrid-dev/issues/6896) with [Taking this role](../../agent/roles/leader.md#taking-this-role) and [Prepare a release](../../agent/shared/workstreams/scope-release.md). Confirm the appointment, working copy, board history, last handled message IDs and open questions. Reuse the board. Verify the host separately and flag any competing claim to [#5476](https://github.com/banodoco/astrid-dev/issues/5476).
2. Reconcile the [source comparison](evidence/scoping/preparation.md#source-comparison), latest merges, carried work and issues. Check the [prior release](../20.md) against what actually ships. Return findings and the owner decision in the first report. The initiative lead verifies receipt. Record verified identity on the master page through an authorized records PR. No first report means no confirmed coverage.
3. After scope acceptance, own the opening checklist, Day-0 protections, bases, shared CI reservations, review limits, qualification appointment and landing order. Keep the owner’s approval for opening and each launch separate. A later operational shift needs verified custody, its own schedule and immediate STATUS per the [Lead check-in](../../agent/roles/leader/run-a-lead-check-in.md).

### Read-only work before R19 publishes

| Deliverable now | Producer and first consumer | Evidence needed to go further |
| --- | --- | --- |
| Record a proposed transaction key (tenant, workspace, expected head and operation ID), atomic receipt and collision refusal. | 103 → 104 session recovery and 105 custody | R20 NF-5 and the installed kernel vectors, then NR-1 and RS1. |
| Trace tenant-scoped object names, digest verification, deletion and copy boundaries. | 103 → 26 media storage | Isolated roots and tests for an unauthorized digest and an interrupted copy. |
| Map principal, capability, expiry and revoke checks. Specify the replay cursor, retained window and a reconnect after a grant changes. | 103 → 105 role manifest and 26 sign-in | Denial before a read, write or replay, no events across tenants and safe resumption on a repeated cursor. |
| Separate durable admission and checkpoint from provider state. List the minimum data a replacement may read. | 104 → App and Agent | Verify lost acknowledgement, restart, duplicate settlement and revoked access on 103. |
| Locate the registry and renderer. List decoder, expected-head and undo witnesses. | 18 → integrated pack test | Check the actual CC and 121 evidence before depending on those paths. |

Return the four versioned examples and counterexamples to [R22](https://github.com/banodoco/astrid-dev/issues/6897) for review before NR-2. At freeze bind the accepted versions to source, artifact and test IDs. A changed interface reopens its consumers.

## Orchestrator

[#6898](https://github.com/banodoco/astrid-dev/issues/6898) is prepared. No session, permit or schedule is assigned. The [orientation](briefs/native-rust-runtime.md#launch) ends in a reply. The Lead checks the [recipient board](../../agent/shared/workstreams/start-session.md#prepare-the-recipients-board), current main and skills, active claims, dispatcher, controller and host before handing over. The owner names the holder and personally sends the eventual operational launch. The Lead records its host-verified ID, assignment, first result and wake receipt.

**After authority is recorded**, use `r21-native-rust-runtime-orchestrator` as the thread and `native-rust-runtime-orchestrator` as the board signature. Read [Taking this role](../../agent/roles/orchestrator.md#taking-this-role) and the [dispatcher lane procedure](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md). Confirm the release is open, lane running, Go linked on main, plans active, R21-0 packets reconciled, plan boards linked, pinned heads current and reviewer limits confirmed. Reply on the receiving issue with the original ID. Keep board cursors, use the Lead board for shared blocks and report evidence back to the lane.

- **First action.** Confirm the parent check-in and report STATUS with the actual next UTC wake and stops. Check `python3 scripts/astrid_dev.py release status 21 --cards` and `task ready` against active claims. The independent starting set is NR-1, AG-1 and A0. A blocked prerequisite holds only the affected work. Record a named obstacle and the next check if none is eligible.
- **Dispatcher.** Only after separate activation, verify a named session, approved host, exclusive state directory, current brief hash, grants, expiry, cancellation and ceilings. Record `managed_profile` as `modal-v1`, an approved `deepseek_ceiling` and the enabled dispatch setting on main. Check the [bindings and ledger](../../docs/task-dispatch.md#managed-projects), ordinary N pass, native parent X/S pass and independent Astra high review. The parent announces supervision. Do not infer execution from a preview or an acknowledgement.
- **First delivery.** Follow the [supervised first pass](../../docs/task-dispatch.md#prepare-a-supervised-first-pass) for one eligible card. Verify its worker identity, proof and result, then admit disjoint work under the recorded limits. Verify the worker schedule independently from the parent wake. Report a missed pass, repeated failure or lost authority with card, holder, last receipt, next check and repair owner. Stop affected starts and reconcile live holders before retry.
- **Landing.** Integrate tested tasks on their plan. Record exact commits, immutable proof and remaining claims. The Lead merges reviewed plans in lane order and owns the joined release. The Qualifier verifies the frozen candidate independently.

With a closed gate, a one-time assessment ends at the report. An authorized transfer needs the [verified handover](../../agent/shared/workstreams/start-session.md#give-the-handover-an-owner) and a checked message for that actual recipient. Preserve a healthy wake. Only on failure or misdelivery arrange a named manual UTC check until repaired or expired. No read-only assessment creates a shift.
