For a lane changing machines, start with [Hand over a lane](workspace:astrid-dev:shared/workstreams/hand-over-a-lane). Keep live authors and their branches in place.

The [Lead](workspace:astrid-dev:roles/leader), [orchestrator](workspace:astrid-dev:roles/orchestrator) or [manager](workspace:astrid-dev:roles/manager) hands over the work they answer for. Only the owner can change scope. Use the role’s master document and [existing board](workspace:astrid-dev:shared/run-contract#coordination-boards-and-check-ins).

- Have the current holder account for each in-flight head. Push outstanding commits only within the existing grant. Preserve any unpushed work and report missing proof. Never replay a spent push. Record `continue <branch> <sha>` and the current state within each open row’s Progress budget.
- Post one HANDOVER citing the master document. Give the head, `claims left:` and next step for each open item. Add only what the record lacks. The receiver starts from that document and post.
- For [work moving to another release](workspace:astrid-dev:shared/workstreams/move-to-release), use that same continuation marker and post. If the holder continues, keep the same session and sole writer.

### Another session

For a routine context refresh, replace a drifting session at a landing or breakpoint, never mid-card. For an owner-directed transfer, follow the applicable role or lane procedure. In either case verify the outgoing writer has stopped before activating its successor. Reuse the [same launch line](workspace:astrid-dev:shared/workstreams/start-session#procedure) with the last STATUS and HANDOVER.

### Project manager

1. **Identify the accountable holder.** Check [the exact project](workspace:astrid-dev:shared/workstreams/take-a-role#find-the-assignment), Owner, Run start, latest STATUS and HANDOVER. In a lane ask the orchestrator to confirm who manages it. A programmatic lane may have no separate manager. For a standalone run verify the accountable session and appointing authority. A worker assignment cannot transfer a project.
2. **Reconcile at the breakpoint.** Compare open task holders and branches, PRs, last proof, review rounds used, decisions due, board cursor and schedules. Verify the outgoing duty stopped. Keep active writers in place. If custody is uncertain, report the gap to the sender and hold the affected work.
3. **Verify the authorized change.** The responsible assigner reconciles the plan Owner and applicable lane or standalone assignment through the supported record procedure. Verify on main. Keep the existing board. During a pause acknowledge standby only. Once authorized, [take the manager role](workspace:astrid-dev:roles/manager#taking-this-role), confirm the first STATUS and [continue the project](workspace:astrid-dev:roles/manager/whole-project). Never repeat a project claim to replace a holder.

### Another author

When an author stalls or refuses a task, the [orchestrator decides](workspace:astrid-dev:shared/run-contract#who-answers-for-a-run) the route and author change. Follow the [liveness rule](workspace:astrid-dev:shared/run-contract#coordination-boards-and-check-ins), item 8. Wait until the old author stops, then start the successor from the card, branch head and HANDOVER.
