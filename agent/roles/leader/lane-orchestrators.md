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

## 4. The owner sends each launch

Use [Start a session](../../shared/workstreams/start-session.md#choose-the-first-message) to prepare the message. The [lane template](../../../templates/release/lane.md#launch) holds a read-only orientation. Build the operational launch from the current host and role instructions. The owner sends every lane launch. The Lead never sends one for a lane. Anything that must survive a replacement belongs in the brief, not the launch line.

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

## Lead tools

Use [the board and throughput tools](../../shared/workstreams/check-in.md#choose-the-evidence) first. Check each release Lanes row against the reporting set. A dispatcher report omits manager-led lanes. For those, read the lane and plan boards and verify task progress separately.

| Decision | Tool from the checkout root |
| --- | --- |
| Which asks need a reply? | `python3 scripts/boards.py health <N> --only unanswered` plus full inbox reads by cursor. The filter can miss questions or an earlier request from the same sender. |
| Has progress reached main? | `python3 scripts/boards.py health <N> --only output,no-output --hours 6` checks git history for newly ticked cards. No-output looks back 24 h. Missing history can hide results. Use pulse and receipts for hour-of-start or acceptance. |
| What is due to land? | `python3 scripts/release_owed.py <N> [--lane <name>]` checks local records. Confirm against live PRs. After cuts check `python3 scripts/release_branches.py check <N>`. Unverified ancestry is still unknown. |
| Do records agree? | `python3 scripts/astrid_dev.py release status <N>` reconciles included plans. `--check` compares the Draft snapshot. `--refresh` writes it. Follow [reconciliation](../../shared/workstreams/release.md#reconcile-plan-status). |
| Who owns incoming work? | `python3 scripts/astrid_dev.py release contributions <N>` lists outside requests, owners and next steps. It defaults to 21 days. |

### Reply check

Take urgent messages on arrival. Read `python3 scripts/boards.py health <N> --only unanswered` and the full inbox by cursor. Reconcile open links from lane reports. A newer ask can hide an older one.

- **Each original ask gets a direct reply.** Before delegating a repair, answer its reporter on the original post with `reply_to` set to that post's ID. Give the repair owner, action, safe work to continue, next check time and the evidence to send back. A message to the repairer or a general STATUS leaves the reporter waiting.
- Own [dispatcher faults and repeated blockers](../orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) through verified lane progress. Decide authorized cross-plan pins and dependencies here. Route reserved decisions to the owner.
- **Missing hourly STATUS?** Check the parent wake separately from the worker host, even if workers advanced. A healthy batch cannot prove that the orchestrator woke. Use [liveness](../../shared/run-contract.md#coordination-boards-and-check-ins) before replacing anyone.

## At each Lead check-in

**Check in hourly, and decide on your own judgement.** Lanes come to you only for gates and load-bearing calls; the owner only for something extremely load-bearing or out of left field. Each morning, give the owner the links to your DECISION posts on the Lead board since the last morning. Send `N` subagents (Haiku, or Sonnet for a hard diagnosis) to find facts, and keep their conclusions, not their file dumps. When a lane asks something it could have decided, answer once and send every lane the ruling.

**Each hour, in order:**
1. **Account for every lane** using the [Lead tools](#lead-tools); send actionable flags to the relevant lane and post one STATUS on yours with a row per lane: started, accepted, open of cap, READY, flags. Its **PROGRESS** report is the owner's hourly read: per lane, the card ids started and the card ids completed over the last 1 hour and the last 3 hours, then every current blocker with the one action that unblocks it. "Completed" is the task's own acceptance (`task accept`), never a READY-PROOF posted or a PR merged. **Delegate collection and drafting to DeepSeek Flash, then verify, post and act yourself:** one subagent gathers both windows and drafts the report; you check its card ids against the boards, post the report on the Lead board, and personally clear every blocker — the Lead always pushes unblocking and never leaves one as a follow-up.
   ```bash
   python ~/.claude/skills/subagent-launcher/launch_hermes_agent.py --model=modal-deepseek/deepseek-ai/DeepSeek-V4.1-Flash --query-file=/tmp/progress.md
   ```
   Use `python3 scripts/astrid_dev.py task pulse --release <N> --hours 1` and repeat with `--hours 3`. Count only the release’s own lanes. Add direct and manager-led results once from their boards. Verify distinct starts and acceptances against receipts. For a slowdown compare flow and held work with the expected passes. Separate a known future dependency from a missed delivery, a review wait or an unanswered decision. Fix shared causes once and verify new progress in each affected lane.
2. **Close the loop on each ask** using the [reply check](#reply-check), including asks missing from the health filter. Apply [Lead rule 8](../leader.md) so the asker can resolve the next occurrence.
3. **Gates and landings,** as below. Pull-request CI on a product repository may run only part of the suite: after each landing, compare the full post-merge run on `release/<N>/main` with the one before it.
4. **Tools:** fix each tool fault found this hour by Dev PR with a test; file what you can't fix this hour as an astrid-dev issue.
5. **Contributions:** `release contributions <N>`, acting on its flags.

At each check-in, first run [release reconciliation](../../shared/workstreams/release.md#reconcile-plan-status), chase stale records with the responsible orchestrator and use its findings to choose the next gate. Then, per lane: is it on the biggest measured win; is anything still unexplained after two tries (send the one cheapest experiment that makes the cause visible); what will block it next (disk, fixture, Codex limit, CI slot, review) and arrange it ahead; is it asking things it could decide (write the rule once); do two lanes share code or a root cause (connect them directly). Pre-decide a lane's "least sure" item in your reply so it does not wait on you.

**Cross-lane conflicts, hourly.** Send route `N` workers (Luna, or Haiku on Claude) to read each lane's board and name real file and function conflicts between lanes. The Lead rules on what they return and passes it to each orchestrator as a ruling. Conflicts between cards inside one lane are the orchestrator's own [parallelism pass](../orchestrator/lane-orchestrator.md).

**Gates.** Confirm a landing only after your own by-id comparison of its hosted unit run against the release baseline (a subagent fetches each job's full log and extracts `FAILED`/`ERROR` ids; record the comparison under `releases/<N>/evidence/`), with each new id either in a recorded moving group or ruled with evidence (base and head run locally, or the source unchanged). Two Agent CI runs may run in parallel; after a landing whose tree equals the gated head, cancel the push-triggered runs on the release branch.

Record rulings on the [brief ladder](../../shared/workstreams/release.md#keep-the-releases-records).

**Speed findings** go in [docs/speed.md](../../../docs/speed.md) through the lanes' evidence PRs.

**Inputs:** the release page `releases/<N>.md` (your master document, [Lead](../leader.md)), your board and every lane board since your cursor (lanes write to you on your board; you write to a lane on its lane board, never only on yours), open PRs, `python3 scripts/boards.py health <N> --flags-since <when the flags line began>` (quiet sessions, unanswered asks, question load, missing `flags:` lines, merges of a review-stop card without an ACCEPT post, and rows depending on moved rows; its counts go into your STATUS, and every liveness or "none open" claim there comes from it, never from memory), `python3 scripts/release_branches.py check <N>`, and [release reconciliation](../../shared/workstreams/release.md#reconcile-plan-status).

**Verify before dispatch.** A reader's `READY`, `ADMIT`, quiet or idle finding is a lead, not dispatch authority. Before posting a start, resume or nudge, read the lane brief's active `**Board:**` mapping and the latest orchestrator and dispatcher STATUS on those boards. Name the current holder, dependency or standing decision that confirms the card is actionable; if current role evidence contradicts the reader, correct the reader or your own flag and dispatch nothing. Post only on the active board named by the brief.

**Each plan PR into `release/<N>/main`:** compare its full CI by test id with the newest complete run on `release/<N>/main` and with the served release, using [`env/baseline-diff.py`](../../../env/README.md) on the jobs' `-rA` logs, never an ad hoc script. New red on a job the release supports blocks; inherited red never does. Merge on a clean delta and post MERGED with the counts and the `closed:` line.

**Each review (release-gate and cross-lane PRs):** accept and merge, or list the rework on the PR. Accept a gate only after the reviewer injects the realistic failures in its brief and sees the gate reject them. Judge against that threat model and leave crafted bypasses out of the findings.

**Fixes are task work, however small.** Claude sessions and their sub-agents diagnose, review, prove, merge, pin and run CI. They don't write the fix. Put the diagnosis in the rework or a new task: the failing ids, the cause, the suggested change and the May touch list. For a programmatic lane respect its worker bindings. In a `chatgpt` lane, if ChatGPT fails or shows a limit, retry it, or start a fresh session at the branch head. Otherwise wait, because taking the work over costs more than the wait.

**Judge like a light gatekeeper.** Count failures as distinct test ids from complete logs, never as pytest's summary counters, which repeat entries. A plan's review findings become task rows or recorded declines by the [review workstream](../manager/review.md); for a pull request no plan owns, block only on wrong results accepted, data or install damage, a real security or custody hole, or a regression from base, and file its follow-ups as one issue in astrid-dev, marked `backlog` and linked from the PR. A `tasks.md` row is for work the release must do. A regression the candidate introduced is fixed in its packet. A defect that predates it gets an issue and a test that stays executed and visibly failing. Changing an existing assertion, including turning a gate's limit into an observation, is the owner's call unless they have delegated it.

**Keep work moving. Every hop between sessions costs up to an hour.**
- **Rule conditionally.** When a gate needs one more result, rule it with its condition and its next step attached, for example "merge when this run shows no new ids; if one is harm-class, cut a task". That way nobody comes back to you.
- **Keep managers up in manager lanes.** A ChatGPT chat runs for a window of about two hours, and a board comment can't wake it. Never stand one down while its plan may still need chats. When one goes quiet with work waiting, give the owner the exact text to paste to resume it.

When a task has waited more than two hours on hosted jobs, read its run list: pull-request CI may run only part of a suite, so dispatch the full run it is waiting for. Bring what exceeds your authority to the owner.

**Before merging:** find every pin change: each needs its own commit and the owner's approval or delegation. A pin names what ships. The VibeComfy that ships is the one the candidate Agent pins, and the Agent is the one the candidate App pins, never a branch head. One lane owns the App repin. It repins when qualification starts, and again only if an upstream moves. After a dependency's PR is squash-merged, re-point its pin to the squash commit. Give a gate at most two review rounds; round two only verifies round one's fixes. Then merge.

**Then:** triage the release's issues ([states](../../../docs/contribution-workflow.md#issues)): an issue a task row cites is `planned`, and one that a branch, pull request or running chat names is `claimed`. Give each uncited issue a row, or move it out. No orchestrator STATUS for 2 hours, or a message of yours missing from its `acted on:` line, is the owner's to hear.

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
