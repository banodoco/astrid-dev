---
parent: otto:workstreams/coordination
description: Hand in-flight work to whoever replaces a session or an author, in four steps: push every head, write the continue ref, post one HANDOVER, and let the old session stop.
---

# Hand over work

## When to use

For a lane changing machines, start with [Hand over a lane](hand-over-a-lane.md). Leave live authors and their branches in place.

When a session or an author is replaced, or when work moves to another release. An orchestrator, a manager or the Lead runs it for the work it answers for.

## Outcome

The replacement starts from the master document and one HANDOVER post, never from anyone's memory, and no unit has two writers.

## Inputs

The master document ([Lead](../../roles/leader.md), [orchestrator](../../roles/orchestrator.md) or [manager](../../roles/manager.md)), the open rows and their branches, and the board.

## Procedure

The same four steps serve every receiver:
1. **Push every in-flight head** to its branch.
2. **Write `continue <branch> <sha>`** and the state in the row's Progress cell, within its budget.
3. **Post one HANDOVER** on the board. For each open item it names the head, `claims left:` and the next step.
4. **The old session stops.** The new one starts from the master document and that post, never from memory.

## Completion

The HANDOVER is on the board, every open row names its `continue` ref, and the old session or author has stopped pushing.

## Steps

Choose the receiver, then run the four steps above.

### Another release

Run [move work to another release](move-to-release.md): its marker is the `continue` ref of step 2, and the HANDOVER is the post of step 3.

### Another session

Replace a session only at a landing or a breakpoint, never mid-card, and only when the current one has drifted (going round in circles, or about half its context used). The replacement gets the same launch line as the session it replaces ([start a session](start-session.md#procedure)), plus the last STATUS and the HANDOVER.

### Project manager

1. **Identify the accountable holder.** Check [the exact project](take-a-role.md#find-the-assignment), Owner, Run start, latest STATUS and HANDOVER. In a lane ask the orchestrator to confirm who manages it. A programmatic lane may have no separate manager. For a standalone run verify the accountable session and appointing authority. A worker assignment cannot transfer a project.
2. **Reconcile at the breakpoint.** Compare open task holders and branches, PRs, last proof, review rounds used, decisions due, board cursor and schedules. Verify the outgoing duty stopped. Keep active writers in place. If custody is uncertain, report the gap to the sender and hold the affected work.
3. **Verify the authorized change.** The responsible assigner reconciles the plan Owner and applicable lane or standalone assignment through the supported record procedure. Verify on main. Keep the existing board. During a pause acknowledge standby only. Once authorized, [take the manager role](../../roles/manager.md#taking-this-role), confirm the first STATUS and [continue the project](../../roles/manager/whole-project.md). Never repeat a project claim to replace a holder.

### Another author

When an author has stalled or refuses a task, the route and author change is the orchestrator's decision ([who answers for a run](../run-contract.md#who-answers-for-a-run)). Never put a second writer on a branch whose session may still push: the old author stops first, or the unit waits ([liveness](../run-contract.md#coordination-boards-and-check-ins), item 8). Then the new author starts from the card, the branch head and the HANDOVER.

## Limits

- A hand-over moves work. It doesn't change scope, which is the owner's.
- It doesn't replace the master document: the HANDOVER cites it and adds only what the document doesn't hold.
