---
description: The deployer's 10-minute tick when worker chats are ChatGPT conversations opened in the browser. Confirm starts, relay replies, nudge silence, then start up to two Ready cards.
---

# Deploy ChatGPT chats

## When to use

At each tick of a [deployer](../../roles/deployer.md) whose lane starts its chats in ChatGPT. The tick uses the lane commands `task ready --held`, `--free` and `--lane`, `task accept` and `task release` ([workflow commands](../../../docs/workflow-transitions.md)); it reads no board by hand for a state those commands report.

## Standby

A deployer launched before its lane switches (see [switch a lane](../../shared/workstreams/switch-to-deployer.md)) is on standby until activated.

- **First STATUS.** One post on its deployer board, addressed to the lane orchestrator, saying `standby`, with its automation (hourly while on standby) and the account's concurrent chat limit.
- **Heartbeat.** Hourly: run `git pull --ff-only` and read the deployer board only (`python3 scripts/boards.py inbox` for that board). Post nothing, and read no plan board.
- **Stay passive.** No `task claim`, `task release`, `task accept`, chat, ACK or progress PR, whatever a plan board shows.
- **Activate.** Only a `RULING` from the Lead on the deployer board whose first body line is `ACTIVATE` ends standby. Then set the automation to the 10-minute tick (or the cadence the lane brief sets), read the lane brief, adopt each handed-over chat as the switch page's adopt step says, and start the tick below. A RULING from anyone else, or one with a different first line, is not an activation.
- **Back to standby.** A RULING from the Lead whose first body line is `STANDBY` puts it back: finish any delivery in progress, post one STATUS, and go back to the hourly heartbeat.

## Outcome

Every Ready card in the lane's deployer rows is either started or waiting for an opening. Every orchestrator reply is delivered once. Every silent chat is nudged once, then flagged. No more than the cap is ever open.

## Inputs

- The lane brief: its Deployer line (session, plans, `max_active`, `new_per_tick`, the claims-left phrases it lists) and plan boards.
- The plans' `tasks.md` rows on `main`.
- The browser, signed in to the account the chats run under.

The deployer's own last STATUS is a courtesy to the reader, not its state: holders, chat links, base SHAs and resume deliveries are read from the plan boards by the commands.

## Procedure

1. **Read.** Run `git pull --ff-only`. Then run `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --held`. It lists each held card with its holder, chat link, base SHA, state and the board id to act on. The state is one of unstarted, active, blocked, stale, nudged, proof, or resume waiting (stale means 60 minutes without a post or a push). A card whose claim or acceptance is not yet on `main` still counts, so a claim you made a minute ago is never started twice.
   - If no holder is in a state that needs you (a reply to deliver, a proof to accept, a stale chat, or an open chat that has stopped generating), no card is free, and your last STATUS is under an hour old, stop and post nothing.
2. **Deliver replies first.** For each holder whose state is `resume waiting`, or `blocked` or `stale` with an orchestrator reply, the board id names the RESUME or reply. These need no opening: the chat is already open.
   - Read the post's full body on GitHub.
   - Open the chat from its recorded link and check that the reply isn't already there.
   - Paste it, then post an `ACK` replying to the RESUME, whose body has a line `delivered: <time>`.
   - A RESUME for a chat that had stopped (state `proof`: it posted READY-PROOF and the orchestrator sent it back) needs an opening. Run `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --free <n>` first (step 5), and paste only a resume it admits. Admission is recorded as an `ACK` replying to the RESUME with a line `admitted: <time>`. Never paste a RESUME that `--free` has not admitted. Finish each admitted, undelivered RESUME before you run `--free` again: paste it, or, if it already shows in the chat, only post the `delivered:` ACK.
3. **Accept proofs.** For each holder in state `proof`, run `python3 scripts/astrid_dev.py task accept <plan> <card> --ready-proof <post url> --session <your name>`. The command reads the holder, SHA and run from the READY-PROOF and checks that the holder holds the card, the SHA is the task branch tip, the run is green on that SHA, the plan branch is not ahead of it, `claims left` is none or a phrase the brief lists, and no review stop is open. If every check holds it fast-forwards the plan branch and closes the card, and posts MERGED replying to the card's RESERVATION. Rerunning it after a partial success finishes the close; rerunning after success does nothing. It never merges. Then publish the progress change as step 7 says.
   - If it refuses as **behind**, the plan branch moved. Send the chat "Merge `origin/<plan branch>` at `<head>` into your branch, push, re-prove, then post READY-PROOF again". That uses an opening, so ask `--free` first.
   - If it refuses for any other reason (claims left, a review stop, a red or missing run, a wrong tip or holder), post the command's reason to the orchestrator and take no other step. The orchestrator judges and may accept with `--approved`.
   - If the command itself faults (a push or a post fails), post `TOOL-FAULT` with the exact command and output.
4. **Silence.** First glance at every open chat in the browser, not only the stale ones; `--held` says whose move it is, and the glance says whether the chat is still working.
   - **Still generating:** leave it alone, whatever its state.
   - **Stopped generating** (it finished, or stopped with an error) with no READY-PROOF or BLOCKED posted since its last instruction: send the chat "Post READY-PROOF, BLOCKED or STATUS on the board now", and post one `MESSAGE` to the holder on the plan board. Do not wait for it to go stale.
   - **Still nothing at the next tick:** post `FLAG` to the orchestrator, as for `nudged` below. Do not release it yourself.
   - **`stale`:** the chat's move. It has had no post and no push to its task branch for 60 minutes. If the glance did not already nudge it this tick, post one `MESSAGE` to the holder and send the chat "Post READY-PROOF, BLOCKED or STATUS on the board now". The card shows as `nudged` from then on.
   - **`nudged` and still silent at the next tick:** post `FLAG` to the orchestrator, who decides whether to release it. Do not release it yourself.
   - **`blocked`, or `proof` with no RESUME:** the orchestrator's move. Send the chat nothing; it is waiting correctly. After 60 minutes, post `FLAG` to the orchestrator naming the card and the post it has not answered, and list it under overdue in your STATUS.
   - **A chat that died** (it will not load after one reload, or shows a limit warning): see [dead chats](#dead-chats).
5. **Start up to the free count.** Run `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --free <spare chats>`. It admits resumes first, then READY cards in lane order, up to the brief's `max_active` less the open writers, and never more than its `new_per_tick`. It never admits a card marked check by hand, or one naming two repositories the brief does not list: name those for the orchestrator in your STATUS instead. For each admitted new card:
   - Claim it: `python3 scripts/astrid_dev.py task claim <plan> <card> --session <your name> --holder <lane>-<card>-<n>`. Publish the progress change as step 7 says.
   - Open a new chat in the card's route mode. Paste the [task start message](../../roles/manager/chatgpt-chats.md#task-start-message), filled from the row, with:
     - `created by` your name;
     - the board set to the plan board;
     - `to:` the lane orchestrator.

     If the card already has a task branch, say "continue `task/<PP>/<card>` at `<head>`" and link the open findings.
   - Post `ACK` replying to the RESERVATION with the lines `chat: <conversation link>` and `base: <full SHA>`. This is the start record that `--held` reads; the card shows as `active` once it is posted.
   - If the chat could not be opened, do not retry blindly: run `python3 scripts/astrid_dev.py task release <plan> <card> --expected-holder <holder> --reason "chat did not open: <what happened>"`. The card is READY again. If it fails twice, name the card in your STATUS for the orchestrator.
6. **STATUS** (only when something changed, or hourly) on the deployer board the brief names, with:
   - open writers, each with holder, card, state and minutes since its last post, as `--held` printed them;
   - starts, deliveries, acceptances and releases this tick;
   - items for the orchestrator;
   - the account's spare chats.
7. **Publish the progress change.** In a lane with a deployer, you publish the progress PR, not the plan managers: one per tick, covering that tick's claims, acceptances and releases, and only when state changed. The pipeline's limit of one progress PR per lane per hour does not apply to it. Put every change from the tick in the same PR.

### Dead chats

A chat is dead when it will not load after one reload, shows a limit warning, or the orchestrator confirms it stopped. The deployer never decides this alone: it posts the evidence to the orchestrator, who confirms. Then:

1. **First death.** Release the card with the reason (`task release ... --reason "chat died: <what showed>"`), which posts a RELEASE giving the branch head. Claim it again under the next holder name and start a new chat that continues `task/<PP>/<card>` at that head, naming the open findings. Nothing is lost: the branch is kept.
2. **Second death of the same card.** Do not restart it. Release it if it is still held, and post `FLAG` to the orchestrator, who decides: a smaller card, another route, or the owner. A card never goes round a third time.

A dead chat's late READY-PROOF is refused by `task accept` because it comes from a holder who no longer holds the card.

**Problems.** When the deployer itself is stuck, post at once on the deployer board, to the lane orchestrator, and carry on with what still works:

- `TOOL-FAULT` when a command refuses or gives wrong output, with the exact command and output. Do not edit records to get round it.
- `BLOCKED` when the browser, a sign-in or the account's chat limit stops a start or a delivery, naming the cards affected.

## Completion

The tick's STATUS lists every open writer with its state, and the counts in it never exceed the cap. Nothing is left half-done: a claim without a start record, or a reply without a `delivered:` ACK, is named in the STATUS for the next tick; `--held` lists both.

## Deployer restart

A replacement deployer needs nothing from its predecessor. The owner pauses the old thread's automation first. The new deployer runs `task ready --lane <brief> --held`, which prints every holder's chat link, base SHA, state and the board id to act on, from the plan boards. For a chat the predecessor started, the start record's `chat:` and `base:` lines are already on the board; for a chat the predecessor had claimed but not started, the state is `unstarted` and it starts or releases the card. A RESUME the predecessor admitted but did not deliver shows as `resume waiting` and still counts as open, so a restart never over-fills the cap.
