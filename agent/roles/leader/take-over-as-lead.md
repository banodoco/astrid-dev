---
parent: otto:workstreams/coordination
description: Replace a release Lead without losing decisions, work or board access. Verify the successor and retire the outgoing duty.
---

# Take over as Lead

## When to use

When the owner asks a new session to take over as a release's Lead, and before an outgoing Lead stops.

## Outcome

One verified Lead with the decisions, inventory and board cursors needed to continue or stand by. A pause keeps operational check-ins off.

## Inputs

The release page `releases/<N>.md`, the Lead board, the lane boards, and the open pull requests.

## Procedure

Everything a Lead needs lives in the release page and on the boards: if it isn't there, it isn't in force. Read in this order, then act.

1. **Read the release page** as a newcomer: Rulings (what you may do alone), Waiting on the owner, Lanes, Check-ins.
2. **[Reconcile the boards](../../shared/workstreams/take-a-role.md#reconcile-the-board-history)** from the last verified handover. Read addenda and decisions through the latest post, including on the Lead issue. Compare them with live PRs and timers. A newer stop receipt, merge or decision can retire work in the original HANDOVER. Replace obsolete host instructions before recreating any schedules. Resolve outstanding decisions and verify later evidence across lanes.
3. **Transfer the duty.** Follow [Take a role](../../shared/workstreams/take-a-role.md). Confirm owner appointment and reconcile outstanding work, machine-only changes and unanswered requests. Check every previous holder of this duty, including interim transfer chats and their reminders. Have the outgoing holder or owner verify that the old duty and schedules stopped. [Complete the Lead appointment](../../shared/workstreams/take-a-role.md#own-the-handover) independently of outstanding lane transfers. If evidence is missing, report the gap to the sender and keep the affected work held. Update both the **Release lead** header and the Lead row under Lanes in the same PR. Confirm the new holder on main and acknowledge on the Lead board under current authority. During a pause keep operational timers off. Check any recorded owner restart decision against its conditions. If satisfied, [resume the authorized scope](../../shared/workstreams/resume-a-release.md). Otherwise state the missing evidence, who will get it and the next check. Continue authorized transfer work.
4. **Schedule your check-ins** from the Check-ins table, one pointer each ([check-in](../../shared/workstreams/check-in.md#schedule-and-resume)), after confirming the prior stop using [the actual host’s setup and proof](../../shared/workstreams/check-in.md#host-setup-and-proof).
5. **Pick up open pull requests** you or the previous Lead opened: merge each once its checks pass.
6. **[Run a Lead check-in](run-a-lead-check-in.md)** now for authorized active scope.

## During the transfer

Use an [expressly assigned transfer reminder](../../shared/workstreams/take-a-role.md#own-the-handover) only for the transfer. On each wake check the last commitment against new evidence. For each open lane, act on the first unmet condition. If the old holder is stopped, check authorized host records, receipts, refs or the person with custody. Sending the same request to an offline session cannot verify a stop. Preserve the affected hold, advance independent checks and return any newly eligible owner launch promptly.

Report the change, action and evidence to the sender. For remaining gaps give a reachable owner, next UTC check and fallback. If the reminder expires before transfer, report the remaining work and who has it. Do not silently extend the grant. For an authorized shift follow [the Lead setup and first check](run-a-lead-check-in.md#set-up-and-verify-check-ins).

## Completion

The accepted holder matches both records. Previous duties have stopped. While paused, report standby. Otherwise verify your first STATUS and check-in.

## Leaving the role

Keep the release page current as you go; at handover there is then nothing to write but a [HANDOVER](../../shared/workstreams/hand-over.md) post naming your open pull requests and anything waiting on a reply.
