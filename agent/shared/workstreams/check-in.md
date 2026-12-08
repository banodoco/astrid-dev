---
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

### Schedule and resume

The scheduler holds a pointer, never content. Each depth a role runs has its own scheduled pointer at its own cadence; a deeper depth is never a clause in a shallower prompt. Each scheduled prompt is exactly one line, with the depth, sign-off, applicable section and file path filled in:

```text
<Hourly|Zoom-out|Deep> check-in as <sign-off>: follow agent/shared/workstreams/check-in.md and the <Check-ins section or Run start> of <file path> on banodoco/astrid-dev main.
```

Set cadence, end condition and additions in the master document's Check-ins table or plan Run start line. At the plan level, customise the manager's check-in with the one line in `inputs.md` Run start. On another machine, follow the launch line to the master document (scope, order, rulings and Check-ins), then the board's last own STATUS (`cursor:`), and the outgoing session's HANDOVER if it posted one, then the plans' `tasks.md`; recreate the scheduled check-ins from these pointers. A replacement records its own session id in its master document in its first progress PR.

### Lane cadence

A lane run by a deployer has two roles that check in often: its orchestrator and its deployer. Each checks in **every 30 minutes at its own two minutes**, set in the release's lane slots, busy or not (owner, 7 Dec 2026).
- **Order:** the orchestrator's slot is 5 minutes before its deployer's, so its answers are on the board when the deployer acts.
- **No collisions:** no two roles share a minute, so their Chrome and GitHub use never coincide.
- **Scheduling:**
  - A Claude session can't schedule under an hour, so it keeps two hourly scheduled tasks, 30 minutes apart.
  - A Codex-app deployer sets its automation to its two minutes (`BYMINUTE=<a>,<b>`).
  - An Antigravity deployer sets one scheduled task with cron `<a>,<b> * * * *`.
  - Nothing checks in between its two minutes: a heartbeat every 10 minutes lands on other roles' minutes and shares their Chrome. A deployer uses the browser only within its own tick, in its own tabs (owner, 8 Dec 2026). The tick is the one the host fired for its slot, even when it starts late: Antigravity starts ticks up to about 10 minutes after their minute. A late tick still delivers and starts everything due, and then stops. It never waits for a later window.
- **Each STATUS** names its `slot: :MM/:MM`.
- **Wake:** a message sent to the session (`send_message`, the Lead or owner in chat) still wakes it at once.

### Hourly

Pull main, re-read your master document, read boards by cursor, answer every REQUEST, BLOCKED and QUESTION addressed to you on the board where it was asked, and act. Post a [STATUS](../run-contract.md#coordination-boards-and-check-ins) on your own board: a shell-capable recorded manager filing on its plan board uses `submit status` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); a Lead, lane orchestrator or Qualifier posting to its own non-plan board follows the existing board procedure. ChatGPT workers post their milestone documents directly and set no check-in. Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

- [Lead](../../roles/leader/lane-orchestrators.md#at-each-lead-check-in)
- [Orchestrator](../../roles/orchestrator/supervise-check-in.md)
- [Manager](../../roles/manager.md#the-answer), including its [ChatGPT loop](../../roles/manager/chatgpt-chats.md#every-hour)
- [Qualifier](release-qualification.md)

### Depths

| Depth | Default | Procedure |
| --- | --- | --- |
| Hourly | All roles, 60 min, faster only as the role's Check-ins set it ([lane cadence](#lane-cadence)) | Shared loop and role links above |
| Zoom-out | Lead, 6 h above the threshold | [Zoom-out](../../roles/leader/zoom-out.md); an orchestrator runs it over its own lane when its Zoom-out row has a cadence, not `off` |
| Deep | Lead, 24 h | [Adherence deep audit](../../roles/leader/adherence.md#steps), also on the occasions named there |

## Completion

The role has acted, recorded its cursor and flags, and routed decisions; its scheduler contains only the pointer and can be recreated from the master document.
