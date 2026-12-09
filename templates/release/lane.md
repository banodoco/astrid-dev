# Lane brief — <lane>

**Lane:** <lane>
**Releases:** <N>, continuing in <M>
**State:** <prepared, running, paused or done>; <one line of note>
**Go:** <Pending while prepared; otherwise the owner's go: date, the owner, and a link to where the owner gave it>
**Orchestrator:** route <X or S>; session <session id, once started>
**Reviewer:** each plan's manager starts one per review, by the [review workstream](../../agent/roles/manager/review.md); name the high-judgment route for this lane's tools
**Board:** `board: lane <lane>`, the orchestrator's board, linked once opened; each plan's manager has its own `board: lane <lane> plan <PP>`, linked in Roles

This brief is the orchestrator's master document ([orchestrator](../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the <lane> lane runs. Its plans, order, rulings and limits live here; the release brief and each plan's `tasks.md` link to it and never copy it.

## Outcome

<The end state for this lane, in a few sentences.>

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| <PP> <title>, `plans/<PP>-<slug>/plan.md` | <N> | <Now, or the joins: the units that must merge first> | <repository and branch `release/<N>/plan-<PP>`, at `<SHA>`, with its base> |

## Queue

The execution-units tables in each plan's `tasks.md` are the queue. Link each plan's `tasks.md` here, one link per plan (`plans/<PP>-<slug>/tasks.md`); never copy its table.

## How it runs

**Option:** <hosted or chatgpt> <A `chatgpt` lane run by one deployer keeps `chatgpt` here and adds the Deployer and Ember lines under Roles ([switch a lane to a deployer](../../agent/shared/workstreams/switch-to-deployer.md)).>

`hosted`: a Claude orchestrator runs a Codex worker per card by `codex exec`, or a Codex manager it hosts when this brief says so. `chatgpt`: one Codex-app manager per plan, on Luna or Terra ([manager model](../../agent/shared/run-contract.md#cheapest-model-first)), runs [its ChatGPT chats](../../agent/roles/manager/chatgpt-chats.md); this brief names only its values (the chat cap, who merges, any extra proof). Fallbacks are the [run contract](../../agent/shared/run-contract.md#coordination-boards-and-check-ins)'s, item 8.

- **Start.** As the [start-session workstream](../../agent/shared/workstreams/start-session.md#procedure) says: open the lane board first, then post one STATUS. <Only this lane's own startup checks, each posted as one STATUS line: passed or failed.>
- **Dispatch.** As [run a plan's ChatGPT chats](../../agent/roles/manager/chatgpt-chats.md) says for `chatgpt`, or the [lane procedure](../../agent/roles/orchestrator/lane-orchestrator.md) for `hosted`, with routes and modes from the [run contract](../../agent/shared/run-contract.md#routing-and-bindings). <Only this lane's choices: the in-flight cap, and whether the first unit runs alone.>
- **Proof.** As the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests) says: the plan's manager proves each task on the merged tree, and the accountable agent runs the plan's full proof when the plan is ready. <Only this lane's choices: where the proof runs (which machine or host).>
- **Reviews.** As the [review workstream](../../agent/roles/manager/review.md) says: each plan's manager runs its reviews and farms out the findings; which cards need one is set by the plan, never by route ([run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries)). <Only this lane's list: the review rows that gate a plan.>
- **Check-ins.** As [check-in](../../agent/shared/workstreams/check-in.md) says; this lane's rows are in the Check-ins table below.
- **Merges.** As the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests) says: the plan's manager merges tasks into plan branches; the orchestrator accepts each finished plan and opens its PR into `release/<N>/main` for the Lead to merge. <Only this lane's choices: the order plans land in.>

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | none | <end condition> |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for every plan in this lane ([who answers for a run](../../agent/shared/run-contract.md#who-answers-for-a-run)); signs its comments `<lane>-orchestrator`. <Only this lane's additions to what it may do without asking.>
- **Manager or chat sessions:** as their role pages say ([manager](../../agent/roles/manager.md)); each manager's board. <Only this lane's differences.>
- **Deployer:** <Only in a lane run by one deployer instead of a manager per plan; otherwise delete this line.> `<lane>-deployer-manager`. Plans: <PP, PP and PP>. It follows [deployer](../../agent/roles/deployer.md) and [deploy ChatGPT chats](../../agent/roles/deployer/chatgpt.md). `task ready` reads this line.
- **Ember:** <on or off; delete with the Deployer line.> When on, `N` cards run as Muse Ember workers by [deploy Muse Ember workers](../../agent/roles/deployer/ember.md), and `X`, `S` and `T` cards and every review stay in ChatGPT ([Muse Ember route](../../agent/shared/run-contract.md#muse-ember-route-for-n)).
- **Reviewer:** started by each plan's manager, one per review ([review workstream](../../agent/roles/manager/review.md)).
- **Advisor:** the chain in the [run contract](../../agent/shared/run-contract.md#who-answers-for-a-run). <Only this lane's differences.>
- **Owner:** <see Owner only.>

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

The owner sends this one line to a new orchestrator session ([start a session](../../agent/shared/workstreams/start-session.md#procedure) is its one home):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/<N>/briefs/<lane>.md on banodoco/astrid-dev main. Created by session <creator session id>, signing <creator sign-off>.
```

## Status

Read `python3 scripts/astrid_dev.py release status <N>` and this lane's board. Do not keep a second copy here.
