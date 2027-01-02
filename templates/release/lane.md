# Lane brief — <lane>

**Lane:** <lane>
**Releases:** <N>, continuing in <M>
**State:** <prepared, running, paused or done>; <one line of note>
**Go:** <Pending while prepared. Once authorised use `Owner, <date>, <link to the owner's go>`.>
**Orchestrator:** route <X or S>; session <session id, once started>, signing `<lane>-orchestrator`
**Reviewer:** <independent high-judgment route and who requests each review>
**Board:** `board: lane <lane>`, the orchestrator's board, linked once opened. Link each plan board in Roles.

Optional planning field — add `**Target release:** 20` above the first `##` heading for a proposed future release. Repeat for distinct targets. Only agreed assignments go in `**Releases:**`. See [lane targeting](../../agent/roles/leader/lane-orchestrators.md#target-a-lane-to-a-release).

This brief is the orchestrator's master document ([orchestrator](../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the <lane> lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

<The end state for this lane, in a few sentences.>

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| <PP> <title>, `plans/<PP>-<slug>/plan.md` | <N> | <Now, or the joins: the units that must merge first> | <repository and branch `release/<N>/plan-<PP>`, at `<SHA>`, with its base> |

<Name the independent first starts and critical handoffs. For each join give the artifact, first consumer and focused replay. Link the [lane rehearsal](../../agent/shared/workstreams/sense-check.md#rehearse-a-lane) and any [early work ruling](../../agent/shared/workstreams/scope-release.md#decide-what-can-start-early). Answer the four rehearsal questions here in a line each: what survives when everything lands, what can start if the slowest plan disappears, what the lane integrates against (the exact release and plan heads), and what happens when the last review returns HOLD or the expensive proof is unavailable. Rerun the affected answers as a [delta rehearsal](../../agent/shared/workstreams/scope-release.md#rehearse-a-change-to-the-lane) when a plan is added or carried, the base changes or shared ownership moves.>

## Queue

The execution-units tables in each plan's `tasks.md` are the queue. Link each plan's `tasks.md` here, one link per plan (`plans/<PP>-<slug>/tasks.md`); never copy its table.

## How it runs

**Option:** <hosted or chatgpt>

<Choose one [execution model](../../agent/roles/leader/lane-orchestrators.md#how-it-runs). For new managed projects use [managed dispatch](../../docs/task-dispatch.md#managed-projects). Other hosted projects keep their approved [worker bindings](../../agent/roles/dispatcher/native-astra.md). For `chatgpt` select managers or [one dispatcher](../../agent/shared/workstreams/switch-to-dispatcher.md). In either dispatcher lane follow [orchestrate a dispatcher lane](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and omit managers.>

- **Start.** <After the [owner's launch](../../agent/shared/workstreams/start-session.md#procedure), verify current heads, holds, role assignments and first eligible cards. State the activation requirement.>
- **Dispatch.** <Name one dispatcher per queue, the [worker routes](../../agent/shared/run-contract.md#routing-and-bindings), limits, escalation and what waits if a route is unavailable.>
- **Proof.** <Who verifies [task proofs](../../agent/shared/pipeline.md#branches-and-pull-requests), checks the merged result and runs full plan proof, and where.>
- **Reviews.** <Who requests and records independent [reviews](../../agent/roles/manager/review.md), and the agreed stops and limits.>
- **Check-ins.** Follow [check-in](../../agent/shared/workstreams/check-in.md) using the table below.
- **Merges.** <Name the [task acceptance](../../agent/shared/pipeline.md#branches-and-pull-requests) owner, who handles exceptions and the order in which the Lead lands plan PRs into `release/<N>/main`.>

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | none | <end condition> |
| Zoom-out | off | none | — |

For programmatic dispatch record the parent interval and authorized worker schedule separately, with the host, state directory owner and stop condition. If the worker schedule is pending, say so. Use [Launch the queue](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue) for first admission and [supervision](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) for subsequent checks. For other modes follow [check-in](../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for every plan in this lane ([who answers for a run](../../agent/shared/run-contract.md#who-answers-for-a-run)). <Only this lane's additions to what it may do without asking.>
- **Plan boards:** <one line per plan with its board link once opened.>
- **Manager or chat sessions:** <Only for a [manager](../../agent/roles/manager.md) lane. Name each manager and plan.>
- **Dispatcher:** unassigned. Plans: <PP, PP and PP>. <Omit for manager lanes. Before activation replace with the [dispatcher](../../agent/roles/dispatcher.md) session in backticks, plans, proof exceptions and approved limits as read by `task ready`.> Older briefs say `- **Deployer:**`; the tools read both.
- **Ember:** on
- **Programmatic dispatch:** off
- **Reviewer:** one independent reviewer per [review](../../agent/roles/manager/review.md).
- **Advisor:** the chain in the [run contract](../../agent/shared/run-contract.md#who-answers-for-a-run). <Only this lane's differences.>
- **Owner:** <see Owner only.>

<For programmatic dispatch name the approved session, turn programmatic dispatch on and record routing and shared limits. For a new managed lane replace the Ember line with `- **Managed profile:** modal-v1`, set `"managed_profile": "modal-v1"` in the permit and name an independent GPT-6.3 Astra high reviewer. For a `chatgpt` dispatcher omit the programmatic line and set the applicable [Ember setting](../../agent/shared/run-contract.md#muse-ember-route-for-n). Omit both without a dispatcher.>

## Standing rulings

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

This lane's decisions in force, current state only: when a ruling changes, rewrite its bullet and update who and when; delete a ruling that is done or expired. One bullet each, as `- **<topic>:** <the ruling, as it now stands> (<who>, <D Mon YYYY>[, <post link or id>])`.

- **<topic>:** <ruling> (<who>, <D Mon YYYY>, <post link or id>)
- **Known red:** `<test id>` fails on `<branch>` and is not this lane's to fix; pass it to `ci compare --known` (<who>, <D Mon YYYY>, <post link or id>)

## Context

- **Decisions and their reasons:** <each with a link to its issue, plan or record.>
- **Skills:** <hand-written guides this lane's work follows, and which pack or plan writes each.>

## Cut line and coordination

- **Never slips:** <what this lane must ship.>
- **Slips first:** <what moves out first if the release is at risk.>
- **Other lanes:** <lanes that touch the same code or fixtures, and how the merges are ordered.>
- **CI:** <how CI capacity is shared, and with which lanes.>

## Owner only

- <What the orchestrator must bring to the owner: scope changes, spending, publication, and anything else reserved.>

## Launch

For a restart, [assign the handover](../../agent/shared/workstreams/start-session.md#give-the-handover-an-owner) and [work the board history](../../agent/shared/workstreams/take-a-role.md#reconcile-the-board-history). Put executable changes in the owning task list. Pass the changed IDs, decision links and last checked post for each board.

The creator [checks the handoff](../../agent/shared/workstreams/start-session.md#check-the-handoff). A replacement follows [Hand over a lane](../../agent/shared/workstreams/hand-over-a-lane.md). Identify which duties stay on their original host.

**Restart.** The creator uses [the message checklist](../../agent/shared/workstreams/start-session.md#check-each-message-before-delivery). During transfer assign [handover work](../../agent/shared/workstreams/start-session.md#give-the-handover-an-owner). Once authorized, the owner sends the complete [operational launch](../../agent/shared/workstreams/start-session.md#set-up-an-authorized-session).

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Apply the declared dispatch mode immediately. Verify a retained controller or set up one authorized dispatcher. For direct supervision use the existing list. Report a specific hold and next action for any blocked work. Continue eligible work now.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/<N>/briefs/<lane>.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Use the recorded mode.
```

## Status

Read `python3 scripts/astrid_dev.py release status <N>` and this lane's board. Do not keep a second copy here.
