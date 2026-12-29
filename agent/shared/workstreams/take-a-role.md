---
description: Volunteer for a role, assign or accept it, name a successor or continue an assignment. Check who can claim a lane or appoint a release Lead.
skill: true
parent: otto:workstreams/coordination
applies_to: planner, optimiser, leader, orchestrator, manager, worker, dispatcher
---

# Take a role

## When to use

**No assignment yet?** [Ask the requester](#no-assignment-yet) before taking work. If the task is outside Astrid Dev, follow that task in its own workspace.

**Defining a role?** Use [Create or update a role](create-or-update-role.md) for its definition. This page assigns an existing role.

**Find your assignment, check what you may do, then pursue the assigned outcome through your role.**

- **Named role and exact brief in hand?** Go straight to [your role](#find-your-role) and follow **Taking this role**. Have only a number, lane name or sign-off? [Find the assignment](#find-the-assignment) first.
- **Offering, assigning or transferring work?** [Choose the change](#choose-the-change). Only a creator setting up a new session needs [Start a session](start-session.md).

For a contributor claiming a queued project, follow [Claim a project](../../../docs/contribution-workflow.md#claim-a-project). For work you already hold, go to the relevant action in your role.

## Outcome

One recognized holder for the duty, or a request to the right decision maker. Assignment and permission to start are separate.

## Inputs

**Identify the work first.** Name the release, lane, plan or task using the request or a verified current assignment. If it is ambiguous, ask for the missing identifier before opening candidate records. Never select by resemblance, cadence or recent activity.

## Procedure

### No assignment yet

Opening a checkout, passing setup or seeing a vacancy gives a session no duty. Check the request and any verified current assignment first.

- **No Astrid Dev task.** If the request is unrelated, leave Astrid Dev untouched and continue the requested work elsewhere. If it is unclear whether you should work here, ask once in this conversation and wait.
- **Astrid Dev work without a role or scope.** Ask the requester for the missing part only. Use the reply below when neither is clear. While waiting, stay read-only. Do not select work, edit, post, claim, schedule or dispatch.
- **A specific request already defines the job.** An explicit one-off contribution, review, setup check or question supplies its own limited scope. Follow the relevant [contribution procedure](../../start.md) within that scope. It grants no standing release or lane authority. Never ask again for a verified assignment.

> Should I work in Astrid Dev? If so, which role and release, lane, project or task should I take? Otherwise I’ll leave it untouched.

### Find the assignment

Use current main for authority and the assigned branch for work in progress. Start with the identifier you were given. Follow the links in the record. Check the release pause and rulings before acting on a lane or plan.

| You have | Read in order | First start | Different holder |
| --- | --- | --- | --- |
| Process improvement assignment across sessions | User’s scope → session evidence, cases and run sheets | [Take the investigation](../../roles/optimiser.md#taking-this-role) | [Pick up the findings](../../roles/optimiser.md#handoff) |
| Planning assignment | User’s named scope → strategy, affected plans, decisions and evidence | [Take the planning assignment](../../roles/planner.md#taking-this-role) | [Pick up the planning handoff](../../roles/planner.md#handoff) |
| Release number | `releases/<N>.md` → Release lead, Rulings, Lanes, inventory, Lead board and Check-ins | [Prepare](scope-release.md#procedure), then [open](release.md#how-a-release-runs) with owner approval | [Take over as Lead](../../roles/leader/take-over-as-lead.md) |
| Lane and release | Release page → Lanes → exact brief → Orchestrator, State, Go, Roles, plans and board | [Prepare the lane](../../roles/leader/lane-orchestrators.md) or [run an authorized lane](../../roles/orchestrator/lane-orchestrator.md) | [Hand over a lane](hand-over-a-lane.md) |
| Project number | [Project index](../../../plans/index.md) → exact `plan.md` and Owner → `inputs.md` Run start → governing release and lane, if any → `tasks.md`, evidence and board | [Start a project](../../roles/orchestrator/start-project.md) or [standalone manager](start-session.md#prepare-a-plan-run-outside-a-lane) | [Transfer the project](otto:workstreams/hand-over) |
| Task or review | Parent project → assigned card or review row → branch, dependencies, limits, proof and receiver | [Worker](../../roles/worker.md#taking-this-role) or [independent review](../../roles/manager/review.md#the-reviewer-brief) | [Change author](otto:workstreams/hand-over) or request a fresh independent assignment |

From the repository root, `python3 scripts/astrid_dev.py projects --search <number>` finds candidates. Match the exact ID. Use `--release <N>` for release membership or `--owner <sign-off>` for recorded project ownership. These filters cannot identify an incoming session. If given only a lane name, locate its exact row in the numbered release pages. If multiple scopes fit, ask for the release or plan number. With only a session ID, match the exact current header and board assignment. Never turn a historical message or the only vacancy into an appointment.

**Project in a lane?** Open the release page named at Run start. Read its dated rulings for pauses, resumptions and moves, even when the brief says Go. Follow each move to the receiving release page and verify its Lanes row and project inventory. A brief can remain in the original directory. Report the governing release and the decisions that establish it.

**Programmatic lane?** Compare the lane’s Roles with the assignment. The orchestrator can own acceptance while the dispatcher sends cards. With no separate manager, ask the sender to record the first appointment and its scope. Neither incumbent hands over their role. If a manager is already named, verify that manager’s custody and transfer the duty before acting.

**Same holder and scope?** Continue from the existing cursor and check the latest STATUS, open work, proof, pending requests and next wake. Use [release coordination](release.md#how-a-release-runs), [lane supervision by dispatch mode](../../roles/orchestrator.md#dispatch-and-supervision) or [manage the project](../../roles/manager/whole-project.md). Do not repeat setup.

### Own the handover

A direct owner instruction to complete a transfer gives you a job now, within its stated limits. It does not hand you the incumbent’s signing authority. Use [Lead takeover](../../roles/leader/take-over-as-lead.md) or [lane handover](hand-over-a-lane.md) for custody.

1. **Establish the next contact first.** For an expressly authorized handover reminder, check for one already on this thread. Set or reuse only that limited reminder. Report its ID, target, next UTC fire and stops immediately. An enabled reminder on this thread with a future first fire is pending verification. Continue the transfer now without requesting human backup. Verify delivery when due. For a staged restart with continued coverage authorized, keep that reminder through registration while execution remains held. When cleared, [switch schedules](check-in.md#switch-from-transfer-to-operations) in the same turn. A narrower grant ends at its stated stop. Respect expiry and cancellation. Before relying on it, [verify the saved reminder](#verify-the-transfer-reminder). A paused duty keeps its operational schedules off. For an authorized operational launch use [session schedules](check-in.md#host-setup-and-proof) first. If scheduling fails, the target is wrong or a due wake is missed, report the failure immediately and repair coverage within the grant. If still uncovered, arrange a named manual check at a specific UTC time.
   If the assignment requires continuing coverage but gives no authority for a reminder during a pause, flag that gap to the sender immediately. Ask for the limited reminder or a named human check at a specific UTC time. Keep doing the permitted work. A promised time or GitHub post alone cannot wake a chat.
2. **Record the appointment.** Finish the current-thread lookup and compare it with the reminder target. Preserve the owner’s chosen destination. Ask for the exact link only if identity remains missing or conflicting. Keep doing independent checks. With an explicit owner appointment and records authority, prepare the PR immediately. Verify the outgoing execution duty and its schedules have stopped or been excluded before enabling overlapping effects. For a lane use the [standby decision](hand-over-a-lane.md#procedure) independently. If the previous session is gone, get stop evidence from the owner or host operator. Clearing context alone proves nothing about timers.
   - **Lead succession.** The incoming Lead takes both release entries through review and merge under existing checks. Verify main and acknowledge on the Lead issue. Keep any disputed lane held separately. A parked worker or missing lane receipt cannot veto a verified Lead transfer.
   - **Lane succession.** The owner’s appointment authorizes the named recovery work immediately. Report the host-verified ID and first result on the Lead issue. Describe the owner’s decision, pending PR and verified main record separately. A verified thread ID proves nothing about the merged record. Keep working while records catch up. Only a volunteer needs to request appointment. The Lead decides the request now, identifies the records PR, replies with accepted scope, holds and next check, then confirms the merged record. Check the decision and PR directly before reporting a wait. Verify main. A lane never appoints itself.
3. **Work to a result.** Verify the destination host, actual main commit, pinned tools and board access. Resolve setup problems within scope and rerun the failing check. [Reconcile board history](#reconcile-the-board-history), secure local work and verify the old duty stopped. An inaccessible host holds the affected duty. Continue other checks. Route only the missing evidence, not the whole job, back to the owner.
   If a gate stays closed, [clear independent blockers](#clear-the-blockers) until the outcome is verified, an explicit limit is reached or further progress genuinely depends on someone else. The first result is a reporting point. Report your assigned finding to the requester on their issue. Give the comparison and remaining decision, or the failed lookup and who can supply it. Do not send the investigation back to them. On manual fallback, each return covers only that turn. Before ending it confirm the next appointment within the grant or report loss of coverage. Record a named person and UTC time. For example, verify a branch tip, reconcile a disputed holder or get the host operator’s stop receipt. Give the authorized decision maker the remaining question and evidence. Follow the answer on the same issue.
4. **Close the transfer.** Report evidence, unresolved decisions and the next authorized step to the sender. A recorded Lead with conditional restart authority verifies its conditions and follows [Resume a release](resume-a-release.md) for eligible scope. The owner still sends required launches. Never turn a check-in into an implicit RESUME.

### Clear the blockers

Own the outcome until the receiving holder can proceed. On the first turn and each return, choose the action most likely to remove a dependency. A pause limits execution. It still leaves you responsible for recovery within the assignment.

1. **Separate the decisions.** Check main and open appointment PRs, CI and replies before asking again. The Lead can record verified supervision while a retained controller stays held. A disputed controller gates admissions. Unsettled reservations gate affected retries and spending. Neither prevents comparing refs, preparing the appointment or correcting a stale proof claim.
2. **Do the available work.** Obtain the receipt, inspect the actual head, repair an authorized setup fault and rerun the failing check, or send a precise finding where the decision belongs. Verify the effect. Give the Lead what they need to decide now. Follow the result into the next permitted task without waiting for a reply. For example, if an artifact is inaccessible, try the job log and existing candidate evidence. If proof requires a held run, record the exact missing proof and continue the next independent task.
3. **Close the remaining gap.** Check who actually accepted the request. A promised board check is no operator appointment. If no one is reachable, the evidence is overdue or the next wake comes too late, [escalate now](../run-contract.md#coordination-boards-and-check-ins) with the missing proof, owner, deadline and a safe alternative. Use the existing request and its named owner. Escalate once per missing decision. Return only on changed evidence, a missed commitment or a new decision. An agent already pursuing a fix needs no parallel owner request. The Lead owns shared repairs, finding an authorized operator and verifying their reply. If every authorized path is exhausted, name the precise dependency and next trigger. Do not invent busywork, duplicate dispatch or promise an unverified wake.

### Verify the transfer reminder

- Read back the job in the receiving chat. Verify enabled state, target, ID, **saved instructions**, next UTC fire, all stops and last fire. Check the [conditional sentence](start-session.md#give-the-handover-an-owner) is intact alongside the role, scope, next action and deadline. Correct missing instructions in place, keeping the job ID and original window. Check again after edits. Treat a detached fallback sentence as conditional on a failed wake. A blocked task, registration delay or future first fire never justifies a backup.
- Enumerate scheduled UTC occurrences against the original grant. Report their count, next and last times and deadline immediately. For four hours starting 04:39 UTC with an hourly wake, expect 05:39, 06:39, 07:39 and 08:39. The final check reports expiry and stops. No work or renewal at the boundary. Cancel earlier on cancellation or verified replacement. If the scheduler excludes the deadline, arrange the final report just before it. Report any uncovered interval.
- On actual failure report the exact error and gap immediately. Restore the authorized job or confirm a person and UTC return within the grant. Renew only while uncovered. A missed wake cannot report itself. Use your own existing coverage for follow-up. A single records decision creates no new scheduling duty. The supervising agent checks delivery during its own coverage. Never ask the owner to monitor, confirm or stand by for a healthy job, even when they pasted the message. Verify your own wake when it arrives.

### Reconcile the board history

The preparer starts with the latest HANDOVER or inventory, unresolved requests, live task rows and [new replies by cursor](check-in.md#choose-the-evidence). With no reliable cursor, start at the latest STATUS and search for missing decisions, holds and proofs by card or thread. Include unstructured requests. Follow older links only to resolve a specific gap. Record what you could not verify. Keep the incumbent’s cursor intact.

1. Match each actionable request to one owning plan and ID. Check later rulings, receipts and the landed result. Preserve accepted evidence, holders and review limits. Link superseded work without opening another card.
2. Within your authority, fix the problem now or update the existing row in `tasks.md` or the sweep’s `items.md`. Add a row only for distinct approved work. Include the source, dependencies, scope, route and a test of the result. Use an explicit `[ ] waiting on …` for a real hold. Keep owner decisions in the brief or release with a recommendation, decision maker and next check. A board request cannot expand authority.
3. Run `python3 scripts/astrid_dev.py task ready <plan>` and check the lane preview or direct list. A held card, a second writer or an administrative row offered as work needs correction. For draft-only assignments provide the exact edits instead.
4. Hand over links to changed rows, outstanding exceptions, [open requests on other GitHub issues](check-in.md#coordinate-on-github) with next actor and deadline, and the last checked post per board. The recipient checks newer and edited replies at cutover and takes the next eligible action from the task list. No parallel backlog.

### Accept or continue an assignment

1. **Verify the duty.** Name the assigning authority, your role, exact scope and reporting destination. Check the release page on main for a pause, rulings and inventory before trusting a lane brief. Open your role below and compare its record with the message. If vacant, conflicting or changing hands, [resolve the change](#choose-the-change) first. Until then, orient read-only unless explicitly tasked to [complete the handover](#own-the-handover).
2. **Check permission to act.** Appointment alone grants no operational start. Continue assigned recovery during a pause or while awaiting a go. Stop before timers, claims, workers or spending beyond explicit exceptions. Only the owner [resumes the release](resume-a-release.md). A prepared lane still needs its own go and owner launch.
3. **Acknowledge and act.** State the duty, scope, authority and next permitted action to the named receiver. For an authorized launch follow the role’s first handoff and [check-in rules](check-in.md) for the first STATUS. A worker session reports to its creator. A subagent returns its card’s final report. Continue an existing duty from its cursor without repeating setup. Receiving a launch never requires creating another session.

### Find your role

Use **Taking this role** for the authoritative record, first check and first handoff. If you hold two assignments, state which one you are acting under now.

| Responsibility | Read next |
| --- | --- |
| Following real session failures through agent tests and verification | [Optimiser](../../roles/optimiser.md#taking-this-role) |
| Planning and revisiting work across decisions or projects | [Planner](../../roles/planner.md#taking-this-role) |
| Release outcome, lane boundaries, cross-lane decisions | [Lead](../../roles/leader.md#taking-this-role) |
| Workspace programme: cross-release intake, coherence, carries and one owner ask | [Initiative Lead](../../roles/leader.md#scope) (`#5476`) |
| One lane and its plan handoffs | [Orchestrator](../../roles/orchestrator.md#taking-this-role) |
| A project and its evidence | [Manager](../../roles/manager.md#taking-this-role) |
| Sending authorized work and reconciling attempts | [Dispatcher](../../roles/dispatcher.md#taking-this-role) |
| One bounded assignment | [Worker](../../roles/worker.md#taking-this-role) |
| Independent judgment on a declared review | [Reviewer brief](../../roles/manager/review.md#the-reviewer-brief) |

### Choose the change

For [Planner](../../roles/planner.md#taking-this-role) or [Optimiser](../../roles/optimiser.md#taking-this-role), confirm the user’s scope, records and receiving owner. A change of holder passes on evidence and open decisions. It creates no execution claim, release seat or recurring job. The operational appointments below are separate.

Identify the assigner and recipient separately. Use the [role above](#find-your-role) to locate the controlling record.

| Situation | Next action |
| --- | --- |
| Volunteer | Request the appointment from the named authority. For a lane, address its Lead on the release board. For Lead, ask the owner. Include the scope, session and duty. No self-claim for these roles. |
| First assignment | Record the authorized holder in the role’s source and verify it on main. A signing name next to “unassigned” still means vacant. |
| Same session and scope | Continue from the existing board cursor. Preserve reservations and schedules. No repeat claim or launch. |
| Different session | Follow the role’s transfer procedure even on the same host. Reconcile open decisions and preserve machine-only work. Verify the outgoing duty stopped before accepting it. Keep unrelated duties, processes and reservations intact. |

After the change, the recipient [verifies the assignment](#accept-or-continue-an-assignment). A creator may [prepare a new session](start-session.md) once the holder is clear. Project activation is separate. `plan claim` cannot appoint a Lead or orchestrator.

## Completion

The recipient can name the duty, scope, authoritative record, current holder and next permitted action. If authority, custody or recovery remains unclear, keep the affected duty held and name the decision needed.
