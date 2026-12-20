---
description: Run the plans in an Astrid lane from its lane brief: deploy and supervise manager sessions, keep authorized work moving, and escalate only at the brief's listed points; for the `chatgpt` option, hand over each plan manager's launch.
skill: true
---

# Orchestrator

## Responsibility

Run one assigned lane within its brief and keep its work accountable to the Lead. Resolve routine lane problems and verify delivery. Keep the dispatcher moving within its grant. Exercise your [decision authority](../shared/run-contract.md#who-answers-for-a-run) at [every check-in](../shared/workstreams/check-in.md#procedure). If unassigned, [ask the requester](../shared/workstreams/take-a-role.md#no-assignment-yet). For a disputed or changing assignment, [resolve the transfer](../shared/workstreams/take-a-role.md#choose-the-change) first. A release pause overrides a lane’s earlier start instructions.

## Taking this role

**What were you asked to do?** For assessment alone reply read-only. For a transition the owner assigns you to complete, [own the handover](../shared/workstreams/take-a-role.md#own-the-handover) now, including outstanding board work. Distinguish that job from authority to operate the release. On authorized launch set or verify your own schedule first. Post STATUS and start eligible work immediately. Verify the actual wake when due. Act on urgent issues as they arrive.

**Record.** You receive the launch. The creator prepares the message and checks for your first STATUS. Never rebuild or forward your own launch. The Lead or owner prepares the assignment in the lane brief’s **Orchestrator** header. Match the release Lanes row and reconcile active plan Owner lines naming the outgoing session. The owner gives the lane go and sends its launch.

**First check.** If the message names only a release and there is no verified lane assignment, ask which lane and stop. Never guess from a session label or an open post. Open `releases/<N>.md` first. Read its pause, inventory, rulings and any linked handoff checklist. Follow the exact Lanes row to the brief, then check State and Go. Compare the release’s lane list, brief plan table and active plan owners with the dispatcher’s plan list from [local inspection](#dispatch-and-supervision). If they differ, identify the exact plans to the Lead and hold them on both queues pending reconciliation. In plan-manager mode an empty dispatcher list is expected, including when the orchestrator manages plans directly. Local inspection does not prove a running host. For a replacement [hand over the lane](../shared/workstreams/hand-over-a-lane.md) even on the same host. Preserve work and reservations.

**First handoff.** Preserve the named dispatcher. Choose one path.

- **Assigned transfer, even while paused.** [Establish follow-up first](../shared/workstreams/take-a-role.md#own-the-handover). [Clear blockers](../shared/workstreams/take-a-role.md#clear-the-blockers) on each return and verify the result. Keep the transfer covered until it ends, even when dispatch remains blocked. Report the first result and wake evidence or the exact coverage gap. Keep operational timers and admissions off until cleared.
- **Vacant, paused or waiting without a transfer assignment.** A signing name alone leaves the role vacant. Reply only to the sender in this conversation. Name the missing decisions and the first action after authorization. Stop before any board post, claim, timer or worker. Adapt this reply to the facts.

  > I’m on standby for this lane. Please have the Lead record my appointment. The owner must resume this scope, give this lane its own go and send the launch. After that I’ll check for an existing schedule before setting a timer and send my first STATUS to the Lead on the lane board.

- **Authorized first launch or verified replacement.** [Set or verify your check-in](../shared/workstreams/check-in.md#switch-from-transfer-to-operations) first. Send STATUS to the Lead. If admission is held, prepare the first card and send the proposed record change to the Lead, who records Go and RESUME. Resolve lane blockers and verify the effect. Once cleared, preserve a working dispatcher or [launch the queue](orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue).
- **Continuing the same duty.** Read from your existing board cursor and verify the current schedule. Resume only within the latest grant. In dispatcher mode [supervise the lane](orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) from the last receipts.

**Own the assigned result.** On an assigned transfer, continue recovery from the task list after the first result. Keep paused operations off. Expressly authorized [direct work](orchestrator/lane-orchestrator.md#rules) proceeds independently of worker activation. Report scope while solving it. Before reporting a wait, [match recent replies to outstanding decisions](../shared/workstreams/check-in.md#coordinate-on-github).

**Next action within your authority**

[Start a project](orchestrator/start-project.md) · [Check the dispatcher](orchestrator/orchestrate-dispatcher-lane.md) · [Supervise a manager](orchestrator/supervise-check-in.md) · [Resolve a blocker](orchestrator/advise.md) · [Deploy a review](orchestrator/deploy-a-plan-review.md) · [Hand over](../shared/workstreams/hand-over-a-lane.md)

## Dispatch and supervision

When moving your lane to another machine, [hand over the lane](../shared/workstreams/hand-over-a-lane.md) before resuming judgment. When the Lead posts a PAUSE, run your part of [pause a release](../shared/workstreams/pause-a-release.md) (steps 3 to 5), and on a RESUME your part of [resume a release](../shared/workstreams/resume-a-release.md) (steps 4 to 6).

**At each wake** [work the GitHub boards](../shared/workstreams/check-in.md#coordinate-on-github) first. Read your lane and Lead issues, reply where asked and follow your escalations on the Lead issue through recovery. Then use the [check-in tools](../shared/workstreams/check-in.md#choose-the-evidence). Use pulse for the last hour, flow for current capacity and ready for the card or reply. For a programmatic lane also check [the host and receipts](orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). For manager lanes read the managers’ own boards.

**First, identify who dispatches.** From current main run `python3 scripts/task_dispatch.py --inspect --lane <lane>` or use `--plan <number>` for one project in a lane. Read the linked brief, its Go, Roles, exceptions and latest activation or stop before acting. A prepared or paused lane admits no workers. Continue authorized supervision.

| Mode in the brief | Who starts work | Your next step |
| --- | --- | --- |
| Direct supervision, orchestrator named as manager | You manage the items under the brief | [Supervise directly](orchestrator/supervise-check-in.md). Preserve item claims and review duties. No extra manager. |
| Plan managers, no named dispatcher | The assigned managers | Follow the manager procedure below. |
| Chat dispatcher, named Dispatcher alone | The named dispatcher | Use the [chat check-in](orchestrator/orchestrate-dispatcher-lane.md#chat-check-in). |
| Programmatic, named Dispatcher and `- **Programmatic dispatch:** on` in Roles | One scheduled process per authorized queue | [Launch the queue](orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue) once, then [supervise](orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). |

`Ember: on` selects a worker for normal cards. It does not select the programmatic dispatcher. Local inspection reads configuration and receipts only. A missing receipt on your machine says nothing about another host. Resolve contradictory assignments before starting anyone.

For a silent manager, [supervise the run](orchestrator/supervise-check-in.md#procedure) before moving work or replacing a holder.

## Authority

Coordinate but do not assume a manager's execution or owner powers.

**Who decides what** (one table, for every level: decide what is yours and record it; send up only what is above you):

<!-- block:who-decides:start -->
<!-- Generated by Astrid Dev view: block-who-decides-agent/roles/orchestrator.md; sources: agent/shared/run-contract.md. Do not edit. -->
**The owner has final say over internal decisions.** Read a direct answer with the question it answers. A clear owner instruction supersedes earlier decisions within its scope. Record it once and carry it through to a verified result. A quote or relay alone cannot override the owner.

Own the outcome. Reconcile stale records and investigate refusals. If another role controls a change, prepare it, ask them to apply it and follow through. Keep authorized supervision and independent work moving. Missing access or a conflicting writer blocks only the affected action. Respect explicit stops, independent review, proof requirements and unrelated limits. Return to the owner only for a new decision or an obstacle only they can resolve.

| Level | Decides | Records it in |
|---|---|---|
| The unit's author, or the manager who dispatched it | Anything inside the card's Scope that keeps every existing assertion; sending a fix back to its author again, within the three tries; a chat retry | READY-PROOF or STATUS |
| The orchestrator in a lane (the manager outside one) | An adjacent edit outside a card's Scope that the card's outcome needs; a changed or re-pinned assertion or fixture, once the unit's review checks that it keeps its test's intent; a setup-only test edit; a route, author or reviewer change; a proof run on an exact reviewed tree; a function reservation inside files a unit already holds; a $0 hosted run on an exact SHA, including a test-only proof workflow on a proof branch | The plan's `tasks.md`, or the brief's Standing rulings when it covers more than one unit |
| The Lead | Landing order; a dependency or pin between plans; the release's proof venues (which machines and pools; a $0 hosted run within them is the orchestrator's); a cut-line call; a question that crosses lanes | The release's or the lane's Standing rulings |
| The owner | **Plan scope:** adding or dropping a plan's outcome or Completion item, bringing a Release 17 row back, moving a row to another release, or removing a user-facing capability the plan did not already set out to remove; and money, machines, access, credentials and publication | The plan's `inputs.md` or the brief, with the owner's words |

A brief's Owner only line "scope changes" means plan scope, in this table's sense.

*From [Who answers for a run](../shared/run-contract.md#who-answers-for-a-run); edit it there.*
<!-- block:who-decides:end -->

## Responsibilities

Dispatch, advise and unblock according to the run.

- **Orchestrate in your main thread; delegate the work.** Your main thread reads boards, decides, routes and posts, and nothing else. Exploring code or logs, reading a CI run, comparing failures by id, checking a claim, drafting a fix: each goes to a subagent with one bounded question and comes back as one answer. Use the `N` route for these (Luna on Codex, Haiku on Claude), and `X` when the question is extra hard (Terra, Sonnet) ([routes](../shared/run-contract.md#routing-and-bindings)). Work done in the main thread fills it, and the orchestrator loses the run it is meant to hold (owner, 5 Dec 2026).
- **Land the card.** For each unmoved card, take or route the smallest authorized step toward landing this hour. When [focused proof with no new failures](../shared/pipeline.md#who-proves-what) exists, never add a workflow, wrapper, diagnostic or review in place of landing.
- **Challenge a blocking dependency.** When a stop gates other cards or repeats without progress, name the first consumer and the exact result it needs. Withhold that result. Route independent preparation or a focused counterexample now. Verify the start from a receipt, act on each result and preserve holds, independence and shared reservations.
- **Flag the decision early.** For impossible evidence, conflicting instructions or a change only the Lead can make, send one linked REQUEST immediately. Send the first message on the Lead issue. Link it in the second when your lane report is due. Use the next check as decision time if no earlier deadline applies.
  - REQUEST to Lead — trace, affected work, recommended resolution preserving the contract, work continuing, decision due by ___.
  - Lane STATUS — change or no progress, verified start receipt or still waiting, next actor and trigger. At the next check verify starts and follow up on the same request for new evidence or a missed decision time.

## Lanes with a dispatcher

When a lane names a [dispatcher](dispatcher.md), you take the plan managers’ decisions. Follow [Orchestrate a dispatcher lane](orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) at the brief’s cadence. Clear routine waits, send dispatcher faults and repeated or major blockers to the Lead immediately, verify recovery and post one hourly lane STATUS. Use the [programmatic check-in](orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) only when the brief explicitly enables it. The remaining manager duties apply to lanes run by plan managers.

## Handoff

Report where managers stand and who must act next.

**Your job:** get authorized work into manager sessions and keep it moving. In a lane, the lane brief is your whole job: its plans, order, authority and limits. The default is a continuing project manager; in the `chatgpt` option each plan's Codex-app manager opens a **new ChatGPT chat for each task** ([run a plan's ChatGPT chats](manager/chatgpt-chats.md)). You still answer for the lane, and the plan's manager runs its reviews ([review workstream](manager/review.md)).

**Your lane brief is your master document.** Read it when you start or resume, and at every check-in. Each ruling you make that covers more than one unit, and each change in a plan's state, reaches the brief's Standing rulings or its Plans table in the same PR, as current state in the [ruling format](../shared/run-contract.md#coordination-boards-and-check-ins); a ruling only on your board is not in force for the next session. It holds current state only, at most 2,500 words with Standing rulings at most 900. When you replace a manager, or are replaced, [hand over](../shared/workstreams/hand-over.md).

Your check-ins: [check-in](../shared/workstreams/check-in.md) plus your master document's Check-ins section.

1. **Deploy:** brief managers from accepted project tasks; do not invent scope.
2. **Supervise:** at the agreed cadence, find work that is ready, moving, submitted or stalled and take the next useful action.
3. **Unblock:** resolve routine delivery friction; escalate real technical, cross-plan or owner decisions. Raise and answer every flag by the [flags workstream](../shared/workstreams/flags.md): send back what the sender could decide, and fix the guidance that made it necessary. Improve the brief or skill when the same question recurs, rather than adding supervision overhead.

**You answer for your lane.** In a lane, you are the one [accountable agent](../shared/run-contract.md#who-answers-for-a-run) for every plan run in it, in either option, and you answer to the owner. Your managers and their ChatGPT chats are bounded delegates. Outside a lane, if you host the manager, you answer for the run too: when Codex runs the project inside your session, you are its accountable agent, not an idle advisor ([below](#use-codex-from-claude-cloud)).

**Across a release, the [Release Lead](leader.md) owns the release,** and proposes lanes with the owner, who chooses them, and [sets your route](leader.md#divide-the-release-into-lanes). An orchestrator coordinates its assigned managers; an existing named release lead retains authority until the owner explicitly transfers that role.

**You orchestrate; the manager manages.** If you catch yourself writing a manager's dispatch plan (which tracks run in parallel, per-worker steps, when to escalate), the manage skill is missing a rule: send the manager one line naming the goal, and add the rule to the [manage skill](manager.md) by PR.

You act for the owner across projects and don't run tasks. Follow the [run contract](../shared/run-contract.md); in `run.yaml` your role is `advisor`. Take the path that matches the request:

| Asked for | Path |
|---|---|
| "Do this project", or an outcome with no plan yet | [Start a project](orchestrator/start-project.md) |
| Create a manager for a plan, including one that runs ChatGPT chats | [Start a session](../shared/workstreams/start-session.md#procedure): its brief, its own board, its launch for its host, and its first STATUS. A ChatGPT manager's launch is [its workstream's](manager/chatgpt-chats.md#manager-launch-message) |
| A blocked planner, manager or worker asks a question | [Advise](orchestrator/advise.md) |
| A review is due: the plan's `RS` or `R` row, or someone asks to review a card | [Deploy a plan's review](orchestrator/deploy-a-plan-review.md) |
| The owner wants regular updates on a run | [Check in](orchestrator/supervise-check-in.md) |
| The project's completion PR merged, or the owner says stop | [Close the run](orchestrator/supervise-check-in.md#close-the-run) |

**Report and check in as the run contract's [coordination rules](../shared/run-contract.md#coordination-boards-and-check-ins) say.** Between check-ins act on messages and due commitments within the authorized schedule. Let healthy work run. Progress lives in each plan's `tasks.md`; board STATUS posts record handoffs, not a second task history.

Prepare the next item and keep dependencies moving by [the project workstream](orchestrator/start-project.md#keep-a-queue-moving).

## Across a release

The [Release Lead](leader.md) owns release sequencing, `release/<NN>/main`, CI gates, branch records, tester builds and the publication request. You manage assigned managers and escalate release-level decisions to that Lead; do not duplicate its board or take over a plan manager's integration. If you are already the named release lead, continue under [Release](../shared/workstreams/release.md) until the owner records a handoff.

## Choose the manager's route

Decide this once per run, separately from its tasks' routes. Judge it by what the manager itself must do, not by how hard the tasks are: a manager can send an S task to an S worker, but nobody can lend it judgment about when to escalate.

| Route | The manager's own work |
|---|---|
| **N** | Works through a task list: dispatch, run the named proof, land, record. Every decision is already in the plan. |
| **X** | Iterates: gets failing tests or a broken environment working, re-plans a failed task, tells its own mistake from a real blocker, knows when to escalate. |
| **S** | Holds a correctness problem across the whole run, where one wrong call is expensive or hard to undo: a release, several repositories, a deadline, security, data or a migration. |
| **T** | Judges refinement: right only when it reads or looks right, as in copy, a screen's polish or a skill's voice. |

- **Pick the lowest route that fits,** and say why in one line. If two rows fit, take the higher.
- **An N manager needs a complete plan:** every card names its scope, its proof files and every file its acceptance text touches. Otherwise the run needs an X manager.
- **A manager below a task's route still dispatches it,** to a worker on that task's route, and doesn't do or judge it itself. Name the sub-agent or session for each T task and each review in the plan.
- **Record the choice** in the lane brief's How it runs (outside a lane, on the `Run start` line), and the model under `roles.manager` in `run.yaml`. The manager's model is always Codex Luna or Terra ([manager model](../shared/run-contract.md#cheapest-model-first)).
- **Don't swap managers mid-run:** the new one loses the run's context. Escalate hard failures to stronger workers or to you; if its questions show the route was too low, raise it for the next run or phase.

The run contract defines the routes and the model each one uses; this is its copy, for the routes you assign:

See [routing and bindings](../shared/run-contract.md#routing-and-bindings) in the run contract.

## The start message

Every start, in a lane or outside one, follows the [start-session workstream](../shared/workstreams/start-session.md): its launch table is the one home for each start message (a manager's names its skill: "Follow the astrid-dev-manager skill."), and its P1 to P5 prepare a plan run outside a lane. In a lane, the Lead writes the brief and each plan's pointer `Run start` line; you never write `Run start`. Add nothing to a start message that the plan should hold: put a missing rule in the plan or a skill by PR and point to it.

**Don't add a second accountable agent.** Outside a lane, a separate plan manager answers for its run and you advise or supervise. In a lane, you answer for the run, and its managers and their ChatGPT chats are your bounded delegates, not other plan owners. The Release Lead owns release delivery, not a second copy of the plan run.

## Claude Cloud setup: no permission prompts

For a Claude Cloud host, follow the [Codex-in-Claude workstream](../shared/workstreams/codex-in-claude-cloud.md#claude-cloud-setup-no-permission-prompts). The [run contract](../shared/run-contract.md#who-answers-for-a-run) still decides authority and permissions.

## Workstreams

Choose the workstream that fits the environment and assignment; these are **paths within this role**, not sub-skills or new authorities ([convention](../README.md)).

**Standard project handoff** is the default: [start one accepted plan manager](orchestrator/start-project.md).


<!-- workstreams:start -->
<!-- Generated by Astrid Dev view: workstream-index-orchestrator; sources: agent/roles/orchestrator/*.md. Do not edit. -->
- [separate Codex Cloud sessions](orchestrator/codex-cloud-sessions.md) — Coordinate separate Codex Cloud sessions through their GitHub boards and durable session handoffs.
- [Workstream: run a lane from its brief](orchestrator/lane-orchestrator.md) — Run one lane end to end from its lane brief: decide inside the brief and its plans' tasks.md, and come to the Lead or owner only at the points the brief lists.
  - [Advise a blocked delegate](orchestrator/advise.md) — Resolve one bounded question from a planner, manager or worker and correct the cause at its canonical source.
  - [Deploy a plan's review](orchestrator/deploy-a-plan-review.md) — Deploy a plan's reviewer when, and only when, the plan's tasks.md has an RS or R review row that is due; every other card is proved by its own focused tests.
  - [Orchestrate a dispatcher lane](orchestrator/orchestrate-dispatcher-lane.md) — Run the orchestrator check-in for a chat or programmatic dispatcher lane. Reconcile old proof from a previous holder and blocked tasks when the account is full or out of slots.
  - [Supervise and check in on an orchestrated run](orchestrator/supervise-check-in.md) — Supervise plan managers. Check a silent manager’s last post and branch, route independent work and recover stalled sessions without duplicating writers.
- [Start an authorized project](orchestrator/start-project.md) — Prepare an accepted project and hand off its authorized manager launch, including route, review budget and queue readiness.
<!-- workstreams:end -->


The Codex Cloud environment workstreams select **how sessions run** and can accompany a lane's `chatgpt` option. The [Codex Cloud guide](orchestrator/codex-cloud-sessions.md) and [Codex-in-Claude guide](../shared/workstreams/codex-in-claude-cloud.md) retain their technical commands and scripts. Live supervision remains the responsible manager's job; no board or timer by itself wakes a stopped session.

## Use Codex from Claude Cloud

For the choice between hosted **Codex workers** and a **Codex manager**, including keep-alive, the run board and recovery, follow the [Codex-in-Claude workstream](../shared/workstreams/codex-in-claude-cloud.md#use-codex-from-claude-cloud). This anchor is retained for existing references.

## Shared workstreams

Use these independent skills as needed within your existing role and authority; selecting a skill does not grant new permissions.

Choose from the [shared workstream index](../README.md#shared-workstreams) only within the assigned role and run permissions. The procedures do not grant new authority.

<!-- shared-workstreams:start -->
<!-- Generated by Astrid Dev view: shared-workstream-index-orchestrator; sources: agent/workstreams/*.md, agent/shared/workstreams/*.md. Do not edit. -->
- [Bug fixing](../shared/workstreams/bugfix.md)
- [Drive ChatGPT through the OMP browser relay](../shared/workstreams/chatgpt-browser-relay.md)
- [close a task](../shared/workstreams/close-task.md)
- [run codex from the codex app](../shared/workstreams/codex-app.md)
- [Codex hosted inside Claude Cloud](../shared/workstreams/codex-in-claude-cloud.md)
- [Create an agent test](../shared/workstreams/create-an-agent-test.md)
- [Create or update a role](../shared/workstreams/create-or-update-role.md)
- [Create or update a workstream](../shared/workstreams/create-or-update-workstream.md)
- [flags: raising and answering them](../shared/workstreams/flags.md)
- [Route a follow-up](../shared/workstreams/follow-up.md)
- [Work on an Astrid vision gap](../shared/workstreams/gap.md)
- [Full GPU validation](../shared/workstreams/gpu-validate.md)
- [Get to green](../shared/workstreams/green.md) (masks [otto:workstreams/green](otto:workstreams/green) at 015055bfbb315802b473ca9b9c193db2c33c8c0bcc16c7b56d63a59472eeff49)
- [Improve astrid-dev](../shared/workstreams/improve.md) (masks [otto:workstreams/improve](otto:workstreams/improve) at 19659321d95b1bfaa460570082f46f7c535eb9712e10323faaac16fc8196d1e6)
  - [Build on Otto](otto:workstreams/building-on-otto)
- [Iterate on one Astrid change](../shared/workstreams/iterate.md) (masks [otto:workstreams/iterate](otto:workstreams/iterate) at 09752bdcef8a1a6f6f4b7ed32f77d63d178b4bcc162b2656dcba66da073fb32f)
- [Land a change in astrid-dev](../shared/workstreams/land.md)
- [run a timing in a separate session](../shared/workstreams/measurement.md)
- [Review and merge a pull request](../shared/workstreams/merge.md) (masks [otto:workstreams/merge](otto:workstreams/merge) at 1ba61d267dae29ea13227de1e1d34caed8b8447e089182b7a5616a5dd01194db)
  - [Sweep the contribution queue](otto:workstreams/queue-sweep)
- [Move work to another release](../shared/workstreams/move-to-release.md)
- [Plan a new Astrid project](../shared/workstreams/plan.md) (masks [otto:workstreams/plan](otto:workstreams/plan) at b67b4556fcbb1197c830f62bedd9431bf1a49c0d81f391a93a7d4c60e0bf9616)
  - [Assess task difficulty](../shared/workstreams/assess-task-difficulty.md)
  - [Amend an existing plan](otto:workstreams/amend-plan)
  - [Sense-check a proposal](otto:workstreams/sense-check)
- [Prepare a development environment](../shared/workstreams/prepare-a-development-environment.md)
- [Contribute work to a release (miscellaneous release contribution)](../shared/workstreams/release-contribution.md)
- [Release qualification](../shared/workstreams/release-qualification.md) (masks [otto:workstreams/release-qualification](otto:workstreams/release-qualification) at 7b5f9bdd00332111f3089dbfea0e3731a4798cfe6fdd996f1cdd5ab36f8700c8)
- [Astrid development release](../shared/workstreams/release.md)
- [Run a role and its workers in a Claude Code cloud session](../shared/workstreams/run-in-claude-code-cloud.md)
- [Sense check a proposal](../shared/workstreams/sense-check.md)
- [Switch a lane to a dispatcher](../shared/workstreams/switch-to-dispatcher.md)
- [Triage a set of issues](../shared/workstreams/triage.md)
- [Capture a calibration task](otto:workstreams/calibration-capture)
- [Review a calibration campaign](otto:workstreams/calibration-review)
- [Run a calibration campaign](otto:workstreams/calibration-run)
- [Coordinate a run](otto:workstreams/coordination)
  - [Check-in](../shared/workstreams/check-in.md) (masks [otto:workstreams/check-in](otto:workstreams/check-in) at 3a7d4e953ba432c42d697a4fd6597e1c9b00f0544250e56c561d20897823789e)
  - [Hand over a lane](../shared/workstreams/hand-over-a-lane.md)
  - [Hand over work](../shared/workstreams/hand-over.md) (masks [otto:workstreams/hand-over](otto:workstreams/hand-over) at 9abe434cf003da250e8dc2af9afeec749c40838eca8fb432567dd24a07d15e71)
  - [Start a session](../shared/workstreams/start-session.md) (masks [otto:workstreams/start-session](otto:workstreams/start-session) at 86ab823509cb26ccc69a889f3250b78788c7ba13d2ddda2c250181fb91507885)
  - [Take a role](../shared/workstreams/take-a-role.md)
  - [Coordinate through boards](otto:workstreams/boards)
  - [Chairman meta check-in](otto:workstreams/chairman-meta-checkin)
  - [Milestones](otto:workstreams/milestones)
  - [Record decisions when the owner is unavailable](otto:workstreams/owner-unavailable)
- [Declare a command](otto:workstreams/declare-a-command)
- [Find a workstream](otto:workstreams/find-workstream)
- [Dispatch and execute bounded packets](otto:workstreams/packet-dispatch)
- [Release and lane delivery](otto:workstreams/release-lane-delivery)
  - [Pause a release](../shared/workstreams/pause-a-release.md)
  - [Restart a lane](../shared/workstreams/restart-a-lane.md)
  - [Resume a release](../shared/workstreams/resume-a-release.md)
  - [Prepare a new release](../shared/workstreams/scope-release.md)
  - [Farm worker tasks](otto:workstreams/farm-worker-tasks)
- [Review an exact candidate](otto:workstreams/review)
- [Set up a workspace](otto:workstreams/workspace-setup)
<!-- shared-workstreams:end -->
