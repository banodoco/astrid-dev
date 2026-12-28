---
parent: otto:workstreams/coordination
description: On a release Lead wake, find work that should have moved, remove the obstacle, verify the result and report the change.
---

# Run a Lead check-in

## When to use

At an authorized [Lead](../leader.md) launch, on every hourly wake and immediately for urgent signals. During a paused transfer use [the takeover procedure](take-over-as-lead.md#during-the-transfer) within the assigned scope. An incoming message can require action before the next report.

## Outcome

Each eligible lane is moving or has a specific impediment someone is actively resolving. Every decision reaches the person who needs it. The next check can tell whether the intervention worked.

## Inputs

Use the release page on main for authority, lanes, boards, Check-ins and stop conditions. Use the last STATUS for cursors, outstanding actions and expected results. Read [fresh evidence](#lead-tools) and the relevant task records. Use the existing boards and task lists.

## Procedure

**Own the next result.** Find the first place progress stopped and make the smallest authorized change that can restore it. Protect healthy work and preserve explicit holds. When a lane is progressing as expected, leave it running.

1. **Check authority and coverage.** Read current rulings and [reconcile the release](../../shared/workstreams/release.md#reconcile-plan-status). At launch [establish your schedules](#set-up-and-verify-check-ins) and post the initial STATUS first. On every wake [read and act on the GitHub boards](../../shared/workstreams/check-in.md#coordinate-on-github). Check overdue promises and missing lane reports before collecting routine totals.
2. **Find what should have moved.** Compare [one and three hours of activity](#measure-progress) with capacity, ready work, held proof and expected passes. For each gap trace one affected card from eligibility through reservation, delivery, proof and acceptance. Identify the first missing event, how long it has waited and who can change it. Separate a legitimate future dependency from a missed commitment.
3. **Act now.** [Answer each original ask](#reply-check). Decide an authorized pin, resolve a collision, arrange a missing review or advance a [cleared landing](#gates-and-landings). For a dispatcher fault protect the affected route, own a tested repair and keep unrelated lanes moving. If the recipient is unavailable, use an authorized alternate source or escalation. A request to a stopped session is still outstanding. Give the owner only decisions outside your authority, with evidence and a recommendation.
4. **Verify the effect.** Check the changed record, delivery receipt, accepted proof or resumed progress in every affected lane. A sent message or successful command alone leaves recovery unverified. If still blocked, record who acts next, the evidence due, the UTC deadline and what you will do if it slips. Arrange a timely follow-up. After two unexplained attempts, change the diagnostic approach.
5. **Prevent the next wait and report.** Look ahead for contention over files, CI, reviews or equipment. Make conditional rulings so people can proceed as soon as evidence arrives. At the reporting deadline post one [hourly STATUS](#report-the-hour), even if a repair is still open. Keep the original deadline during incidents.

## Completion

A fresh reader can identify which work moved, what the Lead did, what effect was observed and which results still need proof. Keep ownership of unresolved repairs through recovery. On the next wake check those commitments first.

## Set up and verify check-ins

Follow [Schedule and resume](../../shared/workstreams/check-in.md#schedule-and-resume) and [host setup](../../shared/workstreams/check-in.md#host-setup-and-proof). Inspect existing jobs on the receiving host before creating any. Use one pointer per enabled depth from the release table. Keep the hourly procedure here, the [Zoom-out](zoom-out.md) and [Deep audit](adherence.md) separate. Record IDs, next fires, stop conditions and any missing coverage. Verify each real wake when due. Start eligible work immediately after the initial STATUS.

## Report the hour

Use the [scheduled evidence and review procedure](../../shared/workstreams/check-in.md#show-what-moved). Open RIGHT with accepted cards per lane. Give starts and acceptances by card ID in the last hour and three hours, capacity used, ready work, blockers and flags. Follow the [board format](../../shared/run-contract.md#coordination-boards-and-check-ins) including numeric cursors. Include **What I moved forward** in `acted on:`. State the obstacle, action taken, observed result and remaining check. If no intervention was warranted, name the evidence of healthy flow or the governing hold. Never invent work for a quiet hour.

> Example · Two lanes waited on one pin. I ruled for the revision that passed both suites and replied to both original asks. One lane confirmed delivery. The other still has no receipt. Its orchestrator will check the host by 14:35 UTC. I will inspect the shared controller if that pass is missing.

## Measure progress

Start with the pulse: `otto pulse release:<N> --for <name>` — the release-wide read at all five zooms ([act on what it shows](../../shared/workstreams/check-in.md#act-on-what-the-pulse-shows)). Then run `python3 scripts/astrid_dev.py task pulse --release <N> --hours 1` and repeat with `--hours 3` for the lane-by-lane card detail. Compare [flow, holders and receipts](../../shared/workstreams/check-in.md#choose-the-evidence). Count each in-scope lane once. Add direct and manager-led results separately. Count acceptance at `task accept`. A submitted proof or merged PR alone does not establish acceptance. Keep unavailable counts unknown.

Use the release’s approved fact-finding routes. Where authorized and available, use one DeepSeek Flash helper to collect both windows and draft PROGRESS, and N readers to identify cross-lane file or function conflicts. Keep the Lead responsible for verifying card IDs, ruling on conflicts, posting and unblocking. If a helper is unavailable, use the permitted tools directly and flag the gap. Respect route and spending limits.

## Lead tools

Use [the board and throughput tools](../../shared/workstreams/check-in.md#choose-the-evidence) first. Check each release Lanes row against the reporting set. A dispatcher report omits manager-led lanes. For those, read the lane and plan boards and verify task progress separately.

| Decision | Tool from the checkout root |
| --- | --- |
| Which asks need a reply? | `python3 scripts/boards.py health <N> --only unanswered` plus full inbox reads by cursor. The filter can miss questions or an earlier request from the same sender. |
| Has progress reached main? | `python3 scripts/boards.py health <N> --only output,no-output --hours 6` checks git history for newly ticked cards. No-output looks back 24 h. Missing history can hide results. Use pulse and receipts for hour-of-start or acceptance. |
| What is due to land? | `python3 scripts/release_owed.py <N> [--lane <name>]` checks local records. Confirm against live PRs. After cuts check `python3 scripts/release_branches.py check <N>`. Unverified ancestry is still unknown. |
| Do records agree? | `python3 scripts/astrid_dev.py release status <N>` reconciles included plans, and `--cards` reads the plan boards and card verdicts live. A Draft page holds no plan status snapshot; `--refresh` writes the one snapshot as the page goes Final. Follow [reconciliation](../../shared/workstreams/release.md#reconcile-plan-status). |
| Where is Release N stuck? | `python3 scripts/astrid_dev.py release status <N> --cards` lists every lane's State line and every plan's cards with Otto's verdict, `UNCLAIMED` and `DECISION-GATE` flags, chokepoints, cycles and totals. `--json` gives the same data to other tools. |
| Who owns incoming work? | `python3 scripts/astrid_dev.py release contributions <N>` lists outside requests, owners and next steps. It defaults to 21 days. |

### Reply check

Take urgent messages on arrival. Read `python3 scripts/boards.py health <N> --only unanswered` and the full inbox by cursor. Reconcile open links from lane reports. A newer ask can hide an older one.

- **Each original ask gets a direct reply.** Before delegating a repair, answer its reporter on the original post with `reply_to` set to that post's ID. Give the repair owner, action, safe work to continue, next check time and the evidence to send back. A message to the repairer or a general STATUS leaves the reporter waiting.
- **New instructions go to the recipient’s issue.** If a second lane must check the same fault, send its orchestrator a REQUEST on that lane’s issue. Ask for the receipt in reply there and read it there yourself. Keep the original incident on the Lead issue. Link related comments. Never make a lane forward routine replies to the Lead issue.
- Own [dispatcher faults and repeated blockers](../orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) through verified lane progress. Decide authorized cross-plan pins and dependencies here. Route reserved decisions to the owner.
- **Missing hourly STATUS?** Check the parent wake separately from the worker host, even if workers advanced. A healthy batch cannot prove that the orchestrator woke. Use [liveness](../../shared/run-contract.md#coordination-boards-and-check-ins) before replacing anyone.

## Gates and landings

Check [contributions](../../shared/workstreams/release.md#track-release-contributions) and act on unplaced or ready requests. **You own contribution custody:** a pushed contribution is yours to integrate, so advance or merge every open row — never hand it back to its contributor — and when `release/<N>/main` has moved under a row or its CI is red, dispatch a worker on the row to merge, fix and land it ([custody](../../shared/workstreams/release-contribution.md#custody)). At release close, confirm every row is `landed`, `carried` or `declined` ([freeze](../../shared/workstreams/release.md#freeze-the-candidate)). For each tool fault, arrange a Dev PR with a regression test or file the unresolved issue within the hour. After each landing compare the full post-merge run with the previous release run. Share reusable rulings with affected lanes. Each morning give the owner the links to the previous day’s decisions.

**Inputs:** the release page `releases/<N>.md` (your master document, [Lead](../leader.md)), your board and every lane board since your cursor (lanes write to you on your board; you write to a lane on its lane board, never only on yours), open PRs, `python3 scripts/boards.py health <N> --flags-since <when the flags line began>` (quiet sessions, unanswered asks, question load, missing `flags:` lines, merges of a review-stop card without an ACCEPT post, and rows depending on moved rows; its counts go into your STATUS, and every liveness or "none open" claim there comes from it, never from memory), `python3 scripts/release_branches.py check <N>`, and [release reconciliation](../../shared/workstreams/release.md#reconcile-plan-status).

**Gates.** Confirm a landing only after your own by-id comparison of its hosted unit run against the release baseline (a subagent fetches each job's full log and extracts `FAILED`/`ERROR` ids; record the comparison under `releases/<N>/evidence/`), with each new id either in a recorded moving group or ruled with evidence (base and head run locally, or the source unchanged). Two Agent CI runs may run in parallel; after a landing whose tree equals the gated head, cancel the push-triggered runs on the release branch.

Record rulings on the [brief ladder](../../shared/workstreams/release.md#keep-the-releases-records).

**Speed findings** go in [docs/speed.md](../../../docs/speed.md) through the lanes' evidence PRs.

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
