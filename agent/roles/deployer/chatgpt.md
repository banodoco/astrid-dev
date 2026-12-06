---
description: The deployer's 10-minute tick when worker chats are ChatGPT conversations opened in the browser. Confirm starts, relay replies, nudge silence, then start up to two Ready cards.
---

# Deploy ChatGPT chats

## When to use

At each tick of a [deployer](../../roles/deployer.md) whose lane starts its chats in ChatGPT. Until the Plan 127 commands exist, the tick uses the existing commands below.

## Outcome

Every Ready card in the lane's deployer rows is either started or waiting for an opening. Every orchestrator reply is delivered once. Every silent chat is nudged once, then flagged. No more than the cap is ever open.

## Inputs

- The lane brief: its deployer rows and plan boards.
- The plans' `tasks.md` rows on `main`.
- The plan boards.
- The deployer's own last STATUS, which lists the open writers.
- The browser, signed in to the account the chats run under.

## Procedure

1. **Read.** Run `git pull --ff-only`. Then run `python3 scripts/boards.py inbox --boards <the lane's plan boards> --since <your last STATUS> --peek`, and `python3 scripts/astrid_dev.py task ready <plan>` for each deployer plan.
   - If there is no new READY-PROOF, BLOCKED or RESUME, no READY card, and no open writer silent for 2 hours, stop. Post nothing unless your last STATUS is an hour old.
2. **Count.** Start from the open-writer list in your last STATUS.
   - Remove each holder that has posted READY-PROOF.
   - Add each RESUME that you deliver this tick.
   - Openings are 6 minus open writers, and never more than the account's spare chats.
3. **Deliver replies first.** A RESUME from the lane orchestrator to a holder goes into that holder's chat.
   - Read the post's full body on GitHub.
   - Open the chat from its start record and check that the reply isn't already there.
   - Paste it, then post `ACK` replying to the RESUME.
   - A RESUME to a chat that had stopped uses an opening.
4. **Accept proofs.** For each new READY-PROOF, check all of these:
   - it comes from the card's recorded holder and names the repository, task branch, a full SHA and its focused-proof run, with `claims left: none`;
   - the SHA is the task branch tip;
   - the run is a successful Actions run on that SHA (`gh api repos/<owner>/<repo>/actions/runs/<id> --jq '.head_sha, .conclusion'`);
   - the plan branch head is inside the SHA (`gh api repos/<owner>/<repo>/compare/<plan head>...<sha> --jq .behind_by` gives 0);
   - the card has no review stop of its own.

   If every check holds, fast-forward and close as [close a task](../../shared/workstreams/close-task.md) says:
   - `git push origin <sha>:refs/heads/<plan branch>`;
   - then `python3 scripts/astrid_dev.py task close <plan> <card> --merge <sha> --run <run url> --ready-proof <post url> --claims-left none --session <your name>`;
   - publish the progress change the usual way. The command posts MERGED.

   If only the plan head check fails, the plan branch moved. Send the chat "Merge `origin/<plan branch>` at `<head>` into your branch, push, re-prove, then post READY-PROOF again"; that uses an opening. Anything else goes to the orchestrator, naming the check that failed. If the push or the command refuses, post TOOL-FAULT.
5. **Silence.** First ask whose move it is.
   - **The chat's move:** its last post is a start or a STATUS, and it has had no post and no push to its task branch for 2 hours. Post one `MESSAGE` to the holder (the nudge), and send the chat "Post STATUS, READY-PROOF or BLOCKED now". At the next tick, if it is still silent, post `FLAG` to the orchestrator, who decides whether to release it.
   - **The orchestrator's move:** the chat's last post is BLOCKED, or a READY-PROOF you routed to the orchestrator, and no RESUME has come. Send the chat nothing; it is waiting correctly. After 60 minutes, post `FLAG` to the orchestrator naming the card and the post it has not answered, and list it under overdue in your STATUS.
6. **Start up to 2 cards.** Only plain READY cards from the brief's deployer rows, and only while openings remain. Never start a card that already has a chat: one in your open-writer list, adopted from a handover, or with a start record on its plan board, even if `task ready` says READY (a claim may not have reached `main` yet). Name it for the orchestrator instead. Anything marked "check by hand", CHECK, or naming two repositories goes to the orchestrator in your STATUS instead. For each card:
   - Claim it: `python3 scripts/astrid_dev.py task claim <plan> <card> --session <your name> --holder <lane>-<card>-<n>`. Publish the progress change the usual way.
   - Open a new chat in the card's route mode. Paste the [task start message](../../roles/manager/chatgpt-chats.md#task-start-message), filled from the row, with:
     - `created by` your name;
     - the board set to the plan board;
     - `to:` the lane orchestrator.

     If the card already has a task branch, say "continue `task/<PP>/<card>` at `<head>`" and link the open findings.
   - Post `ACK` replying to the RESERVATION, with the conversation link and base SHA. This is the start record.
   - If the chat could not be opened, do not retry blindly. Name the card in your STATUS, and the orchestrator releases or re-starts it.
7. **STATUS** (only when something changed, or hourly) on the deployer board the brief names, with:
   - open writers, each with holder, card, state and minutes since its last post;
   - starts and deliveries this tick;
   - items for the orchestrator;
   - the account's spare chats.

**Problems.** When the deployer itself is stuck, post at once on the deployer board, to the lane orchestrator, and carry on with what still works:

- `TOOL-FAULT` when a command refuses or gives wrong output, with the exact command and output. Do not edit records to get round it.
- `BLOCKED` when the browser, a sign-in or the account's chat limit stops a start or a delivery, naming the cards affected.

## Completion

The tick's STATUS lists every open writer with its state, and the counts in it never exceed the cap. Nothing is left half-done: a claim without a start record, or a reply without an `ACK`, is named in the STATUS for the next tick.
