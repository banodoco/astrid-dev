---
parent: otto:workstreams/coordination
description: Transfer lane responsibility between sessions or machines while preserving the governing pause, work and dispatch assignments.
---

# Hand over a lane

## When to use

Use when a lane changes session or host. Read [Take a role](take-a-role.md) and the release pause inventory first. Before retiring a host verify recoverable copies of machine-only work. Reconcile the brief’s Orchestrator header, release Lanes row and active plan owners. During a pause keep the held operations off. An assigned successor owns recovery through verification, including any authorized transfer wake. Reserve a standby-only instruction for an explicit request to wait or assess without further work. For a single author use [Hand over work](otto:workstreams/hand-over). For a new Lead, follow [Take over as Lead](../../roles/leader/take-over-as-lead.md). For a shared host move, agree the affected duties with the Lead and follow [dispatcher recovery](../../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts). A [change of dispatch mode](switch-to-dispatcher.md) is a separate decision.

## Outcome

One orchestrator answers for this lane. Each plan keeps its authorized manager or dispatcher unless separately transferred. Other lanes keep their schedules, reservations and capacity.

## Inputs

Owner instruction, current release assignments and linked lane brief, latest rulings, lane and plan board cursors, task rows, live schedules, processes and receipts on the source host. Identify the destination session, route approvals, spend limits and durable proof store.

Use the [transfer records](../../../docs/handoffs/lane-transfer-records.md) for the source, preview comparison and first STATUS. The [Claude Code Cloud example](../../../docs/handoffs/2026-12-12-cloud-lane.md) includes a standby prompt.

## Procedure

**During an assigned transfer**, [establish follow-up and act](take-a-role.md#own-the-handover) before checking whether workers can start.

**[Reconcile the boards](take-a-role.md#reconcile-the-board-history)** during preparation and again at cutover. Resolve or route open work before resuming.

**First read the governing release page** at `releases/<N>.md`. Look for a pause even if the brief says running. Under a pause, no helpers, workers or timers may start outside a recorded exception. The Lead records the assignment. Only the owner can resume the release or send the lane launch.

Before accepting, compare the release lane assignment and active plan owners with the declared dispatcher coverage. For moved plans, reconcile both host queues and any surviving writer with the Lead. A stale permit grants no work.

**Decide supervision separately from execution.** When the owner supersedes the former supervisor, verify the destination and first result. The Lead records one successor for supervision in the release, brief and affected owner records via the existing checked PR. Preserve the controller, holders, bindings and ledger. Do this before step 4 if necessary. Only overlapping operations need proof that old processes stopped or were excluded. Never infer a stop from silence.

For example, “being paused now” leaves the old trigger unverified. A matched incoming thread and recovery result let the authorized successor investigate, compare inventory and clear blockers. Hold competing timers, control, admissions and unsafe retries. Three unresolved reservations hold the affected spend. Registration alone starts nothing.

**Close the request.** Reply on the requesting issue when allowed and report to the owner now. Name the accepted evidence, current decision, PR, pending checks, exact holds and next UTC check. Verify the merged record and actual wake separately. The receiver checks the PR and issue directly and acts on accepted scope during review. If the owner bars contact with a test chat, leave it alone. Continue the record and owner report, respecting any board restriction. Never use the owner as a routine relay.

1. **Name what moves.** The Lead records the two hosts and sessions, exact plans, board, approver, dispatch mode and parent, check-in depths and rollback owner. Mark each duty moving, staying or held. If one session serves multiple lanes, remove only this lane from its remit and verify the others still have coverage. Keep the existing authority until cutover unless the owner explicitly supersedes it. If the destination already owns the lane, verify its receipts and fill gaps without launching another successor.
2. **Reconcile the source.** The outgoing orchestrator posts one HANDOVER on the lane board with its last STATUS, cursors, unanswered requests, decisions and next UTC deadlines. Match the [held rows](../../roles/orchestrator/orchestrate-dispatcher-lane.md#inputs) to each holder, checkout, base, pushed head, dirty work, proof location and hash, claims left, review, charge and spent approval. Record in-flight work in place. If the predecessor already stopped, ask the serving Lead to reconcile the source under their own signature. List the missing evidence in that request. Never wake or sign for a stopped actor.
3. **Prove standby.** The successor checks the current brief, board access, tool versions, exact [run bindings](../run-contract.md#routing-and-bindings), quota, storage and recovery. Compare the incumbent’s dated receipts with a zero-worker [preview](#read-only-checks) on the same ledger. Verify how each allowed route launches and returns proof. Hold unavailable routes and name who can clear them. Standby grants no operational authority. Continue separately assigned transfer work and its authorized follow-up.
4. **Fence the old execution duty.** At the agreed boundary, stop new takes for any moving execution scope. Re-read replies and receipts through the cutoff. The incumbent or owner pauses the affected schedules and verifies the old writer stopped, including queued jobs and manual loops. Record ID, rule, zone, last result, pending work and observed UTC stop. Follow [schedule ownership](../run-contract.md#coordination-boards-and-check-ins). Missing access or a missing timer leaves the duty unresolved.
5. **Confirm the record before activation.** The Lead records or verifies the authorized successor, host, retained parent, bindings and check-ins in the brief on main. While paused, stop **activation** here. Follow the [remaining recovery work](take-a-role.md#clear-the-blockers) until complete or genuinely blocked. Otherwise verify running State, Go and latest rulings. The owner sends the [launch line](start-session.md#procedure). The successor sets [check-ins](check-in.md#schedule-and-resume), then addresses the first STATUS to the Lead on the lane board, linking the HANDOVER and stop evidence. Include cursors, retained holders, holds, next decision and wake. Resume judgment only within the recorded scope. To verify the start of a lane that restarts after the transfer, follow [restart a lane](restart-a-lane.md#procedure).
6. **Verify or recover.** The Lead checks each wake and the next scheduled pass against the same board and holders. On [Claude Code Cloud](run-in-claude-code-cloud.md), recover from durable records and check for surviving schedules before rearming. Verify that only one writer can resume. Retire only a proven replacement's old duty. On uncertainty, hold affected takes, preserve evidence and reconcile both hosts. Restore one authorized writer only after verifying its replacement stopped and reverting the registration. Never reverse an owner stop automatically.

## Completion

The Lead links the source record, stop, registration, first STATUS, wake and next pass. State explicitly where dispatch stayed or moved. Report any unfinished duty as partial with a decision maker, next action, evidence due and a concrete UTC deadline. If no deadline is assigned, propose a dated UTC check and name who will confirm it. Write the actual date and time in the message, even in a rehearsal. A relative interval or a blank time leaves the next session guessing. A quiet queue needs no invented task.

## Read-only checks

Use a clean current checkout with pinned Otto. Resolve the active brief from the release. On the serving programmatic dispatcher host, use its existing shared state directory. If inaccessible, get the incumbent's dated output and hold any unresolved transfer.

```sh
python3 scripts/astrid_dev.py task ready --lane "${BRIEF:?}" --held
python3 scripts/task_dispatch.py --status --state-dir "${STATE_DIR:?}"
python3 scripts/task_dispatch.py --inspect --lane "${LANE:?}" --state-dir "$STATE_DIR"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE_DIR"
```

Compare holders, replies, capacity, attention and preview handoffs. An empty preview or fresh directory proves no stop. For a manager lane reconcile the assigned managers and task rows directly.

## If the Cloud orchestrator will also dispatch

The Lead records both responsibilities separately in Roles. Name the same authorized session as orchestrator and dispatcher, with its plan list, exclusions, capacity, board and schedule. Preserve any separate approval or review duty. Verify the outgoing dispatcher stopped and require the specific dispatch go before the first take. Use the [dispatcher lane procedure](../../roles/orchestrator/orchestrate-dispatcher-lane.md) for the recorded mode. Combining roles never enables a new worker route or a second queue.

## If a dedicated dispatcher also moves

Require separate activation authority. Keep all overlapping scopes on one host and one ledger. If shared, leave the parent in place. For a dedicated move, reconcile locks, reservations, pending effects, approvals and capacity before restoring state. Verify the source is disabled, refresh the brief hash and scoped permit, and [preflight](../../../docs/task-dispatch.md#prepare-a-supervised-first-pass) under one named supervisor. Prove one eligible reservation through isolated checkout, current base, exact-head tests, hosted checks, authorized acceptance and release once. Verify restart without a duplicate before retiring the old timer. A lost reply or late check stays with its original holder. Never replay a spent push.
