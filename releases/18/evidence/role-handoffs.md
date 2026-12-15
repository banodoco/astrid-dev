# Release 18 role handoffs

15 December 2026 · [Release](../../18.md#lanes) · [Sequencing review](restart-review.md)

**Preparation only.** Check the current release page on main before using an older brief. The owner paused Release 18. Five existing lanes still say running. A sign-off, local checkout or successful environment check grants no duty.

## Who does what

- **Creator.** [Start a session](../../../agent/shared/workstreams/start-session.md) covers setup, authorized delivery and confirming the first STATUS. The owner personally sends lane launches.
- **No assignment.** [Take a role](../../../agent/shared/workstreams/take-a-role.md#no-assignment-yet) asks the requester whether to work here and which role and scope to take. A specific one-off task stays within its own scope.
- **Known assignment.** Open **Taking this role** in the named role and follow the exact brief. With just an identifier, [find the assignment](../../../agent/shared/workstreams/take-a-role.md#find-the-assignment). A continuing holder keeps the board cursor and schedule. A changed holder needs a verified handover.
- **Incoming session.** Acknowledge standby to the sender until authority and custody are clear. A paused duty starts no workers, claims, timers or spending. Do not copy the outgoing host’s session ID. After authorized launch check for a surviving schedule, send the first STATUS to the right board and verify the next wake.

## Lead succession

Proposed first message for a read-only orientation in an existing session

> You are the proposed successor for Release 18. Open astrid-dev-leader at “Taking this role” with releases/18.md on main. Reply here only. Identify the incumbent, pause, recovery risks, unresolved decisions and what would establish transfer. Do not edit records, post, claim, schedule, launch or spend.

Use [Take over as Lead](../../../agent/roles/leader/take-over-as-lead.md). Reconcile [#4341](https://github.com/banodoco/astrid-dev/issues/4341), each lane’s last STATUS and inventory, pending PRs, host-local work and the previous schedules. Confirm appointment with the owner. Verify the old duty stopped. Update **Release lead** and the **Lead** row in Lanes together by records PR, then read both back on main. Keep the historical Opened line intact. If stop evidence is unavailable, name the gap and hold the affected work. Preserve the Release 17 carve-outs.

## Lane orientation

Use the following message with the exact lane and brief from one row below. It is an orientation request only. With just “an orchestrator for Release 18”, ask which lane before choosing any brief.

> You are the proposed orchestrator for this Release 18 lane. Open astrid-dev-orchestrator at “Taking this role”. Read releases/18.md on main first, including Pause, Inventories and Lanes. Follow your exact row to the named brief. Identify the current holder, transfer or first appointment, governing hold and recovery risks. Compare assigned plans with dispatcher coverage in programmatic mode. In manager mode identify the actual manager. Reply here only. Do not edit, post, claim, schedule, launch or spend.

| Lane and exact brief | Handoff and first evidence |
| --- | --- |
| [portable-generation](../briefs/portable-generation.md) | Successor. Reconcile [M8 and Plan 32](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7678130826), dispatcher [#4081](https://github.com/banodoco/astrid-dev/issues/4081) and the extra 12 and 17 in its coverage. |
| [timeline-format](../briefs/timeline-format.md) | Successor. Check [129’s final report](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7678783583) and missing 12 and 17 in dispatch. Preserve the incumbent’s separate Release 19 watch. |
| [timeline-fit](../briefs/timeline-fit.md) | Successor. Recover [claims and proof](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-7678185630) for 136–138. Confirm dispatcher custody separately. |
| [fixes](../briefs/fixes.md) | Successor. Preserve the old machine and recover [16 reported local branches](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-7678155992). The orchestrator manages 135 and 30 directly. |
| [agent-green](../briefs/agent-green.md) | Successor. Confirm the Plan 91 manager role, [inventory and cancelled checks](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7678754392). No separate dispatcher is expected. |
| [steerable-motion](../briefs/steerable-motion.md) | First appointment. The lane has four queued plans and one programmatic dispatcher. Keep Go pending until the owner acts. The existing H3 lane continues under Release 17. |

For a replacement, follow [Hand over a lane](../../../agent/shared/workstreams/hand-over-a-lane.md) even on the same host. Verify one holder, reconcile the release row, brief header and affected project owners, and preserve unrelated responsibilities. A separate dispatcher retains custody unless explicitly transferred. For a first appointment, verify the Lead’s registration. The first operational message must still follow the authorized launch procedure.

## Project lookup example

Given only 141, run `python3 scripts/astrid_dev.py projects --search 141` in the pinned workspace or follow the [project index](../../../plans/index.md). Check [Owner](../../../plans/141-steerable-motion-extraction/plan.md), [Run start](../../../plans/141-steerable-motion-extraction/inputs.md), Release 18, the Steerable Motion brief and [task rows](../../../plans/141-steerable-motion-extraction/tasks.md). At inspection this was a queued project under the lane orchestrator. There was no separate manager to replace. For an actual incumbent manager use [Project manager handover](../../../agent/shared/workstreams/hand-over.md#project-manager).
