---
description: Transfer a running release across roles or hosts while preserving approvals, worker custody and one writer per duty.
---

# Hand over a release

## When to use

Use when the Lead, several lane roles or a dispatch host changes while work is live. For a single author or a move between releases, use [Hand over work](hand-over.md).

## Outcome

Every duty has one verified owner or an explicit hold. A role change leaves existing task holders, approvals and release scope intact.

## Inputs

Use the owner's handoff, current release and lane briefs, board cursors, task rows, live schedules, processes and dispatcher receipts on every affected host.

## Procedure

A schedule can outlive a session. A stopped orchestrator leaves its decisions pending unless a recorded ruling names cover. A dispatcher cannot assume that authority.

1. **Inventory duties.** The outgoing Lead records one row on the Lead board per role and check-in depth. Include host, session, board cursor, last signed event, timer, successor and outstanding decision. Mark each duty serving, stopped or unknown. If the Lead is unavailable, the owner names who reconciles the record.
2. **Preserve work.** Each serving role links its [HANDOVER](hand-over.md) to its row. Record holders, dirty checkouts, heads, proof locations and hashes, pending replies, spent pushes, charges and reviews. For an already stopped actor the Lead signs their own account of the last STATUS and stop evidence. Never wake an owner-stopped session for a signature, recreate missing proof or repeat a spent action.
3. **Prove standby.** The successor checks access, identity, durable storage and recovery without a live claim. For dispatch, compare a [zero-worker preview](../../../docs/task-dispatch.md) with the incumbent's decision. A fresh directory or empty queue proves nothing about custody.
4. **Transfer one duty.** Have the incumbent or owner pause the old schedule reversibly and verify the writer has stopped. Follow the [run contract](../run-contract.md#coordination-boards-and-check-ins) for cancellation. Before moving a shared dispatcher, freeze overlapping admissions with every capacity owner and reconcile the same authoritative ledger, locks and pending effects. Hold on any discrepancy. Verify owner authority, register the successor in the brief and [configure their check-ins](start-session.md#procedure) before they acknowledge the handoff on the board. Follow [Take over as Lead](../../roles/leader/take-over-as-lead.md) for the Lead. Dispatch activation still needs its own grant.
5. **Verify before retirement.** The successor proves a [wake for each depth](check-in.md#schedule-and-resume) and the next scheduled pass. For dispatch also verify the original holder through hosted proof, one acceptance and release, and restart without duplicate effects. Only then retire the old duty and timer. On failure stop new takes, preserve receipts and reconcile both sides before restoring one authorized writer. Never undo an owner stop automatically.

## Completion

The Lead links each old stop, new registration, addressed acceptance and wake evidence. For any gap name the authorized cover or hold, next decision, owner and due time. Report a partial transfer until every duty is accepted or explicitly covered.
