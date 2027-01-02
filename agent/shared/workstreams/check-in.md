---
parent: otto:workstreams/coordination
description: Run and resume a role's scheduled check-ins from its master document and board.
---

# Check-in

## When to use

At a Lead, orchestrator, manager or Qualifier's scheduled check-in, and when resuming its session.

## Outcome

Requests are answered, work moves, and a replacement can resume.

## Inputs

The launch line, master document and its Check-ins, applicable rulings on the [brief ladder](release.md#keep-the-releases-records), boards, and plans' `tasks.md` files.

## Procedure

When your checkout picks up a new Otto pin, read any attached instructions before acting.
Pulse and the board inbox show pending instructions even if the network read fails.
Use the displayed command to acknowledge them locally after reading. Keep existing holds,
permissions and proof requirements. If a change conflicts with your assignment, raise it
with your lead. Include evidence of any required change in your next normal report.

The Chairman or authorized pin operator reviews the Otto maintainer's
`pin-instructions.md` and adds any local bullets in **Instructions** in the
**Otto pin bump** workflow. Name the affected roles, the change to make on
their next turn and the evidence to return. For a limited rollout add a line
such as `Notify boards: #4869` or `Notify boards: #4869, #5140`. That limits
GitHub posts to the selected boards and addresses their named holders when
known. Local instructions remain visible across the workspace, so state the
scope in the text. Leads check adoption against the next scheduled report and
follow up on missing or blocked evidence with the responsible holder.

By default, after merge **Otto pin notices** sends one `NOTE` addressed to `all`
on each open coordination board with a trusted mailbox post for its run in the
last 24 hours. For a board without a declared run, the latest trusted `STATUS`
from its own lead or orchestrator identifies the run. Check the workflow log for
comment links, skips or unverified deliveries. A board post proves publication only.
New worker briefs also include the current note. Supervisors should relay applicable
changes to workers already in a task at their next handoff. No new wake or retry
follows from an announcement.

**Advance the work on the first turn and every return.** Use the current task list and board changes as your queue within the assignment. For each actionable item, do the work or verify what the delegated process actually achieved. Before waiting, ask “What could I finish if the answer came an hour from now?” Do it now. Try an independent source when one route fails. A scheduled wake is a backstop, never a reason to postpone available work.

Record the result and proof or the exact obstacle, attempts, recommendation, decision maker and next trigger. Send the unresolved decision to its owner now. Reuse an existing escalation while its commitment holds. The supervisor clears shared obstacles and verifies progress resumed. Preserve deliberate holds and healthy work in flight. If nothing actionable remains, record why and when that changes. Never manufacture activity or bypass a gate.

### Coordinate on GitHub

At launch, takeover and **every wake**, work the existing [GitHub issue boards](../run-contract.md#coordination-boards-and-check-ins) before collecting totals. Use the same route whenever you need another role between wakes. Assume separate machines with no shared chat.

Check the issue and the addressee separately before sending.

| Message | GitHub issue | Address to | When |
| --- | --- | --- | --- |
| New escalation from a lane | Lead | Lead | Immediately |
| New direction from the Lead | Affected lane | Its orchestrator | Immediately |
| Answer, updated evidence or missed deadline | Issue with the original ask | Other party, with `reply_to` | On discovery |
| Lane STATUS | Own lane | Lead | At operational launch and when the hour is due |

An exchange between reports needs only the directed comment. Do not send an extra STATUS or address one to yourself. At the next reporting deadline include the exchange link and outcome.

1. **Read.** Match boards and current recipients to the release and brief. Read full comments [by cursor](#choose-the-evidence) on your own issue, the issues you supervise and any issue carrying a request you still need answered. A lane includes its Lead issue. Check earlier open links even if a newer post advanced the cursor. On transfer pick up requests to the outgoing holder.
2. **Act and address.** Resolve what you own. For each action someone else must take, post a signed comment on **their** issue now. A lane asks on the Lead issue. The Lead directs each affected orchestrator on that lane’s issue, linking any shared ruling. Include the action, evidence, what can continue and when you need a result in UTC. Ask for the result on the same issue. A general STATUS or a private chat leaves that handoff incomplete.
3. **Reply and verify.** Answer on the issue where the request appeared, addressed to the requester, with `reply_to` set to the original comment ID. Give the decision or action and its evidence, or name the next actor and check time. Verify the posted comment and keep its link. The requester reads the answer there, acts within scope and reports the requested proof against the same exchange. Check the effect before closing. Match proof to the request. A fresh start receipt can prove delivery while the card still awaits review. If instructions change, add a linked comment so a cursor reader sees the change.
4. **Carry forward.** Before reporting a wait after a post or long task, reconcile each open decision against the latest replies and edits on the request and affected boards. Read from the last verified cursor, including replies that crossed your own update. Match by request, addressee and scope even if the reply lacks a link. Apply and acknowledge a matching answer this turn. If the read is incomplete, check the relevant tail or thread directly and report any remaining uncertainty. In your own STATUS when due and in any HANDOVER, keep unresolved links, next actor, deadline and per-issue cursors. Chase missed commitments on the existing exchange. If posting fails, verify whether it landed before retrying and flag any remaining delivery gap.

Act when you see a message. The hourly report catches missed work. GitHub does not guarantee a wake. If the deadline precedes the next wake, use the [urgent route](../run-contract.md#coordination-boards-and-check-ins) with the comment link and arrange a timely check. Respect pauses, slot limits and spending authority.

### Read the facts, never re-derive them

Every depth reads its facts from the same one command, at the depth's own scope, **for the role that is reading it**: `otto pulse [scope] --for <name> [--window <duration | d,d,d>] [--full] [--json]`, over output, flow, cause and effort at all five zooms — initiative, release, lane, project and card. `--for` names the viewer — `owner`, `chairman`, an initiative, release or lane lead, a project manager or `@login` — so the read is personal: a row whose open ask is the viewer's reads **`NEEDS YOU`** and every other row reads **`WAITING ON`** its own owner. `--window` takes one duration or a comma-separated list and defaults to `1h,3h,24h`, `--full` keeps every row the compact layout folds away, and `--json` emits the same document (`otto.pulse/2`) a parser reads. Each role page carries its own exact command.

A scope that could not be read shows `UNKNOWN`, and `GAPS` names what is missing. Report a gap once, to whoever can repair it, and again only when it changes. Never fill one with an estimate or paste the board instead. Full command reference: [Read the pulse](https://github.com/banodoco/otto/blob/main/docs/pulse.md).

### Steerable Motion managed check-in

The [review assignments](../../../pulse-reviews.toml) cover only Steerable Motion
and its Release 19 supervisor. Use current main with the pinned Otto. The lane
keeps its existing board run. Leave dispatch permits and wake schedules alone.

On the assigned lane host use the actual scheduled slot and session. A slot
looks like `slot:steerable-motion-orchestrator@YYYY-MM-DDTHH:MM:SSZ`.
Make the normal trusted reservation on the lane issue at the scheduled wake.
Otto checks the latest standalone `CLAIM orchestrator@<instance-id>` and
rejects one posted more than five minutes before the slot. A line embedded
in a STATUS cannot serve as that reservation. Never manufacture a claim or
slot. Check the sender at deployment and takeover.

```sh
role=steerable-motion-orchestrator
session=$(cat /var/lib/cloud/data/instance-id)
otto board sender --for "$role" --actor-session "$session" --json
otto pulse --for "$role" --managed "$slot" --actor-session "$session" --full
```

Work each handle this turn. Verify a worker's latest receipt, branch, live
holder and ledger before changing course. Preserve uncertain charges and
unpublished work. Take X and S handoffs in the authorized native-parent
wake. Keep independent work moving. On a worker block, reply on its plan
board to the exact comment ID and worker session with the evidence link.
An answer proves that communication happened. Verify recovery from product
or ledger evidence. For an unresolved decision outside your authority or a
second miss, send one targeted request to the [Release 19 Lead](https://github.com/banodoco/astrid-dev/issues/5140)
and track its reply. Reuse an existing open exchange.

Use [managed responses](https://github.com/banodoco/otto/blob/main/docs/pulse.md#managed-review-in-the-normal-check-in)
on the same slot. Use `fixed` with evidence, `follow` with an action and
deadline, or `explained` with a supported hold and recheck. For example,

```sh
otto pulse respond "$handle" follow --for "$role" --managed "$slot" --actor-session "$session" \
  --did "$action" --proof "$receipt" --expect "$outcome" --by "$deadline"
otto comms check-in --role "$role" --actor "$role" --actor-session "$session" \
  --slot "$slot" --run r18-steerable-motion --repo banodoco/astrid-dev --issue 4869 \
  --to release-19-lead --to-session i-0b14f04d43a20cdaf --state "$state" \
  --did "$did" --blocked "$blocked" --ack "$ack" --next "$next" --body-file "$body"
```

Use the real counts, evidence lines and cursors from [Show what moved](#show-what-moved).
Publish once. If using the normal [scheduled report](#show-what-moved) writer
instead of the command above, `boards.py post` now attaches the same staged
reviews. Use the exact same checkout, slot, session, role, recipient and
`--to-session` as above. Read the resulting raw GitHub comment and verify
`pulse-reviews-v1:` and the response count. A narrative alone leaves delivery
unverified. Never repeat an occupied slot. Reconcile an uncertain send before
another attempt.
For a definite sender refusal, keep staged work, include `pulse-sender: blocked`
on its own line in the existing authorized fallback STATUS and route the fault.
If the claim, host, assignment or read cannot be verified, continue ordinary
Pulse and board work, flag the gap and stop managed writes until reconciled.

The Release 19 Lead runs `otto pulse --for release-19-lead --reviews pending --full`
on its existing check-in. Inspect direct reports, unanswered blocks, delivery
gaps and overdue follow-ups. A shared bot post alone leaves holder verification
open. Read the underlying evidence and intervene on missed recovery.

### Act on what the pulse shows

This is the only home of these rules. They apply to Leads, orchestrators, managers and the Chairman. Bounded workers — a ChatGPT task chat included — do not read the pulse or post an `INTERVENTION`.

Keep the default windows: a narrower `--window` also hides older asks and interventions. For each line, use the first row that fits.

| The pulse shows | Do this |
| --- | --- |
| `NEEDS YOU` with an ask | Do it or answer it first. |
| `UNKNOWN`, `unread` or `acting: unknown`, or the command fails | Treat it as neither stalled nor healthy. Repair the read, or report it once as a `TOOL-FAULT`, and continue from your board. |
| An action that is still `due` | Someone is on it. Leave it alone. |
| `OBLIGATIONS`, or `MAYBE CONCERNING` naming a `hold-review`, or `LATE` on one you carry | The wait's holder [answers it with one `EXPLAINED:` line](#answer-a-hold-review) — a restatement, a new ETA or a fresh STATUS renews nothing. |
| `SILENT`, `DARK`, `JAMMED` or an open block, with `NO RECORDED ACTION` | If it is yours, [route the repair](#own-the-outcome-delegate-the-engineering) in this pass. An action you finish now needs no post; if the repair will outlast this pass, launch it, then post one `INTERVENTION`. |
| `LATE`, or `fix landed … still …`, for the first time | If it is yours, change what is being done or who does it, then replace the record. |
| The same after a replacement | Escalate one level. |
| `STALE WAIT` | Correct the record it names, **yourself and in this pass** — a one-line `plan.md` fix is a tiny records pull request the holder opens, never a request bounced to the owner. |
| Your own `expect` has newly expired without proof, even if the scope is moving | Change holder or method; on a second miss escalate. Only if the new action is launched, outlasts this pass, has a supported proof (`pr:`, `closed:`, or `card:`) and has no current intervention, post one `INTERVENTION` (one record per distinct action, full `owner/repo#N` for PRs, keep the 12h intervention deadline distinct from longer loop promises) and link it below `LOOP:`. Otherwise carry or replace the existing record. |
| A loud `BOTTLENECKS` line | It is advice, not a stall, and the scope above it may read `MOVING` — [act on the entry it names](#act-on-a-bottleneck) if the move is yours. |
| `MOVING`, `IDLE`, `QUIET`, `GATED`, `DRY` or `WORKED` | Post no `INTERVENTION`, unless the same row lists a loud `BOTTLENECKS` entry you own — then [act on that bottleneck](#act-on-a-bottleneck). Dispatch ready work as usual. |

**Fresh source.** Before telling another role or the owner that work is open, missing or unstarted, read it from freshly fetched `origin/main` or the GitHub API and cite the SHA. A local checkout is not proof.

**Correct a `STALE WAIT` in the same pass.** A `STALE WAIT` names the record — usually a project's `plan.md` — whose `**Waiting on:**` line still names a pull request that has already merged. The correction is one line inside the accountable holder's own authority: open the **tiny records pull request** that rewrites the line and treat its merge as the receipt. Bouncing a one-line record fix to the owner, or carrying it as an open loop, spends the owner's attention on an edit the reader already told you how to make, and the next read reports the same stale wait until it is fixed. Lead with what is still awaited and keep the wait word (`waits on`, `waiting on`, `merge of`, `review of`, `awaiting`, `until`, `after`, `pending`, `blocked on`) beside its reference: prose listing what has already landed between the word and the reference breaks the adjacency, and the live wait then reads as **no wait at all**.

**Whose stall it is.** A jammed or blocked scope belongs to its own holder. A silent or dark one belongs to the level above, because its holder is not there to act. The level above also takes a stall its holder has left unrecorded or late for a full check-in cycle. Anyone further up leaves it alone.

**Post** only after the action is launched. Name what you did in `do:`, the pull request or card that will prove it in `expect:`, and a `deadline:` within 12 hours. If another role must act, send the `REQUEST` first and put its id in `request:`. Address the record `to: all`, on the stalled scope's own board. If no pull request or card can prove it, post no `INTERVENTION`; carry a `LOOP:` line instead. [Format and command](https://github.com/banodoco/otto/blob/main/docs/pulse.md#stalls-and-what-is-being-done-about-them).

The only proof kinds an `expect:` names are `pr:<owner/repo#N>` (merged after the post), `closed:<owner/repo#N>` (closed without merging after the post and still closed — a merged or reopened pull request does not prove it) or `card:<project>/<card>` (started or landed after it, as a task event or a repository change shows; a board post does not count). Several are comma separated and all must happen. `ci:`, `placed:` and `tag:` are refused as unverified; a record naming one is refused at post time, and one that reached the board unchecked appears under `GAPS`.

**Replace** a record on the same board with the same `run:`, the first attempt's URL in `origin:`, and a different `do:` or `owner:`. Never edit one: an edited record reads as unknown.

**Escalate** with one `REQUEST` that links the record, sent one level up, or to the Chairman for machinery. Add a `LOOP:` line with `owner=` that role. The `LOOP:` line is what puts it under their `NEEDS YOU`; a `REQUEST` alone does not. They take over by replacing the record.

**Moved deadlines.** The original due time is never moved or replaced: it stays on record beside every later one ([fixed time](#own-the-outcome-delegate-the-engineering)). A new attempt's own deadline needs new evidence, a new holder or a new method. Setting a second one without any of them is a second miss: write `RE_STALLED` and escalate. Set `expect` after the holder's next wake, with time to do the work.

Never post another `INTERVENTION` to say one is still running or has worked. The pulse shows both.

#### Answer a hold review

A **`hold-review`** is the fourth record type, beside `LOOP:`, `resolved:` and `INTERVENTION`: the read raises one for a wait a report has carried for at least 12 hours, addresses it to the wait's holder, and keeps raising it until that holder explains it. Its one answer is an `EXPLAINED:` line inside a `STATUS`:

```text
EXPLAINED: <the id the read printed, verbatim> | reason=<why the wait stands, from a fresh source> | receipt=<full URL of the independent ruling or decision it rests on> | recheck=<UTC, later than this post and at most 24h after it>
```

- **The id is `hold-review:<run>:<board>#<N>:<topic>`.** Its second segment is the **run** — a lane's own `run:`, or the release's, not necessarily the release — and the parser matches it against the `run:` your own report carries, so an id naming any other run cannot verify. Take the whole id verbatim: a retyped topic or a reordered segment explains nothing.
- **Only these four fields, on one line, in this order**, in an unedited `STATUS` by the role the record names, on the board the id names. Anything else is dropped silently and the wait reads unexplained.
- **`recheck` is what re-arms the record**: later than the post, at most 24 hours after it, and ending `Z` or `+00:00`. A passed recheck reading `recheck due — verify the wait` is the mechanism working, not a fault.
- **`receipt` must be a post the parser accepts, and most are not.** It must be an unedited `DECISION`, `RULING` or `BLOCKED` earlier than your post, on the id's board, by a **different role** and a **different author**, and by a **non-bot** identity — every agent here posts as `…[bot]`, so only a human receipt can verify one. One line of its body must name the literal `<owner>/<repo>#<N>:<topic>` together with a hold word (`hold`, `held`, `blocked`, `wait`, `waiting`) and no negation (`no`, `not`, `never`, `lifted`, `cleared`, `resolved`, `proceed`, `release`); a later ruling on the same subject supersedes it.
- **An unverified line is worse than none.** It ranks above `open` and reads `verify the cited proof`, so a holder with no accepted receipt states the wait plainly in its report instead of posting the line.
- Repeating the same `receipt` with a later `recheck` is renewal without new proof and reads `renewed without new proof`. A new proof, holder or method is what quiets it.

**The wait itself ends with `resolved:` or with age, never with `EXPLAINED:`.** A hold stops being carried when a `resolved: <ref> <receipt-url>` line naming its topic is posted on that board by that run and by the wait's role, its `owner`, or `owner` ([closed-loop carry-over](#closed-loop-carry-over)) — or when its last report is over 24 hours old. An `EXPLAINED:` line only moves the record between `recheck` and `explained`.

**Retire an invalid intervention.** If the premise for a recorded intervention was wrong, the original human author in the same role or a human explicitly trusted as the workspace owner can post a separate `DECISION` on the same board and run. Use `to: all` and `reply_to: none`. Give the exact comment URL and the original set of scopes. The body has three lines.

```text
void-intervention: <full URL of the current intervention comment>
on: <original scopes>
reason: <why the premise was wrong>
```

Leave both posts unedited. A shared bot identity cannot authorize retirement. When carrying a record older than the read window, carry the retirement URL on its own `intervention:` line alongside the original. Check the next read. Retiring the exact record leaves any newer attempt, open loop, missed start or independent request in force. Only evidence from the work can establish recovery.

#### Own the outcome, delegate the engineering

When the pulse exposes a stall that is yours, you own the outcome until it recovers. The engineering goes to whoever can do it properly. Take the first row that fits; a reserved action or a [hold](otto:settings#owner-holds) overrides every other row for the part it covers.

| The repair | Route |
| --- | --- |
| A known, authorized management action with an existing procedure and immediate readback | Do it now. No Fix Manager. |
| A known, bounded engineering fix with a clear cause and proof | Dispatch it directly through [Iterate](iterate.md). |
| Unknown cause, repeated failure, uncertain ownership or a consequential choice of repair | Assign **one** bounded Fix Manager through the existing holder or dispatcher, never as a competing writer. Route `X` by default; `S` where a wrong call is expensive or crosses systems; `N` helpers for separate fact-finding; `plan_judgment` only for a genuinely consequential choice. |
| A new shared contract, coordinated deliveries or changed scope | Route it to the existing project, else propose one. Keep containment separate from that work. |
| Reserved authority, or a hold in the way | Send [its authority](otto:operating-contract#authority-and-permission) one specific decision with a recommendation and a safe default. |

**A Fix Manager is a bounded assignment, not a role.** It may commission read-only scouts, choose the lowest repair level that works, request an independent [sense check](sense-check.md), commission isolated implementation and verification, and return an exact candidate with adoption targets, rollback and the recovery readback. It must not take lane custody, create a competing dispatcher, edit the live supervising machinery, controller, scheduler or credentials, approve its own work or declare the originating obligation closed.

1. **Show it is being worked on.** The assigning holder posts one `INTERVENTION` naming the assignment in `do:`, with the proof in `expect:`, a `deadline:` and the launch `receipt:`, so the pulse reads `ACTING` and nobody starts a second one. Where no `pr:`, `closed:` or `card:` can prove it, carry the same facts on a `LOOP:` line instead.
2. **Investigate, then act or sense-check.** Bounded route `N` scouts gather context. Where the cause and minimal fix are clear and inside the assignment, implement and prove it. Where the fix is consequential, risky or crosses systems, sense-check it before building.
3. **Send shared causes home.** If the root cause is Otto core, shared machinery or fleet infrastructure outside the assignment, return any safe local containment and raise a `TOOL-FAULT` or `REQUEST` to the Chairman, or bring the owner what is theirs, with the evidence and any tested candidate, so it is fixed at source and not stranded in one lane.
4. **Hand back and be acknowledged.** The Fix Manager ends with one handback, `stage: handed-back` or `stage: escalated`, which the assigning holder acknowledges (`ack=` or `ACK`). For `handed-back` it carries out the authorized adoption; for `escalated` it follows the routed request. Either way the obligation stays open until the recovery readback is real.
5. **Work inside a fixed time.** The assignment's deadline is set when it is assigned: the `INTERVENTION`'s `deadline:`, or, on a `LOOP:`-only assignment, the UTC time in that line's `expect=`. It is never moved. A timeout or inconclusive return is a miss: the first changes holder or approach, and that next attempt gets its own deadline; the second moves custody one level up through [hand over](otto:workstreams/hand-over). Keep the original due time on record beside each later one — the first `INTERVENTION`, which its replacement links in `origin:`, or an `original_due=<UTC>` field on the `LOOP:` line.

**Report by stage.** This is the only home of the Fix Manager's `stage:` vocabulary. It is progress on one bounded assignment, never a project status: those stay in `otto/core/lifecycle.py` and no `stage:` value is one. Each Fix Manager `STATUS` names its assignment and carries one `stage:` line. When an `INTERVENTION` exists, name it with `intervention: <comment URL>`. Otherwise never invent one: write `assignment: <repo#N> | deadline=<UTC>`, with the originating `LOOP:` line's ref and the assignment's fixed deadline. Do not start that line with `LOOP:`, which would open a ledger of the Fix Manager's own.

- `stage: investigating` — working hypothesis and repair level (one-off repair, scoped bugfix, rule or machinery fix, or project or owner gate), posted at intake so readers see it is being worked and what is thought wrong.
- `stage: attempting` — the exact repair, pull request or command in progress, with its receipt.
- `stage: validated` — the targeted proof passed on the candidate. This is not recovery.
- `stage: handed-back` — receipt, adoption targets, rollback and the exact machine readback that will prove recovery.
- `stage: escalated` — the other handback, used instead of `handed-back` when the cause is systemic or out of scope: who it was routed to, with the evidence and any safe containment. It is not a step every assignment passes through after `validated`.

**Closure.** `WORKED` is derived, never supplied by the Fix Manager: the required proof is met **and** the original stall is gone on a real machine readback. The **current accountable holder** verifies it: the assigning holder, or, after a confirmed custody transfer, the holder that received custody. A former holder hands over its evidence and has no authority to settle. An acknowledgement, a revised deadline, `stage: validated` or unrelated progress is never recovery.

### Act on a bottleneck

Movement can hide the one thing everything queues behind, so the read carries a
`BOTTLENECKS` section beside the verdict: a lane can merge all day and still have
every card waiting on one head. Each entry is advice, **not** a stall — no entry
makes a scope stalled, and the scope above one may read `MOVING` — and each has
one id, `<kind>:<subject>`, the same at every zoom: `CARD` and `SERIAL` computed
at project zoom, `READY` and `REVIEW` at lane zoom, `BASE` and `GATE` at release
zoom. Act only on a **loud** entry at **your own** zoom; a quiet one says why it
is held back and asks for nothing.

Read the move the line names, then take the first of these that fits:

- **Act, in this pass.** If the head, the review queue or the base is yours, make
  the move — staff or split a `CARD`, reorder or overlap a `SERIAL`, add takers or
  find the gate behind a `READY`, review or delegate a `REVIEW`. If the fix
  outlasts this pass, launch it and post **one** `INTERVENTION` whose `stall:`
  names the exact entry — `stall: bottleneck card:task:interoperable-packs/PK-15`
  — with `on:` naming the scope the entry belongs to, the proof in `expect:` and a
  `deadline:` inside 12 hours. A `bottleneck` record is judged against that entry
  alone — present while the read lists that id, cleared once it stops listing it,
  unread when the bottleneck could not be computed — so it holds **while the scope
  reads `MOVING`**. That is the one exception to posting no intervention on a
  moving scope, and it is only for an entry the read itself calls loud by name.
- **Declare the order, if it is intentional.** A single-writer phase is a
  decision, not a fault: write `**Serial:** <head-id> — <reason>` in the plan's
  own `plan.md`, naming one head with a nonempty reason. It retires when that head
  closes and shows at project zoom as a quiet entry rather than an alarm. Never
  use it to mute an unrelated fan-out, another kind, or work you have simply not
  started.
- **Escalate a `GATE` or a `BASE`.** A `BASE` is a red base with the pull requests
  behind it: repair the base first, and read `also red on base` as where a failure
  was seen and never whose it is — head CI is not merge eligibility. A `GATE` is
  two or more lanes' latest check-ins naming one `gate:` key: the key is an
  **advisory correlation, not a proven cause**, so route it to whoever owns the
  shared prerequisite — a shared gate across N lanes points at one owner, instead
  of editing one lane; if the prerequisite is yours, publish it as a `gate:` line
  in your own check-in.

Whichever you take, cite the entry's id, so the next read can tell your move apart
from someone else's. [Entry kinds and thresholds](https://github.com/banodoco/otto/blob/main/docs/pulse.md#moving-but-bottlenecked).

### Closed-loop carry-over

Every unblock you launched is **your loop to carry until an artifact proves it closed** — the carry-over is the closed-loop record, and `LAST` is where it lives. Replace the bare `moved` / `flat` / `worse` verdict with one `LOOP:` line per open loop, under the same stable key [Show what moved](#show-what-moved) uses. If the loop has an `INTERVENTION`, add the second line:

```text
LOOP: <repo#N> | VERIFIED_MOVING|PENDING|RE_STALLED | owner=<role> | receipt=<url> | expect=<artifact>@<UTC>
intervention: <full comment URL of the newest attempt>
```

Start each on its own line, with no bullet or label before it, or the pulse cannot read it. The `intervention:` line keeps a record older than 24 hours in view, so never repost one to keep it visible.

- **`<repo#N>`** — the card, pull request or blocker the loop was opened against.
- **state** — `PENDING` (launched, and someone must still act), `VERIFIED_MOVING` (a raw artifact shows real movement, with **no unfulfilled external ask**) or `RE_STALLED` (an `expect` was missed).
- **`owner`** — the role that must act, even when it is not you.
- **`receipt`** — the artifact that proves the current state, never a nudge.
- **`expect`** — the **one artifact** whose existence closes the loop, and the UTC time it is due.

**`PENDING` while another actor still has to act.** A Lead, the Chairman, the owner or a named reviewer who must merge a green pull request, answer a question or approve a record is an **unfulfilled external ask**, so the loop stays `PENDING` until their action lands. `VERIFIED_MOVING` is reserved for work **actively progressing with nothing outstanding outside yourself** — the pull request is moving through review, the card is being built, the check is running — and it is not an optimistic word for "a merged pull request is waiting on someone". The distinction is mechanical, not a matter of degree: `otto/pulse_events.py` keeps exactly `PENDING` and `RE_STALLED` in its open set, so a loop written `VERIFIED_MOVING` **stops being an ask**.

**The four closed-loop rules.**

1. **The launcher carries the loop.** The role that launched the unblock carries it **even when someone else must act** — a loop is never handed off by naming a different holder in `owner`. Only a confirmed custody transfer moves it, and then the new holder carries it.
2. **Only the `expect` artifact closes it.** Partial movement stays `PENDING` with a **new** `expect`; a nudge, a re-ping or a promise is **never** a receipt and never closes a loop.
3. **First missed `expect` → change holder or mechanism. Second missed `expect` → escalate one level.** A third nudge on the same loop is never the answer; the state becomes `RE_STALLED` and the change or the escalation is recorded in the same line.
4. **Omitting an open loop from a ledger you repost counts as `DROPPED`.** A loop you opened and left out of the next full ledger is read as abandoned, not as closed — an unreported loop is a finding against you, and the reader counts loops from the lines, never from the prose.

**Repost cadence.** Repost the **full** `LOOP:` ledger — every open loop in one post, with a `resolved:` line for each one closed — **when a loop changes or comes due, and at least every 12 hours while any loop is open**. A `STATUS` that carries `LOOP:` lines is your whole ledger for that run on that board; a `STATUS` that carries none (an hourly heartbeat, a check-in with nothing to add) leaves the ledger as last posted: it neither closes a loop nor reads as dropping one, each loop keeps its first due time, and an overdue loop stays loud as `LATE` on every read. Pulse reads ledgers up to 24 hours old, so reposting at least every 12 hours means one missed slot never lets a live loop fall out of the read.

**Closing a loop: write the `resolved:` line.** A loop lives in its `LOOP:` line, so a loop whose work is done and which is then dropped from the next ledger you post is indistinguishable from one you walked away from. Close it explicitly, on its own line in the same post, with no bullet or label before it: `resolved: <repo#N>`. `otto/pulse_events.py` reads that line with `^\W{0,4}resolved:\s*(.+)$`, case-insensitively, taking the ref up to the first `|` exactly as it does on a `LOOP:` line, and canonicalises the ref it captures exactly as it canonicalises a `LOOP:` ref, so the spelling matters:

- **Write the ref exactly as the `LOOP:` line carried it.** A loop opened against a topic keeps the topic: `resolved: my-org/app#41:deploy` closes `LOOP: my-org/app#41:deploy`, while `resolved: my-org/app#41` closes nothing, because the two refs canonicalise to different keys.
- **Write it full enough to canonicalise back.** A bare `app#41` resolves to the one declared repository so named; where more than one could match, name the repository yourself (`my-org/app#41`).
- **Keep the full ref, including spaces.** The first `|` ends the ref, just as on a `LOOP:` line. For `LOOP: my-org/app#41:ship today | …`, write `resolved: my-org/app#41:ship today | verified`. A final receipt URL separated by whitespace is also allowed. Other prose before the first `|` becomes part of the ref and can leave the loop open.

**What the parser does is not authoritative closure.** Pulse clears the ref for every ledger on a `resolved:` line that no confirmed custody transfer has outdated, checking no proof; once the board shows a handover the successor acknowledged, only the holder of record's line (role, session and generation together) clears it, and a former holder's or a stale session's is only a request to verify. A loop cleared this way stops being an ask and is no longer reported when a later ledger omits it. Without the line, a `STATUS` that carries a new `LOOP:` ledger and leaves an open loop out of it reads `loop DROPPED: <role> left N unresolved out of its ledger: …` in `GAPS`, unless the pull request the loop named has since merged and its `expect` asked for nothing past that merge. A `STATUS` carrying no `LOOP:` line at all is not read as a ledger: it closes nothing, and the loop stays open as an ask. The line is only a request for verification: closure is the **current accountable holder's**, under [the closure rule](#own-the-outcome-delegate-the-engineering) — it checks the `expect` artifact itself, a former holder's `resolved:` after custody has moved is only a request for it to check, and if the artifact is not there it carries the `LOOP:` line again. As the current accountable holder, write `resolved:` whenever you drop a line whose artifact you have verified.

**Spam control.** An open loop does not make an unchanged pulse speak: post the ledger only on the [repost cadence](#closed-loop-carry-over) — when a loop changes or comes due, and at least every 12 hours while any loop is open. With **zero** open loops **and** nothing changed, post nothing.

### Choose the evidence

Read the governing release and brief before acting. Run from astrid-dev main with the pinned Otto environment. In this table, prefix `task` and `release` with `python3 scripts/astrid_dev.py`. Use the actual release number and the root-relative brief path. `task --help` and `release --help` list the commands.

| Question | What to read | What to do with it |
| --- | --- | --- |
| What is moving, gated and why? | `otto pulse [scope] --for <name>` at your own zoom ([read the facts](#read-the-facts-never-re-derive-them)) | The first read of every check-in: [act on what it shows](#act-on-what-the-pulse-shows) before anything else, then fold it into your report. Default windows `1h,3h,24h`; `--full` keeps every folded row, `--json` the machine document. |
| Who owns this work? | `python3 scripts/boards.py roster <N>` and the current brief | Verify assignments, host and dispatcher board against Roles. |
| What did they actually say? | `python3 agent/shared/run-contract/inbox.py banodoco/astrid-dev <issue> --after <comment-id>` per board | Full comments, including task posts. Start with the complete previous cursor line. Replace only IDs that advanced. Keep unchanged boards, including the Lead board, even on an empty read. Record `cursor: #9200=90 #4341=80` with actual IDs. |
| Which cards moved in my lane? | `task pulse --release <N> --hours 1` for dispatcher lanes, adding `--lane <brief>` to narrow it | Report each lane’s distinct cards. Window totals count events. The default window is three hours. A single-lane view cannot establish release totals. |
| Is the queue moving now? | `task flow --release <N> --lane <brief>` | Inspect live holders, READY depth, spare capacity, last start and acceptance. Timing statistics default to 24 h. Omit the lane for account context. Verify the brief belongs to this release. |
| Which card needs me? | `task ready <plan>` and `task ready <plan> --held` for an active plan | Check dependencies, review rows, holders and the exact post requiring a response. Reconcile with actual receipts before changing custody. |
| No dispatcher? | [Manager supervision](../../roles/orchestrator/supervise-check-in.md), plan boards, task rows, PRs and CI | Account for manager-led plans separately. They do not appear in release pulse. Count verified starts and acceptances on their boards. Report missing evidence as unknown. |

Use only the tools for your role and mode. On an ordinary wake, read the current grant and continue. Never replay a RESUME, set up a second timer or issue a claim because a report shows an inactive queue. For a manager lane skip lane pulse and flow. If the owner asks a direct question, answer it in the requesting conversation.

**Posting.** Follow the [board rules](../run-contract.md#coordination-boards-and-check-ins). For a non-plan board with saved identity, check `python3 scripts/boards.py --as <your-mailbox> whoami` and use the same `--as` for posts (or set `ASTRID_BOARD_IDENTITY` for this session). Use [the scheduled report procedure](#show-what-moved) for check-ins. Preview an ordinary milestone with `python3 scripts/boards.py post --board <lane-issue> --to <lead> --type STATUS --file <body> --dry-run`. Resolve preview warnings about missing counts or cursors. Verify the destination, header, [flags](flags.md#counts) and each numeric cursor yourself before posting once under authority. For an escalation change the board to the Lead issue and use the applicable type. For a directed message set `--to <mailbox>` and the verified `--to-session <id>` when known. For replies keep the original issue number and include `--reply-to <comment-id>`. Remove `--dry-run` to send. Verify the returned ID on the issue. The optional `boards.py inbox --all --peek` shows previews only. Without `--peek` it advances saved cursors even for filtered posts.
**The body is a file, never a shell string.** Write the post with the Write tool and pass it by path (`--file <path>`, or `gh issue comment --body-file <path>`); never build it with a heredoc or `$(cat <<'EOF' …)`, which mangles the canonical header and the numeric cursors your reader depends on. Address a role by its mailbox token in `to:` and `to_session:` — `release-19-lead`, `fixes-orchestrator` — never a raw `session_*` id and never a retired holder. Post `CLAIM` and `STATUS` on your own board, and `type: RULING` only on the board whose decision you own ([board rules](../run-contract.md#coordination-boards-and-check-ins)).

### Show what moved

For a scheduled Lead, lane or Qualifier report, separate **did the process run** from **what changed for the next person**. Check the scheduled slot, actual holder, branch, newest exit and the previous promise. If observations are missing, say unknown. Record a legitimate wait with its owner, remaining condition, first due time and next check. Keep unrelated work moving. Raise a material failure immediately on its owning issue, even if a routine report fails validation.

Before promising a dispatcher start, run `python3 scripts/boards.py preflight <plan> <card> [<card> ...]` with the cards you intend to run together. It shows the paths and tests derived from the records and flags shared files for a single writer. On the receiving host add `--checkout owner/repo@<40-character-base-sha>=<local-root>` for each repository to verify HEAD and committed test paths. An untracked file cannot satisfy this check. For a missing file, distinguish a new test owed by this card from a stale selector or missing dependency.

`CHECK` means inspect the named gap or explicit grant. Even `INPUTS` still needs the actual permit, dependencies, base, test collection, capacity and a single free holder verified on the receiving host. No tests run during preflight. It grants no authority.

On a non-plan board use your own saved identity. Supply the body below as a file, with your actual facts, existing summary and required flags and cursors. Keep the narrative within the board's line budget. Leave the machine line to the writer.

```text
subagents: 0
RIGHT: 55/LS-16 has selectors. Zero starts verified.
WRONG: The record yields no paths. The holder must verify its explicit grant.
NOW: Check admission on the intended base and preserve unrelated work.
LAST: 8098232335 | flat | The records merge alone left the start unresolved.
did-ref: 55/LS-16 diagnosed https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8098232335
ask: Generation Speed to verify permitted paths
LOOP: 55/LS-16 | PENDING | owner=generation-speed-orchestrator | receipt=https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8098232335 | expect=worker pickup on approved base@2026-12-26T17:26Z
intervention: https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8098232335
```

`python3 scripts/boards.py post --as <mailbox> --board <own-issue> --to <recipient> --type STATUS --slot <role@scheduled-UTC> --state blocked --next <UTC> --ack <comment-id> --file <body> --dry-run`

Use `ok`, `blocked`, `failed` or `idle`. Give a real next UTC instant, or `none` at the end. Use comma-separated numeric acknowledgements or omit `--ack`. Include the actual `subagents` count and each delegated result when applicable. Retain the lane's `acted on:`, `flags:` and full `cursor:` lines. For a brief requiring silent Fast Pulses add `--pulse`. An unchanged pulse returns the line for its usual relay without a board post. Keep mandatory reports on their existing schedule.

1. Supply a `did-ref: <task> <stage> <https-url>` for each new result. The writer derives `did`. A diagnosis (`diagnosed`) or admission check (`ready`) has its own stage. Use `started` for worker pickup, `implemented` for changed code, `tested` for the required proof on that commit, `accepted` for the authoritative verdict, `integrated` for a merged landing on the intended target, `closed` for a pull request closed **without** merging on the intended target — an unmerged closure is `closed`, never `integrated` — and `shipped` for a served build with the required user journey. Check for later failures. Count starts and acceptances separately. A link makes a claim inspectable. Open it before relying on it.
2. Use one `gate: owner/repo#number` per blocking PR or `ask: <condition>` for another blocker. Carry each intervention under a stable `LOOP:` key. Use `PENDING`, `VERIFIED_MOVING` with fresh downstream proof or `RE_STALLED`. When changing a deadline, carry `revised: <key> <first-UTC-deadline> <reason>` on every subsequent open report. At closure replace the loop with `resolved: <key> <https-url>` and the matching new `did-ref` for that key. Add the `intervention: <comment URL>` line below a loop that has one, so a record older than the read stays in view ([closed-loop carry-over](#closed-loop-carry-over)). A first actionable miss changes the method or holder within authority. A second goes up one level with a decision the recipient can make. Keep following the result. Escalate immediate machinery failures through the existing route.
3. Preview checks format locally. For a carried issue verify that your saved run matches the issue's original header even after a release move. Preserve that header. Remove `--dry-run` to check history and send once through the configured Otto board poster and shared operation store. Verify the returned URL and the reader's parsed line, including numeric counts and minute-precision `next`. Reuse the scheduled slot across retries and handovers. Reconcile a conflict or uncertain send before retrying. Report missing custody to the operator. Keep worker milestones and urgent messages on their ordinary routes.

### Verify the level below

Start with `python3 scripts/boards.py health <release> --only delivery,progress,quiet`. For each due slot open the original promise, then look for the next scheduled report on that board and run. A delayed reply for an older slot can arrive after the deadline. The report must cover the due slot or a later one. Verify silent pulses, pauses, duty changes and unreadable posts against the original scheduler before treating silence as a missed wake. Use the mailbox writer above. Put copies in the body and keep `cc` out of the header.

When several lanes go quiet together, assign one operator to trace the earliest shared gap through the running revision, scheduler poll, queue decision, current holder and board receipt. Check active work and reconcile uncertain delivery before any retry. Verify one recovery end to end on existing capacity, then check the other missed duties. At the next level, independently open that receipt and the corresponding task result. A recorded wake establishes contact. Count progress using the actual evidence below.

Verify where each handoff went. Run `python3 scripts/boards.py health <release> --only routing` and compare cited comments with the active issue, its opening run and the recipient's current session. A STATUS is a clue. Verify the holder independently. Open archives can still take comments. Keep their history available and use the active board for new work. For a single ordinary reply to a different declared run, use `post --board <issue> --board-run <declared-run>` with the verified `--to` and `--to-session`. The live send checks the declaration and preserves the saved identity. Scheduled reports use their own run.

At an already scheduled review, use the assigned independent reviewer and two passes. Preserve each release's timing, scope and holds.

1. **Start from raw facts.** Inventory the complete assigned list including quiet plans. Before opening previous reviews, write down expected next step, observed result and oldest dependency. Use the actual tasks, branch tips, proof runs and exits. `python3 scripts/boards.py health <release> --only handoffs,no-output` highlights stopped or aging worker handoffs and output gaps. Check missing holders and older history at source. An empty sample cannot establish health.
2. **Compare the claims.** Now open the prior log and rulings. Run `python3 scripts/boards.py health <release> --only progress,gates,sample`. Use `--json` for all findings. Verify the oldest actionable miss, the dependency holding up the most work and one randomly drawn success. If no claim is readable, draw from the underlying completions. Follow each one step downstream. The board sample covers three days on discovered open issues. Confirm old commitments, valid waits and moved boards directly. A merged prerequisite makes the next action due.

| Reviewer | Independent test and response |
| --- | --- |
| Lane orchestrator at each wake | Match reservations to pickup, latest worker exit, actual changes, proof and acceptance. Recover existing work or correct the first failing dispatch input. |
| Release Lead | Recount distinct starts, acceptances and integrations per lane. Inspect spare capacity and one quiet plan. Rehearse the intended final state. On the proposed tree run `python3 scripts/boards.py health <release> --only intake` to compare carried work with the local claim and task readers. Verify the live board and holder independently. Resolve ordering and check that the receiving lane advanced. |
| Initiative Lead | Reconcile releases, exceptions and orphaned plans. Retest a shared fix in another affected lane. Give the common defect one owner and a regression check. |
| Chairman | Trace a normal wake and a competing trigger to one holder, one terminal outcome and a readable report. Verify a missed promise reached the right role and changed the downstream result. Keep portfolio records in their own log. |

For a Dev Deep Dive, record once in [the Dev log](https://github.com/banodoco/astrid-dev/issues/5709) with `python3 scripts/boards.py post --as <mailbox> --board 5709 --to all --type DEEP --slot <role@scheduled-UTC> --file <review> --dry-run`. Use five nonempty fields in order within ten lines. Give `window:` with coverage, `pattern:` with the recurring cause, `evidence:` with raw links, sample and last intervention's effect, `change made:` with the correction and `escalation:` with owner, expected proof and deadline or none. Verify the destination and post once. Send necessary actions to their own boards with the log link.

After two windows compare due, on-time, actionable overdue and valid waits against original deadlines. Report oldest actionable age, eligibility to pickup, passing proof to integration and whether the same cause returned. Separate reporting accuracy from delivery. If reports improved but work still waits, change the intervention.

### Schedule and resume

The scheduler holds a pointer, never content. Each depth a role runs has its own scheduled pointer at its own cadence; a deeper depth is never a clause in a shallower prompt. Each scheduled prompt is exactly one line, with the depth, sign-off, applicable section and file path filled in:

```text
<Hourly|Zoom-out|Deep> check-in as <sign-off>: follow agent/shared/workstreams/check-in.md and the <Check-ins section or Run start> of <file path> on banodoco/astrid-dev main.
```

Use the master document’s named depths, including any release-specific review in place of a default. When changing hosts translate the UTC slots, check which required helpers are available, and surface gaps without changing the approved route. Set cadence, end condition and additions in the master document's Check-ins table or plan Run start line. At the plan level, customise the manager's check-in with the one line in `inputs.md` Run start. On another machine, follow the launch line to the master document (scope, order, rulings and Check-ins), then the board's last own STATUS (`cursor:`), and the outgoing session's HANDOVER if it posted one, then the plans' `tasks.md`; recreate the scheduled check-ins from these pointers. Verify the replacement in the [role’s authoritative record](take-a-role.md#find-your-role). The Lead records a lane transfer. Never copy scheduler state between machines or claim a recurring check-in is live before a test wake actually fires.

### Switch from transfer to operations

An appointed holder receiving the owner’s personal launch starts or reuses the authorized session check-in immediately, even if worker admission is blocked. Until clearance, check the Lead issue, advance independent work and verify the outstanding change. Report there if the lane board has yet to open. Respect explicit scheduling stops. Preparation alone grants no timer. Never extend an expired transfer grant.

In the receiving thread, **list schedules again**. Match target, enabled state, interval, next fire and stops. Retire a remaining transfer reminder once its replacement is verified and check for duplicates. On failure preserve authorized coverage within its expiry and report the gap. Reuse supervision at activation. Preserve the existing dispatcher.

For a new **or reused** job post initial **STATUS** immediately, even while admission is held. Give the ID, target, cadence, next wake, actual stop conditions, flags and cursors. Verify the first actual fire when due.

### Host setup and proof

Use the actual host's session-scoped scheduler, one pointer per depth. The versions below are the tested reference setup; upgrade them deliberately, not by copying another machine's state.

#### Codex app

At authorized launch, check this thread for an existing [heartbeat](codex-app.md#hourly-automation). Reuse it or create one with the pointer above at the brief’s cadence. Record its identifier, next wake and stop condition in the first STATUS. Verify an actual firing, then cancel at the end condition. If unavailable, follow [waking and urgency](../run-contract.md#coordination-boards-and-check-ins). Keep worker timers off during a pause.

This wakes the orchestrator. A [dispatcher pass](../../../docs/task-dispatch.md#parent-check-every-30-minutes) exits after one batch. Separately verify the authorized worker host's schedule, last run and receipts. Neither a heartbeat nor a successful manual preview proves batch scheduling.

#### Oh My Pi

On macOS or Linux with [Bun](https://bun.sh/), install OMP and the scheduler, then check the plugin:

```sh
bun install -g @oh-my-pi/pi-coding-agent@17.4.0
omp plugin install npm:@jl1990/pi-scheduler@0.8.0
omp plugin doctor
```

Start a new OMP session, or run `/reload` in an existing one. Use a six-field cron expression for an exact local-time minute, or an interval when the minute does not matter:

```text
/schedule prompt cron 0 0 52 * * * :: <one-line pointer>
/schedule prompt every 1h :: <one-line pointer>
```

The default scope is `session`. Use the `schedule_task` tool's `cwd` or `global` scope only when sharing is intentional. `/schedules`, `/schedules history` and `/schedule-cancel <id>` manage the tasks. Prove the wake with `/schedule notify once 1m :: Scheduler proof for <sign-off>` and observe it before relying on recurrence. Keep a scheduler-enabled OMP process running; overdue one-shot/interval tasks run on restart and cron catch-up is bounded. State defaults to `~/.pi/agent/state/scheduler/tasks.json`; recreate it from the master document on another machine rather than copying it. See the [scheduler contract](https://github.com/jl1990/pi-scheduler#readme).

#### Claude Code

Install or update Claude Code, then verify it; `/loop` is bundled and needs no plugin:

```sh
curl -fsSL https://claude.ai/install.sh | bash
claude --version
```

Inside the Claude Code session, use `/loop` for an ordinary interval:

```text
/loop 1h <one-line pointer>
```

For an exact minute, ask Claude to use `CronCreate` with recurring five-field cron `52 * * * *` and the one-line pointer. Ask Claude to list or cancel its session tasks. Prove the wake with `in 1 minute, confirm the scheduler for <sign-off>` and observe it. Claude Code fires tasks only while the session is running and idle, does not catch up missed fires, jitters recurring tasks, and expires recurring tasks after 30 days in the current contract. Resume restores eligible `CronCreate` tasks, but rerun a self-paced `/loop` after resume; never assume restoration means a missed run happened. See the current [scheduled-task contract](https://code.claude.com/docs/en/scheduled-tasks), including version-specific limits.

In a Claude Code **cloud** session, `/loop` and `CronCreate` die with the container. Use a server-side scheduled task bound to the session instead, which wakes it even after a reclaim, and keep it busy between wakes: [run in a Claude Code cloud session](run-in-claude-code-cloud.md#wake-and-stay-awake).

### Lane cadence

When Roles says `- **Programmatic dispatch:** on`, schedule the [orchestrator check-in](../../roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) at the brief’s cadence (default 30 minutes, 15 minutes when explicitly authorized). A shared orchestrator uses one pointer to the briefs and keeps separate board cursors and STATUS posts per lane. The [programmatic dispatcher](../../../docs/task-dispatch.md) runs as a command on the brief’s own schedule. Leave chat deployment off.

In a lane run by a chat dispatcher, its orchestrator and dispatcher each check in **every 30 minutes at their own two minutes**, set in the release's lane slots, busy or not (owner, 7 Dec 2026).
- **Order:** the orchestrator's slot is 5 minutes before its dispatcher's, so its answers are on the board when the dispatcher acts.
- **No collisions:** no two roles share a minute, so their Chrome and GitHub use never coincide.
- **Scheduling:**
  - A Claude Code session can use `/loop` or `CronCreate` for sub-hour schedules; request `<a>,<b> * * * *` for its two minutes. Recurring tasks can be jittered, so verify actual fires before claiming collision-free slots; if the host cannot preserve them, use a verified alternative or name the manual receiver.
  - A Codex-app dispatcher sets its automation to its two minutes (`BYMINUTE=<a>,<b>`).
  - An Antigravity dispatcher sets one scheduled task with cron `<a>,<b> * * * *`.
  - Nothing checks in between its two minutes: a heartbeat every 10 minutes lands on other roles' minutes and shares their Chrome. A dispatcher uses the browser only within its own tick, in its own tabs (owner, 8 Dec 2026). The tick is the one the host fired for its slot, even when it starts late: Antigravity starts ticks up to about 10 minutes after their minute. A late tick still delivers and starts everything due, and then stops. It never waits for a later window.
- **Each STATUS** names its `slot: :MM/:MM`.
- **Wake:** a message sent to the session (`send_message`, the Lead or owner in chat) still wakes it at once.

### Hourly

[Coordinate on GitHub](#coordinate-on-github) first. Send each instruction and answer before summarizing the hour.

**Release Lead.** [Run a Lead check-in](../../roles/leader/run-a-lead-check-in.md) now. Trace missing progress, act, verify and report once. During a paused transfer follow [the transfer check](../../roles/leader/take-over-as-lead.md#during-the-transfer) instead. Use the shared board and validation steps below for the same check-in.

For a dispatcher lane, [supervise at every wake](../../roles/orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane). Run the hourly steps once when due, including just one lane STATUS. Use the same wake path even at a faster cadence.

Pull main, re-read your master document, [choose the evidence](#choose-the-evidence), verify each REQUEST, BLOCKED, TOOL-FAULT and QUESTION has an answer and check the effect of earlier actions. Post a [STATUS](../run-contract.md#coordination-boards-and-check-ins) on your own board: a shell-capable recorded manager filing on its plan board uses `submit status` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); a Lead, lane orchestrator or Qualifier posting to its own non-plan board follows the existing board procedure. ChatGPT workers post their milestone documents directly and set no check-in. Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

- Orchestrator with a [dispatcher](../../roles/orchestrator/orchestrate-dispatcher-lane.md) or [plan managers](../../roles/orchestrator/supervise-check-in.md)
- [Manager](../../roles/manager.md#the-answer), including its [ChatGPT loop](../../roles/manager/chatgpt-chats.md#every-hour)
- [Qualifier](release-qualification.md)

### Depths

| Depth | Default | Procedure |
| --- | --- | --- |
| Hourly | All roles, 60 min, faster only as the role's Check-ins set it ([lane cadence](#lane-cadence)) | Shared loop and role links above |
| Zoom-out | Lead, 6 h above the threshold | [Zoom-out](../../roles/leader/zoom-out.md); an orchestrator runs it over its own lane when its Zoom-out row has a cadence, not `off` |
| Deep | Lead, 24 h | [Adherence deep audit](../../roles/leader/adherence.md#steps), also on the occasions named there |

## Completion

The role has acted, verified the comments that others need, carried open requests forward, and recorded cursors and flags; its scheduler contains only the pointer and can be recreated from the master document.
