---
description: Move one lane from per-plan manager sessions to one deployer and its orchestrator, without two writers on any card, and move it back if the pilot fails.
---

# Switch a lane to a deployer

## When to use

When the Lead, on the owner's go, moves a lane from per-plan managers to a [deployer](../../roles/deployer.md).

## Outcome

The lane has:
- one deployer starting chats;
- one orchestrator doing all judgement;
- no per-plan manager running;
- every open chat adopted by the deployer.

No card has two writers at any point.

## Inputs

- The lane brief.
- Each manager's last STATUS and open chats.
- The owner's go.

## Procedure

1. **Brief (the Lead, by PR).** In the lane brief's Roles:
   - name the deployer and its deployer rows;
   - name its deployer board: a new issue titled `board: lane <lane> deployer` that takes its STATUS and its own problems;
   - give the orchestrator task-merge authority (the Roles text "merge tasks into their plan branch", which `task close --as orchestrator` checks);
   - mark each plan manager as stopping.

   Until the Plan 127 tools exist, the deployer is also recorded as each plan's **Manager** line, so `task claim` accepts it. In the release roster, replace the managers' rows with one deployer row, every 10 minutes.
2. **Hand over (each retiring manager).** Follow [hand over work](hand-over.md): one post on its plan board listing each open chat with holder, card, conversation link and branch head. Then it opens no new chat. The owner pauses its automation; the thread is kept, not deleted.
3. **Launch the deployer (the owner).** Paste the deployer launch message from the brief into a new Codex-app thread that can use the browser. Its first STATUS gives its 10-minute automation and the account's chat limit.
4. **Adopt (the deployer).** For each open chat from step 2, post `ACK` replying to that chat's RESERVATION, with its link and head. From now on its replies go through the deployer. Its first tick starts nothing until every handed-over chat is adopted.
5. **Switch the orchestrator (the Lead posts it on the lane board).** It now does the following:
   - takes READY-PROOF and BLOCKED from the plan boards;
   - merges, proves the merged tree, and runs `task close <plan> <card> --as orchestrator`, or posts a RESUME to the holder;
   - keeps each plan's queue full, by finding why a plan has no READY card and fixing its rows;
   - releases dead chats;
   - starts reviews and opens plan PRs.

   Reviews are started through the deployer's recorded manager identity until Plan 127's DP-1.
6. **Watch (the Lead).** Check every :07 and :37 against the cap, deliveries within a tick, READY-PROOF answered within an hour, silent chats nudged, and holders left without an owner.
7. **Move back if needed.** If the pilot leaves a card without a writer or an answer for two ticks, the Lead stops the deployer. The owner resumes the managers' automations, and the brief's Roles revert by PR. Each manager re-adopts its chats from the deployer's last STATUS.

## Completion

One STATUS from the Lead on the lane board:
- the switch time;
- the adopted chats;
- the first deployer STATUS;
- either "managers stopped" or the move back with its reason.
