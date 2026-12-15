# Release 18 role handoffs

15 December 2026 · [Release](../../18.md#lanes) · [Sequencing review](restart-review.md)

**Start here.** Check the [current release ruling](../../18.md#rulings) first. For a restart use [the handover instruction](#lead-succession) first. For an authorized shift use the [launch checklist](../../../agent/shared/workstreams/start-session.md#check-each-message-before-delivery) for every recipient. The owner personally sends operational launches after the required checks.

| Who is changing? | What to use |
| --- | --- |
| New Lead | [Assign the transfer to one Lead](#lead-succession) |
| New lane orchestrator | [Choose the lane](#lane-orientation). Have the Lead reconcile its board and prepare the authorized step for the owner. |
| Same holder, duty and host | Keep the existing chat and cursors. Check the schedule and pause. No new appointment or launch. |

Preparing a session? Follow [Check the handoff](../../../agent/shared/workstreams/start-session.md#check-the-handoff). Receiving one? Use the checklist below.

## Incoming checklist

**For each continuing transfer draft** use the hourly, four-hour maximum in [Lead succession](#lead-succession) unless the owner specifies otherwise. Include renewal of the manual fallback at every blocked return. The owner grants this coverage by sending the message.

**While a gate is closed**, the Lead and each assigned lane still [own their transfer](../../../agent/shared/workstreams/take-a-role.md#own-the-handover). Check the receiving chat’s authorized transfer reminder first. Verify one concrete result now. If the message only schedules work after clearance, report missing coverage to the sender immediately and get a reachable fallback. Keep normal jobs and admissions off during the pause.

Use the [release page](../../18.md) as the current record. Start at its rulings, Lanes and Check-ins, then open the exact lane brief. Verify the following against live evidence before taking custody.

1. **Identify the change.** A replacement follows [Take over as Lead](../../../agent/roles/leader/take-over-as-lead.md#procedure) or [Hand over a lane](../../../agent/shared/workstreams/hand-over-a-lane.md#procedure). A continuing holder keeps their cursors and verified schedules. Steerable Motion needs a first appointment and its own Go.
2. **Compare both sides.** Read the last HANDOVER, STATUS and unanswered posts from the saved cursors. Check the [restart inventory](restart-review.md#before-dispatch). For a lane use the [standby comparison](../../../docs/handoffs/lane-transfer-records.md#standby-comparison) to match holders, local work, proofs, routes, costs and the next decision. Verify the stop for each moving duty. Identify any dispatcher staying on its current host.
3. **Resolve differences.** Match both Lead fields or the lane row, brief, plan owners and dispatcher coverage on main. Keep any disputed duty held. Report missing evidence, who can supply it and the next UTC check to the sender. A pause ends the handover at standby.
4. **Prove the restart separately.** After authorization and owner launch, verify the [first STATUS](../../../docs/handoffs/lane-transfer-records.md#incoming-first-status), each due wake and the next worker receipt where applicable. The Lead checks the evidence before treating the transfer as complete.

## Who does what

- **Creator.** [Start a session](../../../agent/shared/workstreams/start-session.md) covers setup, authorized delivery and confirming the first STATUS. Confirm the recipient and delivery host before sending anything.
- **No assignment.** [Take a role](../../../agent/shared/workstreams/take-a-role.md#no-assignment-yet) asks the requester whether to work here and which role and scope to take. A specific one-off task stays within its own scope.
- **Known assignment.** Open **Taking this role** in the named role and follow the exact brief. With just an identifier, [find the assignment](../../../agent/shared/workstreams/take-a-role.md#find-the-assignment). A continuing holder keeps the board cursor and schedule. A changed holder needs a verified handover.
- **Incoming session.** If the owner assigned transfer work, [own it now](../../../agent/shared/workstreams/take-a-role.md#own-the-handover). Otherwise acknowledge standby until authority and custody are clear. A paused duty starts no workers, claims, operational timers or spending. An expressly assigned handover reminder is separate. Do not copy the outgoing host’s session ID. After authorized launch check for a surviving schedule, send the first STATUS to the right board and verify the next wake.

## Dispatch and reporting

The owner’s selected Codex hosts are GPT-6.3 Astra for the Lead and GPT-6.1 Terra for each lane. The role changes affect supervision. Preserve worker and review bindings. Keep unavailable routes held and raise them with the Lead. A Codex host cannot assume it has the outgoing Claude host’s native Opus tool, local branches, provider access or timers.

- **Portable Generation, Timeline Format, Timeline Fit and Steerable Motion** use [one programmatic dispatcher per lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Verify each host, ledger, limits, permit and prior stop independently. Reconcile one supervised pass with limit one before enabling repeats. Prove the worker timer and the orchestrator wake separately at the intervals in each brief. The dispatcher admits tasks between checks. At each wake follow [Programmatic check-in](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). Stay available during native handoffs.
- **Fixes and Agent Green** have one orchestrator each, handling the manager duties directly. The CLI calls this mode `plan managers`. Do not launch additional managers. Fixes uses a [sweep item board](../../../plans/135-release-18-friction-sweep/items.md) under a single task and retains local branches. Agent Green uses a sealed failure inventory, grouped cards and independent batch reviews. The ordinary runner reads task rows and pushes task branches. Switch only after proving individual claims, branch recovery, proof and review on a representative isolated item or card.
- **Every hour while active**, send the Lead one STATUS on the lane board with health, distinct starts, acceptances, retries, blockers, owner and next action. Follow [check-in evidence](../../../agent/shared/workstreams/check-in.md#choose-the-evidence). Raise recurring or major blockers and dispatcher faults immediately on #4341. The Lead owns repair through confirmed recovery and posts the six-lane report there hourly. Combine release pulse for the four automated lanes with two direct reports. Report missing evidence as unknown.

**When work slows down**, the orchestrator traces a delayed card from eligibility through reservation, delivery, proof and acceptance. Compare the last expected pass with the host receipt, full task posts and actual writer. Identify the first missing step and how long it has waited. Resolve local contention or a pending verdict, preserve documented holds and keep safe work moving. [Escalate a proven fault or recurring blocker](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) immediately. Keep the hourly deadline anchored to the last STATUS even during an incident. In the [hourly report](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#hourly-lane-report) include the evidence, action, owner and next check even when zero cards moved.

**Lead at :23.** Compare [one- and three-hour pulse](../../../agent/roles/leader/run-a-lead-check-in.md) with flow, receipts and the lane reports. Sum the four named dispatcher rows by distinct plan and card, then add Fixes and Agent Green once. Exclude continuing Release 17 H3 and Dependable from Release 18 totals. Split retries from starts and pending proofs from acceptances. Investigate free capacity with eligible work, missed passes and aging proof. Answer waiting decisions and own shared repairs through a verified receipt in each affected lane. Follow the [separate six-hour review](../../18.md#check-ins) for patterns across hours.

## Lead succession

**While paused, for an assigned transfer only.** The owner sends this to the intended Astra Lead if granting the listed permissions. Confirm the recipient on the cloud host first.

> I appoint this receiving cloud Codex thread to take over Release 18 as release-18-lead, subject to verified custody. Complete the transfer now. First set or reuse one hourly handover reminder in this chat through registration and outstanding holds until the earliest of verified operational coverage, four hours from now or cancellation. Check that the reminder includes all three stop conditions. Give me the ID, next fire and stop condition now and verify the actual wake when due. If scheduling fails, arrange the next manual return with me now and renew it before ending every blocked check. Confirm the named person and UTC time, or report uncovered time immediately. Continue independent work. Open astrid-dev-leader at “Taking this role” with releases/18.md on main and follow “Own the handover”. You may repair your setup and take the appointment PR through checks and merge. Verify your thread ID, asking me for the link if hidden. Check prior Lead stops including interim reminders. Once Lead custody is clear, update both Lead entries, verify main and acknowledge on #4341. Own lane registration separately. Give each incoming orchestrator an immediate action, coverage and a named route to registration. Use releases/18/evidence/board-actions.md and check only changes and outstanding decisions. Verify prior stops, machine-only work and queue custody. Return the evidence, what you resolved and the next step for each lane. Keep production paused, preserve spending limits and Release 17 gates. I send the launches.

For a replacement, verify the current chat and use [Give the handover an owner](../../../agent/shared/workstreams/start-session.md#give-the-handover-an-owner). Ask the named recipient to resolve the [restart inventory](restart-review.md) and [board actions](board-actions.md), return a scoped decision on each lane and prepare the owner’s next launch. Grant host repair, records changes and any time-limited follow-up only to the extent intended. Keep operational timers and dispatch off until authorized. Re-read all seven destinations after a context reset.

**Optional assessment only.** The owner can send this read-only orientation in a new or existing chat. For a live launch follow [Start a session](../../../agent/shared/workstreams/start-session.md#choose-the-first-message).

> You are the proposed successor for Release 18. Open astrid-dev-leader at “Taking this role” with releases/18.md on main. Use the incoming checklist in releases/18/evidence/role-handoffs.md. Reply here only. Identify the incumbent, pause, recovery risks, unresolved decisions and what would establish transfer. Do not edit records, post, claim, schedule, launch or spend.

Use [Take over as Lead](../../../agent/roles/leader/take-over-as-lead.md). Reconcile [#4341](https://github.com/banodoco/astrid-dev/issues/4341), each lane’s last STATUS and inventory, pending PRs, host-local work and the previous schedules. Confirm appointment with the owner. Verify the old duty stopped. Update **Release lead** and the **Lead** row in Lanes together by records PR, then read both back on main. Keep the historical Opened line intact. If stop evidence is unavailable, name the gap and hold the affected work. Preserve the Release 17 carve-outs.

## Lane orientation

Use each row to find the exact brief. At activation use its **Launch** instructions and verify the first action. For an assigned transition follow [Own the handover](../../../agent/shared/workstreams/take-a-role.md#own-the-handover). The message must identify the lane and its full brief path even when copied alone. With just “an orchestrator for Release 18”, ask which lane before choosing any brief.

| Lane and exact brief | Handoff and first evidence |
| --- | --- |
| [portable-generation](../briefs/portable-generation.md#launch) | Successor. Reconcile [M8 and Plan 32](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7678130826), dispatcher [#4081](https://github.com/banodoco/astrid-dev/issues/4081) and any old holders for 12 and 17. Both plans now dispatch only under Timeline Format. |
| [timeline-format](../briefs/timeline-format.md#launch) | Successor. Check [129’s final report](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7678783583) and the transfer of 12 and 17 to [#4075](https://github.com/banodoco/astrid-dev/issues/4075). Preserve the incumbent’s separate Release 19 watch. |
| [timeline-fit](../briefs/timeline-fit.md#launch) | Successor. Recover [claims and proof](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-7678185630) for 136–138. Confirm dispatcher custody separately. |
| [fixes](../briefs/fixes.md#launch) | Successor. Preserve the old machine and recover [16 reported local branches](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-7678155992). The orchestrator manages 135 and 30 directly. |
| [agent-green](../briefs/agent-green.md#launch) | Successor. Confirm the Plan 91 manager role, [inventory and cancelled checks](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7678754392). No separate dispatcher is expected. |
| [steerable-motion](../briefs/steerable-motion.md#launch) | First appointment. The lane has four queued plans and one programmatic dispatcher. The owner’s conditional go requires Release 17 Final and the recorded first appointment before activation. The existing H3 lane continues under Release 17. |

For a replacement, follow [Hand over a lane](../../../agent/shared/workstreams/hand-over-a-lane.md) even on the same host. Verify one holder, reconcile the release row, brief header and affected project owners, and preserve unrelated responsibilities. A separate dispatcher retains custody unless explicitly transferred. For a first appointment, verify the Lead’s registration. The first operational message must still follow the authorized launch procedure.

## Project lookup example

Given only 141, run `python3 scripts/astrid_dev.py projects --search 141` in the pinned workspace or follow the [project index](../../../plans/index.md). Check [Owner](../../../plans/141-steerable-motion-extraction/plan.md), [Run start](../../../plans/141-steerable-motion-extraction/inputs.md), Release 18, the Steerable Motion brief and [task rows](../../../plans/141-steerable-motion-extraction/tasks.md). At inspection this was a queued project under the lane orchestrator. There was no separate manager to replace. For an actual incumbent manager use [Project manager handover](../../../agent/shared/workstreams/hand-over.md#project-manager).
