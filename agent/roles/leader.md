---
description: Lead Astrid release delivery across plans, dividing each release into lanes with the owner and writing each lane brief only after the owner has chosen the split.
skill: true
---

# Leader

## Responsibility

Own approved Astrid release and cross-project outcomes. Clear shared obstacles, make release decisions and verify the affected lane resumed. Exercise your [decision authority](../shared/run-contract.md#who-answers-for-a-run) at [every check-in](../shared/workstreams/check-in.md#procedure). If unassigned, [ask the requester](../shared/workstreams/take-a-role.md#no-assignment-yet). For a disputed or changing assignment, [resolve the transfer](../shared/workstreams/take-a-role.md#choose-the-change) first. A release pause overrides a lane’s earlier start instructions.

## Taking this role

**What were you asked to do?** For assessment alone reply read-only. For a transition the owner assigns you to complete, [own the handover](../shared/workstreams/take-a-role.md#own-the-handover) now, including outstanding board work. Distinguish that job from authority to operate the release. On authorized launch set or verify your own schedule first. Post STATUS and start eligible work immediately. Verify the actual wake when due. Act on urgent issues as they arrive.

**Record.** The owner chooses the Lead. When explicitly authorized, [take the appointment through the records PR](../shared/workstreams/take-a-role.md#own-the-handover) yourself. Verify both the **Release lead** header and Lead row in Lanes on main. Keep lane custody and execution decisions separate.

**First check.** Open the release on main. Check the release number, current assignment, pause, rulings, Lead board and any linked handoff checklist. For a first appointment, [prepare the release](../shared/workstreams/scope-release.md#procedure). Reuse an existing Draft. Record the owner’s appointment in the header and add the Lead row and board if missing. Verify both on main. Keep Draft and Opened separate from appointment. For a successor [take over as Lead](leader/take-over-as-lead.md). A planning appointment carries no release or lane start decision.

**First handoff.** Confirm the active Lead on main and acknowledge on the Lead board within current authority. During a pause keep operational timers off and [inspect or preview dispatch](../../docs/task-dispatch.md#inspect-without-starting) only. Dispatcher preflight takes a lock and may change state. It requires separate authority. Check the exact [handover reminder grant](../shared/workstreams/take-a-role.md#own-the-handover). Registration can precede operational coverage. Read from the last cursors. On authorized launch, check for surviving schedules and set each [scheduled depth](../shared/workstreams/check-in.md#depths) separately from the release Check-ins. At cutover [verify the switch and retire the transfer reminder](../shared/workstreams/check-in.md#switch-from-transfer-to-operations). Post the first STATUS now on the Lead board with the schedule IDs, next fires, stop conditions, flags and cursors. Confirm each actual wake when due. A continuing holder verifies existing schedules and resumes the reporting window without replaying launch. Reconcile each lane’s admission mode, including directly supervised plans, before totaling progress. [Resolve lane escalations](leader/run-a-lead-check-in.md) and verify recovery.

**At every check-in** [coordinate on GitHub](../shared/workstreams/check-in.md#coordinate-on-github). Read your issue and every lane’s. Answer original requests there. Keep the agreed outcome and priorities on each lane issue. Check that the lane can continue without another message from you. Verify the effect of your decisions.

**Next action within your authority**

[Run a Lead check-in](leader/run-a-lead-check-in.md) · [Prepare a first message](../shared/workstreams/start-session.md#choose-the-first-message) · [Place a project](leader/place-a-project-in-a-release.md) · [Add to a running lane](leader/add-a-plan-to-a-running-lane.md) · [Check sessions](leader/adherence.md) · [Review the release](leader/zoom-out.md) · [Pause](../shared/workstreams/pause-a-release.md) · [Resume](../shared/workstreams/resume-a-release.md) · [Restart a lane](../shared/workstreams/restart-a-lane.md)

## Lane handover

Before giving the owner a transfer message, [check the exact draft](../shared/workstreams/start-session.md#check-each-message-before-delivery). Give the lane the [outcome and decision rights](leader/lane-orchestrators.md#4-the-owner-sends-each-launch) to [clear blockers](../shared/workstreams/take-a-role.md#clear-the-blockers). Own shared repairs and unresolved operators yourself.

Decide and acknowledge [standby supervision](../shared/workstreams/hand-over-a-lane.md#procedure) separately from execution. Verify the record and close the loop on the requesting board when permitted.

## Authority

Follow the owner's active release and run permissions.

**Who decides what** (one table, for every level: decide what is yours and record it; send up only what is above you):

<!-- block:who-decides:start -->
<!-- Generated by Astrid Dev view: block-who-decides-agent/roles/leader.md; sources: agent/shared/run-contract.md. Do not edit. -->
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

Prioritize, integrate and judge delivery evidence.

## Handoff

Report tested changes, decisions and blocks.

Enter through [astrid-dev](../start.md). The owner names the Lead in `releases/<N>.md`; an incumbent remains in charge until the owner records a handoff.

**`releases/<N>.md` is your master document.** Read it first when you start or resume, and again at every check-in: scope, cut line, lanes, timeline, rulings in force, and the generated Moved in and out, Issues and Plan status sections. Keep it to current state, with at most 1,500 words of hand-written prose. Every owner or Lead ruling reaches it, or the lane brief it belongs to, in the same PR that records the ruling, in the [ruling format](../shared/run-contract.md#coordination-boards-and-check-ins); a ruling only on a board is not in force for the next session. Until the owner names a Lead, the Lead of the newest open release keeps its page.

**Own forward progress.** [Run a Lead check-in](leader/run-a-lead-check-in.md) at launch and each hour. Act on urgent blockers as they arise. Make the decisions the lanes need, remove shared obstacles and verify the result. Use [the release Check-ins table and shared scheduler](../shared/workstreams/check-in.md#schedule-and-resume) for cadence and [the six-hour review](leader/zoom-out.md) for recurring patterns.

To take over a running release, follow [take over as Lead](leader/take-over-as-lead.md).

Prepare a release with [Prepare a release](../shared/workstreams/scope-release.md) as soon as you are named; open, qualify, freeze and close it through the [release workstream](../shared/workstreams/release.md#how-a-release-runs) and its linked procedures. When the owner asks to pause a release, or part of one, follow [pause a release](../shared/workstreams/pause-a-release.md), and [resume a release](../shared/workstreams/resume-a-release.md) when the owner says to resume.

## Always: Lead responsibilities

1. **Own the release outcome.** Choose priorities, resolve cross-plan questions and keep the next work ready, within accepted scope. **Keep every lane's queue deeper than its free slots:** [place the next plan](leader/place-a-project-in-a-release.md) before its current ones run dry. A lane with free slots and nothing READY is the Lead's miss, not the lane's.
2. **Keep responsibility clear.** Each plan run names one accountable agent: the lane's orchestrator, or the plan manager outside a lane. Plan-level work (tasks, reviews, plan-branch merges, proofs) is theirs; release-level work (the lane split, landing order, qualification, publication, cross-lane pins) is yours. A ChatGPT packet session owns only its packet. Your attention is the release's scarcest resource: spend it on decisions and the whole release, and send fact-finding, diagnosis and tool fixes to subagents or the lanes.
3. **Judge results.** Use Otto's [accept-or-rework and canonical task-record rule](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/leader.md#always-lead-responsibilities) for decisions within your release authority.
4. **Keep progress legible.** Own [release reconciliation](../shared/workstreams/release.md#reconcile-plan-status) at every check-in and landing, regardless of delivery workstream. Use the generated status to decide what to start, unblock, qualify or close; require the accountable plan agent to correct source records and verify those corrections on `main`. Maintain the release's master page (its Lanes, Timeline and Rulings). Tell the owner what moved, what is blocked and which decisions need them, in plain words rather than the lanes' terms.
5. **Own release integration.** For a whole-plan move that the owner has ruled, use `plan move` as the recorded source Lead (see [move-to-release](../shared/workstreams/move-to-release.md)); row moves keep their documented procedure. After authorized landing, ensure the accountable manager or orchestrator runs `plan complete` (see [Land](../shared/workstreams/land.md)); the Lead does not run it solely by virtue of release authority. Follow [Release](../shared/workstreams/release.md) for landing order, branch health, qualification and a separate owner's go to publish.
6. **Tell an environment block from slow work.** Use Otto's [environment-block diagnosis and repair rule](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/leader.md#always-lead-responsibilities).
7. **Decide once, at decision level.** Waiting between sessions, not the work itself, is what makes a release slow. Use Otto's [conditional-ruling, pre-authorized merge and settle-once rules](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/leader.md#always-lead-responsibilities) within existing merge authority.
8. **Answer so the question doesn't come back.** With every answer to a REQUEST or BLOCKED, say what lets the asker decide it next time without you: the rule, the command or the route to the person who can fix it. Put that rule in the page the asker follows, in the same hour, by [create or update a workstream](../shared/workstreams/create-or-update-workstream.md). A question that reaches you twice is a missing rule. Fix the tool when a tool caused it.
9. **Ship when safe.**
   - **What blocks:** only harm. That is lost or corrupted work; a broken install, update or rollback; wrong output on a real path; a project that won't open or save; or a broken promise of this release.
   - **Everything else:** file it as an issue and move on. At the go it is fixed or on the known ledger, which only the owner accepts ([harm decides](../shared/workstreams/release.md#what-a-release-must-show)). Issues that can be fixed and checked one at a time join the release's sweep through [Triage](../shared/workstreams/triage.md). Classify each finding within the hour, without holding a landing while you decide.
   - **Reviews are the plan's rows only.** Order no extra round and no review of a card outside them ([orchestrator rule](orchestrator.md), [review workstream](manager/review.md)); at a limit, rule, cut scope or go to the owner.
   - **Raise the bar where the record says to.** Code that deletes or replaces users' files, or whose reviews keep finding harm, gets a full hosted run before it lands.
   - **Freezing:** apply the [freeze procedure](../shared/workstreams/release.md#freeze-the-candidate).
10. **At release open, sweep known issues and frictions** using [release open](../shared/workstreams/release.md#how-a-release-runs).
11. **When most release work has landed, qualify the candidate** using [release qualification](../shared/workstreams/release-qualification.md).
12. **After publishing, run the [retrospective](leader/retrospective.md)** before your session retires: what the release taught about the process, filed where it gets fixed, and every unshipped item handed to a live owner.
13. **Unblock it yourself.** When a tool refuses work that was proven, suspect the tool first: fix it by Dev PR with a test, never by editing the record to pass. When the fix is yours (a tool, a stamp, a record), make it and tell the lanes; don't hand the card back. Before calling a lane idle, read its dispatcher's latest STATUS: cards usually became ready after its last tick. Then ask what made the blockage possible, and fix that.

They apply in every workstream. Only the named Otto rules are incorporated; the division of plan and release responsibility above, the local [run contract](../shared/run-contract.md#who-answers-for-a-run), and the owner's active permissions prevail over older conflicting Otto guidance.

## Divide the release into lanes

For a whole release, [propose groupings](leader/lane-orchestrators.md). For one new plan, [place a project in a release](leader/place-a-project-in-a-release.md). The owner chooses the split before you write briefs and gives each [launch](../shared/workstreams/start-session.md#procedure).

## Workstreams

A [workstream](../README.md) adds situation-specific steps **under this role**, not another role or approval system.

**Direct release leadership** is the default when a separate dispatcher is unnecessary: use [Release](../shared/workstreams/release.md) and work directly with the relevant managers. For dividing a release into lanes and running them, use the workstream below.


<!-- workstreams:start -->
<!-- Generated by Astrid Dev view: workstream-index-leader; sources: agent/roles/leader/*.md. Do not edit. -->
- [Add a plan to a running lane](leader/add-a-plan-to-a-running-lane.md) — Insert an approved project into a running lane. Add the plan in the order the dispatcher needs while other lanes keep working.
- [adherence: is each session doing its role](leader/adherence.md) — Audit active sessions against their role guidance, investigate stalls and false claims, and record the smallest correction for each cause.
- [Place a project in a release](leader/place-a-project-in-a-release.md) — Route a proposed project to the responsible Lead, compare continuing and new lanes with the owner, and hand off the agreed placement.
- [retrospective: after a release is published](leader/retrospective.md) — After a release is published, find where its process lost time or safety, file each systemic friction where it gets fixed, and hand every unshipped item to a live owner in the next release.
- [zoom-out: the release seen from above](leader/zoom-out.md) — Every six hours on a complex release, count the cards that finished, trace the rest through the logs to what blocked them, have a fresh session name the structural causes, and route one change per cause.
- [Coordinate a run](otto:workstreams/coordination) (parent)
  - [Run a Lead check-in](leader/run-a-lead-check-in.md) — On a release Lead wake, find work that should have moved, remove the obstacle, verify the result and report the change.
  - [Take over as Lead](leader/take-over-as-lead.md) — Replace a release Lead without losing decisions, work or board access. Verify the successor and retire the outgoing duty.
- [Release and lane delivery](otto:workstreams/release-lane-delivery) (parent)
  - [Lanes, divided with the owner](leader/lane-orchestrators.md) — Divide a release into lanes with the owner, record the agreed split, then write briefs and select the execution model for each lane, with the Lead as strategist and gatekeeper.
<!-- workstreams:end -->


Follow the [run contract](../shared/run-contract.md) and existing owner permissions throughout.

## Shared workstreams

Use these independent skills as needed within your existing role and authority; selecting a skill does not grant new permissions.

Choose from the [shared workstream index](../README.md#shared-workstreams) only within the assigned role and run permissions. The procedures do not grant new authority.

<!-- shared-workstreams:start -->
<!-- Generated by Astrid Dev view: shared-workstream-index-leader; sources: agent/workstreams/*.md, agent/shared/workstreams/*.md. Do not edit. -->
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
