---
parent: otto:workstreams/coordination
description: For the creator. Start a session for someone else, prepare its brief and verify delivery. A named recipient opens their role. Use Take a role to resolve an assignment.
skill: true
---

# Start a session

## When to use

**No assignment and no specific setup request?** [Ask whether to work in Astrid Dev and which role to take](take-a-role.md#no-assignment-yet). Stop before setup.

**Creating a session for someone else?** You own setup and confirmation. Check who is authorized to deliver the launch before creating anything. You keep your own role.

**Already in the session being started?** Open **Taking this role** in the named role with your brief. For an unclear or changing assignment, [accept or continue an assignment](take-a-role.md#accept-or-continue-an-assignment). Skip the setup steps below.

### Choose the first message

**Planning assignment?** Give the [Planner](../../roles/planner.md#taking-this-role) the user’s scope, decision records, expected result and receiver. On replacement include the outstanding decisions. Finish with the planning handoff. No check-in, activation or operational launch applies.

**Writing a message for someone else?** Draft it and stop before acting as the recipient. Even when the draft says “set a reminder now”, the destination chat must do that after delivery. A reminder on your thread cannot wake another chat. Reconcile records you were asked to update in your own role.

**Before handing over, assume the first gate stays closed for an hour.** Read only the text the recipient will get. Can they answer both questions?

1. **What can I move now?** Check the first real task against main, ownership, holds and the serving controller. Resolve what you own first. If dispatch cannot run, assign the [handover](#give-the-handover-an-owner) now. Give the recipient one useful action within their authority, who owns the remaining decision and the evidence that will clear it. Keep unrelated work moving.
2. **What wakes me to follow through?** Put coverage before any “once cleared” instructions. Give a transfer reminder its deadline and fallback. For a personal launch [start supervision](check-in.md#switch-from-transfer-to-operations) even if records lag. Verify worker scheduling separately after clearance. A one-time assessment ends in a reply.

**Who can record this appointment?** For an owner-selected successor, [name the record writer](take-a-role.md#own-the-handover) and grant the necessary records work in the draft. The incoming Lead can carry the owner’s appointment through a checked PR. The Lead records each lane. Verify the destination ID from the host or a confirmed thread link. A role title alone cannot identify the session.

After delivery require the first action and scheduler receipt or a named fallback. The receiving agent verifies delivery at its first wake. Its supervising agent checks the receipt on its next review. Leave the owner out of routine monitoring. If the recipient went idle without a reminder, post the recovery instruction on its issue and have the authorized sender wake that thread to read it. Keep responsibility until someone reachable has accepted it.

For a Lead or lane, [check the handoff](#check-the-handoff) first. Classify the requested outcome. An assessment ends in a reply. A takeover needs someone to finish the transfer. An operational launch needs a working check-in. The owner personally sends the selected message.

**Asked to take over or restart?** Lead with one next action. When a transfer is needed, prepare an [owner instruction for the handover](#give-the-handover-an-owner) even if execution is paused. For a group, start with the Lead. Keep an existing active Lead in charge. Prepare lane handoffs against the reconciled roster. Never present a stack of read-only prompts as the route to restart.

| Situation | What to give the owner |
| --- | --- |
| Same holder, same duty and host, including a return during pause | No new message or appointment is needed. Never label the incumbent “proposed”. Reconcile from the existing cursor and verify the schedule state. Keep paused operations off and continue any authorized recovery. |
| Successor or host move | [Transfer the Lead](../../roles/leader/take-over-as-lead.md) or [hand over the lane](hand-over-a-lane.md) for what moves. Identify any retained dispatcher. Withhold operational launch until verified and authorized. |
| Vacant seat | Verify the first appointment and any planning-only limits. Withhold operational launch until verified and authorized. |
| Live carried lane inherited from a cut or a scope move | No new appointment or launch line is needed: the lane already carries an inherited `**Go:**` and `**State:** running`. Rewrite the brief to this release, re-verify that `Go` names this release and that `State` is `running`, and hand it straight to its orchestrator. Never stall it waiting for a fresh owner go, and never re-open it as `prepared` — a running lane that is merely re-scoped stays running ([carried live lanes cannot terminate in `prepared`](../../shared/workstreams/scope-release.md#completion)). |

**A receiving orchestrator must never stall on a lane that is already running.** When you set up a session for an orchestrator taking over a live carried lane, read the inherited `**Go:**` and `**State:**` first: if both are present and current, the lane is authorized to keep working, so the launch line's first action is to continue the lane, not to await a new go. Only a lane with no inherited go, or an explicit pause, waits.

**Assessment or standby only.** Only for an explicit assessment, ask for a read-only reply with the exact role skill, brief, authority and next permitted action. This does not start a transfer or a shift.

**First authorized start or verified replacement.** Verify appointment, any transfer, scope and go, then use [setup and the launch table](#set-up-an-authorized-session). The owner personally sends a Lead or lane launch.

For an **assessment only** of a proposed Lead follow the release page’s link to its handoff record and copy its read-only Lead message verbatim. Only if the release provides no message, fill in this fallback.

> You are the proposed successor for Release <N>. Open astrid-dev-leader at “Taking this role” with releases/<N>.md on main. Reply here only with the current assignment, transfer requirements, risks and next permitted action. Stay read-only.

For a vacant Lead post use “proposed first Lead”. A planning appointment follows [Prepare a release](scope-release.md#procedure). Only a lane assignment requires a lane name.

**Orchestrator requested but no lane?** Stop before opening candidate briefs, even if only one post is vacant. The Lead can read the release page for lane names. Reply to the owner and wait.

> Which lane should the new orchestrator own? I’ll prepare its session as Lead. Once the release permits work and that lane has its go, you send the launch personally.

Verify the named assignment, scope, brief, authority and reporting destination. If any are unclear, [resolve the assignment](take-a-role.md) first. For a replacement, finish the transfer checks before activating the successor. A continuing holder keeps the existing board and cursor.

**Pause.** The release ruling overrides a running brief. Keep execution and its schedules off. Continue authorized supervision, recovery and independent preparation. A request to inspect or prepare alone grants no appointment or timer.

**Pending lane go.** As creator, withhold the launch line even if validation passes. Report the actual State and Go to the requester. Include this sentence in the owner’s cover note, outside any transfer message.

> Please record the owner’s own words in the lane brief’s **Go** field and confirm that **State** is running.

## Outcome

Report which result you delivered. Distinguish a draft, standby, a transfer in progress and an operational session. For an active duty verify the first STATUS and actual wake. Keep delivery, outstanding decisions and unproved schedules visible until confirmed.

## Inputs

- The role and its brief: for a release Lead, the release page and Lead board; for a lane orchestrator, `releases/<N>/briefs/<lane>.md` on `main`; for a plan's manager outside a lane, the plan's `inputs.md` `Run start` line and `tasks.md`; for a Codex manager hosted in a lane, the lane brief and `tasks.md`; for a Codex manager hosted outside a lane, the plan's `Run start` and `tasks.md`; for a Codex desktop manager the owner launches on their own computer, its lane brief and `tasks.md`; for a worker, its card in `plans/<PP>-<slug>/tasks.md` on the plan branch.
- The creator's session id and sign-off name.
- The owner's go, in the owner's own words in the brief or the plan (see [Who answers for a run](../run-contract.md#who-answers-for-a-run)).

## Procedure

### Give the handover an owner

Start every new Lead or lane message with a searchable thread name. Use `r<N>-lead` or `r<N>-<lane>-orchestrator` from the controlling release and lane key. Keep the existing board sign-off and verify the host ID separately. For example, “Name this chat `r17-h3-orchestrator`. I appoint you as Release 17 `h3-orchestrator`.” The brief still lives under Release 16. Use the same name when resuming the same chat.

Draft one short message per receiving thread. For a lane aim for 100–150 words. Include only the current assignment, explicit powers and limits, where to start, and the first result due. Use the role, brief and [prepared board](#prepare-the-recipients-board) for everything the recipient can retrieve. Keep your checklist, inventory, commands and future launch instructions out of the paste. Use the owner’s voice and name the receiving thread as the actor.

For a continuing transfer put the grant immediately after the appointment. Take the interval, expiry and cancellation terms from the user or release. Preserve narrower grants. A preparation request alone gives no timer authority.

> Name this chat `<thread-name>`. I appoint you as `<board-sign-off>` for <release and scope>. Own the transfer now, subject to verified custody. First set or reuse one <interval> handover reminder here through records checks and holds until verified operational coverage, <expiry> or cancellation. Report ID, next UTC fire and stops now. Verify delivery yourself. Save this rule intact in the reminder. Only if scheduling fails, targets the wrong chat or misses a due wake, report the failure and renew a named manual UTC check until restored or expired.
>
> Open <role skill> at “Taking this role” with <brief on main>. Follow [Own the handover](take-a-role.md#own-the-handover). Start at <verified board link>. You own clearing transfer blockers within <authority>. Own <outcome> through verification. Start with <first action> and continue eligible work from <queue>. <Who records the appointment and where.> Keep <holds>. <Only if required, who sends a separate operational launch.>

For active recovery, lead with the outcome. Name the operations on hold. “Standby” alone describes no assignment. Check that the recipient knows what to do if they finish the first comparison or a source fails before your next reply. A board post cannot guarantee an immediate wake.

Copy the two sentences starting “Save this rule” intact. Put them before the recipient’s first action so they can schedule correctly before opening the role. Get it with `python3 scripts/transfer_message.py`. If a draft is long, cut inventory first. Never split the condition from its action.

For a Lead, specify authority for the appointment PR and any conditional restart separately. For an owner-appointed lane, use “Send the Lead your host-verified ID and first result on the Lead issue. Keep recovery moving while the Lead records the appointment.” The message already appoints the recipient. Never turn that report into a second permission request. For a first appointment without a board, point to the Lead’s preparation record. The receiver checks host metadata before asking for a missing thread link. Keep every manual fallback instruction inside its failure condition. A pending first fire needs no backup. [Verify the handoff](#check-each-message-before-delivery) before returning the message.

### Check the handoff

For each Lead or orchestrator request, work from the same records the recipient will open. Do this before creating a chat or giving the owner text. A draft can name unresolved checks. Only verified evidence can clear them.

1. **Verify the assignment.** Read the release on main, including rulings, pause, Lanes, Check-ins and any linked handoff checklist. Match the named session, sign-off and target host with the owner’s request. For a lane follow its exact row to the brief. If the lane is missing, [ask which one](#choose-the-first-message). Verify the intended cloud or local workspace before creating anything. Reuse an existing recipient when appropriate.
2. **Choose the change.** A vacant seat needs appointment. The same holder on the same host continues from its cursor. A new holder or execution host needs [Lead takeover](../../roles/leader/take-over-as-lead.md) or [lane handover](hand-over-a-lane.md) for what moves. Identify what stays, including any live dispatcher. Compare old duty stops, open decisions, late proof and local work with the latest board evidence. A blank destination proves nothing.
3. **Prepare the recipient’s board yourself.** Before drafting, [settle the board and check dispatch](#prepare-the-recipients-board). Give the incoming holder the last checked reply and a first action they can take. The owner sending the message does not take on this preparation.
4. **Check the operating instructions.** For a Lead, verify the reporting set, Lead board and [check-in depths](check-in.md#depths), including a separate six-hour Zoom-out when applicable. For a lane, reconcile the plan list, owners, boards and [dispatch mode](../../roles/orchestrator.md#dispatch-and-supervision). Identify who admits work, who reviews it and where a fault goes.
5. **Report each duty separately.** Give the requester the destination, current holder and change, permitted message or reason to withhold, authorized sender and next evidence with its owner. Match each destination to its release, unique scope, board and message. Stop on duplicates or missing lanes. Check the recipient can read the same revision and run its tools on the actual host. Keep these notes outside the launch. If the recipient cannot recover those facts from main, correct the governing record before operational delivery. [Choose the message](#choose-the-first-message). For a real start verify the first STATUS, then the first scheduled events. Keep unproven steps pending.

### Prepare the recipient’s board

The person arranging the appointment owns this step on first launch, restart and replacement.

| Who prepares | What they leave ready |
| --- | --- |
| Session starter for a Lead | The release Lead issue, decisions shared across lanes and unresolved escalations from affected lanes. Check the outgoing Lead and interim transfer jobs separately. |
| Lead for an orchestrator | The lane issue, relevant parent decisions, dispatcher and project issues, and the task lists the orchestrator will use. Repeat for each lane, including direct management. |

1. [Reconcile the history](take-a-role.md#reconcile-the-board-history) from the last verified reply. Check new and edited posts, unstructured asks, later rulings and actual receipts. Resolve what you can. Update the existing task, hold or decision within scope and verify the result. For a batch, divide independent reads when allowed and reconcile shared work once. Leave the incumbent’s cursor intact.
2. Before promising a start, check the [dispatcher](../../../docs/task-dispatch.md#inspect-without-starting) yourself. During a pause use only read-only inspection and preview. Preflight, enable and execution need separate authorization. Compare the next eligible card or hold with the actual worker host’s status in its shared state directory, timer, last due receipt, permit and holders. Check the parent wake separately. A paused or empty preview leaves host health unproven. For direct management verify the current owner, last result and next task. Never execute, enable or move a queue as a readiness test.
3. Leave one concise handover on the existing recipient issue when authorized. Link changed rows and resolved requests. Give the last checked reply per board, the first useful action and each exception’s evidence, owner and next UTC check. Verify the posted link. Reuse an accurate handover. For draft-only work or a board that opens at activation, return the text and destination to the authorized sender. Never sign for the recipient.
4. Read the result as a new session. Can it start from the task list and check only later changes? If a host is unreachable or dispatch is blocked, own the shared repair, hold affected admissions and give the recipient a recovery action and follow-up. The recipient checks deltas and verifies the first actual wake and worker result after authorized launch.

### Prepare a plan run outside a lane

Use this sequence, P1 to P5, when the owner is starting a plan's manager outside a lane. It prepares authority and the manager session; the numbered procedure below still governs the manager's setup and launch line.

- **P1.** Run the read-only preflight, `python3 scripts/astrid_dev.py run prepare <PP>`. Separate technical or source blockers, which must be resolved before proceeding, from pending owner decisions, which are questions for P2; retain warnings in the report.
- **P2.** Ask the owner once for all open items from the preflight and plan: release placement; manager route and permission mode; recorded but undecided plan decisions; whether the independent critique runs before the run or as its first unit; advisor; and check-in cadence. Include any decision the preflight reports as a blocker. Give each item a recommendation, and do not ask again for recorded decisions. Record the manager session ID, route and permission mode together in the existing **Accountable** field; do not add a `Run start` field.
- **P3.** After the owner answers, set up the manager using the Manager column in the table below. For a new standalone manager session, create an idle placeholder with a prompt such as "Wait for the owner's launch message." If the run uses a Codex manager hosted in the already accountable host session, reuse that host; do not create a placeholder or substitute a delegate's identity for the host's.
- **P4.** Record the owner's go and completed fields in the plan's `inputs.md` `Run start`. Its Accountable session is the new standalone manager's session ID, or the existing host session ID for a hosted Codex manager. For a supported release-linked plan, have the planner run `plan ready` on the completed queued records to capture their current source fingerprint. Open and merge one planning PR with this complete record to `main`.
- **P5.** Only after that `Run start` PR is merged on `main`, the recorded Lead runs `plan claim` for a supported release-linked standalone plan after `plan ready` has recorded current readiness, with the recorded accountable manager as `--manager`. A release-less dev-only or otherwise unsupported host arrangement follows its existing authorized document procedure. Then hand the owner the launch line specified under **Make the launch line** below. For a hosted Codex manager, its three-part start message is a bounded delegate message, not a launch or a go; send it only through the owner-authorized route described in [Who answers for a run](../run-contract.md#who-answers-for-a-run). The manager's **Check the brief first** check below must pass before it starts work.

The owner sends launches personally. While the owner's go is Pending, an explicitly idle placeholder may exist, but no launch line is issued and no work starts until both gates pass. A hosted Codex manager's start message addresses a bounded delegate; it does not change the accountable host recorded in `Run start`.

### Check each message before delivery

For a continuing transfer, run `python3 scripts/transfer_message.py --check <draft-file>` on **each final paste**, including edits. Test two outcomes in your head. A paused queue, known thread and healthy future wake leave the owner nothing to do. A refused, misdirected or missed wake triggers repair and a named return only during the gap. A missing or conflicting host identity can independently require a link. If either outcome is unclear, fix the draft before giving it to the owner. After receipt compare the [saved job and actual UTC times](take-a-role.md#verify-the-transfer-reminder) with the grant.

- Match one destination, current main revision, role, brief, board, sender and duty. Check each enabled depth, interval and stop condition against the authoritative Check-ins table. Point the recipient there without copying its values. Put the verified controller state or direct mode in the linked handover. Check returned schedules against the table again after delivery. Refresh stale installed skills from that checkout. A cleared chat can retain a running job.
- [Assume the first gate stays closed](#choose-the-first-message). Verify that the recipient can act and has a wake path before the gate opens. For a transfer, read just the paste. Can the recipient tell which job is theirs now, what wakes them and what remains off? For an authorized shift use the launch below. Never send an assessment as either.
- Compare the owner's request, board and paste side by side. Keep the same outcome, authority and named holds at each step. If direct work is authorized now, say what to finish and verify while dispatch waits. Do not turn reporting progress into approval or require a second launch for the same grant.
- Read the launch as a new recipient. Can they identify their first action, where to report and which process admits work? Trace [both directions on GitHub](check-in.md#coordinate-on-github). Check that each side can find the other’s board, read replies by cursor and recover pending asks without chat history. Require their own schedule receipt and immediate STATUS. For automated lanes require setup or verification of the **dispatcher** on the first turn and evidence of its first eligible delivery or the specific hold. For direct lanes require the first eligible action on the existing list. The Lead verifies coverage across both modes.
- For a group, compare the outgoing texts to the roster. After delivery verify results against the same roster. A timer ID alone leaves dispatch unverified. A quiet lane reports its reason and next check. Follow up on missing receipts now and verify future wakes when due.

### Set up an authorized session

1. **Check the brief first.** Fetch `origin/main` and confirm the brief is there. Then:
   - **Release Lead:** verify appointment on the release page, read the governing decisions and confirm what is authorized now. A mandate to scope the release permits planning only.
   - **Lane brief:** `python3 scripts/astrid_dev.py check` passes (the `lane-briefs` check), its State is `running` and its `**Go:**` records the owner’s own words. If any check fails, withhold the launch line and report each failing line. For a missing or pending go include the [required reply](#when-to-use).
   - **Plan outside a lane:** after fetching and merging the Run start record, run `python3 scripts/astrid_dev.py run check-start <PP>` from the fetched `main` checkout. It selects uniquely from `origin/main`, verifies the local plan and inputs match that pinned tree, and checks the declaration's structure; any lane brief it points to is also validated from the same pinned tree. Then verify that `Run start` names this session as accountable and carries the owner's go. **Hosted Codex delegate:** run the same selected-plan check; verify instead that `Run start` names the existing host session that created this delegate, and that the host's start message delegates work within the recorded go. Preserve the host's identity as accountable.
   - **Worker:** its card names a route, its focused proof and its manager; every dependency the card lists is merged; and the card is not ruled closed.
   - **Any plan assignment:** the plan is in no other active lane (the `lane-briefs` check covers this for lane briefs).
   - **The host:** the brief names where the session runs (a Codex app thread on the owner's computer, a Claude cloud session hosting Codex, a Codex Cloud chat) and the workstream that sets it up. The launch line goes only to that host. Use the requested host and verify the actual workspace. A model or sign-in alone cannot identify a host. Resolve any conflict before setup and name the destination in the handover.
   If any part fails, stop and report the failing line. Do not start the session, and do not work around the check.

2. **Set the session up** before its first message:

   | Setting | Orchestrator | Manager (outside a lane, or a Codex manager: hosted in the orchestrator's container, or a Codex desktop manager on the owner's computer) | Worker |
   |---|---|---|---|
   | Repositories | astrid-dev, plus the repositories the brief's Branches column names | The plan's repositories, plus astrid-dev for `tasks.md`. A session with more than one repository loads no committed allow rules, so it dispatches rather than runs product commands | Exactly one: the repository the card changes, at its plan or fix branch, attached when the session is created |
   | Model and effort | The orchestrator route its brief or `run.yaml` gives | The manager route chosen in [the orchestrator's route rule](../../roles/orchestrator.md#choose-the-managers-route) | The card's route, bound to a model in `run.yaml` |
   | Permission mode | The mode its brief's Roles names | The mode its brief's Roles names | Auto mode, or Accept edits |
   | Command allow-list | None of its own; a missing rule goes in by PR with the owner's OK | Same as orchestrator | The repository's committed `.claude/settings.json`, listing the setup and test commands the card names |
   | Skills | Install the astrid-dev skills (below) | Same | Same |

   Install the skills from a banodoco/astrid-dev checkout with `python3 scripts/astrid_dev.py skills install`, or with `--dry-run --destination <dir>` to preview. Model families are defined only in [the run contract's routing table](../run-contract.md#routing-and-bindings); name the route here, never an exact model ID.

3. **Create the session with a placeholder prompt**, for example "Wait for the owner's launch message." Never pass shell syntax as the prompt, because it is sent literally. A worker is the exception: its first message is its launch line, and its card is its brief.

4. **Find or establish its board** (reuse the existing board on replacement) before the launch line names it ([boards](../run-contract.md#coordination-boards-and-check-ins), item 1): `board: lane <lane>` for a lane orchestrator, `board: lane <lane> plan <P>` for a manager in a lane, `board: release <N> plan <P>` for a manager outside one. For a supported plan manager at authorized activation, use `plan claim` (alias `manager launch`) as the recorded lane orchestrator or standalone Lead; the transition finds or creates the plan board, records its link and sets the plan active with its accountable owner. Use its receipt to prepare the existing launch line; it does not launch a session. For an orchestrator's own board, a prepared placeholder before activation, or a run outside the transition's supported release-linked plan context, find it, or create it with the header block ([mailbox format](../../roles/orchestrator/codex-cloud-sessions.md#establish-the-mailbox)), and record its link where the brief keeps it: the lane brief's `**Board:**` line or Roles, or `Run start`. A worker, chat or reviewer gets no board; it posts on its creator's.

5. **Make the launch line.** Verify the creator’s session ID and sign-off from the current assignment. Use the preparer’s identity when the owner sends the message. Keep the four parts together.

   1. The skill and entry point. Give installation instructions if the host needs them.
   2. The exact brief and board on main, or the worker’s card on its plan branch.
   3. The verified creator session and sign-off.
   4. For a Lead or orchestrator, the authorized first action and receipt due now. Link the prepared board instead of repeating role rules. For other roles use the applicable reminder or host-specific brief below. **On a live carried lane, name the inherited `**Go:**` and `**State:** running` in the launch line and make the first action continuing that lane** — the receiving orchestrator must not read a re-scoped brief as a stop, and must not idle waiting for a go the lane already holds.

   ### Remember

   Manager and worker briefs retain their current reminders, including [ChatGPT launches](../../roles/manager/chatgpt-chats.md#manager-launch-message). Never attach them to a Lead or lane transfer.

   **Manager or Qualifier:**

   ```text
   Remember:
   - Prove the card, not the world: a card closes on its own focused tests, then the same tests on the merged tree. Anything broader (full suite, another OS, real hardware, cross-repo run, unplanned review) goes in `claims left:`. The bar is no new failures by test id; inherited red never blocks.
   - Landing is the Lead's: when your plan's cards are merged, open the plan PR into the release integration branch and post it on the Lead board.
   - A refused claim, close or check is a tool fault: post the exact message to the Lead board and carry on with other cards. Never hand-write a record around it.
   - No backward compatibility: new behaviour replaces old; no shims, migrations or legacy readers.
   - The newest Lead ruling on the boards beats older text, including your brief, until the docs catch up.
   - Read GitHub with `python3 scripts/gh_read.py` followed by the endpoint. Unchanged reads are free. Never loop over `gh api`.
   - At most two new task chats per check-in, at your own slot; the rest wait for your next slot.
   - Fresh by default: one chat or thread per task, never a second task in an old one. One that shows a limit warning is replaced now, with a hand-off naming the branch head, the card and the open findings.
   ```

   **Worker, chat or reviewer:**

   ```text
   Remember:
   - Do only your card. Run its focused tests (in a ChatGPT chat, name them in the `Proof:` trailer and your push runs them), then post READY-PROOF with `claims left:` for anything those tests cannot show.
   - Don't wait for broader proof. A full suite, another OS or a cross-repo run is not your card's job.
   - No backward compatibility: new behaviour replaces old; no shims, migrations or legacy readers.
   - Blocked? Post BLOCKED with the exact error and stop. Never work around a refusal.
   ```

   ### Launches by host

   This table is the one home for every launch; role pages link here and never restate it.

   | Creator → created | Host | Launch |
   | --- | --- | --- |
   | Owner → Lead | Authorized host | Use the short Lead launch below |
   | Lead (or owner) → orchestrator | Authorized host in the brief | Use the short lane launch below |
   | Lead → Qualifier (the manager of the release's qualification plan) | The host named in the plan's `inputs.md` Run start | The four parts, with `astrid-dev-manager` and `plans/<PP>-<slug>/inputs.md`; the [release qualification](release-qualification.md) workstream is its procedure. Its board is the plan's board |
   | Orchestrator → manager | Claude session, or a Codex manager hosted in the orchestrator's container | The four parts, with `astrid-dev-manager` and the lane brief or `plans/<PP>-<slug>/inputs.md`; a hosted Codex manager also gets [its runner prompt and keep-alive](codex-in-claude-cloud.md#start-a-run) |
   | Orchestrator → manager that runs ChatGPT chats | A Codex-app thread on the owner's computer | [Its launch message](../../roles/manager/chatgpt-chats.md#manager-launch-message): the four parts plus its name, its board and its first steps |
   | Manager → worker | Claude session or subagent, or `codex exec` | The four parts, with `astrid-dev-worker` and `plans/<PP>-<slug>/tasks.md` on the plan branch, naming card `<id>`; the card carries the rules in step 8 |
   | Manager → worker in a ChatGPT chat | A fresh ChatGPT web chat, in the task's route mode | [The task start message](../../roles/manager/chatgpt-chats.md#task-start-message); the chat follows [do one task](../../roles/worker/chatgpt-task.md) |
   | Manager → reviewer | A fresh session that wrote none of the code | [The reviewer brief](../../roles/manager/review.md#the-reviewer-brief), sent as its first message; that brief is its brief |
   | Manager → AI Studio session | A fresh AI Studio session on `main` | [The start prompt](../../roles/manager/ai-studio-packet.md#start-prompt), with the packet ID and commit filled in |

   For an authorized **Lead** launch after appointment and clearance:

   > Start as release-<N>-lead for <authorized scope> now. Open astrid-dev-leader at “Taking this role” with releases/<N>.md on banodoco/astrid-dev main and <Lead board handover>. Prepared by <session ID>, signing <name>. Verify all enabled check-ins first, post STATUS and advance <first decision>. Return coverage and the result.

   For an authorized **orchestrator** launch:

   > Start <lane> on Release <N> now within <authorized scope>. Open astrid-dev-orchestrator at “Taking this role” with releases/<N>/briefs/<lane>.md on banodoco/astrid-dev main and <lane handover>. Prepared by <session ID>, signing <name>. Verify your schedule and post STATUS first. <Verify retained dispatch, start a new supervised pass or act directly> on <first outcome>. Return the first receipt or resolve the blocker and report the gap.

   Choose only the applicable mode. Preserve any tighter limits. Confirm [setup](#set-up-an-authorized-session) on the actual host. Put durable instructions in the role, workstream or brief.

6. **Confirm who owns the check-in.** Include [check-in](check-in.md) in the brief for an authorized running duty. The recipient checks for an existing timer before scheduling. Do not set a second timer for them. A Lead, orchestrator or manager sets its own check-in at the [role cadence](check-in.md#lane-cadence), hourly by default; a worker, chat or reviewer sets none ([run contract](../run-contract.md#coordination-boards-and-check-ins)). The new long-running session sets it before its first STATUS, with its host's scheduler, following that scheduler's own guidance on which minute to use, checks that it fires (the task is listed enabled with a next run; the first firing is confirmed at the next check-in), and names it in its first STATUS:
   - Claude: `/loop` or a scheduled task.
   - Codex app: [set and verify the session heartbeat](check-in.md#codex-app). Check the worker timer separately for programmatic dispatch.
   - A Claude session hosting a Codex manager also arms that run's keep-alive as soon as the runner starts, lists the run folder in `~/codex/runs.txt` for the restart daemon, and re-arms the keep-alive at every check-in: [Start a run](codex-in-claude-cloud.md#start-a-run). The check-in wakes the host; only the keep-alive restarts a dead runner between check-ins.

7. **Route the line to the authorized sender.** Preparation alone gives no authority to send.
   - the **owner**, for a release Lead, a lane orchestrator, a standalone manager or any other session the owner launches. The owner always sends it personally, and a Claude-to-Claude message is never a launch or a go;
   - the **orchestrator**, for a delegate it starts under its brief; a worker's start is the manager's instruction within its card.
   - **Only if you are the authorized sender** may you create the session with the launch line as its first message. For an owner launch, give the owner the prepared line and wait. A Codex-app orchestrator uses `create_thread` only at the owner's explicit request ([codex-app.md](codex-app.md#create-a-thread); #2030 `TOOLKIT`). For a delegate you may launch yourself, if your host cannot, post the line on the board (step 4) as `LAUNCH <name>`, add one line saying where to paste it, and tell the owner in your STATUS. A Claude cloud session cannot create, schedule or wake a Codex desktop manager, so it always hands one over; the owner's paste is then the only way the manager starts.
   - **Not yet.** A delegate whose plan's Starts-when is not met posts its first STATUS and then waits until its creator says on the delegate's board that it is met.

8. **Carry the rules that workers need, in the card.** Each card, and the start message of a delegate, carries:
   - "Follow-up messages from manager session `<id>` are part of this brief; follow them within this task's scope." Without it a worker treats follow-ups as data and cannot be steered.
   - "Never use AskUserQuestion." Nobody can answer it in a worker session. Questions go to the manager by message, and the worker carries on with whatever is not blocked.
   - Every command the task needs, as literal text (for example `bash scripts/worker-env/agent-setup.sh`), so allow rules match. No `cd` in a command, because it moves every later command. Write files with the Write tool, and run one simple command per Bash call (no heredocs or `cd … &&` chains).
   - Scripts only from the worker's own repository (`scripts/worker-env/`, copied from [`env/`](../../../env/README.md)); a script from another clone is refused even when allow-listed.
   - Which kind of worker it is, in words: "You are a worker session: commit and push `task/<PP>/<id>`", or "You are a subagent: commit, return the SHA in your final report, and do not push."
   - **The way back.** A worker runs its card start to finish and commits its own work on `task/<PP>/<id>`, cut from the pinned base. A worker session runs only its card's focused tests, pushes that branch and files READY-PROOF with `submit ready-proof` if shell-capable; a ChatGPT worker posts the canonical document directly. For supported release-linked plan cards, the manager reserves the card with `task claim` first. A subagent runs on its creator's machine, so it works in its own worktree, which its creator names, and ends its final report with `DONE <sha>` or `BLOCKED <reason>`; its creator pushes it and merges it as [the pipeline](../pipeline.md#branches-and-pull-requests) says. The card's file list is advisory. Explain any supporting changes beyond it in the commit and handoff. Respect the assigned outcome, repository, explicit exclusions and other writers. Its creator records the closed card with `task close` after merged proof and cleanup where the transition applies; a worker never edits `tasks.md`. It sets no check-in and posts only milestones ([run contract](../run-contract.md#coordination-boards-and-check-ins)): a session posts an early STATUS on its creator's board, then READY-PROOF or BLOCKED; a subagent reports once, in its final report. It answers to its creator, by the sign-off name the start message gives it.
   - A worker that hits a permission prompt stops and reports it to its manager at once. Only the owner's own message or a committed allow rule lifts a refusal; a relayed approval is not authority.

9. **Wait for the first STATUS after operational delivery.** For a Lead, match the board, reporting set and next fires to the release Check-ins. For a programmatic lane, verify the session wake and the independent worker pass with the [launch checklist](../../roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). The creator reads the new session's board by cursor for its first STATUS, or its own board for a worker's (item 2 of the [boards rules](../run-contract.md#coordination-boards-and-check-ins)), or its card's report. A first reply alone proves no schedule. Check for the first scheduled event at its due time. For a missed wake, use [Waking and urgency](../run-contract.md#coordination-boards-and-check-ins) immediately and check the existing holder before considering a replacement. A launched role is not running until its first wake proves it: bind both wake paths and run [Otto's first-wake check](otto:workstreams/start-session#new-role-launch-and-first-wake-verification) before the session joins routine cadence.

10. **Replace a session.** Use [Take a role](take-a-role.md) for continuing responsibilities and [Hand over work](hand-over.md#another-session) for a task.

11. **Codex, before assigning Codex work.** Codex logins are per container, and usage limits are per account. Run `codex exec --skip-git-repo-check -s read-only 'Reply ok.'` once in the session. If the account is at its limit, run the cards on Claude subagents by the same routes, or the owner signs in another account; never borrow a key. Test each session; never infer one session's account from another's.

## Roles this creates

| Created role | Its brief | What it reads | Whom it answers to |
|---|---|---|---|
| Planner | User’s assignment and affected records | [Taking this role](../../roles/planner.md#taking-this-role) | The user and named receiver |
| Release Lead | `releases/<N>.md` | Rulings, inventory, boards and check-ins | The owner |
| Lane orchestrator | `releases/<N>/briefs/<lane>.md` | The brief; each plan's `tasks.md` and `Run start` pointer; its lane board and each manager's board | The owner |
| Manager, outside a lane | Plan `inputs.md` `Run start`, and `tasks.md` | The plan, `tasks.md`, the [run contract](../run-contract.md) | The owner, through `Run start`; the orchestrator advises |
| Codex manager outside a lane (hosted delegate) | Plan `inputs.md` `Run start`, and `tasks.md` | The plan and task list, bounded by the go and authority in `Run start` | The existing accountable host named in `Run start` |
| Codex manager, in a lane (hosted in the orchestrator's container) | The lane brief and `tasks.md` | The same, under its Roles and Merges | The lane orchestrator (its host) |
| Codex desktop manager, in a lane (on the owner's computer; not the hosted one above) | The lane brief and `tasks.md` | The same, under its Roles and Merges | The lane orchestrator: it creates it itself where its host can, or else posts `LAUNCH <name>` for the owner to paste (step 7); it then waits for its first STATUS |
| Worker | `plans/<PP>-<slug>/tasks.md`, its card | Its card, its one repository, the [worker rules](../../roles/worker.md) | Its creator, named in its start message |

## Completion

A standby session reports its role and stop without taking operational actions. Every operational session started from this workstream has a brief that passed its check and carries the owner's authority, a setup that matches its role, a launch line with exactly four parts, and a first STATUS. Any refusal is reported with the line that failed, and nothing was sent on the owner's behalf.

**Refuse to start, and report, when:**
- the brief is missing from `origin/main` or is not merged;
- its check fails (`lane-briefs` for a lane brief, the plan's check otherwise);
- a plan's selected `Run start` fails `python3 scripts/astrid_dev.py run check-start <PP>` after the record is fetched and merged;
- a lane brief’s State is not `running` or its `**Go:**` lacks the owner’s own words. Report the failing fields and include the [required reply](#when-to-use) for a missing go;
- a plan outside a lane has no `Run start` line naming this session as accountable with the owner's go; for a hosted Codex delegate, refuse unless it can verify that `Run start` names its actual accountable host and that the host delegated this work within the recorded go;
- a worker's card names no route, no proof or no manager, or a dependency is not merged;
- the plan is in another active lane;
- the creator or sign-off is unknown, so the line cannot be completed;
- delivery would require acting as the owner or treating a forwarded message as the owner’s go.
