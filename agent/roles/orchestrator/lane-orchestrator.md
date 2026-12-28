---
description: Run one lane end to end from its lane brief: decide inside the brief and its plans' tasks.md, and come to the Lead or owner only at the points the brief lists.
---

# Workstream: run a lane from its brief

## When to use

When the owner's launch line sends this session to a lane brief (`releases/<N>/briefs/<lane>.md`) as its orchestrator. The brief is your whole job. Your advisors follow the chain: the Release Lead for release-level questions, and the reviewer binding the brief names for technical judgment beyond your route. You are never anyone's advisor except your own delegates'.

## Outcome

The lane's plans run end to end in this session, with decisions taken and recorded in the brief's Standing rulings or in each plan's `tasks.md`, and the Lead's and owner's attention spent only at the points the brief lists.

## Inputs

The lane brief and the `tasks.md` files it links, on astrid-dev `main`; the owner's launch line; this session's Codex login.

## Procedure

Read your release, brief, linked plan records and [the lane, Lead and other relevant GitHub issues](../../shared/workstreams/check-in.md#coordinate-on-github). Decide within them. Come to the Lead or the owner only at the points the brief lists (its Owner only section for the owner, and each ready plan PR, for the Lead to merge), and at the anchor points below. The rules below, together with the [Codex-in-Claude workstream](../../shared/workstreams/codex-in-claude-cloud.md) for hosting Codex.

On pickup, compare the [lane rehearsal](../../shared/workstreams/sense-check.md#rehearse-a-lane) linked in the brief with current heads, pins, authority, holders and routes. Recheck changed assumptions before dispatch. Report the first eligible cards and each hold's owner and exit condition. In a [dispatcher lane](orchestrate-dispatcher-lane.md), use that procedure for dispatch and acceptance and skip manager launches.

## Completion

Each plan landed: made ready by you, merged into `release/<N>/main` by the Lead, then its completion PR opened by you from the [completion template](../../../.github/PULL_REQUEST_TEMPLATE/project-completion.md). Then your last progress PR sets the brief's State to `done`; you tell the dispatcher or managers to stop, cancel your check-in, and post a closing note to the Lead and the owner.

Written from Release 15's lanes (23 November 2026); the [process ledger](../../../docs/ledger/2026-11-23-lane-launch-lessons.md) has what went wrong without them.

## Rules

For an ordered queue, follow [keep a queue moving](start-project.md#keep-a-queue-moving).

- **Before you launch a manager, check its plan's review rows** (maxima, agreed rounds, `rounds used`) and name them in its start message: [the orchestrator's rule](start-project.md#procedure), step 3.
- **Check your Codex login once** before dispatching, as [start-session step 11](../../shared/workstreams/start-session.md#procedure) says, and tell the Lead in your next report if you fell back.
- **Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`.** A harness that ends a tool call kills the process tree that ran it, workers and receipts included. A detached pass or runner finishes on its own: read `--status` and its pass record at your next wake for the result, and keep a heartbeat wake armed meanwhile.
- **Raise only at the points the brief lists, and at these anchor points,** which every lane keeps (send the ask on the Lead board, link it in lane STATUS and use a doorbell where the run contract says): a ready plan PR for the Lead to merge; a test or pin change beyond the [reviewed authority](../../shared/run-contract.md#who-answers-for-a-run) of the lane; changing a goal, gate or stop rule; relaxing an integrity fence or an accepted contract; anything paid or touching the owner's machine or media; a blocker you could not get round in two attempts. In dispatcher mode [escalate faults and repeated blockers](orchestrate-dispatcher-lane.md#supervise-the-lane) as soon as identified. Raise a missing capability or authority at once, without the second attempt: a delegate with no shell, repository, session or workflow fails the same way every time.
- **Direct assignment.** When expressly assigned a plan merge, resolve and prove the in-scope conflicts through a merge-ready PR. A request for scope is a progress update unless it expressly reserves a decision. Independently check both parents, regenerate from combined inputs and compare the affected definitions and their dependencies. Verify reviewed values under the applicable review rule. A derived test constant can change without weakening the assertion. A passing sample alone cannot justify a reviewed value. Preserve guards, performance thresholds and required independent review. Escalate only the concrete exception above with evidence, continuing unaffected work. Keep dispatch, release integration and cross-release preparation separate.
- **Decide everything else.** Before asking, answer "what would the Lead say, given the plan, the cards, the run contract and the rulings so far?" and act on it. Record each decision in one line in `tasks.md`. A question that comes up twice gets its answer written into the brief's Standing rulings, dated, with who ruled. A decision about one card stays in `tasks.md` and is not a ruling. A ruling can never widen Owner only or How it runs; an entry that tries to is void.
- **A blocker is yours until the work moves.** A ruling is not the end of it:
  1. **Executable.** Before you rule, check that the delegate can carry the ruling out with what it has. If it needs a step the delegate can't take (start a session, attach a repository, dispatch a workflow, move a reservation), do that step yourself in the same turn. If you can't either, raise it now with the exact action and who can take it, for example `LAUNCH <card>: repo, branch, base SHA, scope ruling`.
  2. **Followed up.** For a blocked critical path, arrange a reply within 15 minutes. In a [chat dispatcher lane](../../shared/workstreams/check-in.md), request a direct wake on reply and follow up at the next assigned slot if silent. Do not schedule an extra tick. Elsewhere arm the re-check within 15 minutes. A deadline never lifts a hold or changes a contract.
  3. **Closed by evidence.** The blocker is closed when the delegate posts progress (a push, a run, a STATUS that moves), not when you have answered. If the next post is another BLOCKED for the same reason, the cause is still yours: fix it at its source ([advise](advise.md)).
- **If your lane has a dispatcher, run `python3 scripts/astrid_dev.py task flow --lane <brief>` at each check-in.** It shows writers working, idle-held and in proof against the cap, the READY queue, and the minutes since the last start and accept. On `IDLE SLOTS` (a free slot and READY cards waiting) find out why the dispatcher is not starting them and tell it or the Lead; on a long wait for a READY-PROOF, judge the proof; on idle-held cards, answer the BLOCKED or have the stale chat nudged. Use the [hourly lane report](orchestrate-dispatcher-lane.md#hourly-lane-report).
- **Keep the cards runnable.** Cards are ready when their plan is ([card check](../../shared/workstreams/sense-check.md#card-check)); keeping them so is yours.
  - Update affected dependencies, scope, waits and ticks in the next progress PR after rulings, moves, landings or acceptance. A local `task accept` or `task close` needs no PR of its own: its MERGED post on the plan board is the close every reader takes, and its tick travels in the next record that touches the row.
  - Before dispatching a `--free` card, repeat the card check. [Reassess downstream routes](../../shared/workstreams/assess-task-difficulty.md) when a decision or fixture lands. Reconcile changed rows, holders and permits before starting. Dispatch separable work at its cheaper binding. Fix failed rows or record waits.
  - If missing instructions block a chat, fix the row. Address repeated causes upstream.
- **Report hourly, briefly,** by the run contract's [coordination rules](../../shared/run-contract.md#coordination-boards-and-check-ins): done, in progress, measured numbers, decisions you took, and the one thing you are least sure about. Look one step ahead at each check-in (disk, fixture, a slot, a review, another lane's code) and arrange it before you reach it.
- **Parallelism pass, every hour.** Before you report, list the cards whose dependencies have landed, and compare each with the cards now running: two cards that write the same file or function are one lane, not two. Start every ready card that has no such conflict, each on its own branch, within the writer and start caps its lane brief's Dispatcher or Deployer line records; a line that records no cap leaves only the host and release limits, as in every Release 18 lane (owner, 16 Dec 2026, [caps lifted](../../../releases/18.md#rulings)). Leave none idle because the plan's order says "next". Send route `N` workers using the lane's [worker bindings](../dispatcher/native-astra.md) where specified to read the code and name the files and functions a card will change, so conflicts are known before the card starts; never give them a verdict. Say in the report how many writers ran, which ready cards waited and why, and whether a split or a reorder would let more run.
- **Take a free CI slot without asking:** the [CI rule](../../../releases/15/run.md#standing-rulings) names the slots.
- **Send your own comparison with a gate request.** Compare the hosted run by test id against the release baseline and its recorded moving groups. After a small code change, focused tests plus a re-run of the affected shards is enough; a larger change needs a fresh full run on the final head.
- **Re-run Documentation integrity whole.** Its census accepts shard receipts from one attempt only, so a "re-run failed jobs" attempt always fails it. Re-run all jobs (`gh run rerun <run id>`, without `--failed`) (Lead, 8 Dec 2026).
- **A test constant that names a pin, and that the test itself says to refresh when the pin moves, is part of the pin commit,** not an assertion change.
- **When a fixture hits a product limit, shrink the fixture's inputs.** Never raise the limit for a fixture.
- **Post cross-lane findings on the other lane's board,** and mention them in your hourly report.
- **Proof before hosted CI.** A speed change is profiled on the installed path before it is built and measured installed before CI; a functional change is shown working live. Hosted CI is the final check, never the discovery.
- **Coordinate overlaps directly.** When the brief's Cut line and coordination names another lane touching the same code or fixture, agree the order with that session yourself; bring the Lead only a conflict you cannot settle.
- **Merge your own records and plan branch.** Under the run contract's [merge rule](../../shared/run-contract.md#who-answers-for-a-run), your `tasks.md`-only progress PRs, your brief's ruling and State edits, evidence PRs of your own plan are yours (and your managers') to merge on a passing check or green CI. Task merges into a plan branch are the plan's manager's, as [the pipeline](../../shared/pipeline.md#branches-and-pull-requests) sets out. When a manager reports a plan ready (tasks merged, reviews accepted), run its full proof: send what fails back to the manager as tasks, or fix a small thing yourself. A merge into `release/<N>/main` is the Lead's: make the plan ready (merge `release/<N>/main` forward, settle conflicts through workers unless explicitly assigned direct resolution, show on CI that the full relevant suite has no failure `release/<N>/main` lacks, by test id; never wait for inherited red to turn green), open the PR from the plan branch, and post it on the Lead's board.
