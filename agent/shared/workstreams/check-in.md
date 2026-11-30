---
description: Run and resume a role's scheduled check-ins from its master document and board.
---

# Check-in

## When to use

At a Lead, orchestrator, manager or Qualifier's scheduled check-in, and when resuming its session.

## Outcome

Requests are answered, work moves, and the board and master document let a replacement resume.

## Inputs

The launch line, master document and its Check-ins, applicable rulings on the [brief ladder](release.md#keep-the-releases-records), boards, and plans' `tasks.md` files.

## Procedure

### Schedule and resume

The scheduler holds a pointer, never content. Each scheduled prompt is exactly one line, with the depth, sign-off, applicable section and master document path filled in:

```text
<Hourly|Zoom-out|Deep> check-in as <sign-off>: follow agent/shared/workstreams/check-in.md and the <Check-ins section or Run start> of <master document path> on banodoco/astrid-dev main.
```

Set cadence, end condition and additions in the master document's Check-ins table or plan Run start line; record rulings at their rung on the [brief ladder](release.md#keep-the-releases-records). Follow [start-session](start-session.md#procedure) and the [waking rule](../run-contract.md#coordination-boards-and-check-ins). On another machine, a fresh session follows its launch line to the master document (scope, order, rulings and Check-ins), then its board's last own STATUS (`cursor:`), then the plans' `tasks.md`; recreate its scheduled check-ins from these one-line pointers. At the plan level, customise the manager's check-in with the one line in `inputs.md` Run start and its rulings with the decisions in `inputs.md`.

### Hourly

Every Lead, orchestrator, manager and Qualifier: pull main, re-read your master document, read your boards by cursor, answer every REQUEST, BLOCKED and QUESTION addressed to you on the board where it was asked, and act. Post one STATUS on your own board, at most 10 lines, with `acted on:`, `cursor:` and `flags:` ([counts](flags.md#counts)).

#### Lead

**Inputs:** the release page `releases/<N>.md` (your master document, [Lead](../../roles/leader.md)), your board and every lane board since your cursor (lanes write to you on your board; you write to a lane on its lane board, never only on yours), open PRs, `python3 scripts/boards.py health <N> --flags-since <when the flags line began>` (quiet sessions, unanswered asks, question load, missing `flags:` lines, merges of a review-stop card without an ACCEPT post, and rows depending on moved rows; its counts go into your STATUS, and every liveness or "none open" claim there comes from it, never from memory), `python3 scripts/release_branches.py check <N>`, and [release reconciliation](release.md#reconcile-plan-status).

**Each plan PR into `release/<N>/main`:** compare its full CI by test id with the newest complete run on `release/<N>/main` and with the served release, using [`env/baseline-diff.py`](../../../env/README.md) on the jobs' `-rA` logs, never an ad hoc script. New red on a job the release supports blocks; inherited red never does. Merge on a clean delta and post MERGED with the counts and the `closed:` line.

**Each review (release-gate and cross-lane PRs):** accept and merge, or list the rework on the PR. Accept a gate only after the reviewer injects the realistic failures in its brief and sees the gate reject them. Judge against that threat model and leave crafted bypasses out of the findings.

**Fixes are task work, however small.** Claude sessions and their sub-agents diagnose, review, prove, merge, pin and run CI. They don't write the fix. Put the diagnosis in the rework or a new task: the failing ids, the cause, the suggested change and the May touch list. If ChatGPT fails or shows a limit, retry it, or start a fresh session at the branch head. Otherwise wait, because taking the work over costs more than the wait.

**Judge like a light gatekeeper.** Count failures as distinct test ids from complete logs, never as pytest's summary counters, which repeat entries. A plan's review findings become task rows or recorded declines by the [review workstream](../../roles/manager/review.md); for a pull request no plan owns, block only on wrong results accepted, data or install damage, a real security or custody hole, or a regression from base, and file its follow-ups as one issue in astrid-dev, marked `backlog` and linked from the PR. A `tasks.md` row is for work the release must do. A regression the candidate introduced is fixed in its packet. A defect that predates it gets an issue and a test that stays executed and visibly failing. Changing an existing assertion, including turning a gate's limit into an observation, is the owner's call unless they have delegated it.

**Keep work moving. Every hop between sessions costs up to an hour.**
- **Rule conditionally.** When a gate needs one more result, rule it with its condition and its next step attached, for example "merge when this run shows no new ids; if one is harm-class, cut a task". That way nobody comes back to you.
- **Keep managers up.** A ChatGPT chat runs for a window of about two hours, and a board comment can't wake it. Never stand one down while its plan may still need chats. When one goes quiet with work waiting, give the owner the exact text to paste to resume it.

When a task has waited more than two hours on hosted jobs, read its run list: pull-request CI may run only part of a suite, so dispatch the full run it is waiting for. Every few hours, run a [sense check](sense-check.md) on bottlenecks, order and scope; bring what exceeds your authority to the owner.

**Before merging:** find every pin change: each needs its own commit and the owner's approval or delegation. A pin names what ships. The VibeComfy that ships is the one the candidate Agent pins, and the Agent is the one the candidate App pins, never a branch head. One lane owns the App repin. It repins when qualification starts, and again only if an upstream moves. After a dependency's PR is squash-merged, re-point its pin to the squash commit. Give a gate at most two review rounds; round two only verifies round one's fixes. Then merge.

**Then:** triage the release's issues ([states](../../../docs/contribution-workflow.md#issues)): an issue a task row cites is `planned`, and one that a branch, pull request or running chat names is `claimed`. Give each uncited issue a row, or move it out. No orchestrator STATUS for 2 hours, or a message of yours missing from its `acted on:` line, is the owner's to hear.

Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; reconcile the release and its records. Once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

#### Orchestrator

Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the brief as a newcomer, deleting completed material and shortening what has grown. A finished item with an idle manager and a prepared next item is a stall: send the next action. Check parallelism, merges and ticks against the plans' `tasks.md`.

A ChatGPT plan manager keeps its own [hourly loop](../../roles/manager/chatgpt-chats.md#every-hour); the Lead retains release-wide review and issue intake. Otherwise use this general project check-in path.

Your hourly check-in is set at start-up by [start-session step 6](start-session.md#procedure), not on request; its end condition goes in your first STATUS ([run contract](../run-contract.md#coordination-boards-and-check-ins), item 7). Ask the owner to speed the cadence up (30 minutes is the usual step) while cards wait on your merge or on a manager's relay, and to slow it when nothing is in flight. A cadence other than hourly is recorded in the master document's Check-ins table or the plan's Run start check-in line, and as `checkin` in the run's `run.yaml`. Without a verified scheduler or resume path, poll in the foreground while active and tell the owner when a manual nudge is needed ([what works](../../roles/orchestrator/codex-cloud-sessions.md#what-works-and-what-does-not)). When hosting a Codex manager, re-arm its keep-alive at the [path 3 check-in](codex-in-claude-cloud.md#use-codex-from-claude-cloud). Follow any shorter hosting cadence named in the brief. A [hosted Codex manager's keep-alive check-in](codex-in-claude-cloud.md#use-codex-from-claude-cloud) is a different timer.

Each check-in compares the run with the previous check-in. To gather the facts (logs, CI runs, the manager's recent events), send N helpers; keep the judgment yourself.
- **Liveness (every check-in):** if the manager is idle while work is in flight, wake it with one next action.
- **Strategy:** compare authored decisions in [`strategy.md`](../../../strategy.md) with catalog priority ([`plans/priority.md`](../../../plans/priority.md)); report a substantive mismatch to the owner. Do not edit decisions yourself ([hierarchy](../../../docs/contribution-workflow.md#review-the-strategy)).
- **Issues:** triage the issues opened or updated since the last check-in under the [issue rules](../../../docs/contribution-workflow.md#issues). Pull each active release’s issue list with `python3 scripts/release_issues.py <N>`.
- **Progress record (every check-in):** `tasks.md` must match reality (merged PRs ticked, open and blocked tasks showing their state; [the manager's rule](../../roles/manager.md#the-answer)). Also reconcile the canonical plan status and owner with authorized work and the Lead's [release reconciliation](release.md#reconcile-plan-status) findings. If a record lags, the nudge is to bring it up to date and verify its merge on main. Report progress from it, not from memory.
- **Moving:** tasks finished or candidates landed since last time. **Stuck:** the same failure twice, the same open question, or idle agents. **Blocked:** waiting on a person, an event or a dependency, and for how long.
- **Drifting:** work outside its scope, or undoing a recorded decision. **Wasteful:** reruns with nothing changed, or a costlier route than the task needs.
- **Parallelism:** ready independent work left idle, or a dependency that could be unblocked. Give the manager the goal; it chooses and supervises its workers.

For each manager or cross-track blocker, take the next useful action:
- **On track:** note one line; send the manager nothing.
- **Needs a nudge:** send the manager one next action to unblock or improve the run.
- **Needs the owner:** bring one decision with your recommendation.

**Improve astrid-dev as you go.** Record friction in astrid-dev as a [`meta` issue](../../../docs/contribution-workflow.md#issues); fix small ones in the same check-in by the [improve skill](improve.md).

After three check-ins in a row with nothing to report, you may recommend a slower cadence; keep the agreed one until the owner changes it or its end condition is met. A check-in may nudge a manager to continue already authorized work through a verified resume mechanism.

#### Manager and Qualifier

Managers follow their role's loop, including [ChatGPT chats](../../roles/manager/chatgpt-chats.md#every-hour) when applicable. The Qualifier follows [release qualification](release-qualification.md).

### Zoom-out

The Lead runs this every 6 hours by default; an orchestrator does so only when its brief's Check-ins row explicitly opts in; `none` does not opt in. Use your own board and scope when running it as an orchestrator.

- **Zoom-out, every 6 hours** (about 15 minutes, no helpers):
  1. Run `python3 scripts/boards.py health <N> --hours 6`.
  2. Answer three questions in a post of 10 lines or fewer on the Lead board, headed `ZOOM`:
     - What has not moved in 6 hours, and what does it wait on?
     - Is there one cause above it ([step 6](../../roles/leader/adherence.md#steps))?
     - What one change would unblock the most?
  3. Give that summary to one fresh high-judgment session ([routes](../run-contract.md#routing-and-bindings)) that wrote none of the run, and ask for its own direction. Fold in what it sees that you didn't.
  4. Route what it finds the same day: a ruling, a correction, or a doc fix.
### Deep

The Lead runs the [adherence deep audit](../../roles/leader/adherence.md#steps) daily by default, and on the additional occasions named there.

## Completion

The role has acted, recorded its cursor and flags, and routed decisions; its scheduler contains only the pointer and can be recreated from the master document.
