---
description: Environment guide for running Codex inside a Claude Code cloud session.
---

# Run Codex from a Claude Code cloud session

**Environment:** a Claude Code cloud session that runs Codex in its own container. For managers in separate Codex Cloud chats, use the [Codex Cloud guide](../codex-cloud/README.md) instead.

The [Codex-in-Claude workstream](../../shared/workstreams/codex-in-claude-cloud.md#use-codex-from-claude-cloud) says which of the two shapes a run uses. The first section below is for Codex workers under a Claude manager; the sections from [Start a manager](#start-a-manager) on are for a Codex manager. Which model each route uses is the run contract's [table](../../shared/run-contract.md#routing-and-bindings).

## One-time setup in the session

1. **Install:** `npm i -g @openai/codex` if `codex` is missing.
2. **Sign in with the owner's ChatGPT account:** run `codex login --device-auth` and give the owner the link and code it prints. Don't ask for an OpenAI API key.
3. **Check which model IDs this sign-in accepts:** run `codex exec -m <id> -s read-only --skip-git-repo-check 'Reply ok.'`. A ChatGPT sign-in refuses some IDs that exist elsewhere, and IDs can carry a minor version (such as `<family>-6.1-<tier>`), so check OpenAI's current Codex model list before concluding a tier is unavailable.
4. **Check which IDs subagents accept,** which can differ from the main model's list: ask Codex to spawn a subagent with an unknown ID, and the error lists the IDs it accepts.
5. **Install the astrid-dev skills for Codex:** `mkdir -p ~/.agents/skills && python3 <astrid-dev>/scripts/astrid_dev.py skills install --destination ~/.agents/skills`. Codex finds skills in `~/.agents/skills/` and in `.agents/skills/` under the directory it starts in. Regenerate skill packages after canonical Markdown changes; installed links continue to point at the current generated packages. Leave `~/.codex` alone: it holds the sign-in.

## Use Codex for the workers under a Claude manager

Use this when a Claude manager session keeps managing (briefing, checking diffs, ruling, integrating) and its workers run on Codex. It needs no runner, keep-alive or mailbox: each task is one `codex exec` call that returns when the task is done.

Each task goes to its route's Codex model, as this table maps it:

See [routing and bindings](../../shared/run-contract.md#routing-and-bindings) in the run contract, including the bounded-fix review rule and [per-card review boundaries](../../shared/run-contract.md#review-and-promotion-boundaries).

- **Routes.** Choose and escalate routes as the run contract's [cheapest-model-first rules](../../shared/run-contract.md#cheapest-model-first) say. Reviews go to the high-judgment role's Codex model, run read-only (`-s read-only`) on the exact commit range and given the previous round's report. `T` (taste) tasks may run on the Codex taste family; Claude is recommended.
- **Sign-in first, once per session** (its own container needs its own): do the [one-time setup](#one-time-setup-in-the-session), then post the link and code `codex login --device-auth` prints in your own reply, where the owner can see them, and tell the orchestrator they are waiting. The code expires in minutes, so ask when the owner is present, and again if it lapses. Never read or copy `~/.codex`.
- **One task, one call, one worktree.** From a Claude sub-agent, so the output stays out of the manager's context:

  ```bash
  codex exec -m <model-id> -s danger-full-access -c agents.max_threads=$(nproc) \
    --skip-git-repo-check -C <worktree> "$(cat <brief.md>)" </dev/null
  ```

  The wrapping sub-agent writes the brief to a file, runs the call, and returns Codex's last message plus the commit SHA and the test tail. The manager checks the change is inside the card's scope, re-runs every proof the card names, and commits it if the worker did not. A proof that needs a commit (a rename, a `--base` comparison) is run by the manager after it commits, in a real scratch clone made with `git clone`; a `cp -a` copy of a worktree shares the real `.git`. It does not do the task itself. Give every task its own `git worktree add` path, and name it in the brief.
- **Always full access.** Run every Codex worker with `-s danger-full-access` (reviewers read-only, as Routes says); the runner sets it. The container is the sandbox. Codex's own `workspace-write` sandbox makes everything outside the worktree read-only, including `~/.codex`, so a worker cannot start its sub-agents or a child `codex exec`: that silently turned every X, S and judgment task into a solo task (12 Nov 2026). Verified that day: under full access a worker's nested `codex exec` answered; under `workspace-write` it failed with "Read-only file system". A reviewer stays read-only because its brief says so, not because of the sandbox.
- **Always tell the worker to use sub-agents.** Every X, S and judgment brief says, in these words or close: *"Use your sub-agents on the N route's model for reading, inventories, call-site and test searches, mechanical edits and running checks; keep your own effort for the design and the judgment; run independent sub-agents in parallel."* Codex spawns them itself; you do not launch helpers beside it.
- **Set the sub-agent cap as high as the CPU allows:** `-c agents.max_threads=$(nproc)`, one thread per core, never below Codex's default of 6. Sub-agents mostly run tests and searches, so cores are the real limit. Finished sub-agents can keep their slot, so a low cap stalls a worker quietly. When several Codex workers run at once, split the cores between them (`$(( $(nproc) / <workers> ))`, at least 6 each).
- **The brief is the same four things** as for any worker: one outcome, the exact repository, branch and files or selectors, what done looks like, and what to return. Add the run contract's rules that Codex cannot infer: [commits only](../../shared/run-contract.md#scope-source-identity-and-state), no model names in commit messages, [never edit, skip or weaken a test or check to get a pass](../../shared/run-contract.md#checks-and-failure-repair), and [stop after three attempts or 45 minutes](../../shared/run-contract.md#cheapest-model-first).
- **What stays with the manager.** Pushing the task's branch, pushing to release or plan branches, dispatching CI, messages to the orchestrator, anything paid, and anything that needs a credential. A Codex worker inherits the session's network, so a credential the proxy injects reaches it too: do not give Codex workers tasks that call a paid provider.
- **Switch at a task boundary.** Let running Claude workers finish; start new tasks on Codex. If a model ID is refused or the sign-in is lost, fall back to the Claude route for that task and say so.
- **A review is independent of the work it reviews.** The reviewer is never the worker that wrote the change and is not briefed with the author's conclusions, only the commit range, the rules that apply and the questions to press on. The plan's manager commissions each review and disposes of its findings; the orchestrator rules only on a blocking finding left after the last round ([review](../../roles/manager/review.md)).

## Start a manager

Only when you have chosen a Codex manager. Its start message is one line that names the lane brief and the plan's `tasks.md`, and nothing more. [`manager-brief.md`](manager-brief.md) holds the mechanics every Codex manager shares: the workspace layout, route-to-model lines, the rules that differ under Codex, and what to report. The lane brief holds the plan, branches, timing and limits.

## Start a run

```bash
CODEX_EFFORT=medium setsid nohup agent/guides/codex-in-claude-cloud/codex-runner.sh <workdir> <prompt.md> <run-dir> 6 <model-id> >/dev/null 2>&1 </dev/null &
```

- **`<prompt.md>`** is the one-line start message from [Start a manager](#start-a-manager), with the finish line below.
- **`<workdir>`** is where Codex works. For a manager, make it a folder of partial clones (`git clone --filter=blob:none`) of the repositories the plan touches, plus `run/`. Codex can write only there and in `/tmp`. The runner passes `--skip-git-repo-check`, because that folder isn't itself a repository.
- **`CODEX_EFFORT`** sets the reasoning effort (`low`, `medium` or `high`). **`CODEX_MAX_THREADS`** sets the cap on open sub-agent threads; the runner defaults it to the CPU count (at least 6), as the worker rule above sets it, and Codex may give the manager no tool to close a finished sub-agent. Lower it only when several runs share the machine. Tell the manager to keep a slot free for its reviewer.
- **Keys:** Codex sees only PATH, HOME and the proxy and certificate variables. Add a key it needs by name, for example `CODEX_PASS_ENV=RUNPOD_API_KEY`. With that key passed, the runner also logs the RunPod balance and pod list to `money.log` every 5 minutes, and never logs the key.
- **Resumes:** `6` is the maximum number of times it resumes a Codex session that stopped before finishing.
- **Finish line:** the prompt must tell Codex to end with `RUN-STATUS: DONE`, `RUN-STATUS: BLOCKED: <reason>`, or `RUN-STATUS: WAITING` (see the mailbox below).

Then arm the keep-alive with the Bash tool's `run_in_background` (timeout 7200000). Re-arm it at every check-in, with all live runs:

```bash
agent/guides/codex-in-claude-cloud/codex-hold.sh <run-dir> [<run-dir> ...]
```

It keeps the session busy for about 55 minutes, then exits so the next check-in re-arms it. Every 30 seconds it checks each run:
- **Runner gone:** if the runner process has disappeared while the run is unfinished, it restarts it. The runner saved its arguments in `runner.args` and `runner.env`, and resumes the same Codex session. After three failed restarts, it exits with `RESTART FAILED`.
- **Wake the orchestrator:** it exits when Codex writes to the mailbox, or when a run reaches `done`, `blocked`, `gave-up` or `waiting`.

`codex-watch.sh` still works as a watch-only version, and also reports a dead runner.

**Restarts kill everything.** A restart of the Claude session's worker kills every process in the container: the runner, Codex and the keep-alive. Restarting is safe: Codex rebuilds its state from the mailbox, `run.yaml`, `tasks.md`, and its branches and worktrees. Three layers bring a run back, from fastest to most durable:

| Layer | Survives a restart | What it does |
| --- | --- | --- |
| `codex-hold.sh` (background task) | No | Restarts a dead runner and wakes you on mailbox text or a finished run. Re-arm it at every check-in. |
| `codex-hold-daemon.sh` (SessionStart hook) | Yes, when the session resumes | Restarts a dead runner within 30 seconds of the session starting again, without waiting for you. Wakes nobody. |
| Hourly check-in (a scheduled task) | Yes, server-side | The only thing that wakes you after a restart; re-arm `codex-hold.sh` at each one. A brief may set a shorter cadence when up to an hour idle after a restart is too long. |

**Set up the daemon once per container:**
1. List each live run folder, one per line, in `~/codex/runs.txt`, or point `CODEX_RUNS` at another file. Remove a run's line when it finishes.
2. Add this SessionStart hook to the user settings (`~/.claude/settings.json`). It starts the daemon detached, so session start isn't held up. A lock keeps a second copy from running:

```json
{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "timeout": 10,
  "command": "setsid nohup <workdir-parent>/bin/codex-hold-daemon.sh >/dev/null 2>&1 </dev/null & exit 0"}]}]}}
```

3. Start it once by hand with the same command; the hook covers later starts.

Auto mode refuses Claude's own edits to its settings file ("Self-Modification"), so the owner adds the hook, or approves the edit. Until it's added, the hourly check-in is what restarts the run, through `codex-hold.sh`.

## Mailbox

**Warning: the mailbox is only a doorbell.** Put the content of every question, answer, decision and verdict on the lane's board, as the [Codex-in-Claude workstream](../../shared/workstreams/codex-in-claude-cloud.md) says, and append one line here: `board: <comment link>`.

| File | Who writes | Use |
| --- | --- | --- |
| `<run-dir>/to-orchestrator.md` | Codex | One line per board post: `board: <comment link>`. The watcher wakes the orchestrator. |
| `<run-dir>/to-codex.md` | Orchestrator | One line per board post: `board: <comment link>`. Codex reads it after each major step and before any costly action. |

If Codex can't continue without an answer, it posts its question on the board, adds the doorbell line and ends with `RUN-STATUS: WAITING`. The runner then holds until `to-codex.md` grows, and resumes Codex with the reply. That doesn't count against the resume limit. Answer quickly if paid resources may still be running.

## Run directory

- `status`: one of `running`, `waiting`, `done`, `blocked` or `gave-up`.
- `heartbeat`, `codex.log` and `result.md` (Codex's last message).
- `runner.pid`, `runner.args` and `runner.env`, which the keep-alive and the daemon use to restart the runner, and `hold.log`, the restarts both have made.
- `money.log` and the mailbox files.

## Oversight

The hosting session answers for the run ([who answers for a run](../../shared/run-contract.md#who-answers-for-a-run)); what it does at each check-in is in the [Codex-in-Claude workstream](../../shared/workstreams/codex-in-claude-cloud.md#use-codex-from-claude-cloud). Codex's own reviewer sub-agent reviews, and a Codex manager integrates its own work under the authority in the lane brief its start message names; a mailbox note can't grant it.

## Known limits

- **Caches:** the runner points pip and XDG caches at `/tmp`, so parallel workers don't share one.
- **Resume flags:** `codex exec resume` takes no `-C` or `-s`. The runner passes the sandbox through `-c sandbox_mode=...` and runs from the workdir.
- **The run lives in this container,** sign-in included. If the container is reclaimed, sign in and start the run again; the runner resumes from `codex.log`'s session id when that file survives.
- **Sub-agents and nested Codex:** both work under full access. Prefer Codex's built-in sub-agents for parallel work; a child `codex exec` is the fallback when a different model is needed for one piece.
- **Shared filesystem:** sub-agents share one. Every worker brief must name its own `git worktree add` path and `<worktree>.env`, and only the manager touches the base clones; two workers in one checkout collide on git locks. Proof logs and diffs go outside every `<worktree>.env`, and no helper runs `agent-setup` from a worktree that owns an environment: the reset deletes the environment's contents, including the raw evidence behind a reported count.
- **GitHub through the proxy:** `git push`, the REST API (`POST /pulls`, workflow dispatch) and artifact downloads work with no token. The proxy appends a Claude Code attribution to PR bodies Codex creates, so mention in the PR body that Codex wrote it.
- **One branch per task or PR:** never push to a branch that is already merged. Cut a fresh one for each.
- **Manage skill under a Codex manager:** which of its cloud-session rules don't apply, and what stands in for them, is in the [manager brief's Hard rules](manager-brief.md#hard-rules).
- **bubblewrap:** Codex warns that `bubblewrap` isn't on PATH and uses its bundled copy. That works.
- **On a local machine,** run Codex in a terminal instead. This runner and keep-alive exist for cloud sessions.
