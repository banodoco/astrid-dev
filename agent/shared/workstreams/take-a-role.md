---
description: Volunteer for a role, assign or accept it, name a successor or continue an assignment. Check who can claim a lane or appoint a release Lead.
skill: true
parent: otto:workstreams/coordination
applies_to: leader, orchestrator, manager, worker, dispatcher
---

# Take a role

## When to use

**No assignment yet?** [Ask the requester](#no-assignment-yet) before taking work. If the task is outside Astrid Dev, follow that task in its own workspace.

**Find your assignment, check what you may do, then follow one action in your role.**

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
| Release number | `releases/<N>.md` → Release lead, Rulings, Lanes, inventory, Lead board and Check-ins | [Prepare](scope-release.md#procedure), then [open](release.md#how-a-release-runs) with owner approval | [Take over as Lead](../../roles/leader/take-over-as-lead.md) |
| Lane and release | Release page → Lanes → exact brief → Orchestrator, State, Go, Roles, plans and board | [Prepare the lane](../../roles/leader/lane-orchestrators.md) or [run an authorized lane](../../roles/orchestrator/lane-orchestrator.md) | [Hand over a lane](hand-over-a-lane.md) |
| Project number | [Project index](../../../plans/index.md) → exact `plan.md` and Owner → `inputs.md` Run start → governing release and lane, if any → `tasks.md`, evidence and board | [Start a project](../../roles/orchestrator/start-project.md) or [standalone manager](start-session.md#prepare-a-plan-run-outside-a-lane) | [Transfer the project](hand-over.md#project-manager) |
| Task or review | Parent project → assigned card or review row → branch, dependencies, limits, proof and receiver | [Worker](../../roles/worker.md#taking-this-role) or [independent review](../../roles/manager/review.md#the-reviewer-brief) | [Change author](hand-over.md#another-author) or request a fresh independent assignment |

From the repository root, `python3 scripts/astrid_dev.py projects --search <number>` finds candidates. Match the exact ID. Use `--release <N>` for release membership or `--owner <sign-off>` for recorded project ownership. These filters cannot identify an incoming session. If given only a lane name, locate its exact row in the numbered release pages. If multiple scopes fit, ask for the release or plan number. With only a session ID, match the exact current header and board assignment. Never turn a historical message or the only vacancy into an appointment.

**Programmatic lane?** Compare the lane’s Roles with the assignment before assuming a separate manager exists. The orchestrator can own project decisions while the dispatcher sends cards.

**Same holder and scope?** Continue from the existing cursor and check the latest STATUS, open work, proof, pending requests and next wake. Use [release coordination](release.md#how-a-release-runs), [lane supervision by dispatch mode](../../roles/orchestrator.md#dispatch-and-supervision) or [manage the project](../../roles/manager/whole-project.md). Do not repeat setup.

### Accept or continue an assignment

1. **Verify the duty.** Name the assigning authority, your role, exact scope and reporting destination. Check the release page on main for a pause, rulings and inventory before trusting a lane brief. Open your role below and compare its record with the message. If vacant, conflicting or changing hands, [resolve the change](#choose-the-change) first. Until then, orient read-only.
2. **Check permission to act.** Appointment alone starts nothing. Acknowledge standby during a pause or while awaiting a go. Stop before timers, claims, workers or spending beyond explicit exceptions. Only the owner [resumes the release](resume-a-release.md). A prepared lane still needs its own go and owner launch.
3. **Acknowledge and follow one action.** State the duty, scope, authority and next permitted action to the named receiver. For an authorized launch follow the role’s first handoff and [check-in rules](check-in.md) for the first STATUS. A worker session reports to its creator. A subagent returns its card’s final report. Continue an existing duty from its cursor without repeating setup. Receiving a launch never requires creating another session.

### Find your role

Use **Taking this role** for the authoritative record, first check and first handoff. If you hold two assignments, state which one you are acting under now.

| Responsibility | Read next |
| --- | --- |
| Release outcome, lane boundaries, cross-lane decisions | [Lead](../../roles/leader.md#taking-this-role) |
| One lane and its plan handoffs | [Orchestrator](../../roles/orchestrator.md#taking-this-role) |
| A project and its evidence | [Manager](../../roles/manager.md#taking-this-role) |
| Sending authorized work and reconciling attempts | [Dispatcher](../../roles/dispatcher.md#taking-this-role) |
| One bounded assignment | [Worker](../../roles/worker.md#taking-this-role) |
| Independent judgment on a declared review | [Reviewer brief](../../roles/manager/review.md#the-reviewer-brief) |

### Choose the change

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
