---
description: The dispatcher's 30-minute tick when worker chats are ChatGPT conversations opened in the browser. Confirm starts, relay replies, nudge silence, then start up to two Ready cards.
---

# Deploy ChatGPT chats

## When to use

At each tick of a [dispatcher](../../roles/dispatcher.md) whose lane starts its chats in ChatGPT. The tick uses the lane commands `task ready --held`, `--free` and `--lane`, `task accept` and `task release` ([workflow commands](../../../docs/workflow-transitions.md)); it reads no board by hand for a state those commands report.

## Standby

A dispatcher launched before its lane switches (see [switch a lane](../../shared/workstreams/switch-to-dispatcher.md)) is on standby until activated.

- **First STATUS.** One post on its dispatcher board, addressed to the lane orchestrator, saying `standby`, with its automation (hourly while on standby) and the account's concurrent chat limit.
- **Heartbeat.** Hourly: run `git pull --ff-only`, read the dispatcher board only (`python3 scripts/boards.py inbox` for that board), and post one STATUS there, to the lane orchestrator, whose first body line is `standby`. Health reads that STATUS, so a dispatcher on standby never shows as quiet. Read no plan board.
- **Stay passive.** No `task claim`, `task release`, `task accept`, chat, ACK, progress PR or post other than the hourly STATUS, whatever a plan board shows.
- **Activate.** Only a `RULING` from the Lead on the dispatcher board whose first body line is `ACTIVATE` ends standby. Then set the automation to your two minutes in the release's lane slots ([lane cadence](../../shared/workstreams/check-in.md#lane-cadence)), read the lane brief, adopt each handed-over chat as the switch page's adopt step says, and start the tick below. A RULING from anyone else, or one with a different first line, is not an activation.
- **Back to standby.** A RULING from the Lead whose first body line is `STANDBY` puts it back: finish any delivery in progress, post one STATUS, and go back to the hourly heartbeat.

## Outcome

Every Ready card in the lane's dispatcher rows is either started or waiting for an opening. Every orchestrator reply is delivered once. Every silent chat is nudged once, then flagged. No more than the cap is ever open.

## Inputs

- The lane brief:
  - its Dispatcher line: the session, `Plans: <numbers>`, the dispatcher rows, the cards whose READY-PROOFs always go to the orchestrator, and the limits in the words `At most <max_active> open writers and <new_per_tick> new starts`, which `--free` and `--lane` read;
  - its `**Accepted claims left:**` line, if it has one, a separate line whose backticked phrases `task accept` passes beside `none`;
  - its plan boards.
- The plans' `tasks.md` rows on `main`.
- The browser, signed in to the account the chats run under.

The dispatcher's own last STATUS is a courtesy to the reader, not its state: holders, chat links, base SHAs and resume deliveries are read from the plan boards by the commands.

For every browser action and relay recovery, follow [Drive ChatGPT through the OMP browser relay](../../shared/workstreams/chatgpt-browser-relay.md). A missing relay target triggers that workstream's recovery before a chat can be treated as unavailable or dead.

## Procedure

1. **Read.** Run `git pull --ff-only`. Then run `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --held`. It prints one `HELD` line per held card, a `DELIVER` line after a held card that has a reply to deliver, and a last summary line, `<n> held, <n> open`:

   `HELD [<plan>] <card> by <holder> chat: <url|none> base: <sha|none> state: <state> act-on: <post id>`

   `DELIVER [<plan>] <card> to <holder> reply: <post id>`

   `chat: none` and `base: none` mean the start record (the ACK with `chat:` and `base:` lines) is not on the board yet. A card whose claim or acceptance is not yet on `main` still counts, so a claim you made a minute ago is never started twice. Each state, the post its `act-on` names, and whether it counts as an open writer:
   - `unstarted`: claimed, no start record yet. act-on: the RESERVATION. Open. Start or release it (step 5).
   - `active`: working. act-on: the holder's last post. Open.
   - `blocked`: the holder posted BLOCKED and awaits a reply or has a [retained stop](../orchestrator/orchestrate-dispatcher-lane.md) (`disposition: HOLD`). Do not deliver a superseded reply. act-on: the BLOCKED. Not open: its chat is idle.
   - `blocked, reply waiting`: the orchestrator's RESUME, RULING or ANSWER to a BLOCKED is not yet admitted. act-on: that reply. Not open. Only `--free` may admit it (step 5).
   - `stale`: no post and no push for 60 minutes. act-on: the holder's last post. Open. Nudge it (step 4).
   - `nudged`: a MESSAGE to the holder since its last post. act-on: the holder's last post. Open.
   - `proof`: a READY-PROOF nothing has answered. act-on: the READY-PROOF. Not open. Accept it (step 3).
   - `resume waiting`: the orchestrator sent a proof-stopped holder back with a RESUME that is not yet admitted. act-on: the RESUME. Not open. Only `--free` may admit it (step 5).
   - `resume admitted`: admitted by an `admitted:` ACK, not yet delivered. act-on: the RESUME. Open. Deliver it (step 2).

   A `DELIVER` line names an orchestrator RESUME, by its post id, to a holder that is still open (`unstarted`, `active`, `stale` or `nudged`) and has no `delivered:` ACK yet. It stays after the holder posts again, until that ACK.
   - If no holder needs you (no `DELIVER` line, no `proof`, `stale`, `unstarted`, `blocked, reply waiting`, `resume waiting` or `resume admitted` state, and no open chat that has stopped generating), no card is free, and your last STATUS is under an hour old, stop and post nothing.
2. **Deliver replies first.** Two outputs carry a reply that already holds its opening: each `DELIVER` line (reply: the RESUME), and each holder in state `resume admitted` (act-on: the RESUME). For each:
   - Read the RESUME's full body on GitHub.
   - Open the chat from its recorded link and check that the reply isn't already there.
   - Paste it, check delivery (see [delivery check](#delivery-check)), then post an `ACK` replying to the RESUME, with the post id the line prints, whose body has a line `delivered: <time>`. If the reply already shows in the chat, post only that ACK.

   A holder in state `resume waiting` or `blocked, reply waiting` gets nothing here: its chat had stopped after READY-PROOF, so restarting it needs an opening. Never paste a RESUME that `--free` has not admitted; step 5 does it from an `ADMIT RESUME` line. Finish every `resume admitted` holder before you run `--free`.
3. **Accept proofs.** First drop every holder in state `proof` whose card the brief's Dispatcher line routes to the orchestrator (its READY-PROOFs always go there): never run `task accept` on it, and list it in your STATUS under items for the orchestrator, which accepts it or answers it. For each other holder in state `proof`, run `python3 scripts/astrid_dev.py task accept <plan> <card> --ready-proof <post url> --session <your name>`. The command reads the holder, SHA and run from the READY-PROOF and checks that the holder holds the card, the SHA is the task branch tip, the run is green on that SHA, the plan branch is not ahead of it, `claims left` is none or a phrase the brief lists, and no review stop is open. If every check holds it fast-forwards the plan branch and closes the card, and posts MERGED replying to the card's RESERVATION. Rerunning it after a partial success finishes the close; rerunning after success does nothing. It never merges. Then publish the progress change as step 7 says.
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
   - **A chat that died** (it will not load after one reload, says your account has no access to it, or says the conversation is too long): see [dead chats](#dead-chats).
   - **"Temporary limit"**, or any usage-limit message that says to try again later: the account is rate-limited. The chat is not dead. Wait for the next tick: send nothing more, start nothing new, and release nothing this tick. Say `temporary limit: <cards>` in your STATUS, and retry the same sends at your next tick. If the same chat still shows the limit at that next tick (two ticks in a row), replace it: treat it as a [dead chat](#dead-chats), release the card and start a new chat on its branch head (owner, 8 Dec 2026).
5. **Start up to the free count.** In a lane whose brief has an `Ember:` line, run [Deploy Muse Ember workers](ember.md) first: it takes the `N` cards. Then run `python3 scripts/astrid_dev.py task ready --lane <the lane brief> --free <spare chats>`. It prints the `HELD` and `DELIVER` lines, then one `ADMIT RESUME [<plan>] <card> to <holder> reply: <post id>` or `ADMIT START [<plan>] <card>` line for each admission, then a summary `<n> held, chatgpt open <m> of <c>, ember running <r>; free <f>, <n> admitted` (with `account cap <K>, account open <m>` added when the release page has a ChatGPT account line). It admits `resume waiting` and `blocked, reply waiting` holders first (a blocked chat is idle and not open), oldest first, then READY cards in lane order, up to the brief's `max_active` less the open writers (and the account cap less every lane's open writers), and never more starts than its `new_per_tick`. It never admits a card marked check by hand, or one naming two repositories the brief does not list: name those for the orchestrator in your STATUS instead.
   - **Each `ADMIT RESUME`, first.** Post an `ACK` replying to the RESUME, RULING or ANSWER (the `reply:` id) whose body has a line `admitted: <time>`; the holder is now `resume admitted` and counts as open. Then deliver it as step 2 says, ending with the `delivered:` ACK.
   - **Each `ADMIT START`.** Start it only if it is one of the brief's dispatcher rows. If it is not, start nothing for it and name it in your STATUS for the orchestrator; in its place you may start the next READY card, in lane order, from `python3 scripts/astrid_dev.py task ready <plan>`, that is a dispatcher row and has no `HELD` line, so the tick still starts no more than `--free` admitted.

   Never start a card that still has a chat holding it: one in a `HELD` line, adopted from a handover, or with a start record on its plan board, even if the plan's `task ready` says READY (a claim may not have reached `main` yet). After `task release` the card no longer has one, so it may be started again. For each new card you start:
   - Claim it: `python3 scripts/astrid_dev.py task claim <plan> <card> --session <your name> --holder <lane>-<card>-<n>`, where `<n>` is 1 for the card's first chat and one more than its last holder's after any release: a released holder never claims the card again, and `task claim` refuses it. Publish the progress change as step 7 says.
   - The composer draft is shared by every tab on the account, other dispatchers' included. Send what you paste in the same step, and never leave an unsent draft. If a new chat's composer already holds text you didn't write, it's another dispatcher's unsent start: clear it, note its first line in your STATUS, and go on. Its dispatcher re-sends at its next tick, because a start nobody saw in a fresh tab isn't delivered (Lead, 8 Dec 2026).
   - Open a new chat in the card's route mode. Paste the [task start message](../../roles/manager/chatgpt-chats.md#task-start-message), filled from the row, with:
     - `created by` your name;
     - the board set to the plan board;
     - `to:` the lane orchestrator.

     If the card already has a task branch, say "continue `task/<PP>/<card>` at `<head>`" and link the open findings.
   - Check delivery (see [delivery check](#delivery-check)) before you post the start record. Then post `ACK` replying to the RESERVATION with the lines `chat: <conversation link>` and `base: <full SHA>`. This is the start record that `--held` reads; the card shows as `active` once it is posted.
   - If the chat could not be opened, do not retry blindly: run `python3 scripts/astrid_dev.py task release <plan> <card> --session <your name> --expected-holder <holder> --reason "chat did not open: <what happened>"`. The card is READY again, for a new holder name. If it fails twice, name the card in your STATUS for the orchestrator.
6. **STATUS** (only when something changed, or hourly) on the dispatcher board the brief names, with:
   - open writers, each with holder, card, state and minutes since its last post, as `--held` printed them;
   - starts, deliveries, acceptances and releases this tick;
   - items for the orchestrator;
   - the account's spare chats.
7. **Publish the progress change.** In a lane with a dispatcher, you publish the progress PR, not the plan managers: one per tick, covering that tick's claims, acceptances and releases, and only when state changed. The pipeline's limit of one progress PR per lane per hour does not apply to it. Put every change from the tick in the same PR.

### Delivery check

After every send into a chat (a start message, a RESUME, a nudge), reopen the chat in a fresh tab and confirm the message is there before you post the ACK. An ACK replies to the RESERVATION or RESUME by its comment id (the `act-on` or `reply:` id `task ready` prints) or by its message_id; `--held` reads either. A send you did not see in a fresh tab is not delivered: do not ACK it, and send it again at the next tick (owner, 6 Dec 2026, from the H3 pilot).

### Dead chats

A chat is dead when it will not load after one reload, says the conversation is too long, or the orchestrator confirms it stopped. A "Temporary limit" is not a death at first: wait for the next tick (step 4). The same chat limited at two ticks in a row is dead. A send that showed on screen but is gone when you reopen the chat in a fresh tab counts as "will not load" the second time it happens, so two such sends in a row make the chat dead (Lead ruling on #3149, 7467189467). The dispatcher never decides this alone: it posts the evidence to the orchestrator, who confirms. One case is mechanical and needs no confirmation: the same chat limited at two ticks in a row. Release it and restart once on its branch head in the same tick, then name it in your STATUS (Lead, 8 Dec 2026). Then a first death is `task release` plus one restart, and a second death goes as `FLAG`:

1. **First death.** Release the card with the reason (`task release <plan> <card> --session <your name> --expected-holder <holder> --reason "chat died: <what showed>"`), which posts a RELEASE replying to the card's RESERVATION. This works the same when the holder is on the board only (a RESERVATION whose progress change has not reached `main`): the Progress cell is left unchanged. The RELEASE has one `branch:`/`head:` pair for each of the plan's code repositories where the card's task branch exists, the branch written `<owner>/<repo>:task/<PP>/<card>` outside astrid-dev, so a card spanning two repositories names both heads. `head: none` means no repository has the branch, so start fresh. `head: unreadable` means the tool could not read that repository, not that there is no work: restart nothing and never start fresh over it, but send the RELEASE to the orchestrator, which reads the branch and names the head to continue. Otherwise claim the card again under the next holder name (a released holder name is refused) and start a new chat that continues each branch the RELEASE names, in its repository, at its head, naming the open findings. Nothing is lost: the branch is kept.
2. **Second death of the same card.** Do not restart it. Release it if it is still held, and post `FLAG` to the orchestrator, who decides: a smaller card, another route, or the owner. A card never goes round a third time.

A dead chat's late READY-PROOF is refused by `task accept` because it comes from a holder who no longer holds the card.

**Problems.** When the dispatcher itself is stuck, post at once on the dispatcher board, to the lane orchestrator, and carry on with what still works:

- `TOOL-FAULT` when a command refuses or gives wrong output, with the exact command and output. Do not edit records to get round it.
- `BLOCKED` when the browser, a sign-in or the account's chat limit stops a start or a delivery, naming the cards affected. A "Temporary limit" on one chat is not a BLOCKED: wait a tick, then replace that chat. A new chat that hits the limit is the same: wait a tick. Post the BLOCKED only when new chats still hit the limit at your next tick, because nobody can lift a temporary limit sooner (Lead, 8 Dec 2026).

## Completion

The tick's STATUS lists every open writer with its state, and the counts in it never exceed the cap. Nothing is left half-done: a claim without a start record, or a reply without a `delivered:` ACK, is named in the STATUS for the next tick; `--held` lists both.

## Dry runs

`task accept` and `task release` take `--dry-run`, which shows the edits and posts without applying them. A dry run still checks the role, so it needs the real recorded session (the lane brief's Dispatcher, its orchestrator, or the plan's manager); any other name is refused as not recorded for the role.

## Dispatcher restart

A replacement dispatcher needs nothing from its predecessor. The owner pauses the old thread's automation first. The new dispatcher runs `task ready --lane <brief> --held`, which prints every holder's chat link, base SHA, state and the board id to act on, from the plan boards. For a chat the predecessor started, the start record's `chat:` and `base:` lines are already on the board; for a chat the predecessor had claimed but not started, the state is `unstarted` and it starts or releases the card. A RESUME the predecessor admitted but did not deliver shows as `resume admitted` and still counts as open, so a restart never over-fills the cap: deliver it (step 2) before anything else. A RESUME it never admitted shows as `resume waiting`, does not count as open, and waits for `--free`. A RESUME to a chat that is still open shows on a `DELIVER` line until its `delivered:` ACK, so a reply the predecessor did not deliver is never lost.
