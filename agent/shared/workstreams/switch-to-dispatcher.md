---
description: Move one lane from per-plan manager sessions to one dispatcher and its orchestrator, without two writers on any card, and move it back if the pilot fails.
---

# Switch a lane to a dispatcher

## When to use

When the Lead, on the owner's go, moves a lane from per-plan managers to a [dispatcher](../../roles/dispatcher.md).

## Outcome

The lane has:
- one dispatcher starting chats;
- one orchestrator doing all judgement;
- no per-plan manager running;
- every open chat adopted by the dispatcher.

No card has two writers at any point.

## Inputs

- The lane brief.
- Each manager's last STATUS and open chats.
- The owner's go.

## Procedure

Five stages. **Prepare** can be done days ahead and touches no running manager; the rest happens on switch day.

1. **Prepare (the Lead, in advance).**
   - **Dispatcher board:** a new issue titled `board: lane <lane> dispatcher` that takes the dispatcher's STATUS and its own problems.
   - **Standby dispatcher:** launch the [dispatcher](../../roles/dispatcher.md) now, in a new Codex-app thread that can use the browser, with the launch message from the brief. It runs [on standby](../../roles/dispatcher/chatgpt.md#standby) until the Lead activates it, so it starts nothing and touches no plan board.
   - **Lane brief PR, left open until switch day.** It carries:
     - the `**Dispatcher:**` line, which authorizes the dispatcher for `task claim`, `task release` and `task accept` on its plans (do not also record it as a plan's Manager). On one line it carries the session in backticks, `Plans: <numbers>`, the dispatcher rows, the cards whose READY-PROOFs always go to the orchestrator, and the limits in the words `At most <max_active> open writers and <new_per_tick> new starts`, which `task ready --free` and `--lane` read. Older briefs say `- **Deployer:**`; the tools read both.
     - an `**Accepted claims left:**` line, only if the lane accepts claims-left phrases beside `none`: each phrase in backticks, which `task accept` reads;
     - a `Plan board, Plan N` line for each plan;
     - a Stopped plan managers line naming each manager that is switching off;
     - the orchestrator's task-merge authority (the Roles text "merge tasks into their plan branch", which `task close --as orchestrator` checks);
     - the Check-ins rows: the managers' rows replaced with one dispatcher row, every 10 minutes.
2. **Take over (the Lead).** Post one `RULING` on every plan board of the lane, addressed to its manager, whose first body line is `TAKEOVER Plan <N>`. It tells the manager to:
   - post its HANDOVER, following [hand over work](otto:workstreams/hand-over): each open chat with holder, card, conversation link and branch head;
   - open no new chat;
   - switch off its own check-in automation (pause it, do not delete it or the thread), and say `check-ins off` in the HANDOVER;
   - then stop.

   The owner pauses any manager automation still running after that manager's next slot.
3. **Activate (the Lead).** When every manager has posted its HANDOVER, or one hour after the TAKEOVER rulings, whichever is first:
   - merge the lane brief PR;
   - post a `RULING` on the dispatcher board whose first body line is `ACTIVATE`;
   - message the lane orchestrator that the lane is switched.

   TAKEOVER and ACTIVATE are RULING posts; there is no new board type.
4. **Adopt (the dispatcher).** On ACTIVATE it leaves standby, reads its brief, and for each open chat in the HANDOVERs posts `ACK` replying to that chat's RESERVATION, with `chat:` and `base:` lines. From now on that chat's replies go through the dispatcher. Check with `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --held`: every handed-over chat shows with its link and a state. Its first tick starts nothing until every one does. The orchestrator now does the following:
   - takes READY-PROOF and BLOCKED from the plan boards;
   - merges, proves the merged tree, and runs `task close <plan> <card> --as orchestrator`, or posts a RESUME to the holder;
   - keeps each plan's queue full, by finding why a plan has no READY card and fixing its rows;
   - releases dead chats (`task release`), and rules on a second death of the same card;
   - rewrites prose Depends cells in its plans into card ids, so `task ready` resolves them (Plans 67 and 116 first);
   - starts reviews and opens plan PRs.

   The orchestrator passes the manager checks for a lane with a Dispatcher line, so reviews and plan activation need no manager identity.
5. **Watch (the Lead).** Run `task ready --lane <the lane brief> --held` every :07 and :37 and check it against the cap, deliveries within a tick, READY-PROOF answered within an hour, silent chats nudged, and holders left without an owner.

**Move back if needed.** If the pilot leaves a card without a writer or an answer for two ticks, the Lead stops the dispatcher (a `RULING` on the dispatcher board whose first body line is `STANDBY`, which returns it to standby, or the owner pauses its automation). The owner resumes the managers' automations, and the brief's Roles revert by PR. Each manager re-adopts its chats from the dispatcher's last STATUS and the `--held` list.

## Completion

One STATUS from the Lead on the lane board:
- the switch time (the ACTIVATE post);
- the adopted chats;
- the first dispatcher STATUS;
- either "managers stopped" or the move back with its reason.
