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

The scheduler holds a pointer, never content. Each scheduled prompt is exactly one line, with the depth, sign-off, applicable section and file path filled in:

```text
<Hourly|Zoom-out|Deep> check-in as <sign-off>: follow agent/shared/workstreams/check-in.md and the <Check-ins section or Run start> of <file path> on banodoco/astrid-dev main.
```

Set cadence, end condition and additions in the master document's Check-ins table or plan Run start line. At the plan level, customise the manager's check-in with the one line in `inputs.md` Run start. On another machine, follow the launch line to the master document (scope, order, rulings and Check-ins), then the board's last own STATUS (`cursor:`), and the outgoing session's HANDOVER if it posted one, then the plans' `tasks.md`; recreate the scheduled check-ins from these pointers. A replacement records its own session id in its master document in its first progress PR.

### Hourly

Pull main, re-read your master document, read boards by cursor, answer every REQUEST, BLOCKED and QUESTION addressed to you on the board where it was asked, and act. Post a [STATUS](../run-contract.md#coordination-boards-and-check-ins) on your own board: a shell-capable recorded manager filing on its plan board uses `submit status` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); a Lead, lane orchestrator or Qualifier posting to its own non-plan board follows the existing board procedure. ChatGPT workers post their milestone documents directly and set no check-in. Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

- [Lead](../../roles/leader/lane-orchestrators.md#at-each-lead-check-in)
- [Orchestrator](../../roles/orchestrator/supervise-check-in.md)
- [Manager](../../roles/manager.md#the-answer), including its [ChatGPT loop](../../roles/manager/chatgpt-chats.md#every-hour)
- [Qualifier](release-qualification.md)

### Depths

| Depth | Default | Procedure |
| --- | --- | --- |
| Hourly | All roles, 60 min | Shared loop and role links above |
| Zoom-out | Lead, 6 h | Steps below; an orchestrator runs it when its Zoom-out row has a cadence, not `off` |
| Deep | Lead, 24 h | [Adherence deep audit](../../roles/leader/adherence.md#steps), also on the occasions named there |

### Zoom-out

Allow about 15 minutes, without helpers:

1. Run `python3 scripts/boards.py health <N> --hours 6`; for a lane, name the lane when interpreting its results.
2. Post `ZOOM` on your own board in at most 10 lines: what has not moved in 6 hours and what it waits on; whether there is [one cause above it](../../roles/leader/adherence.md#steps); and the one change that would unblock most.
3. Give the summary to one fresh high-judgment subagent of this session (no launch needed), which wrote none of the run; ask for its direction and fold in what it sees.
4. Route its findings the same day as a ruling, correction or doc fix.

## Completion

The role has acted, recorded its cursor and flags, and routed decisions; its scheduler contains only the pointer and can be recreated from the master document.
