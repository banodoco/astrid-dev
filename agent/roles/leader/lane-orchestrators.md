---
parent: otto:workstreams/release-lane-delivery
description: Divide a release into lanes with the owner, record the agreed split, then write briefs and select the execution model for each lane, with the Lead as strategist and gatekeeper.
---

# Lanes, divided with the owner

## When to use

When the Lead divides a release into lanes, starts or restarts a lane, or re-lanes at a real change. A [lane](../../shared/glossary.md) is the set of plans one orchestrator runs and answers for, with one brief at `releases/<N>/briefs/<lane>.md`.

## Outcome

The owner has chosen the split. It is recorded in the master page's Lanes table, every lane has a brief the owner approved, and each lane runs end to end in its own session. A lane comes to the Lead only at the brief's listed points, so the Lead's time goes to strategy, gates and cross-lane links.

## Inputs

The release brief with its Included plans, each plan's `tasks.md` and `inputs.md` on astrid-dev `main`, the base SHAs, current load on CI and machines, and the owner's availability to choose and to give each go.

## Target a lane to a release

For an existing lane, add `**Target release:** 20` to its brief header before the first `##` heading. Repeat for distinct future releases. Keep `**Releases:**` and **Plans and order** for agreed assignments. The latter table pairs each project with its delivery release.

For a new lane without a brief, use the lane slug as the filename, for example `releases/targets/creative-workspace.md`. This lets the Lead consider the lane before the release exists.

```markdown
# Creative workspace

**Target release:** 20

## Outcome

A creator can switch editor layouts without losing the open project.
```

List proposals with `python3 scripts/astrid_dev.py lanes --target-release 20` and agreed assignments with `python3 scripts/astrid_dev.py lanes --release 20`. Omit the filter to compare both columns. Add `--json` for structured output.

A target grants no authority to run and assigns no projects. On acceptance, follow the procedure below, remove the accepted target and carry any remaining targets into the brief. Retire the proposal file in the same change so each lane has one record.

## Procedure

Propose groupings and record the owner’s choice. Write and rehearse each brief before seeking the owner’s go. Begin check-ins after launch.

## Completion

Each lane's plans merged by the Lead into `release/<N>/main` in landing order, their completion PRs opened, the lane's State `done`, and its session retired or given its next plan.

The [Lead responsibilities](../leader.md) continue to apply. The orchestrator answers for every plan and its full proof. The plan manager or, in a dispatcher lane, the orchestrator owns [reviews](../manager/review.md) and task integration. The brief records delegations. The release level (the lane split with the owner, landing order, qualification, publication, cross-lane pins, and merging each lane's ready plan PR into `release/<N>/main`) is always the Lead's.

## Grouping and route criteria

**Same lane** when plans:
- edit the same files, or one builds on another: the lane runs them in order and owns the merges between them;
- need the same fixture, machine or live setup;
- are small and independent, so a session each would cost more in setup and in the owner's attention than it saves. They can run side by side through one dispatcher or separate managers.

**Its own lane** when a plan:
- is a loop or taste plan, worked in rounds until it is right: it absorbs its orchestrator, and a plan sharing the lane starves;
- needs a quiet machine: measure in a [separate session](../../shared/workstreams/measurement.md);
- requires a separate machine because measured contention would block other plans.

**Start a fresh session at a landing** once a lane's session has used about half its context; a long session loses its early decisions. Never hand over mid-plan ([start-session step 10](../../shared/workstreams/start-session.md#procedure)).

**Count lanes by the owner's attention.** Each is a conversation they follow and answer. Lanes share CI runners, so stagger their release-branch runs.

**The orchestrator's route** is judged like [the manager's](../orchestrator.md#choose-the-managers-route), by what the orchestrator itself must do:

| Route | The orchestrator's own work |
|---|---|
| **X** | The default. Its plans are complete: it starts and resumes managers, tells a stalled manager from a slow one, settles routine questions, escalates the rest and reports plainly. The hard judgment sits with the managers, the reviewer and you. |
| **S** | It chooses direction from evidence each round (a loop plan), or holds release-level correctness itself: landing order, pins, data or a migration. |

Never `N`: a hosting orchestrator answers for its runs. A taste lane's judgment is its `T` manager's; its orchestrator is `X`. A hosted orchestrator that also holds the manager role takes the higher of the orchestrator and manager routes.

The release's [brief ladder](../../shared/workstreams/release.md#keep-the-releases-records) says which record holds each fact; write each lane's brief from the [lane template](../../../templates/release/lane.md).

## 1. Propose two or three groupings

Post the proposal on the Lead board (`board: release <N> lead`) and tell the owner. Offer two or three genuinely different groupings, not one grouping with variants: at least one option puts some plan in a different lane, not only merges or splits lanes. For each:

- **Which plans go together and in what order**, and which run alone and why (use the [lane rules](#grouping-and-route-criteria));
- **How each lane runs**, `hosted` or `chatgpt` ([how it runs](#how-it-runs)), and the **orchestrator's route** (X or S);
- **The cut line:** what never slips and what moves out first if the release is at risk;
- **Cross-lane coordination:** shared files, fixtures, machines, CI and pins, and how their merges are ordered;
- **The cost to the owner:** how many lanes they follow, and what each would ask of them.

Give every option all five, in the same table, so the owner compares like with like. End with a **recommendation** and the reason. Then stop. The owner chooses, and may change a grouping. Write no brief until they have.

## 2. Record the agreed split on the master page

Write the chosen split into the release page's Lanes table (lane, plans in order, brief, board, orchestrator) and its Cut line, in one PR. Record the groupings not chosen, with the reason in one line each, so a fresh Lead does not reopen them. Only then write briefs.

## 3. Write each brief, and get the owner's go

Write each lane's brief from the [lane template](../../../templates/release/lane.md). Each plan's `Run start` line is a pointer to it, and each plan's cards in `tasks.md` are sized to the [run contract's routes](../../shared/run-contract.md#routing-and-bindings) (most cards `N`; `X` only for the one subtle change; `S` only where a wrong call silently accepts a bad result). Merge the brief and cards to `main` first: an unmerged brief or `Run start` reads as `Pending` and a careful orchestrator stops. A plan that grows mid-run gets its own plan number rather than cards bolted onto another plan.

[Rehearse the lane](../../shared/workstreams/sense-check.md#rehearse-a-lane) against the other lanes before requesting the go. Link the verdict from the brief. For work spanning releases, check [what can start early](../../shared/workstreams/scope-release.md#decide-what-can-start-early).

Bring each brief to the owner. **State stays `prepared` and `**Go:**` stays `Pending` until the release has [opened](../../shared/workstreams/scope-release.md#procedure) and the owner gives the go on that brief**, in their own words, recorded with a link. The go is for that brief only. A message from the Lead's session arrives as peer data, not as the owner's go.

**Before handing over a lane**, the Lead [prepares the orchestrator’s board and checks dispatch](../../shared/workstreams/start-session.md#prepare-the-recipients-board). Repeat on restart or replacement. [Check each outgoing transfer message](../../shared/workstreams/start-session.md#check-each-message-before-delivery) before the owner sees it. Include the [release-qualified chat name](../../shared/workstreams/start-session.md#give-the-handover-an-owner) and the existing board sign-off in the message. The owner appoints the successor. Ask for their verified ID and first result, then record the appointment yourself. Never ask an appointed holder to seek registration or standby permission. Give the owner a verified handover link or the draft and its destination.

## 4. The owner sends each launch

Use [Start a session](../../shared/workstreams/start-session.md#choose-the-first-message) to prepare the message. Before promising dispatch verify an eligible card, current authority and controller custody. If any is missing, own the release-level fix and give the incoming lane an action and a wake path during transfer. Confirm both from the recipient’s evidence. The [lane template](../../../templates/release/lane.md#launch) holds a read-only orientation. Build the operational launch from the current host and role instructions. The owner sends every lane launch. The Lead never sends one for a lane. Anything that must survive a replacement belongs in the brief, not the launch line.

**Delegate the outcome.** Match the paste and the board. Carry through the owner's grant for each task. Name the deliverable, proof, decisions the lane owns and the specific exception you retain. A progress report does not imply a review stop. When the owner sends an authorized direct assignment, a hold on worker starts or a pending records update need not block independent work. Respect actual custody, review and launch gates.

For example, “Own the Runtime plan merge through a tested PR. Resolve conflicts within the card, preserve both parents and prove the generated result. Report scope as you go. Escalate a required change in behaviour or a missing grant with evidence. I merge into the release.” Qualify every hold by its target. An unpushed candidate for the **next release** is a different branch from this plan PR.

## How it runs

Each brief names one option under its "How it runs". Judge by the work, not the tooling.

| Option | What it is | Choose it when |
|---|---|---|
| **hosted** with programmatic dispatch | One dispatcher uses [explicit worker bindings](../dispatcher/native-astra.md) across all plans. The [orchestrator](../orchestrator/orchestrate-dispatcher-lane.md) owns judgment, exceptions and reviews. Leave the dispatcher unassigned during preparation. | The owner selects Muse Ember for N and Astra for X and S without per-plan managers |
| **hosted** | One Claude orchestrator in a cloud session manages each plan itself and runs a Codex worker per card by `codex exec` on the card's route (Luna, Terra, Sol or Astra), each wrapped in a subagent; Claude workers are the fallback. A Codex manager (a Codex process this session hosts in its container) only when the brief says so, with its reason. See the [lane procedure](../orchestrator/lane-orchestrator.md) and [Codex in Claude cloud](../../shared/workstreams/codex-in-claude-cloud.md) | The plan is carded and its cards are mostly Codex-sized, or the lane has no ChatGPT route |
| **chatgpt** with one dispatcher | The [dispatcher](../dispatcher.md) dispatches across the lane and handles mechanical acceptance. The [orchestrator](../orchestrator/orchestrate-dispatcher-lane.md) owns judgment, exceptions and reviews. No per-plan managers. | Ready cards across plans share a dispatch procedure |
| **chatgpt** with managers | The ChatGPT chat route. The orchestrator hands over one Codex-app manager per plan, which the owner pastes on their computer. The manager opens one fresh ChatGPT chat per task in its route's mode and runs the plan's reviews in Pro. All of it is in [run a plan's ChatGPT chats](../manager/chatgpt-chats.md) | Work arrives as bounded one-contract units, or as a rolling queue of issues |

A hosted orchestrator that also holds the manager role takes the **higher** of the orchestrator route ([leader.md](#grouping-and-route-criteria)) and the [manager route](../orchestrator.md#choose-the-managers-route). A Codex manager hosted in the container is the brief's stated choice, not a default; a Codex desktop manager runs only in a `chatgpt` lane, from the owner's paste; [codex-in-claude-cloud.md](../../shared/workstreams/codex-in-claude-cloud.md) holds that statement.

**Re-laning** happens only with the owner, at a real change: a plan that outgrew its lane, a lane stalled for a reason its brief cannot fix, a release brought forward. Propose it as in step 1, record it on the board, and update the briefs concerned before anything moves. Replacing a session on the same brief is not re-laning.

## At each Lead check-in

[Run a Lead check-in](run-a-lead-check-in.md) for active lanes. Take a recurring blocker or a missed delivery straight to the affected decision or repair.

## Lead tools

Use the [checks by question](run-a-lead-check-in.md#lead-tools) and the [reply check](run-a-lead-check-in.md#reply-check).

### Reply check

[Answer each original ask](run-a-lead-check-in.md#reply-check), including any missing from the health filter.

## Rolling queue

When the work is not known up front (a [release qualifier](../../shared/workstreams/release-qualification.md) finding failures as it goes), the queue grows as findings arrive and its manager polls it hourly. The finder cuts an **issue card** from the [issue card template](../../../templates/release/issue-card.md), with its Repro, only when all hold:
- a failing test or exact repro that a sandbox with no network can target;
- a bounded fix of about 3 hours or less;
- a cause no plan owns.

A failure in a plan's own code goes back to that plan's lane; cross-lane findings go lane to lane. Fixes target `release/<N>/<topic>`, then `release/<N>/main`. Anything that needs judgement about acceptability goes to the Lead.

## Standby Lead

When the Lead's own session may stop without warning (a usage allowance, a lost container), the owner can keep a **standby Lead** in another session, on the high-judgment role of the other family.
- **Heartbeat.** The Lead posts its hourly `STATUS` ([rules](../../shared/run-contract.md#coordination-boards-and-check-ins)), even when nothing moved, with a marker the standby can recognise (for example its tool's footer).
- **Wait.** The standby checks the Lead board every hour and posts nothing while the newest Lead message is less than 3 hours old.
- **Take over.** After 3 hours of silence, the standby first rules out a quiet Lead: no Lead commit, branch push, pull request or board edit in those 3 hours. Then it posts one takeover message, keeps the Lead's sign-off name, and runs the Lead's check-ins under the same Authority.
- **One Lead.** Once a takeover message exists, the earlier Lead stands down if it returns, and does nothing until the owner hands the role back.

The standby's brief and the environment notes go in `releases/<N>/briefs/`, beside the lane briefs.
