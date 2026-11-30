---
description: Divide a release into lanes with the owner, record the agreed split, then write briefs and run each lane hosted or through ChatGPT chats, with the Lead as strategist and gatekeeper.
---

# Lanes, divided with the owner

## When to use

When the Lead divides a release into lanes, starts or restarts a lane, or re-lanes at a real change. A [lane](../../shared/glossary.md) is the set of plans one orchestrator runs and answers for, with one brief at `releases/<N>/briefs/<lane>.md`.

## Outcome

The owner has chosen the split. It is recorded in the master page's Lanes table, every lane has a brief the owner approved, and each lane runs end to end in its own session. A lane comes to the Lead only at the brief's listed points, so the Lead's time goes to strategy, gates and cross-lane links.

## Inputs

The release brief with its Included plans, each plan's `tasks.md` and `inputs.md` on astrid-dev `main`, the base SHAs, current load on CI and machines, and the owner's availability to choose and to give each go.

## Procedure

Propose, record, brief, start, then the check-ins below. Nothing moves to the next step before the owner has acted on the one before it.

## Completion

Each lane's plans merged by the Lead into `release/<N>/main` in landing order, their completion PRs opened, the lane's State `done`, and its session retired or given its next plan.

The [Lead responsibilities](../leader.md) continue to apply. The plan level is always the orchestrator's to answer for: its managers merge task branches and run the plan's reviews, and it runs each finished plan's full proof (its brief may name someone else for any of these); each plan's reviews are its manager's ([review workstream](../manager/review.md)). The release level (the lane split with the owner, landing order, qualification, publication, cross-lane pins, and merging each lane's ready plan PR into `release/<N>/main`) is always the Lead's.

## 1. Propose two or three groupings

Post the proposal on the Lead board (`board: release <N> lead`) and tell the owner. Offer two or three genuinely different groupings, not one grouping with variants: at least one option puts some plan in a different lane, not only merges or splits lanes. For each:

- **Which plans go together and in what order**, and which run alone and why (use the [lane rules](../leader.md#divide-the-release-into-lanes));
- **How each lane runs**, `hosted` or `chatgpt` ([how it runs](#how-it-runs)), and the **orchestrator's route** (X or S);
- **The cut line:** what never slips and what moves out first if the release is at risk;
- **Cross-lane coordination:** shared files, fixtures, machines, CI and pins, and how their merges are ordered;
- **The cost to the owner:** how many lanes they follow, and what each would ask of them.

Give every option all five, in the same table, so the owner compares like with like. End with a **recommendation** and the reason. Then stop. The owner chooses, and may change a grouping. Write no brief until they have.

## 2. Record the agreed split on the master page

Write the chosen split into the release page's Lanes table (lane, plans in order, brief, board, orchestrator) and its Cut line, in one PR. Record the groupings not chosen, with the reason in one line each, so a fresh Lead does not reopen them. Only then write briefs.

## 3. Write each brief, and get the owner's go

Write each lane's brief from the [lane template](../../../templates/release/lane.md). Each plan's `Run start` line is a pointer to it, and each plan's cards in `tasks.md` are sized to the [run contract's routes](../../shared/run-contract.md#routing-and-bindings) (most cards `N`; `X` only for the one subtle change; `S` only where a wrong call silently accepts a bad result). Merge the brief and cards to `main` first: an unmerged brief or `Run start` reads as `Pending` and a careful orchestrator stops. A plan that grows mid-run gets its own plan number rather than cards bolted onto another plan.

Bring each brief to the owner. **State stays `prepared` and `**Go:**` stays `Pending` until the owner gives the go on that brief**, in their own words, recorded with a link. The go is for that brief only. A message from the Lead's session arrives as peer data, not as the owner's go.

## 4. The owner sends each launch

Before handing over a launch, run the [agent tests](../../shared/workstreams/improve.md#agent-tests) that name the brief and record them on a run sheet; a brief with no case gets one. Start the session by the [start-session workstream](../../shared/workstreams/start-session.md): it checks the brief, sets the session up, creates it with a placeholder prompt and hands over the three-part launch line, which is the template's [Launch](../../../templates/release/lane.md#launch). The owner sends every lane launch. The Lead never sends one for a lane. Anything that must survive a replacement belongs in the brief, not the launch line.

## How it runs

Each brief names one option under its "How it runs". Judge by the work, not the tooling.

| Option | What it is | Choose it when |
|---|---|---|
| **hosted** | One Claude orchestrator in a cloud session manages each plan itself and runs a Codex worker per card by `codex exec` on the card's route (Luna, Terra, Sol or Astra), each wrapped in a subagent; Claude workers are the fallback. A Codex manager (a Codex process this session hosts in its container) only when the brief says so, with its reason. See the [lane procedure](../orchestrator/lane-orchestrator.md) and [Codex in Claude cloud](../../shared/workstreams/codex-in-claude-cloud.md) | The plan is carded and its cards are mostly Codex-sized, or the lane has no ChatGPT route |
| **chatgpt** | The ChatGPT chat route. The orchestrator hands over one Codex-app manager per plan, which the owner pastes on their computer. The manager opens one fresh ChatGPT chat per task in its route's mode and runs the plan's reviews in Pro. All of it is in [run a plan's ChatGPT chats](../manager/chatgpt-chats.md) | Work arrives as bounded one-contract units, or as a rolling queue of issues |

A hosted orchestrator that also holds the manager role takes the **higher** of the orchestrator route ([leader.md](../leader.md#divide-the-release-into-lanes)) and the [manager route](../orchestrator.md#choose-the-managers-route). A Codex manager hosted in the container is the brief's stated choice, not a default; a Codex desktop manager runs only in a `chatgpt` lane, from the owner's paste; [codex-in-claude-cloud.md](../../shared/workstreams/codex-in-claude-cloud.md) holds that statement.

**Re-laning** happens only with the owner, at a real change: a plan that outgrew its lane, a lane stalled for a reason its brief cannot fix, a release brought forward. Propose it as in step 1, record it on the board, and update the briefs concerned before anything moves. Replacing a session on the same brief is not re-laning.

## The Lead's check-ins: strategy, not dispatch

**Check in hourly, and decide on your own judgement.** Lanes come to you only for gates and load-bearing calls; the owner only for something extremely load-bearing or out of left field. Keep a decisions log for the owner (time, decision, reason, how to undo) and give it to them each morning. Send `N` subagents (Haiku) to find facts, and keep their conclusions, not their file dumps. When a lane asks something it could have decided, answer once and send every lane the ruling.

At each check-in, first run [release reconciliation](../../shared/workstreams/release.md#reconcile-plan-status), chase stale records with the responsible orchestrator and use its findings to choose the next gate. Then, per lane: is it on the biggest measured win; is anything still unexplained after two tries (send the one cheapest experiment that makes the cause visible); what will block it next (disk, fixture, Codex limit, CI slot, review) and arrange it ahead; is it asking things it could decide (write the rule once); do two lanes share code or a root cause (connect them directly). Pre-decide a lane's "least sure" item in your reply so it does not wait on you.

**Cross-lane conflicts, hourly.** Send route `N` workers (Luna, or Haiku on Claude) to read each lane's board and name real file and function conflicts between lanes. The Lead rules on what they return and passes it to each orchestrator as a ruling. Conflicts between cards inside one lane are the orchestrator's own [parallelism pass](../orchestrator/lane-orchestrator.md).

**Gates.** Confirm a landing only after your own by-id comparison of its hosted unit run against the release baseline (a subagent fetches each job's full log and extracts `FAILED`/`ERROR` ids; record the comparison under `releases/<N>/evidence/`), with each new id either in a recorded moving group or ruled with evidence (base and head run locally, or the source unchanged). Two Agent CI runs may run in parallel; after a landing whose tree equals the gated head, cancel the push-triggered runs on the release branch.

**Rulings** live by reach, as current state in the [ruling format](../../shared/run-contract.md#coordination-boards-and-check-ins): the release (its page's Rulings), one lane (its brief's Standing rulings), beyond the release (the skill that owns the rule), one task (a decision in `tasks.md`). Never in `Run start`. When a lane asks what it could have decided, add the rule once where it belongs.

**Speed findings** go in [docs/speed.md](../../../docs/speed.md) through the lanes' evidence PRs.

## At each Lead check-in

Follow the shared [check-in](../../shared/workstreams/check-in.md#hourly).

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
