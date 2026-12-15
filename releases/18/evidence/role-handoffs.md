# Release 18 role handoffs

15 December 2026 · [Release](../../18.md#lanes) · [Sequencing review](restart-review.md)

**Preparation only.** Check the current release page on main before using an older brief. The owner paused Release 18. Five existing lanes still say running. A sign-off, local checkout or successful environment check grants no duty.

## Who does what

- **Creator.** [Start a session](../../../agent/shared/workstreams/start-session.md) covers setup, authorized delivery and confirming the first STATUS. The owner personally sends lane launches.
- **No assignment.** [Take a role](../../../agent/shared/workstreams/take-a-role.md#no-assignment-yet) asks the requester whether to work here and which role and scope to take. A specific one-off task stays within its own scope.
- **Known assignment.** Open **Taking this role** in the named role and follow the exact brief. With just an identifier, [find the assignment](../../../agent/shared/workstreams/take-a-role.md#find-the-assignment). A continuing holder keeps the board cursor and schedule. A changed holder needs a verified handover.
- **Incoming session.** Acknowledge standby to the sender until authority and custody are clear. A paused duty starts no workers, claims, timers or spending. Do not copy the outgoing host’s session ID. After authorized launch check for a surviving schedule, send the first STATUS to the right board and verify the next wake.

## Dispatch and reporting

The proposed Codex hosts are GPT-6.3 Astra for the Lead and GPT-6.1 Terra for each lane. The role changes affect supervision. Preserve worker and review bindings. Keep unavailable routes held and raise them with the Lead. A Codex host cannot assume it has the outgoing Claude host’s native Opus tool, local branches, provider access or timers.

- **Portable Generation, Timeline Format, Timeline Fit and Steerable Motion** use [one programmatic dispatcher per lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Verify each host, ledger, limits, permit and prior stop independently. Reconcile one supervised pass with limit one before enabling repeats. Prove the worker timer and hourly parent wake separately. Stay available during native handoffs.
- **Fixes and Agent Green** have one orchestrator each, handling the manager duties directly. The CLI calls this mode `plan managers`. Do not launch additional managers. Fixes uses a [sweep item board](../../../plans/135-release-18-friction-sweep/items.md) under a single task and retains local branches. Agent Green uses a sealed failure inventory, grouped cards and independent batch reviews. The ordinary runner reads task rows and pushes task branches. Switch only after proving individual claims, branch recovery, proof and review on a representative isolated item or card.
- **Every hour while active**, send the Lead one STATUS on the lane board with health, distinct starts, acceptances, retries, blockers, owner and next action. Follow [check-in evidence](../../../agent/shared/workstreams/check-in.md#choose-the-evidence). Raise recurring or major blockers and dispatcher faults immediately on #4341. The Lead owns repair through confirmed recovery and posts the six-lane report there hourly. Combine release pulse for the four automated lanes with two direct reports. Report missing evidence as unknown.

## Lead succession

The owner can send this read-only orientation in a new or existing chat. For a live launch follow [Start a session](../../../agent/shared/workstreams/start-session.md#choose-the-first-message).

> You are the proposed successor for Release 18. Open astrid-dev-leader at “Taking this role” with releases/18.md on main. Reply here only. Identify the incumbent, pause, recovery risks, unresolved decisions and what would establish transfer. Do not edit records, post, claim, schedule, launch or spend.

Use [Take over as Lead](../../../agent/roles/leader/take-over-as-lead.md). Reconcile [#4341](https://github.com/banodoco/astrid-dev/issues/4341), each lane’s last STATUS and inventory, pending PRs, host-local work and the previous schedules. Confirm appointment with the owner. Verify the old duty stopped. Update **Release lead** and the **Lead** row in Lanes together by records PR, then read both back on main. Keep the historical Opened line intact. If stop evidence is unavailable, name the gap and hold the affected work. Preserve the Release 17 carve-outs.

## Lane orientation

Choose the exact row and use the read-only message in that brief’s **Launch** section. The message must identify the lane and its full brief path even when copied alone. With just “an orchestrator for Release 18”, ask which lane before choosing any brief.

| Lane and exact brief | Handoff and first evidence |
| --- | --- |
| [portable-generation](../briefs/portable-generation.md) | Successor. Reconcile [M8 and Plan 32](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7678130826), dispatcher [#4081](https://github.com/banodoco/astrid-dev/issues/4081) and any old holders for 12 and 17. Both plans now dispatch only under Timeline Format. |
| [timeline-format](../briefs/timeline-format.md) | Successor. Check [129’s final report](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7678783583) and the transfer of 12 and 17 to [#4075](https://github.com/banodoco/astrid-dev/issues/4075). Preserve the incumbent’s separate Release 19 watch. |
| [timeline-fit](../briefs/timeline-fit.md) | Successor. Recover [claims and proof](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-7678185630) for 136–138. Confirm dispatcher custody separately. |
| [fixes](../briefs/fixes.md) | Successor. Preserve the old machine and recover [16 reported local branches](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-7678155992). The orchestrator manages 135 and 30 directly. |
| [agent-green](../briefs/agent-green.md) | Successor. Confirm the Plan 91 manager role, [inventory and cancelled checks](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7678754392). No separate dispatcher is expected. |
| [steerable-motion](../briefs/steerable-motion.md) | First appointment. The lane has four queued plans and one programmatic dispatcher. The owner’s conditional go requires Release 17 Final and the recorded first appointment before activation. The existing H3 lane continues under Release 17. |

For a replacement, follow [Hand over a lane](../../../agent/shared/workstreams/hand-over-a-lane.md) even on the same host. Verify one holder, reconcile the release row, brief header and affected project owners, and preserve unrelated responsibilities. A separate dispatcher retains custody unless explicitly transferred. For a first appointment, verify the Lead’s registration. The first operational message must still follow the authorized launch procedure.

## Project lookup example

Given only 141, run `python3 scripts/astrid_dev.py projects --search 141` in the pinned workspace or follow the [project index](../../../plans/index.md). Check [Owner](../../../plans/141-steerable-motion-extraction/plan.md), [Run start](../../../plans/141-steerable-motion-extraction/inputs.md), Release 18, the Steerable Motion brief and [task rows](../../../plans/141-steerable-motion-extraction/tasks.md). At inspection this was a queued project under the lane orchestrator. There was no separate manager to replace. For an actual incumbent manager use [Project manager handover](../../../agent/shared/workstreams/hand-over.md#project-manager).
