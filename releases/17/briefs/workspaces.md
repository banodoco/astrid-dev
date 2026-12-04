# Lane brief — workspaces

**Lane:** workspaces
**Releases:** 17
**State:** running; started 30 November 2026. Ships as soon as ready, ahead of the rest of Release 17 (owner, 30 November).
**Go:** given on 30 November 2026 by the owner in the [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo): "You're basically acting as the orchestrator… and then you're going to share me the two messages we should send… to spin them up". Later the same day the owner asked for a separate orchestrator session: "can you share the instructions for the orchestrator as well, who's going to be orchestrating both of these?" Covers Plans 113 and 114 to their completion, within Owner only below.
**Orchestrator:** route S, Claude, sign-off `workspaces-orchestrator`; a fresh session launched from [Launch](#launch), which records its session ID here in its first progress PR. The planning session `session_011EzfW1Lc24EARJQsmbgNfo` wrote this brief and opened the boards.
**Reviewer:** each plan's manager starts one per review by the [review workstream](../../../agent/roles/manager/review.md): a fresh ChatGPT chat in Pro mode
**Board:** [`board: lane workspaces`](https://github.com/banodoco/astrid-dev/issues/2357), the orchestrator's board, opened on 30 November. Each manager has its own: [`board: lane workspaces plan 113`](https://github.com/banodoco/astrid-dev/issues/2359), [`board: lane workspaces plan 114`](https://github.com/banodoco/astrid-dev/issues/2360) and [`board: lane workspaces plan 117`](https://github.com/banodoco/astrid-dev/issues/2498).

This is the one home for how the workspaces lane runs. **Precedence:** for this lane, this brief wins over the orchestrator skill wherever they differ. The [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches, merges and pull requests follow [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests), except where the Merges line below says otherwise.

## Outcome

Three plans, one orchestrator, a Codex manager each.

- **[Plan 113](../../../plans/113-cloneable-workspace-template/plan.md)** ships an Otto release in which `otto new` starts a workspace that a person and an agent can use within an hour. It carries a compact `otto.toml`, the stand-up interview, issues as intake and communication, the task contract, and the agent-test runner. It ends with the owner standing up Astrid Marketing on it.
- **[Plan 114](../../../plans/114-dev-declares-its-structure-once/plan.md)** makes astrid-dev read its structure from `otto.toml` through one module. It renames `plans/` to `projects/` and adopts Otto's issue vocabulary, task reader and runner.
- **[Plan 117](../../../plans/117-workflow-cli/plan.md)** adds a generic transition registry to Otto (validate through guards, act through idempotent effects, `--dry-run`, a receipt) and has astrid-dev declare its plan, task, review and move checkpoints on it, so a manager or worker can start a project or claim a task in the documented format with one command. Added by the owner on 1 December 2026.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [113 Cloneable workspace template](../../../plans/113-cloneable-workspace-template/plan.md) | 17 | Now: TP-1, then TP-4 and TP-5 in parallel | banodoco/otto: plan branch `project/113-cloneable-workspace-template` cut from `main`, one task branch per card from it, merged into it by the manager; the plan branch lands on Otto `main` by PR, at TP-7 (for the owner's tag) and at the end |
| [114 Dev declares its structure once](../../../plans/114-dev-declares-its-structure-once/plan.md) | 17 | Now: DD-1; DD-6 to DD-8 when Plan 113's TP-4, TP-5 and TP-8 are in an Otto release | banodoco/astrid-dev: `project/114-dev-declares-its-structure-once` cut from `main`, task branches `task/114/DD-1` and so on from it, landing by PR to `main` |
| [117 Workflow transitions](../../../plans/117-workflow-cli/plan.md) | 17 | Now: WF-1, then WF-2; the astrid-dev cards (WF-3 to WF-6) after RS1, the Otto release and Plan 114 landing on `main` | banodoco/otto: plan branch `project/117-workflow-cli` cut from `main`, task branches from it, merged into it by the manager, landing on Otto `main` by PR; banodoco/astrid-dev: plan branch `project/117-workflow-cli` cut from `main`, task branches `task/117/WF-n` merged into it by the manager, landing on `main` by PR like Plans 113 and 114 (owner, 1 December 2026) |

## Queue

Each plan's `tasks.md` is the queue: [Plan 113](../../../plans/113-cloneable-workspace-template/tasks.md) [Plan 114](../../../plans/114-dev-declares-its-structure-once/tasks.md) and [Plan 117](../../../plans/117-workflow-cli/tasks.md).

## How it runs

**Option:** chatgpt

- **Start.** Open `board: lane workspaces` first, then post one STATUS. Then:
  - check this session's Codex login once (`codex exec --skip-git-repo-check -s read-only 'Reply ok.'`);
  - confirm banodoco/otto is reachable with push access;
  - post each plan's manager launch on that manager's board as `LAUNCH <manager name>` ([start messages](#start-messages)) and give it to the owner to paste into a new Codex-app thread on their computer, with Chrome signed in to the owner's ChatGPT account.

  Post each check as one STATUS line, passed or failed.
- **Dispatch.** Each plan's manager runs [its plan's ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md): one fresh chat per Ready task, in the task's route mode (N High, X Extra High, S Pro). At most two chats per plan at once. The two plans run in parallel from the start.
  - **Otto CLI.** TP-2, TP-8 and TP-3 all change `otto/cli.py` or `otto/starter/`, so they merge in that order.
  - **Plan 114's first card.** DD-1 runs alone; DD-2a to DD-2c then run in parallel.
- **Proof.** Each chat proves its card by the card's focused proof and posts `READY-PROOF <repo> <branch> <sha> <tests>`. The plan's manager merges each card into the plan branch by [close a task](../../../agent/shared/workstreams/close-task.md) and runs no tests itself beyond the card's focused proof. When a plan is ready (its tasks merged and its reviews accepted), the manager posts `PLAN READY` on its own board. The orchestrator then runs the plan's full proof in its own session: for Otto `python3 -m unittest discover -s tests`; for astrid-dev, the cards' commands and `python3 scripts/astrid_dev.py check`. It sends what fails back to the manager as tasks, fixes a small thing itself, or lands the plan.
- **Reviews.** These rows need a review's ACCEPT:
  - Plan 114's RS1, which must clear before DD-5 or DD-6;
  - each plan's final R row;
  - Plan 113's R, which also covers Plan 109's review.

  Each plan's manager runs its reviews and farms out the findings. The orchestrator records the kept rows in a progress PR.
- **Merges.** Owner ruling, 30 November: this lane ships as soon as ready, ahead of the rest of Release 17, so it does not use `release/17/main`.
  - **Task cards:** each plan's manager merges them into its plan branch (`project/113-cloneable-workspace-template` in Otto, `project/114-dev-declares-its-structure-once` in astrid-dev) on the chat's proof and a passing check, and ticks them in `tasks.md`. If a manager cannot push, it posts BLOCKED and the orchestrator merges that card instead.
  - **Landing:** the orchestrator lands a ready plan by PR after its full proof. Otto's plan branch goes to Otto `main` at TP-7, so the owner can tag, and again at the end. Plan 114's project branch goes to astrid-dev `main` after RS1, R and full CI, with the owner's go (Owner only).
  - **Progress PRs:** `tasks.md`-only progress PRs merge to `main` on a passing check.
  - **Release 17's record** pins the Otto tag and the astrid-dev commit this lane ships.
- **Check-ins.** Every 30 minutes (owner, 30 November): the orchestrator and all three managers each set a 30-minute check-in, because a ready plan waits for the orchestrator's full proof, and a manager's next card waits for its own merge. The signed STATUS stays one an hour. Each manager posts a signed STATUS on its own board, ending `Signed: r17-p<PP>-manager`, and reads that board by cursor. The orchestrator reads the lane board and both manager boards by cursor, writes to each manager on that manager's board, acts, and posts one STATUS on the lane board, of 10 lines or fewer: units merged, in flight, blocked with cause, next, `acted on:`, `cursor:` and the [`flags:` line](../../../agent/shared/workstreams/flags.md#counts). Each check starts by pulling astrid-dev `main`, so this brief and both `tasks.md` files are current.

## Roles

- **Orchestrator:** accountable for both plans in this lane. It answers to the owner; Release 17's Lead is release-17-lead (session session_011EzfVzwqZJRctZ5jAQnQc9); this lane lands on `main`, outside `release/17/main`, as the owner ruled. It signs its comments `workspaces-orchestrator`. It may:
  - run each ready plan's full proof, and land it by PR to Otto `main` or (with the owner's go) astrid-dev `main`;
  - merge a card into a plan branch when a manager cannot;
  - merge its own progress and evidence PRs;
  - hand over, resume and replace managers;
  - post on boards;
  - file friction as `meta` issues.
- **Managers:** a Codex-app manager per plan on the owner's computer, `r17-p113-manager` (board [#2359](https://github.com/banodoco/astrid-dev/issues/2359)) `r17-p114-manager` (board [#2360](https://github.com/banodoco/astrid-dev/issues/2360)) and `r17-p117-manager` (board [#2498](https://github.com/banodoco/astrid-dev/issues/2498); Codex Terra at High effort, the owner's choice). Each opens, resumes and replaces its plan's ChatGPT chats, writes each task's start message, posts its STATUS on its own board and replies to the orchestrator on the lane board, merges each task into its plan branch, runs its plan's reviews and reports the plan ready. Managers merge no plan into `main`.
- **Reviewer:** started by each plan's manager, one per review ([review workstream](../../../agent/roles/manager/review.md)).
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run): managers ask the orchestrator; the orchestrator asks the owner.
- **Owner:** see [Owner only](#owner-only).

## Standing rulings

Dated and append-only; this is the one home for this lane's rulings.

- 30 Nov 2026 (owner, in the [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo)):
  - Plans 113 and 114 run as separate projects, "driven by the same orchestrator, but have their own manager", each manager a Codex manager on ChatGPT.
  - The lane sits in Release 17 and ships "as soon as it's ready".
  - Check-ins run every 30 minutes, for the orchestrator and all three managers; the STATUS stays hourly.
  - 1 Dec 2026 (owner): Plan 117 joins the lane under its own Codex manager, `r17-p117-manager`, Terra at High effort, "driven to completion" by this orchestrator. Its Otto work lands on Otto `main` like Plan 113's; its astrid-dev work follows Release 17's record (`release/17/plan-117`, the Lead merges into `release/17/main`).
  - 1 Dec 2026 (owner, ~21:40Z: "I'm happy for you to land everything else"): Plan 117's astrid-dev cards land on `main` like Plans 113 and 114, through plan branch `project/117-workflow-cli`, not `release/17/*`, which waits for Release 16 Final. The Plan 114 rename window (D2) is delegated to the orchestrator: Friday 4 December from 10:00Z, or the first hour after Release 16 is announced Final if later, announced on the lane boards on 3 December.
  - 2 Dec 2026 (owner): **Plan 114 is cancelled.** What landed on `main` stays. DD-5 (the rename), DD-8 and R do not run, and `r17-p114-manager` stops. Its remaining ground moves to banodoco/otto's astrid-dev adoption project. Plan 117 lands when its last rows are done.
  - The owner accepted the planner's recommendations on the open decisions: Plan 114's D2 and Plan 113's D6 and D9.

## Context

- **Decisions and their reasons:** each plan's `inputs.md` Owner decisions: [Plan 113](../../../plans/113-cloneable-workspace-template/inputs.md#owner-decisions), [Plan 114](../../../plans/114-dev-declares-its-structure-once/inputs.md#owner-decisions).
- **Skills:**
  - [run a plan's ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md) and [do one task](../../../agent/roles/worker/chatgpt-task.md), for managers and chats;
  - the [improve workstream](../../../agent/shared/workstreams/improve.md), for Plan 114's changes to astrid-dev's own checks;
  - Otto's own `README.md` and `docs/contract.md`, for Plan 113.

## Cut line and coordination

- **Never slips:**
  - Plan 113 through the first-hour handoff (TP-7);
  - Plan 114 through the guard and its review (DD-4, RS1).
- **Slips first:**
  - Plan 114's DD-8 (the runner switch);
  - Plan 113's TP-9 (Marketing), which waits on the owner's go anyway.
- **Other lanes:** Release 16's `h3` and `dependable` lanes do not touch Otto. Plan 114 changes astrid-dev scripts that [Plan 108](../../../plans/108-lane-briefs/plan.md), [Plan 111](../../../plans/111-outside-lane-run-start/plan.md) and [Plan 31](../../../plans/31-releases-from-astrid-dev/plan.md) also touch (`scripts/records.py`, `checks.py`, `astrid_dev.py`, `run_prepare.py`, `release_status.py`). Before each DD-2 card starts, the orchestrator checks those plans for open branches on the same functions. It agrees the order with that plan's session, or with the owner if there is none.
- **The rename (DD-5)** lands at a moment with no lane run in flight, announced on every open lane board a day ahead (Plan 114's D2).
- **CI:** astrid-dev's documentation job is shared with every lane; the Otto CI is this lane's alone.

## Owner only

- The Otto release tag (Plan 113's D6), after TP-7 passes, and the later Otto tag that carries Plan 117's engine (WF-1 and WF-2).
- Resuming [Plan 96](../../../plans/96-astrid-marketing-organisation/plan.md) for TP-9 (Plan 113's D9).
- The window for the `plans/` to `projects/` rename (Plan 114's D2).
- Merging Plan 114's project branch into astrid-dev `main`.
- Any scope or completion change, any change to another lane's brief, and anything paid.

## Start messages

**Manager launches.** Each is the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) with its values filled in; the brief adds nothing to the line.

```text
You are r17-p113-manager, the ChatGPT manager for Plan 113 in the workspaces lane; sign comments r17-p113-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/workspaces.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session session_011EzfW1Lc24EARJQsmbgNfo, signing workspaces-orchestrator. Board: https://github.com/banodoco/astrid-dev/issues/2359; your orchestrator's board: https://github.com/banodoco/astrid-dev/issues/2357. Use the Codex-app steps in agent/shared/workstreams/codex-app.md for automation and for opening and resuming chats. First: create your hourly automation, read the board, and post one STATUS.
```

```text
You are r17-p114-manager, the ChatGPT manager for Plan 114 in the workspaces lane; sign comments r17-p114-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/workspaces.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session session_011EzfW1Lc24EARJQsmbgNfo, signing workspaces-orchestrator. Board: https://github.com/banodoco/astrid-dev/issues/2360; your orchestrator's board: https://github.com/banodoco/astrid-dev/issues/2357. Use the Codex-app steps in agent/shared/workstreams/codex-app.md for automation and for opening and resuming chats. First: create your hourly automation, read the board, and post one STATUS.
```

```text
You are r17-p117-manager, the ChatGPT manager for Plan 117 in the workspaces lane; sign comments r17-p117-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/workspaces.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session session_011EzfW1Lc24EARJQsmbgNfo, signing workspaces-orchestrator. Board: https://github.com/banodoco/astrid-dev/issues/2498; your orchestrator's board: https://github.com/banodoco/astrid-dev/issues/2357. Use the Codex-app steps in agent/shared/workstreams/codex-app.md for automation and for opening and resuming chats. First: create your hourly automation, read the board, and post one STATUS.
```

## Launch

The owner sends this one line to a new Claude session:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/workspaces.md on banodoco/astrid-dev main. Created by session session_011EzfW1Lc24EARJQsmbgNfo, signing planning-session.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
