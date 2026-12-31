---
parent: workspace:astrid-dev:roles/orchestrator/lane-orchestrator
description: Run the orchestrator check-in for a chat or programmatic dispatcher lane. Reconcile old proof from a previous holder and blocked tasks when the account is full or out of slots.
---

# Orchestrate a dispatcher lane

## When to use

Use this procedure when the brief names a [dispatcher](../dispatcher.md). You take the plan managers’ decisions. With `- **Programmatic dispatch:** on` in Roles, follow [the programmatic check-in](#programmatic-check-in). Otherwise use [the chat check-in](#chat-check-in). A lane with plan managers follows the [orchestrator role](../orchestrator.md).

## Outcome

Apply the [orchestrator’s dependency and escalation checks](../orchestrator.md) on both dispatch paths. Each authorized card has one writer, one current base and a clear next step. Every free slot has a reason. Every block has an owner, evidence and a next check. Never fill a slot by overriding a hold.

## Inputs

- The lane brief, your master document: its plans, order, Dispatcher line limits and Standing rulings.
- [Check-in tools](../../shared/workstreams/check-in.md#choose-the-evidence) for the hour’s pulse, current flow and full board posts. Read your own lane first with `otto pulse lane:<id> --for <name>` and [act on what it shows](../../shared/workstreams/check-in.md#act-on-what-the-pulse-shows); then use `task pulse --release <N> --lane <brief> --hours 1` for the lane's distinct-card detail. Check the latest board even when the hour has no events. An open proof can be older than the window.
- `python3 scripts/astrid_dev.py task ready --lane <brief> --held` gives each holder's state and the post to act on. For chat capacity only, `--free <spare-chats>` previews admission with waiting resumes first. Ember capacity is separate.
- For programmatic dispatch use `python3 scripts/task_dispatch.py` with the lane **slug** and the worker host’s shared `--state-dir`. Use the modes below. No new worker command is part of an ordinary check-in.

| Need | Mode | Boundary |
| --- | --- | --- |
| Confirm the configured lane and plans | `--inspect --lane <lane>` | Local configuration and receipts only. Check the actual host timer separately. |
| Recover a reservation or native handoff | `--status` | All local receipts and waiting handoffs. Verify the actual process, branch, board and CI. |
| Explain the next admission or hold | `--lane <lane>` | Live queue preview. Verifies no authority and starts no work. |
| Verify a proposed pass | `--lane <lane> --preflight` | Authorized host only. May lock and refresh the checkout. An empty queue can return before authorization checks. |
| First authorized batch | `--lane <lane> --execute --limit 1 --detach` | Can change records and launch or integrate work. Returns at once; the pass runs on in a session of its own. Check receipts and the pass record even on exit zero. Follow [Launch the queue](#launch-the-queue). |

## Procedure

Check the brief and the latest stop, go and activation messages first. On standby or pause, prevent new admissions. Preserve current work and report anything requiring handoff. A timer alone cannot start a lane.

### Launch the queue

[Start supervision](../../shared/workstreams/check-in.md#switch-from-transfer-to-operations) on personal launch. If preview refuses admission, trace the first card [past the refusal](../../shared/workstreams/restart-a-lane.md#procedure). Run the first eligible pass as soon as cleared. Verify the session wake and worker timer independently. On takeover [reconcile the existing host](../../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts) first. On an ordinary wake go straight to [supervision](#supervise-the-lane).

1. **Your session** wakes at the brief’s parent or Hourly interval. Check for an existing wake, then [set and prove it on this host](../../shared/workstreams/check-in.md#host-setup-and-proof). Post the first STATUS to the Lead before the first batch. Use the Lead issue until the lane board opens. Give the wake ID, next fire and stop condition, flags and numeric cursors. The first hourly report comes an hour later. Mark each schedule **pending first fire** until you observe its own scheduled event. A manual pass cannot prove either timer.
2. **The worker host** runs authorized batches. Check the existing timer, host state and receipts. If a verified controller stays in service, observe its next due receipt without issuing another execute or enable. Escalate an overdue pass. The remaining setup applies to new controllers only. Follow [the supervised first pass](../../../docs/task-dispatch.md#prepare-a-supervised-first-pass) with the same state directory throughout. Preview, preflight, execute with limit one and confirm a real start or explain the hold. Resolve outstanding receipts or holds, name the next trigger and leave a new worker timer off until a supervised admission is reconciled. Then enable the approved repeat schedule if absent and verify its first automatic receipt. If no interval or host is authorized, report that gap. Never assume a timer was installed.
3. **Let the dispatcher work.** It handles eligible admissions between your wakes. Do not wake yourself for every batch, race it with manual launches or start a parallel queue. Stay available for [native handoffs](../../../docs/task-dispatch.md#bind-x-and-s-per-route) while supervising a native pass. You handle exceptions, proof, decisions and [the hourly lane report](#hourly-lane-report).

### Supervise the lane

You own progress. [Read and act on your lane and Lead issues](../../shared/workstreams/check-in.md#coordinate-on-github) first, including replies to your earlier escalations. Check the dispatcher at the [lane cadence](../../shared/workstreams/check-in.md#lane-cadence), act on urgent messages when they arrive and report hourly. At every check run `python3 scripts/astrid_dev.py task flow --release <N> --lane <brief>` alongside `otto pulse lane:<id> --for <name>` and held work. Compare the last verified starts and acceptances with what was supposed to run. For a delayed card find the first missing step between eligibility, reservation, delivery, proof and acceptance. Compare the expected time to receipts and full task posts. Record elapsed wait, cause or missing evidence, what you tried, next owner and recheck time. Clear routine waits yourself, protect stopped work and keep independent slots moving. Apply the following to both routes.

**Keep the dispatcher running.** A lane never pauses or disables its scheduled check-in — the parent wake and the dispatcher automation under it. Only the owner or the Lead does. Whatever happens at a wake, the lane reports it and goes back to its scheduled check-in: a refused card is skipped and the rest dispatch, and an empty queue, a missed or unevidenced tick, a brief-hash change or a failed pass is recorded in the next report. On a pass-level failure — authority refused (stopped, superseded or wrong host), wrong session, release Paused, state or lock corruption, or an unsafe route — the lane starts nothing on that route, posts one `TOOL-FAULT` to the **Chairman** once (and, where a lane decision is also needed, one REQUEST to the recorded **Release Lead**), and rechecks at every wake until it clears (Lead, 16 Dec 2026).

**Get each fault to its owner immediately.** Address the recorded **Release Lead** by its role token (`release-18-lead`, `release-19-lead`), never a raw `session_*` id, for anything inside the release or its lanes; send shared machinery to the **Chairman** (`peteromallet/2nd-Renaissance-Man#1`), and spend, scope or publication to the **Owner** (`@peteromallet`). Do not wait for the hourly report or for the owner to ask.

- **TOOL-FAULT** for a machinery or dispatcher defect: a wrong refusal, lost delivery, a broken scheduler, or anything in Otto core, the AWS fleet, a host adapter or a shared workstream. Include the exact command and output with secrets removed, expected result and last good receipt. Stop the affected route if unsafe. A normal hold, one busy lock or a failing card test alone does not establish a dispatcher defect.
- **REQUEST** for a major dependency, a decision outside your authority or a recurring blocker. Escalate when the same cause returns after a fix, blocks multiple cards or is still stuck at the next check despite intervention. Respect a documented wait with a named owner and future deadline. Never spend another retry proving the same failure.

Send [one flag](../../shared/workstreams/flags.md#raising-a-flag) per cause **only on the owning issue** — the Lead issue for anything inside the release, the Chairman's `peteromallet/2nd-Renaissance-Man#1` for machinery. Ask for the answer there. Put the link in your next lane STATUS. A task issue supplies evidence and remains the home for worker actions. The Lead owns the release's own records and branches; the Chairman owns shared machinery repair ([who goes to whom](../../shared/run-contract.md#escalate-each-fault-to-the-role-that-owns-it)). Give affected cards, evidence, attempted fix, what continues, recommended action, who must act and by when. Link existing asks, including a dispatcher's report. Follow up on the same post for new evidence or a missed deadline. Carry unresolved links forward if another ask could supersede them in board health. For a blocked critical path use the [15-minute follow-up](lane-orchestrator.md) and [urgent wake rules](../../shared/run-contract.md#coordination-boards-and-check-ins). Verify a fresh receipt or actual progress before declaring recovery. Silence never lifts a hold.

### Hourly lane report

After the first launch STATUS, post **one STATUS per hour on your own lane board**, addressed to the Lead, even on a quiet hour. Faster checks and urgent messages do not reset the hour. Check the last post before sending after a restart. Follow the [board format](../../shared/run-contract.md#coordination-boards-and-check-ins). Write the actual counts and card IDs in the post, including zeroes. A list of checks performed cannot tell the Lead whether the lane moved. Keep the body within ten lines. Fill in the window from the pulse header. The interval ends at the check-in, never at the next wake. Use this body structure:

```text
<pulse window ending now> · <health and reason>
<distinct cards line from pulse>
Running <used/cap, holders and models> · ready not dispatched: <cards, free slots and reasons>
Blocked <cards or none> · <cause, attempted fix, owner, escalation link and recheck time>
acted on: <ids and actions> · next: <actor, next step and time>
flags: raised <n> (<n> up a level, <n> to the owner), answered <n>, sent back <n>, doc gaps fixed <n>
cursor: <each board number and actual last comment id read>
```

**Handoff deltas.** Core Pulse reads this lane's board, not a manager or card board it is not bound to, so carry what you already read there as typed lines beneath the body, never as an extra post or request. `python3 scripts/astrid_dev.py task flow --lane <brief> --hours 1` prints each plan board's new receipts in this exact form. Copy them, at most six a post and the rest next hour:

```text
handoff: <task:plan/card> <dispatch|decision> <open|close|end|pause|resume> <UTC> ref=<original comment URL> by=<actor> [chain=<reservation id>] [head=<sha>] [after=<UTC>] [pause=<dependency|authorization|custody|deferral|gpu|review>] [draft] [edited]
```

The time is the original provider's, `ref` the original comment, `chain` the reservation's comment id and `head` the exact proof head. A READY-PROOF with no `message_id` is cited by its native comment id. Add the order that opened a dispatch yourself from the Lead's own comment: its time, and, for a conditional order ("once #N merges"), `after=` the prerequisite's own merge time. `draft` marks a draft without an explicit inspection handoff; `edited` an edited or ambiguous receipt, which counts for nothing. Write a hold only from a typed `pause:` field. These lines are a reported projection, not independent verification: the original `ref` stays the evidence, and a board you could not read leaves the handoff **unknown**, never a number you inferred.

Place this summary in the [scheduled report](../../shared/workstreams/check-in.md#show-what-moved), folding its facts into RIGHT, WRONG, NOW and LAST. Check the receiving worker's admission inputs before promising a start. Say healthy, at risk or blocked and why. Copy the last hour’s `distinct cards` line from `task pulse` and reconcile it with receipts. It counts each plan/card once per window and shows additional starts separately. The lane totals count events. Use the actual model and cap for each route. Mark partial coverage explicitly. A reservation is no start and READY-PROOF is no acceptance. Check source boards for truncated events. Mark missing evidence unknown. Name unused slots, open flags, fixes tried, outstanding proof and next owner and time. Link detail for long lists. Use the [board preview and numeric cursors](../../shared/workstreams/check-in.md#choose-the-evidence) even in the first report. Carry forward the complete cursor line, including the Lead board and unchanged plan boards. “Latest” cannot resume a cursor. Include `slot:` for chat lanes.

### Programmatic check-in

**Steerable Motion.** Follow the [managed check-in](../../shared/workstreams/check-in.md#steerable-motion-managed-check-in)
for the scheduled Pulse read and STATUS. On a pin change verify the loaded
Otto revision in both the CLI and native parent, plus the dispatcher checkout
and shared state directory. Include the revisions, receipt or precise fault
and first observed outcome in the next report to the Release 19 Lead.
Keep one dispatcher. Reconcile existing work before any retry.

At each wake apply [Supervise the lane](#supervise-the-lane) and the steps below. For native workers use [Deploy native Astra subagents](../dispatcher/native-astra.md). Delegate mechanical steps with explicit authority, a testable result and a safe stop. Own decisions, recovery, independent reviews and progress PRs the [programmatic dispatcher](../../../docs/task-dispatch.md) does not open.

1. **Reconcile the last pass.** On the worker host run `python3 scripts/task_dispatch.py --status`, the pulse and held commands above, then `python3 scripts/task_dispatch.py --lane <lane>`. Use the scheduler’s `--state-dir` for every programmatic dispatcher command. Read the lane, dispatcher and plan boards from their last cursors. Compare the scheduler’s last start and finish, receipts, replies, progress PRs, branch tips and capacity across both providers. Check sibling plans even for a single-plan pass. Investigate missed passes and repeated lock deferrals.
2. **Recover before replacing.** After a restart or partial batch, [reconcile each receipt and reservation](../../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts). For BLOCKED, RECONCILE or an unanswered claim, check the process, worktree, remote head, board and CI run. For a [late native result](../../../docs/task-dispatch.md#recover-a-late-native-result), check the saved outcome, proof receipt and affected cards in the next pass. Escalate unresolved custody to the Lead before any replacement. Preserve unpushed work and verify a post is missing before restoring it. Confirm the old writer stopped before release. Supervise retries from the recovered head. A one-shot worker cannot receive a chat RESUME, including for incomplete proof. The programmatic queue flags a reply when the plan, card, holder and reservation comment ID match its local receipt instead of offering chat delivery or a new reply admission. An already admitted reply remains counted while its capacity is uncertain. Inspect the existing head and proof first. Record missing evidence and use guarded recovery when authorized. A receipt from another host or a missing receipt is not evidence that a session can receive a reply.

   For a programmatic lane with an existing chat, the parent queue binds the reply to the current stop or reservation. Check the exact chat from the dispatcher's start ACK and confirm it can still receive the reply. The parent records `admitted:` on the plan board in reply to the instruction, with `reservation: <comment id>`, `chat: <link>`, and `delivery-due: <ISO 8601 timestamp with offset>`. Use the brief's delivery deadline or the first verified scheduled parent tick after admission. Read back the instructions and bound chat before delivery. Check for the instruction in that chat before sending it once. Record `delivered:` on a separate ACK to the same reply, with the same binding and `progress-due:` set to the next verified scheduled parent tick. An earlier `checkpoint:` timestamp on the instruction takes precedence.

   Check the programmatic queue's `resume_observations` for delivery and progress. A matching READY-PROOF from the holder replies to the instruction or its delivery ACK, with the exact `reservation:` and `chat:` lines. The queue verifies the named task branch head independently. If the timing or binding is unavailable, or either deadline is missed, use one exception on the orchestrator's board per plan, card, holder, reservation and reply. Keep that same exception on subsequent ticks and add new evidence to it. A hold, proven exit or existing result goes through the normal reconciliation and proof checks. A deadline leaves the allocation and recovery authority in place.
3. **Verify and land.** Inspect the diff, outcome, exact proof and claims. Use [clean integration](../../../docs/task-dispatch.md#integrate-clean-changes) for permitted refreshes and inspected product heads. Check pending runs, escalations and closure PRs before repeating any action. A card that landed by its own PR passes `task close --pr` once (see [close a task](../../shared/workstreams/close-task.md#steps)); no accept, tick PR or second approval follows. Take conflicts, changed review trees and outstanding claims through the authorized [accept or close transition](../../../docs/workflow-transitions.md). For records on main retain PR head, proof link, run, ruling and landing commit. Before opening or merging a PR that lands a card, run `python3 scripts/astrid_dev.py task landing-scope <plan> <card> --repo <owner/repo> --pr <n>`. For ADVISORY, compare unexpected files and the commit rationale with the outcome and proof during normal acceptance. Return unrelated work for repair. No extra approval or re-cut is needed just because the forecast missed a file. Resolve a FLAG (wrong target or incomplete evidence) before proceeding.
4. **Read each review stop now.** Use `task ready <plan>` and the review rows. Resolve due or open reviews with `review start`, a fresh independent reviewer over exact ranges, and `review verdict` within budget. A HOLD creates numbered findings. Dispatch eligible fixes and rerun the original failing gate. Keep unrelated plans moving. A review row never starts an author.
5. **Unblock the next pass.** For a new in-scope repair, record a bounded row in the plan’s tasks.md by progress PR. Include the triggering evidence, dependencies, owner of the wait, route, repository, paths and focused proof. Link the blocked card to the repair without a dependency cycle. Once it lands, the next pass admits it by the ordinary rules. Preflight against fresh main. A merge decision belongs to the authorized integrator. A new task cannot grant merge authority, interrupt a writer, outrank a waiting resume or bypass scope, capacity, proof or review.
6. **Confirm the next check.** Verify the next scheduled pass and parent wake separately. Post the [hourly lane report](#hourly-lane-report) when due. Keep a live watch for native handoffs as [the dispatcher requires](../../../docs/task-dispatch.md).

### Chat check-in

Check in every 30 minutes at your slot, 5 minutes before your dispatcher's ([lane cadence](../../shared/workstreams/check-in.md#lane-cadence)), so that what you clear is there for its tick. Each tick, in this order:

1. **Read the pulse, and account for every slot.** Run `otto pulse lane:<id> --for <name>` first and [act on what it shows](../../shared/workstreams/check-in.md#act-on-what-the-pulse-shows), then `task pulse --lane <brief> --hours 1` for the lane's own `distinct cards` line. Write down how many cards were started and accepted, and the open writers against the cap. For each free slot, name why it's empty: nothing READY, a READY card not started, or a chat that died. Then clear the cause below. Each flag is a fault to clear this tick:

   | Flag | What it means | Step that clears it |
   | --- | --- | --- |
   | `PROOF WAITING` | a READY-PROOF unanswered over 60 minutes | 2 |
   | `EMPTY QUEUE` | a free slot and no READY card | 4 |
   | `NO CLOSE` | cards held, none accepted in the window | 2 and 3 |
   | `SILENT CHATS` | a stale or nudged holder | 6 |
   | `IDLE SLOTS` | a free slot and a READY card, but nothing started | the dispatcher's; if it repeats, a TOOL-FAULT (step 7) |
   | `OVER CAP` | more open writers than the lane's cap | release dead chats (step 6) |

2. **Answer every proof.** The dispatcher accepts the proofs that pass `task accept`'s checks. You get the ones its Dispatcher line routes to you, and the ones it refused, with the command's reason. For each:
   - **accept**, with `task accept <plan> <card> --session <your name> --ready-proof <post> --approved <your ruling>`. The RULING replies to the READY-PROOF by its comment id or message_id. It accepts claims left you agree with. It also passes a red run when you have compared it with a base run by test id, with `python3 -I scripts/ci_compare.py <proof run URL> [--base <run>] [--known <file>]` ([green 3A](../../shared/workstreams/green.md#3a-no-new-failures)): quote its final `ci compare: …` line and name the base run in the same RULING, and rule on every `new` id;
   - **accept a known-red run**, with `task accept … --known-red <the Lead's RULING>`, when the Release Lead has ruled the proof run's failures known intermittent reds. The Lead's RULING says `known red`, names the full head SHA and each test id in full, and replies to the READY-PROOF or names the card. The run must be on that exact head, and every failing job's failing test ids must be among those named; any other failure, or a failing job with no test ids, still refuses. Never rerun the proof with those ids deselected, or leave out the original run, to get a green run. The record cites the run, the RULING and the ids;
   - **or** post a RESUME to the holder that says what to fix.

   No READY-PROOF waits longer than one tick. If a standing Lead fallback routes the proof to the recorded Release Lead, the Lead supplies the claims-left RULING and the dispatcher executes `task accept` with `--approved`; do not wait for a silent orchestrator.
3. **Answer every BLOCKED,** with a RULING or a RESUME to the holder, which the dispatcher delivers. The RESUME's declared `to:` must name the holder (`to: <holder>`), not only its body; `task ready --free` ignores a RESUME addressed to anyone else. Reply to the holder's BLOCKED by comment id. Take every decision that is yours to take ([decide it yourself](#decide-it-yourself)). Send what only the Lead or the owner can decide as one REQUEST on the Lead board, with the options and your recommendation.

   To retain the stop, address a RULING or ANSWER (Lead: DECISION) to the holder on the plan board. Reply directly to the current BLOCKED by comment id or message_id. Put `disposition: HOLD` alone on the first body line, then give the reason. This cancels any pending reply for that stop, including an admitted one. To lift it, the orchestrator or Lead sends a RESUME to the same holder replying to that BLOCKED, or uses the same reply format with `disposition: RESUME`. Wait for admission before delivery. A follow-up without the marker cannot lift a retained stop. Without a hold, ordinary replies still enter admission regardless of their prose.

4. **Keep the queue full.** The lane needs at least as many READY cards as the dispatcher's next tick can start: its free slots, up to its new starts per tick. For each plan with no READY card, find out why and fix it in the rows, using the [card check](../../shared/workstreams/sense-check.md#card-check):
   - an open dependency;
   - a vague card;
   - a card that spans two repositories;
   - a prose Depends cell, which `task ready` prints as `CHECK <card>: check by hand: …`: rewrite it into card ids, which `task ready` resolves. A condition no card id can name (the owner's go, a booked machine) you check yourself: when it holds, add `checked by hand (<your name>, <date>: <evidence>)` to the Depends cell, and the card is READY;
   - a closed dependency whose Progress is a hand-written tick naming no commit (a records-only card ticked `[x] done` by hand, such as Plan 135 SW-0c), which reads as `CHECK <card>: unmerged dependencies <dependency>: record the exact merge, linked READY-PROOF and closure proof`: once ticked, no `task close` form takes the card. In the dependency's own Progress cell name the commit its records landed in (its records PR's merge commit on `main`, or a commit on a recorded plan branch), as `…; Dev PR #<n> merged to main as <full SHA>`, by progress PR; the tool verifies that commit and counts the dependency closed;
   - a hold.

   Fix the rows by progress PR. Split, unblock or record the wait. Cards are ready by default.
5. **Let closes count.** A card `task close` or `task accept` closed on the plan board is closed for `task ready`, `plan complete`, `boards.py health` and `release status`, whether or not its tick has reached main, so its dependents unblock with no records PR. Never open one for a tick alone: carry the row in the next record that touches the file.
6. **Deal with silent chats.** For a `SILENT CHATS` card, have the dispatcher nudge it. On the evidence of a dead chat, release it with `task release`. The dispatcher restarts the card once on its branch head. A second death of the same card is yours to decide: a smaller card, another route, Release 18, or the owner.
7. **Escalate** under [Supervise the lane](#supervise-the-lane). Never edit a record by hand to get past a tool.
8. **Report** using the [hourly lane report](#hourly-lane-report) when due.

**Every other tick (hourly):**
- read the diffs of accepted cards at the plan's review rows, and start reviews when due (`review start` passes for you with no manager in the lane);
- when a plan's cards are all closed, merge the release branch forward and open the plan PR.

Mechanical reads, such as a CI run by id or a long log, go to cheap helpers.

## Decide it yourself

Use the decisions below within the brief. Chat delivery, restart and provider fallback instructions apply only to chat lanes. For programmatic dispatch, use [supervised recovery](#programmatic-check-in).

Before you ask the Lead, check this list. Each is a decision the Lead has already handed you.

- **Carry the rest of a card to the next release.** When the remaining work needs something that has already moved there, land what's done with `claims left:`, record "carried to R<N+1>" on the row, and rule it on the plan board. Tell the Lead in your STATUS. The Lead rules only on dropping a release outcome, a change to another lane's plan, or what the owner reserved.
- **A proof that misses a mechanical check.** Send the author a RESUME naming the check, so the next READY-PROOF passes plain `task accept` and the dispatcher lands it. Keep `--approved` for claims left that need your judgement.
- **The account is full.** `--free` prints `account open` at the account cap while your lane is under its own cap. Run `task ready --lane <brief> --held` on the other lanes' briefs. For each holder there in state `unstarted` or `stale`, post to that lane's orchestrator on its lane board, naming the card and asking them to release it this tick. Ask the Lead only if the account is still full an hour later.
- **A default you've stated.** Use a timed default only within delegated authority. A hold, gate or reserved decision still needs explicit clearance. Don't wait for a yes.
- **Land the green part.** When part of a card is green and part is red, land the green part with `claims left:` and keep the red tests on their task branch for a follow-up card. Never land a new failing test id.
- **A green proof from an earlier holder, or behind a moved plan head.** A READY-PROOF from an earlier holder of the same card, released or re-pointed on the plan board, still counts when the current holder or you accept it: run `task accept` yourself, or post a RULING replying to it for the dispatcher's `--approved`. When the plan branch moved after the proof, forward-merge the proven tip onto the current plan head yourself (first parent the plan head, second the proven tip) and push it; a green hosted run on that merge counts as the proof, so the dispatcher accepts with `--forward-merge <merge> --forward-run <run>`. Don't send either back to the chat. (Lead, 8 Dec 2026)
- **A card with no code to write:** a forward-merge, a generate, a repost or a trailer-only commit. Do it yourself, or have the tool do it. Never give it to a chat: a chat has no checkout and costs an account slot.
- **A card names a repository with no plan branch.** Cut `release/<N>/plan-NNN` there yourself from that repository's `release/<N>/main` head. Add its row to the release page's Branches table and the plan's line in one PR, then give the dispatcher the branch and base sha. It is git-only, so you may hold it yourself.
- **The tool leaves out a message you already ruled.** When `task ready` doesn't admit a RESUME or ruling you posted, tell the dispatcher in the same tick to deliver it into the chat by its comment id, and post the TOOL-FAULT to the Lead. Never change the card's records to get round the tool.
- **A plan with nothing left for this release.** When every remaining row has moved to the next release by a recorded decision, the plan is complete for this one. Record the move on the rows and run `plan complete` yourself in the same PR.
- **A card's full outcome needs files another area owns.** Ship the card's own part with a typed refusal where the missing piece would be, and write the rest in `claims left:`. Card the missing seam for the next release, with an owner from that area. Don't widen the card's scope.
- **The reviewer's route is limited** (ChatGPT Pro locked by the account's usage limit). Don't wait a tick for a review row: start the round the same tick on another high-judgment route the [review workstream](../manager/review.md) names. Use a fresh Claude Opus sub-agent of your own session that wrote none of the plan's code, read-only, with the same brief, range and reviewer identity you gave `review start`. Record its verdict yourself with `review verdict`. The wait-a-tick rule is for task chats (Lead, 8 Dec 2026).
- **The ChatGPT account is limited and the Lead has posted HOLD.** Finish what is close to done with sub-agents of your own session, choosing the smallest model that can do the step. Light work is the card's own files only: forward-merge a proven tip onto the plan head, run a generate or vendor step, re-run a focused proof, fix a failing focused test when the fix is a few lines in the card's own files, and write the READY-PROOF with its claims-left line and the records PR. Push to the card's task branch and accept on the hosted run at that exact tip. Anything larger — a new behaviour, a contract, another area's files, a review finding's design — waits for LIFT. A due review row still runs on Claude Opus (Lead, owner, 8 Dec 2026). A review finding is light work only when its fix fits that list, as Plan 128 RS1.1's two count assertions do; a finding across repositories or one that changes behaviour waits for LIFT, with its brief ready. When a push or merge onto a product plan branch is refused for permission, stop at the green run on the task branch, post the READY-PROOF, and leave the landing for LIFT. Never ask another session to make a push you were refused (Lead, 8 Dec 2026).
- **A held card whose next move is yours** (a split, an accept, a ruling) **is done in your next slot, or released.** So is a claim that no dispatcher can start or nudge for two slots, for example while your dispatcher is down. A chat held open while it waits on you counts against the account cap and blocks other lanes' starts (Lead, 8 Dec 2026: Plan 126 TS-15 held a chat for 4 h).
- **Something only the owner can fix:** a session's permissions, a browser, a sign-in, or spend. Send it to the Lead once, as a REQUEST naming what the owner must change. Meanwhile, keep the lane's other cards moving.

## Limits

- **Prove the card, not the world.** Never hold a card for a full suite, another operating system, real hardware, a joined run across repositories or a review outside the plan's review rows: write it in `claims left:` ([manager rule 11](../manager.md)).
- **Never leave a slot idle for a decision you could have taken.** "Waiting for the current card" is not a reason to leave a plan without a READY card.
- **The dispatcher judges nothing.** Anything it posts to you is a decision for you. In chat lanes the dispatcher starts chats, delivers messages and publishes progress PRs.
- **Each ruling that covers more than one card reaches the lane brief's Standing rulings in the same PR.**

## Completion

Finish each check with an action and next check for every flag, immediate escalations sent and the hourly STATUS posted if due. Confirm the effect on the next pulse.
