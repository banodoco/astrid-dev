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

### Adaptive cadence

A role whose Check-ins give it a fast cadence runs fast only while it has something to do, and says so on its board each time it changes speed, so quota goes where it counts (owner, 7 Dec 2026).

**When to go up and down:**
- **Orchestrator, in a lane with a deployer:** fast while a **decision is pending**, meaning anything addressed to it that's still unanswered:
  - a BLOCKED;
  - a READY-PROOF the deployer could not accept;
  - a FLAG, TOOL-FAULT or REQUEST;
  - an ask from the Lead or the owner.

  Otherwise hourly. Go down in the same check-in that answers the last pending item, not after quiet rounds.
- **Deployer:** fast while there is mechanical work: a card to start, a reply to deliver, a proof to accept or a chat to nudge. After 3 ticks in a row with none, go hourly; each STATUS carries `quiet: <n>`.

**Say each change.** Every STATUS carries `cadence: fast` or `cadence: hourly`. The check-in that changes speed opens its STATUS with one of these lines:
- `CADENCE UP: <the post or work that needs it>`
- `CADENCE DOWN: <nothing pending | 3 quiet ticks>`

A STATUS whose cadence differs from the one before it, without that line, is a fault, and the Lead raises it.

- **Floor.** The role's scheduled pointer stays hourly and never changes. A Claude session cannot schedule a cron under an hour, so the floor is always that pointer.
- **Fast.** At the end of each fast check-in, arm one follow-up at the fast interval: `send_later` in a Claude session, the automation's interval in the Codex app. Keep at most one follow-up pending. CADENCE DOWN arms none.
- **Watch, don't poll.** A Claude orchestrator at the floor can wait on a background shell watch, which costs no quota while it waits and wakes the session when it ends. Watch for a decision: `task ready --lane <brief> --held` shows a holder in `state: blocked`, or the deployer board has a new FLAG, TOOL-FAULT or BLOCKED addressed to you. Its waking check-in is CADENCE UP. Re-arm it at each hourly check-in.
- **Wake.** A message sent to the session (`send_message`, the Lead or owner in chat) wakes it at once. Anyone who needs a decision sooner than the floor sends one; a deployer in the Codex app can't, which is what the watch is for.

### Hourly

Pull main, re-read your master document, read boards by cursor, answer every REQUEST, BLOCKED and QUESTION addressed to you on the board where it was asked, and act. Post a [STATUS](../run-contract.md#coordination-boards-and-check-ins) on your own board: a shell-capable recorded manager filing on its plan board uses `submit status` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); a Lead, lane orchestrator or Qualifier posting to its own non-plan board follows the existing board procedure. ChatGPT workers post their milestone documents directly and set no check-in. Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

- [Lead](../../roles/leader/lane-orchestrators.md#at-each-lead-check-in)
- [Orchestrator](../../roles/orchestrator/supervise-check-in.md)
- [Manager](../../roles/manager.md#the-answer), including its [ChatGPT loop](../../roles/manager/chatgpt-chats.md#every-hour)
- [Qualifier](release-qualification.md)

### Depths

| Depth | Default | Procedure |
| --- | --- | --- |
| Hourly | All roles, 60 min, faster only as the role's Check-ins set it ([adaptive cadence](#adaptive-cadence)) | Shared loop and role links above |
| Zoom-out | Lead, 6 h above the threshold | [Zoom-out](../../roles/leader/zoom-out.md); an orchestrator runs it over its own lane when its Zoom-out row has a cadence, not `off` |
| Deep | Lead, 24 h | [Adherence deep audit](../../roles/leader/adherence.md#steps), also on the occasions named there |

## Completion

The role has acted, recorded its cursor and flags, and routed decisions; its scheduler contains only the pointer and can be recreated from the master document.
