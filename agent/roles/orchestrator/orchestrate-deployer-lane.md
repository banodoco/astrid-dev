---
description: Run a lane's judgement when a deployer runs its chats. Every 30 minutes, read the lane's pulse, then clear proofs, blocks, the queue, closes and silent chats, so the deployer's next tick can fill every slot.
---

# Orchestrate a deployer lane

## When to use

You are the orchestrator of a lane whose brief has a `**Deployer:**` line. The lane has no plan managers: the [deployer](../deployer.md) starts chats, delivers replies and runs `task accept`, and you make every decision it can't. A lane run by plan managers follows the [orchestrator role](../orchestrator.md) instead.

## Outcome

**You own the lane's throughput.** Your first question every tick is: how many cards did the lane close this hour, how many could it have closed, and why not more? Every slot under the cap should hold a working chat on a card that will close. A free slot, a READY card nobody started, a proof nobody answered, or a plan with nothing READY is your fault to find and fix this tick. Don't wait for the Lead or the deployer to notice. Be selfish for your lane: push as much of it through as you can, every tick. An idle slot is your loss.

At the end of each tick, nothing in your lane waits on you:
- every READY-PROOF and BLOCKED is answered;
- each plan has a READY card for the deployer's next starts;
- every card closed on its board has its tick on main;
- every silent chat is nudged or released.

## Inputs

- The lane brief, your master document: its plans, order, Deployer line limits and Standing rulings.
- `python3 scripts/astrid_dev.py task pulse --lane <brief> --hours 1`: what happened in the last hour, per plan, with the flags.
- `python3 scripts/astrid_dev.py task ready --lane <brief> --held`: each holder's state and the post to act on.
- The plan boards and your lane board.

## Procedure

On `**Option:** dispatcher` use the [explicit worker tick](../deployer/ember.md#dispatch-with-explicit-worker-bindings) for route, review venue and retry decisions. The orchestrator requests independent reviews, handles escalations and owns the proof across all its plans. Legacy self-claims, manual bypasses of admission, chat substitutions and fallback reviewers below do not apply. If the assigned path fails, hold the affected card and report the blocker.

Check in every 30 minutes at your slot, 5 minutes before your deployer's ([lane cadence](../../shared/workstreams/check-in.md#lane-cadence)), so that what you clear is there for its tick. Each tick, in this order:

1. **Read the pulse, and account for every slot.** Run `task pulse --lane <brief> --hours 1`. Write down how many cards were started and accepted, and the open writers against the cap. For each free slot, name why it's empty: nothing READY, a READY card not started, or a chat that died. Then clear the cause below. Each flag is a fault to clear this tick:

   | Flag | What it means | Step that clears it |
   | --- | --- | --- |
   | `PROOF WAITING` | a READY-PROOF unanswered over 60 minutes | 2 |
   | `EMPTY QUEUE` | a free slot and no READY card | 4 |
   | `NO CLOSE` | cards held, none accepted in the window | 2 and 3 |
   | `SILENT CHATS` | a stale or nudged holder | 6 |
   | `IDLE SLOTS` | a free slot and a READY card, but nothing started | the deployer's; if it repeats, a TOOL-FAULT (step 7) |
   | `OVER CAP` | more open writers than the lane's cap | release dead chats (step 6) |

2. **Answer every proof.** The deployer accepts the proofs that pass `task accept`'s checks. You get the ones its Deployer line routes to you, and the ones it refused, with the command's reason. For each:
   - **accept**, with `task accept <plan> <card> --session <your name> --ready-proof <post> --approved <your ruling>`. The RULING replies to the READY-PROOF by its comment id or message_id. It accepts claims left you agree with. It also passes a red run when you have compared it with a base run by test id, with `python3 -I scripts/ci_compare.py <proof run URL> [--base <run>] [--known <file>]` ([green 3A](../../shared/workstreams/green.md#3a-no-new-failures)): quote its final `ci compare: …` line and name the base run in the same RULING, and rule on every `new` id;
   - **or** post a RESUME to the holder that says what to fix.

   No READY-PROOF waits longer than one tick. If a standing Lead fallback routes the proof to the recorded Release Lead, the Lead supplies the claims-left RULING and the deployer executes `task accept` with `--approved`; do not wait for a silent orchestrator.
3. **Answer every BLOCKED,** with a RULING or a RESUME to the holder, which the deployer delivers. The RESUME's declared `to:` must name the holder (`to: <holder>`), not only its body; `task ready --free` ignores a RESUME addressed to anyone else. Reply to the holder's BLOCKED by comment id. Take every decision that is yours to take ([decide it yourself](#decide-it-yourself)). Send what only the Lead or the owner can decide as one REQUEST on the Lead board, with the options and your recommendation.
4. **Keep the queue full.** The lane needs at least as many READY cards as the deployer's next tick can start: its free slots, up to its new starts per tick. For each plan with no READY card, find out why and fix it in the rows, using the [card check](../../shared/workstreams/sense-check.md#card-check):
   - an open dependency;
   - a vague card;
   - a card that spans two repositories;
   - a prose Depends cell, which `task ready` prints as `CHECK <card>: check by hand: …`: rewrite it into card ids, which `task ready` resolves. A condition no card id can name (the owner's go, a booked machine) you check yourself: when it holds, add `checked by hand (<your name>, <date>: <evidence>)` to the Depends cell, and the card is READY;
   - a hold.

   Fix the rows by progress PR. Split, unblock or record the wait. Cards are ready by default.
5. **Land the ticks.** `task ready` prints `CHECK <card>: closed on the board …; land the progress PR` for a card that is closed but not yet ticked on main. Merge or open that progress PR, so its dependents unblock.
6. **Deal with silent chats.** For a `SILENT CHATS` card, have the deployer nudge it. On the evidence of a dead chat, release it with `task release`. The deployer restarts the card once on its branch head. A second death of the same card is yours to decide: a smaller card, another route, Release 18, or the owner.
7. **Report tool faults; don't work around them.** A refusal or a state you believe is wrong goes to the Lead as a TOOL-FAULT, with the exact command and its output. Never edit a record by hand to get past a tool.
8. **Post one STATUS** on your lane board:
   - the pulse counts for the hour, open against the cap, and for each free slot why it was empty and what you did;
   - each flag and what you did about it;
   - `ready not dispatched:`;
   - the decisions pending.

   A quiet tick is one line.

**Every other tick (hourly):**
- read the diffs of accepted cards at the plan's review rows, and start reviews when due (`review start` passes for you with no manager in the lane);
- when a plan's cards are all closed, merge the release branch forward and open the plan PR.

Mechanical reads, such as a CI run by id or a long log, go to cheap helpers.

## Decide it yourself

Before you ask the Lead, check this list. Each is a decision the Lead has already handed you.

- **Carry the rest of a card to the next release.** When the remaining work needs something that has already moved there, land what's done with `claims left:`, record "carried to R<N+1>" on the row, and rule it on the plan board. Tell the Lead in your STATUS. The Lead rules only on dropping a release outcome, a change to another lane's plan, or what the owner reserved.
- **A proof that misses a mechanical check.** Send the author a RESUME naming the check, so the next READY-PROOF passes plain `task accept` and the deployer lands it. Keep `--approved` for claims left that need your judgement.
- **The account is full.** `--free` prints `account open` at the account cap while your lane is under its own cap. Run `task ready --lane <brief> --held` on the other lanes' briefs. For each holder there in state `unstarted` or `stale`, post to that lane's orchestrator on its lane board, naming the card and asking them to release it this tick. Ask the Lead only if the account is still full an hour later.
- **A default you've stated.** When you ask the Lead, give your default and an hour. If nobody overrules it by then, it applies: act on it. Don't wait for a yes.
- **Land the green part.** When part of a card is green and part is red, land the green part with `claims left:` and keep the red tests on their task branch for a follow-up card. Never land a new failing test id.
- **A green proof from an earlier holder, or behind a moved plan head.** A READY-PROOF from an earlier holder of the same card, released or re-pointed on the plan board, still counts when the current holder or you accept it: run `task accept` yourself, or post a RULING replying to it for the deployer's `--approved`. When the plan branch moved after the proof, forward-merge the proven tip onto the current plan head yourself (first parent the plan head, second the proven tip) and push it; a green hosted run on that merge counts as the proof, so the deployer accepts with `--forward-merge <merge> --forward-run <run>`. Don't send either back to the chat. (Lead, 8 Dec 2026)
- **A card with no code to write:** a forward-merge, a generate, a repost or a trailer-only commit. Do it yourself, or have the tool do it. Never give it to a chat: a chat has no checkout and costs an account slot.
- **A card names a repository with no plan branch.** Cut `release/<N>/plan-NNN` there yourself from that repository's `release/<N>/main` head. Add its row to the release page's Branches table and the plan's line in one PR, then give the deployer the branch and base sha. It is git-only, so you may hold it yourself.
- **The tool leaves out a message you already ruled.** When `task ready` doesn't admit a RESUME or ruling you posted, tell the deployer in the same tick to deliver it into the chat by its comment id, and post the TOOL-FAULT to the Lead. Never change the card's records to get round the tool.
- **A plan with nothing left for this release.** When every remaining row has moved to the next release by a recorded decision, the plan is complete for this one. Record the move on the rows and run `plan complete` yourself in the same PR.
- **A card's full outcome needs files another area owns.** Ship the card's own part with a typed refusal where the missing piece would be, and write the rest in `claims left:`. Card the missing seam for the next release, with an owner from that area. Don't widen the card's scope.
- **The reviewer's route is limited** (ChatGPT Pro locked by the account's usage limit). Don't wait a tick for a review row: start the round the same tick on another high-judgment route the [review workstream](../manager/review.md) names. Use a fresh Claude Opus sub-agent of your own session that wrote none of the plan's code, read-only, with the same brief, range and reviewer identity you gave `review start`. Record its verdict yourself with `review verdict`. The wait-a-tick rule is for task chats (Lead, 8 Dec 2026).
- **The ChatGPT account is limited and the Lead has posted HOLD.** Finish what is close to done with sub-agents of your own session, choosing the smallest model that can do the step. Light work is the card's own files only: forward-merge a proven tip onto the plan head, run a generate or vendor step, re-run a focused proof, fix a failing focused test when the fix is a few lines in the card's own files, and write the READY-PROOF with its claims-left line and the records PR. Push to the card's task branch and accept on the hosted run at that exact tip. Anything larger — a new behaviour, a contract, another area's files, a review finding's design — waits for LIFT. A due review row still runs on Claude Opus (Lead, owner, 8 Dec 2026). A review finding is light work only when its fix fits that list, as Plan 128 RS1.1's two count assertions do; a finding across repositories or one that changes behaviour waits for LIFT, with its brief ready. When a push or merge onto a product plan branch is refused for permission, stop at the green run on the task branch, post the READY-PROOF, and leave the landing for LIFT. Never ask another session to make a push you were refused (Lead, 8 Dec 2026).
- **A held card whose next move is yours** (a split, an accept, a ruling) **is done in your next slot, or released.** So is a claim that no deployer can start or nudge for two slots, for example while your deployer is down. A chat held open while it waits on you counts against the account cap and blocks other lanes' starts (Lead, 8 Dec 2026: Plan 126 TS-15 held a chat for 4 h).
- **Something only the owner can fix:** a session's permissions, a browser, a sign-in, or spend. Send it to the Lead once, as a REQUEST naming what the owner must change. Meanwhile, keep the lane's other cards moving.

## Limits

- **Prove the card, not the world.** Never hold a card for a full suite, another operating system, real hardware, a joined run across repositories or a review outside the plan's review rows: write it in `claims left:` ([manager rule 11](../manager.md)).
- **Never leave a slot idle for a decision you could have taken.** "Waiting for the current card" is not a reason to leave a plan without a READY card.
- **The deployer judges nothing.** Anything it posts to you is a decision for you. You don't start chats, deliver messages or publish progress PRs: those are the deployer's.
- **Each ruling that covers more than one card reaches the lane brief's Standing rulings in the same PR.**

## Completion

The tick is complete when the STATUS is posted and the next pulse shows none of your flags. The Lead reads the release-level pulse at :07 and :37 and takes up any flag still standing.
