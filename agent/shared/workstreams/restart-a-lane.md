---
parent: otto:workstreams/release-lane-delivery
description: Get one or more lanes moving again after a pause, a holder change or a silent stall, through the machine gate, coverage, blocker tracing, a recorded RESUME and a verified owner launch.
---

# Restart a lane

## When to use

Lanes that should be running are not dispatching: a pause or holder change has ended, or a lane has gone silent. [Resume a release](resume-a-release.md) records the RESUME and restores the orchestrators' parked branches. Use this page for what it leaves out: the machine gate, coverage, blocker tracing, the owner's start message and proof of the start. One delayed card is a [Lead check-in](../../roles/leader/run-a-lead-check-in.md#procedure) matter.

## Outcome

- Every lane in scope reads `running` to the dispatcher, and each holder has a live hourly wake.
- Each lane's first cards are admitted through one supervised pass and reach acceptance.
- Former holders are retired and excluded on the record.
- The owner has been told in plain words what started, what did not and why.

## Inputs

- The release page, its rulings and Check-ins, the Lead board and each lane board.
- Each lane brief, its restart review or inventory, and its board posts since the last handover.
- The owner's restart decision and its conditions.

## Procedure

1. **Verify your custody and records (Lead).** Confirm the **Release lead** header, each Lanes row and each current holder on main. [Reconcile the boards](take-a-role.md#reconcile-the-board-history) from the last HANDOVER, STATUS and restart review. Keep any disputed duty held.
2. **Check the machine gate.** For each lane, the release header's Active scope and the brief's `**State:**` must say `running` on main, with no `**Paused:**` header. Prove it:
   ```sh
   python3 scripts/task_dispatch.py --lane "${LANE:?}" --inspect
   ```
   The output must show state `running`. A launch sent while the brief says paused produces only a standby, so correct the record first.
3. **Check coverage.** List each lane's last holder post on its board against the hourly rule. A transfer reminder expires silently and is not coverage. Each holder needs a live hourly wake on its own host, with the schedule ID and next wake in its first STATUS. A GitHub post cannot wake a thread that has no schedule; only the owner's launch or a schedule can.
4. **Trace blockers per lane.** Fan out cheap read-only fact-finders, one per lane, in parallel, over the brief, restart review and board posts since the last handover. Each returns: holds in force; dispatcher, tool, CI, access and route blockers with first and last seen and their owner; unanswered requests to the Lead; and the ordered conditions before the first card, each marked lane, Lead or owner. Verify each claim by comment id before acting on it.
5. **Collect exclusion evidence for former holders.** Read what you can actually see: enabled schedules on the account and each session's idle time. State the limits: none of this proves a container's contents. Rule explicitly, on the Lead board, that former holders are retired and excluded. Never message or wake a retired session; write only to current holders on their GitHub boards.
6. **Take owner decisions once.** Ask the owner early, in one message, for every open decision: lost local work (recover it or re-card it), holds to lift, routes and caps. Record each answer. Re-card lost work from its inventory line; never reuse an old holder or claim an old review. Do not let it hold the lane indefinitely.
7. **Check routes on each host.** Before launch confirm the reviewer route (a host without native Opus requests its reviews from the Lead), the free-model windows (the last start must fit before the window ends) and the paid-model ledger and cap. A ledger reservation left by a killed run stays counted until it is reconciled.
8. **Separate the Lead's shared blockers from lane work.** Landings, shared tooling and forward merges are the Lead's. Name an owner for each and keep each lane on independent cards meanwhile.
9. **Record and post RESUME (Lead).** Record RESUME with the records PR and read it back on main with `--inspect`, following [resume a release](resume-a-release.md#procedure), steps 1 and 2 and the orchestrator's steps 4 to 6. Post RESUME on the Lead board and on each lane board, addressing the current holders.
10. **Prepare one start message.** Key it by thread id, with each lane's signing name, full brief path and board. Its step 1 checks authority (the posted RESUME and the running brief) and stops with a STATUS if either is missing. It then covers coverage, exclusion, each lane's execution mode as its brief states it, the first cards per lane, the routes and the unchanged limits. A dispatcher lane runs one supervised limit-one pass before repeats. A direct lane keeps the worker timer off, sends its first card to one worker and verifies that receipt before parallel work. Read the mode from `--inspect` and the brief's **Option**, never from another lane. [Check it before delivery](start-session.md#check-each-message-before-delivery). The owner sends it.
11. **Verify the start within the hour.** Check each lane's STATUS and schedule ID, then the first supervised receipt (dispatcher pass or first worker card), then starts through acceptance. When the same attempt stalls again, change the approach instead of resending.
12. **Delegate repairs.** Act at a high level: fact-finding to cheap workers, harder fixes to a capable worker with a ledger, each change independently reviewed before landing, findings returned to the same author within the try limit.

For example, the Release 18 restart (15 Dec 2026) traced its six lanes this way; see its [sequencing review](../../../releases/18/evidence/restart-review.md).

## Completion

Every lane in scope has posted a first STATUS with a schedule ID, has a first supervised receipt and has started its first card. Main shows `running` and the RESUME record. The owner has been told what started and what did not.
