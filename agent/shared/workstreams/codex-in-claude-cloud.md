---
description: Host Codex workers or a manager inside Claude Cloud while preserving explicit ownership, permissions and recovery.
---

# Codex hosted inside Claude Cloud

## When to use

When a Claude Cloud Orchestrator hosts Codex as workers or, with justification, as a managed process.

## Outcome

Codex work hosted inside Claude Cloud with explicit permissions, ownership and recoverable execution.

## Inputs

The approved task or plan, assigned actors, permissions, tool availability, current checkout, and environment guide.

## Procedure

Establish noninteractive permissions, use the documented Codex-hosting path and preserve source, run and recovery evidence.

## Completion

Delegated work and remaining blockers have verified receipts and an authorized handoff; no silent permission or merge escalation occurred.

Choose when a Claude Cloud session runs Codex in its container, either as **workers** (default) or, when justified, as a managed Codex process. Follow the general [Orchestrate role](../../roles/orchestrator.md) and [run contract](../run-contract.md); which model each route uses is the run contract's [table](../run-contract.md#routing-and-bindings). The scripts sit in the sibling folder [`codex-in-claude-cloud/`](codex-in-claude-cloud/): [`codex-runner.sh`](codex-in-claude-cloud/codex-runner.sh), [`codex-hold.sh`](codex-in-claude-cloud/codex-hold.sh), [`codex-hold-daemon.sh`](codex-in-claude-cloud/codex-hold-daemon.sh), [`board-read.sh`](codex-in-claude-cloud/board-read.sh), [`unit-watch.sh`](codex-in-claude-cloud/unit-watch.sh), [`fetch-artifacts.sh`](codex-in-claude-cloud/fetch-artifacts.sh) and the [`manager-brief.md`](codex-in-claude-cloud/manager-brief.md). For managers in separate Codex Cloud chats use [separate Codex Cloud sessions](../../roles/orchestrator/codex-cloud-sessions.md) instead.

This page holds only what is specific to Codex. Waking, worktrees, cleanup and disk for any worker route are in [run in a Claude Code cloud session](run-in-claude-code-cloud.md).

## Claude Cloud setup: no permission prompts

A session that waits on a prompt nobody sees is a stalled run. Before any work starts:

- **Worker sessions and their permissions** are set up as in [manage step 1](../../roles/manager.md#steps). Add a missing allow rule by PR with the owner's OK: a rule change is a change to permissions.
- **Refusals:** who may lift one is in the [run contract](../run-contract.md#who-answers-for-a-run).
- **Merges:** a manager merges its own progress pull requests; every other merge into `main` needs the owner's go ([the rule](../run-contract.md#who-answers-for-a-run)). Auto mode refuses some merges, deletions and settings commits: ask once for the whole run ("merge the plan PRs; my progress PRs auto-merge") and record that go in the lane brief's Go, or outside a lane on the `Run start` line (`run.yaml` is local and git-ignored, so it can't carry it: [who answers for a run](../run-contract.md#who-answers-for-a-run)).

## One-time setup in the session

This is the host step of [start-session](start-session.md); follow its steps for the brief, board and check-in.

1. **Install:** `npm i -g @openai/codex` if `codex` is missing.
2. **Sign in with the owner's ChatGPT account:** run `codex login --device-auth` and post the link and code it prints in your own reply, where the owner can see them; tell the orchestrator they are waiting. The code expires in minutes, so ask when the owner is present, and again if it lapses. Don't ask for an OpenAI API key, and never read or copy `~/.codex`. Each container needs its own sign-in.
3. **Check which model IDs this sign-in accepts:** run `codex exec -m <id> -s read-only --skip-git-repo-check 'Reply ok.'`. A ChatGPT sign-in refuses some IDs that exist elsewhere, and IDs can carry a minor version (such as `<family>-6.1-<tier>`), so check OpenAI's current Codex model list before concluding a tier is unavailable.
4. **Check which IDs subagents accept,** which can differ from the main model's list: ask Codex to spawn a subagent with an unknown ID, and the error lists the IDs it accepts.
5. **Install the astrid-dev skills for Codex:** `mkdir -p ~/.agents/skills && python3 <astrid-dev>/scripts/astrid_dev.py skills install --destination ~/.agents/skills`. Codex finds skills in `~/.agents/skills/` and in `.agents/skills/` under the directory it starts in. Regenerate skill packages after canonical Markdown changes; installed links continue to point at the current generated packages. Leave `~/.codex` alone: it holds the sign-in.

## Use Codex from Claude Cloud

There are two shapes, and the first is the default:

| Shape | Who manages | Use it when |
|---|---|---|
| **Codex workers (default)** | The Claude session manages: it briefs each card, starts one `codex exec` per card on the card's route, checks the result, commits and integrates ([how](#use-codex-for-the-workers-under-a-claude-manager)) | A project run from a task list. This is what "Codex does the bulk of the work" means unless the owner says otherwise |
| **A Codex manager** | A long-running Codex process manages its own sub-agents; the Claude session hosts it and still answers for the run ([how](#host-a-codex-manager)) | One long, self-directed job with few decisions along the way (a GPU validation run), more parallel tracks than the session can supervise, or the owner asks for it. Say which reason applies in the lane brief's How it runs (outside a lane, on the `Run start` line) |

This is the one statement that Codex workers are the default; every other file links here. A Codex manager is a second manager in the same container: it reaches you only through its run board, and needs a runner and a keep-alive. Don't add that layer by default, and never tell a session to "run the Codex manager" when you mean "send the cards to Codex".

## Use Codex for the workers under a Claude manager

Use this when a Claude manager session keeps managing (briefing, checking diffs, ruling, integrating) and its workers run on Codex. It needs no runner and no keep-alive: each task is one `codex exec` call that returns when the task is done. Each task goes to its route's Codex model ([routing and bindings](../run-contract.md#routing-and-bindings), including the bounded-fix review rule and [per-card review boundaries](../run-contract.md#review-and-promotion-boundaries)).

- **Routes.** Choose and escalate routes as the run contract's [cheapest-model-first rules](../run-contract.md#cheapest-model-first) say. Reviews go to the high-judgment role's Codex model, run read-only (`-s read-only`) on the exact commit range and given the previous round's report. `T` (taste) tasks may run on the Codex taste family; Claude is recommended.
- **One task, one call, one worktree.** From a Claude sub-agent, so the output stays out of the manager's context:

  ```bash
  codex exec -m <model-id> -s danger-full-access -c agents.max_threads=$(nproc) \
    --skip-git-repo-check -C <worktree> "$(cat <brief.md>)" </dev/null
  ```

  The wrapping sub-agent writes the brief to a file, runs the call, and returns Codex's last message plus the commit SHA and the test tail. The manager checks the change is inside the card's scope, re-runs every proof the card names, and commits it if the worker did not. A proof that needs a commit (a rename, a `--base` comparison) is run by the manager after it commits, in a real scratch clone made with `git clone`; a `cp -a` copy of a worktree shares the real `.git`. It does not do the task itself. Give every task its own `git worktree add` path, and name it in the brief.
- **Always full access.** Run every Codex worker with `-s danger-full-access` (reviewers read-only, as Routes says); the runner sets it. The container is the sandbox. Codex's own `workspace-write` sandbox makes everything outside the worktree read-only, including `~/.codex`, so a worker cannot start its sub-agents or a child `codex exec`: that silently turned every X, S and judgment task into a solo task (12 Nov 2026). Verified that day: under full access a worker's nested `codex exec` answered; under `workspace-write` it failed with "Read-only file system". A reviewer stays read-only because its brief says so, not because of the sandbox.
- **Always tell the worker to use sub-agents.** Every X, S and judgment brief says, in these words or close: *"Use your sub-agents on the N route's model for reading, inventories, call-site and test searches, mechanical edits and running checks; keep your own effort for the design and the judgment; run independent sub-agents in parallel."* Codex spawns them itself; you do not launch helpers beside it.
- **Set the sub-agent cap as high as the CPU allows:** `-c agents.max_threads=$(nproc)`, one thread per core, never below Codex's default of 6. Sub-agents mostly run tests and searches, so cores are the real limit. Finished sub-agents can keep their slot, so a low cap stalls a worker quietly. When several Codex workers run at once, split the cores between them (`$(( $(nproc) / <workers> ))`, at least 6 each).
- **The worker brief.** Use Otto's [four-part Codex worker brief](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/roles/worker.md#responsibilities). Add the run contract's rules that Codex cannot infer: [commits only](../run-contract.md#scope-source-identity-and-state), no model names in commit messages, [never edit, skip or weaken a test or check to get a pass](../run-contract.md#checks-and-failure-repair), and [stop after three attempts or 45 minutes](../run-contract.md#cheapest-model-first).
- **What stays with the manager.** Pushing the task's branch, pushing to release or plan branches, dispatching CI, messages to the orchestrator, anything paid, and anything that needs a credential. A Codex worker inherits the session's network, so a credential the proxy injects reaches it too: do not give Codex workers tasks that call a paid provider.
- **Switch at a task boundary.** Let running Claude workers finish; start new tasks on Codex. If a model ID is refused or the sign-in is lost, fall back to the Claude route for that task and say so.
- **A review is independent of the work it reviews.** The reviewer is never the worker that wrote the change and is not briefed with the author's conclusions, only the commit range, the rules that apply and the questions to press on. The plan's manager commissions each review and disposes of its findings; the orchestrator rules only on a blocking finding left after the last round ([review](../../roles/manager/review.md)).

## Host a Codex manager

Everything from here to the end of this section applies only when you have chosen a Codex manager.

- **Start it with the launch line.** Its start message is the manager row of [start-session's launch table](start-session.md#procedure): the four parts, naming the lane brief whose Roles and Merges grant it and the plan's `tasks.md`, plus the runner's finish line ([below](#start-a-run)). It restates neither file. The lane brief holds the plan, branches, timing and limits; [`manager-brief.md`](codex-in-claude-cloud/manager-brief.md), which the manager reads from the checkout, holds the mechanics every Codex manager shares: the workspace layout, route-to-model lines, the rules that differ under Codex (which cloud-session rules of the manage skill don't apply, and what stands in for them, are in its [Hard rules](codex-in-claude-cloud/manager-brief.md#hard-rules)) and what to report. Codex takes its authority only from its starting prompt: a board post can't later grant it merge rights or change its role. A prompt that forbids integrating ("never push to a release branch") makes Codex a worker, and you end up relaying every branch. To change a running Codex's role, have it checkpoint (push work in progress, write a handover entry, end `DONE`) and start a fresh manager run from the handover.
- **You host it.** Codex can't keep itself alive, wake itself, reach the owner or run a model outside Codex; you hold all of those. Say "my run" and "my Codex manager". The hosting session answers for the run ([who answers for a run](../run-contract.md#who-answers-for-a-run)); Codex's own reviewer sub-agent reviews, and a Codex manager integrates its own work under the authority in its lane brief. At every check-in, without waiting for a board post:
  - **Compare `tasks.md` and the plan branch with the last check-in.** If nothing moved, read `codex.log` for why and post one next action on the run board.
  - **Start every task Codex can't run** (a route bound to a Claude model, including a Claude Opus reviewer a manager asks for) as soon as its inputs have landed, or Codex posts `READY: <task id>` on the board; don't wait to be asked.
  - **Clear what is stuck on your side:** an unmerged or conflicting progress PR, a dead runner, a refused command to take to the owner.
  - **Re-arm `codex-hold.sh`** with all live run folders (below), then open the final PR and bring the owner their decisions.
- **Codex still manages the tasks.** Don't redo its fixes, re-review what its reviewer passed, or relay its branches: it dispatches, judges and integrates under its starting brief. Answer its questions, and raise a structural cause when its reports show a pattern it hasn't named.

### Start a run

This is the host step of [start-session](start-session.md); follow its steps for the brief, board and check-in.

```bash
CODEX_BOARD=banodoco/astrid-dev#<board issue> CODEX_ME=<manager id> CODEX_HOST=<host id> CODEX_EFFORT=medium \
  setsid nohup agent/shared/workstreams/codex-in-claude-cloud/codex-runner.sh <workdir> <prompt.md> <run-dir> 6 <model-id> >/dev/null 2>&1 </dev/null &
```

- **The board** is the only channel between you and the Codex manager: `CODEX_BOARD` names it, and `CODEX_ME` and `CODEX_HOST` are the `from:` and `to:` ids in its header block. The runner tells Codex to post there and to read posts addressed to it with `board-read.sh`, and resumes a waiting Codex when you reply there. Nothing is exchanged through files.

- **`<prompt.md>`** is the start message: the manager row of [start-session's launch table](start-session.md#procedure) (four parts), with the finish line below.
- **`<workdir>`** is where Codex works. For a manager, make it a folder of partial clones (`git clone --filter=blob:none`) of the repositories the plan touches, plus `run/`. Codex can write only there and in `/tmp`. The runner passes `--skip-git-repo-check`, because that folder isn't itself a repository.
- **`CODEX_EFFORT`** sets the reasoning effort (`low`, `medium` or `high`). **`CODEX_MAX_THREADS`** sets the cap on open sub-agent threads; the runner defaults it to the CPU count (at least 6), as the worker rule above sets it, and Codex may give the manager no tool to close a finished sub-agent. Lower it only when several runs share the machine. Tell the manager to keep a slot free for its reviewer.
- **Keys:** Codex sees only PATH, HOME and the proxy and certificate variables. Add a key it needs by name, for example `CODEX_PASS_ENV=RUNPOD_API_KEY`. With that key passed, the runner also logs the RunPod balance and pod list to `money.log` every 5 minutes, and never logs the key.
- **Resumes:** `6` is the maximum number of times it resumes a Codex session that stopped before finishing.
- **Finish line:** the prompt must tell Codex to end with `RUN-STATUS: DONE`, `RUN-STATUS: BLOCKED: <reason>`, or `RUN-STATUS: WAITING` (see [The run board](#the-run-board)).

### Arm the keep-alive as a tracked background task

A Claude Cloud session with no harness-tracked background task counts as idle, and its VM can be paused and restored, which ends every process in it: the runner, Codex and the keep-alive. A process started with `setsid`, `nohup` or `&` does not count as activity. That is what happened on 14 Dec 2026: the dependable lane started `codex-hold.sh` with `setsid nohup ... &`, the session counted as idle, its VM was paused and restored, and Plan 90's LAND-FX-1 lost about 2 hours.

So `codex-hold.sh` and every unit launch go through the Bash tool's `run_in_background`, never `&`, `nohup` or `setsid`. Arm the keep-alive with it (timeout 7200000), and re-arm it at every check-in, with all live runs:

```bash
agent/shared/workstreams/codex-in-claude-cloud/codex-hold.sh <run-dir> [<run-dir> ...]
```

Only the runner and the daemon are started detached, because each has to keep running after the command that started it ends: the launch line returns at once, the hold exits to wake you, and the SessionStart hook is stopped after 10 seconds. Neither of them keeps the session awake; that is the hold's job.

It keeps the session busy for about 70 minutes, then exits so the next check-in re-arms it. Seventy minutes is longer than the hour between check-ins, so an armed hold outlasts the next wake whenever in the hour it was armed, and the session does not count as idle while it waits. Every 30 seconds it checks each run:
- **Runner gone:** if the runner process has disappeared while the run is unfinished, it restarts it. The runner saved its arguments in `runner.args` and `runner.env`, and resumes the same Codex session. After three failed restarts, it exits with `RESTART FAILED`.
- **Wake the host:** it exits when the run board has a new post addressed to you that needs action (any type but STATUS and ACK), printing every new post, or when a run reaches `done`, `blocked`, `gave-up` or `waiting`. `host.cursor` in the run folder records the last post it printed.

`fetch-artifacts.sh <owner/repo> <run-id> <dest-dir>` unpacks a GitHub Actions run's artifacts, trace.zip files included, for a worker that can't download archives.

### Restarts kill everything

A restart of the Claude session's worker kills every process in the container: the runner, Codex and the keep-alive. Restarting is safe: Codex rebuilds its state from the run board, `run.yaml`, `tasks.md`, and its branches and worktrees, and resumes from `codex.log` without losing work. The first layer keeps a restart from happening; the other three bring a run back, from fastest to most durable:

| Layer | Survives a restart | What it does |
| --- | --- | --- |
| Staying busy (a tracked `codex-hold.sh`) | Prevents it | A session with a harness-tracked background task does not count as idle, so its VM is not paused and restored. Keep the hold armed through `run_in_background` at every wake, and never start it or a unit with `&`, `nohup` or `setsid` ([why](#arm-the-keep-alive-as-a-tracked-background-task)). |
| `codex-hold.sh` (background task) | No | Restarts a dead runner and wakes you on a board post to you or a finished run. Re-arm it at every check-in. |
| `codex-hold-daemon.sh` (SessionStart hook) | Yes, when the session resumes | Restarts a dead runner within 30 seconds of the session starting again, without waiting for you. Wakes nobody. |
| Hourly check-in (a scheduled task) | Yes, server-side | The only thing that wakes you after a restart, and your hosting check-in. A restart can therefore leave a run idle for up to an hour; a brief that can't accept that names a shorter hosting cadence. |

**Set up the daemon once per container:**
1. List each live run folder, one per line, in `~/codex/runs.txt`, or point `CODEX_RUNS` at another file. Remove a run's line when it finishes.
2. Add this SessionStart hook to the user settings (`~/.claude/settings.json`). It starts the daemon detached, so session start isn't held up. A lock keeps a second copy from running:

```json
{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "timeout": 10,
  "command": "setsid nohup <workdir-parent>/bin/codex-hold-daemon.sh >/dev/null 2>&1 </dev/null & exit 0"}]}]}}
```

3. Start it once by hand with the same command; the hook covers later starts.

Auto mode refuses Claude's own edits to its settings file ("Self-Modification"), so the owner adds the hook, or approves the edit. Until it's added, the hourly check-in is what restarts the run, through `codex-hold.sh`.

### The run board

The run board, one astrid-dev issue ([boards](../run-contract.md#coordination-boards-and-check-ins)), is the only channel between you and a hosted Codex manager. Every STATUS, milestone, question, READY, DECISION and answer is one comment there with the header block, from either side. Nothing is exchanged through files in the run folder.

- **Codex posts** with `curl -sS -X POST https://api.github.com/repos/<repo>/issues/<n>/comments -d @<json file>`, and reads posts addressed to it with `board-read.sh new <repo> <n> <last id> <its id>` after every major step and before any paid action. The runner's prompt says so.
- **You are woken** by `codex-hold.sh`, which reads the board for posts addressed to you and wakes you only for one that needs action: any `type:` but `STATUS` and `ACK`. A STATUS or ACK waits for your hourly check-in, where you read the board by cursor; so a manager that needs you uses `REQUEST`, `QUESTION`, `BLOCKED`, `READY` or `DONE`. Post your replies on the board; a waiting runner resumes Codex as soon as a post addressed to it appears.
- A ruling stays in its one home (the brief's Standing rulings); the board post links it. Carry what the lane or Lead needs into your hourly STATUS.
- A reviewer that can't reach astrid-dev reports to you; post its verdict verbatim on its creator's board and say you did.

If Codex can't continue without an answer, it posts its question and ends with `RUN-STATUS: WAITING`. The runner then holds until you reply on the board, and resumes Codex with the reply. That doesn't count against the resume limit. Answer quickly if paid resources may still be running.

### Run directory

- `status`: one of `running`, `waiting`, `done`, `blocked` or `gave-up`; a worker unit can also end `uncertain` ([below](#running-release-17-x-units-under-keep-alive)).
- `heartbeat`, `codex.log` and `result.md` (Codex's last message).
- `runner.pid`, `runner.args` and `runner.env`, which the keep-alive and the daemon use to restart the runner, and `hold.log`, the restarts both have made.
- `money.log`, `board` (the board and the two ids, written by the runner) and `host.cursor`.

## Running Release 17 X units under keep-alive

A Release 17 X unit started as `x-unit.sh <workdir> <prompt> <outdir> workspace-write` (Codex CLI on GLM-5.4 on Modal, with a private HOME and CODEX_HOME, and the key `MODAL_PROXY_TOKEN` passed by name) dies with no result when the container restarts. `codex-runner.sh` in unit mode (`CODEX_UNIT` set) runs the same unit and survives a restart by resuming the same Codex session. It needs no run board.

**Once per container:**
1. Copy the scripts beside `x-unit.sh`: `cp <astrid-dev>/agent/shared/workstreams/codex-in-claude-cloud/*.sh ~/r17w/bin/`.
2. Put the provider settings your `x-unit.sh` gives Codex in `~/r17w/codex-glm.toml`, outside every repository (`chmod 600`). It names the key; it never holds it:

   ```toml
   model = "<GLM model id>"
   model_provider = "modal-glm"
   [model_providers.modal-glm]
   name = "GLM-5.4 on Modal"
   base_url = "<the private Modal base URL>"
   env_key = "MODAL_PROXY_TOKEN"
   ```

   Copy any other provider setting (such as `wire_api`) from the config `x-unit.sh` writes, so the unit talks to Modal exactly as before.
3. Install the daemon as in [restarts kill everything](#restarts-kill-everything), with the copied path. The hook in `~/.claude/settings.json` (the owner adds it, or approves the edit):

   ```json
   {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "timeout": 10,
     "command": "setsid nohup \"$HOME\"/r17w/bin/codex-hold-daemon.sh >/dev/null 2>&1 </dev/null & exit 0"}]}]}}
   ```

   Start it once by hand with the same command. If an older daemon is running, stop it first (`kill "$(cat /tmp/codex-hold-daemon.lock.pid)"`) so the new copy takes the lock. Units list themselves in `~/codex/runs.txt`. The daemon inherits the session's environment, which is where `MODAL_PROXY_TOKEN` comes from; the runner checks that the name is set before it calls Codex, and never writes the value.

**Launch each X unit** in place of the `x-unit.sh` line, with the Bash tool's `run_in_background` (timeout 7200000) as before, never `&`, `nohup` or `setsid` ([why](#arm-the-keep-alive-as-a-tracked-background-task)), and a fresh `<outdir>` per unit:

```bash
CODEX_UNIT=<unit id> CODEX_SANDBOX=workspace-write CODEX_UNIT_CONFIG=~/r17w/codex-glm.toml CODEX_KEY_ENV=MODAL_PROXY_TOKEN \
  ~/r17w/bin/codex-runner.sh <workdir> <prompt> <outdir> 0 </dev/null >/dev/null 2>&1; \
  echo "unit: $(cat <outdir>/unit) status: $(cat <outdir>/status) resumed: $(cat <outdir>/resumed) commit: $(cat <outdir>/commit-status)"; tail -n 40 <outdir>/result.md
```

- Without a restart this is the same single `codex exec` as `x-unit.sh`, and the task ends when the unit ends, so you are notified as before. `0` means Codex is never resumed just because it stopped early; only a restart resumes it. The model comes from the config, or pass it as a fifth argument.
- `<outdir>` holds `result.md` (Codex's last message), `codex.log`, `status`, `exit` (Codex's exit code), `unit`, `resumed`, the commit records below, and the unit's private `home/` and `codex-home/`. A resume needs `codex-home/`, so delete the folder only once the unit is recorded.
- `workspace-write` keeps the limit in [always full access](#use-codex-for-the-workers-under-a-claude-manager): the unit cannot start sub-agents or a nested Codex, as under `x-unit.sh`.
- To stop a unit on purpose, write `gave-up` to `<outdir>/status` before you stop its task; otherwise the daemon brings it back.

**The unit's commit is made by the runner.** `workspace-write` mounts `.git` read-only, so a unit cannot run `git add` or `git commit` (`Unable to create .../.git/index.lock: Read-only file system`); a self-contained clone fails the same way. Do not switch the unit to `danger-full-access` to get round it. When `<workdir>` is the top of a git worktree, the runner commits for the unit, outside the sandbox:
- Before Codex starts, it records the branch the worktree is on in `<outdir>/branch` (or checks it is `CODEX_UNIT_BRANCH`, and blocks the unit if not) and HEAD in `<outdir>/base`, and adds `/.codex-unit/` to `.git/info/exclude`.
- It adds a closing section to the prompt: make no git call that writes, and finish by writing the commit message (subject, blank line, body, any trailers the card asks for, such as `Proof: <selectors>`) to `<workdir>/.codex-unit/COMMIT_MSG`. Card prompts need no change for this.
- After Codex exits 0, it checks the worktree is still on the recorded branch at the recorded base, stages the tracked changes (deletions included) and the new files `.gitignore` allows, and refuses a path outside the worktree, under `.git` or in a nested repository. It commits with the unit's message, adding each line of `CODEX_UNIT_TRAILERS` (newline-separated `Key: value` lines) unless the message already has it. Git hooks do not run: the tree they would run from was writable by the unit.
- It stages only tracked changes and new files the unit made: untracked files already there when Codex started (listed in `<outdir>/untracked-before`) and the unit's artifacts (`REPORT.md`, `COMMIT_MSG`, `COMMIT_MSG.txt` and `result.md` at the worktree root, anything under `.codex-unit/`) stay uncommitted, and the prompt tells the unit to write its report to `.codex-unit/REPORT.md`. The new files it committed are listed in `<outdir>/commit-files`.
- It records the SHA in `<outdir>/commit` and the outcome in `<outdir>/commit-status`, and appends it to `result.md` as `RUNNER-COMMIT: committed <sha> on <branch>; new files: <n>`, `RUNNER-COMMIT: none: <why>` (no message file, or no changes), or `RUNNER-COMMIT: REFUSED: <why>`. It does this before it writes `status`, so `codex-hold.sh` and the launch line above show it. A `REFUSED` or `none` unit has no commit: report it with that line.
- It never pushes. Units never pushed; the orchestrator pushes the unit's branch as before.
- It never commits twice: a runner run again finds `<outdir>/commit`, and one that died between its commit and that record finds its own commit (parent the base, same message) and records it.

To commit a tree whose unit finished but could not commit (it ran before this change), write the message to `<worktree>/.codex-unit/COMMIT_MSG` or any file outside the worktree, and run, with the unit's own `<outdir>` or a new folder:

```bash
CODEX_UNIT_BRANCH=<the card's branch> ~/r17w/bin/codex-runner.sh --commit-only <worktree> <outdir> [<message-file>]
```

It makes the same checks and records, prints the outcome line, and exits 1 only on `REFUSED`. `CODEX_UNIT_BRANCH` is required unless `<outdir>/branch` exists. It refuses an `<outdir>` whose status is still `running` or `waiting`.

**After a restart.** When the session starts again, the hook starts the daemon, which restarts the dead unit within 30 seconds. The runner resumes the same Codex session (`codex exec resume <session id>`), tells it to check the workdir before trusting half-done work, and adds one to `<outdir>/resumed`. The background task died with the container, so no notification comes: at your next wake read each live unit's `<outdir>/status`, and `~/codex/alerts.log`.

**Reporting.** A resumed unit keeps its unit id. Report it as that unit with `resumed: N` from `<outdir>/resumed`, for example `unit: ts19-x3 status: done resumed: 1`. It is the same delivery continued, not a re-dispatch.

**The never-rerun rule.** Keep-alive only ever resumes; it never sends a unit's prompt twice:
- A restart resumes the same session. The runner refuses a unit folder whose status is `done`, `blocked`, `gave-up` or `uncertain`, and a lock lets only one runner work a unit.
- If the unit died before Codex recorded its session id, the prompt may already have been delivered: the unit ends `uncertain` and nothing is sent.
- A unit gets at most 3 restarts (`CODEX_UNIT_MAX_RESTARTS`). If it dies again, it ends `uncertain`, with the reason in `<outdir>/uncertain` and a line in `~/codex/alerts.log`.
- `uncertain` is final. Report the unit UNCERTAIN with its `codex.log` tail and the workdir's state, and do not re-dispatch it.

**N (Muse Ember) units cannot resume.** `scripts/ember_runner.py` has no resume path: each call adds a new worktree with `git worktree add -b task/<plan>/<card>`, runs one `muse exec` under a temporary HOME, and records no session id, and Muse's own `resume` is interactive only. Running it again would be a fresh duplicate delivery (and would stop at the existing local task branch). So keep-alive cannot bring an N unit back; it can only make its death visible. Wrap each N launch in `unit-watch.sh`:

```bash
~/r17w/bin/unit-watch.sh <unit id> <outdir> -- <the n-unit.sh or scripts/ember_runner.py command line>
```

It refuses an `<outdir>` that was used before, runs the command once with its output in `unit.log`, and records `exit` and `status`. If the container restarts meanwhile, the daemon marks the unit `uncertain` and adds a line to `~/codex/alerts.log`. Report it UNCERTAIN, and do not re-dispatch it.

## Known limits

- **Caches:** the runner points pip and XDG caches at `/tmp`, so parallel workers don't share one.
- **Resume flags:** `codex exec resume` takes no `-C` or `-s`. The runner passes the sandbox through `-c sandbox_mode=...` and runs from the workdir.
- **The run lives in this container,** sign-in included. If the container is reclaimed, sign in and start the run again; the runner resumes from `codex.log`'s session id when that file survives.
- **Sub-agents and nested Codex:** both work under full access. Prefer Codex's built-in sub-agents for parallel work; a child `codex exec` is the fallback when a different model is needed for one piece.
- **Shared filesystem:** sub-agents share one. Every worker brief must name its own `git worktree add` path and `<worktree>.env`, and only the manager touches the base clones; two workers in one checkout collide on git locks. Proof logs and diffs go outside every `<worktree>.env`, and no helper runs `agent-setup` from a worktree that owns an environment: the reset deletes the environment's contents, including the raw evidence behind a reported count.
- **GitHub through the proxy:** `git push`, the REST API (`POST /pulls`, workflow dispatch) and artifact downloads work with no token. The proxy appends a Claude Code attribution to PR bodies Codex creates, so mention in the PR body that Codex wrote it.
- **One branch per task or PR:** never push to a branch that is already merged. Cut a fresh one for each.
- **bubblewrap:** Codex warns that `bubblewrap` isn't on PATH and uses its bundled copy. That works.
- **On a local machine,** run Codex in a terminal instead. This runner and keep-alive exist for cloud sessions.
