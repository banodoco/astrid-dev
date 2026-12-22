---
description: Run a Lead, orchestrator or manager, and the workers it starts, from a Claude Code cloud session, where the container is temporary, the scheduler and GitHub access behave differently from a desktop host, and disk is a fixed allowance.
---

# Run a role and its workers in a Claude Code cloud session

## When to use

For a single lane arriving from another machine, follow [Hand over a lane](hand-over-a-lane.md) before setting check-ins.

When a Lead, orchestrator or manager runs in a Claude Code cloud session: at its start, when it takes over from another session, and whenever it starts workers in its own container, whichever route they use (`N` Ember, `X` GLM, `S` Opus subagents).

## Outcome

The session is woken on time even after its container is reclaimed. Workers run in parallel in their own worktrees. Nothing the role needs lives only in the container. Disk never runs out.

## Inputs

The role's master document and its Check-ins section, the lane brief's Routes, and the run contract's [routing and bindings](../run-contract.md#routing-and-bindings).

## Procedure

Two ideas cover the cases the steps don't:
- **The container is temporary.** It can be reclaimed whenever the session is idle, and a restart kills every process in it. Anything not pushed, posted or scheduled on the server is lost. Rebuild from GitHub, never from local state.
- **Something must always be able to wake you.** A scheduled task on the server is the only wake that survives a reclaim. A background task is the wake while the container lives. Run both.

### Wake and stay awake

1. **Hourly check-in on the server.** Create it with the session's scheduled-task tool (`create_trigger`, bound to this session, a five-field cron such as `52 * * * *`). It holds the one-line pointer from [check-in](check-in.md#schedule-and-resume). It fires into this session even when the session is idle or its container was reclaimed. `/loop` and `CronCreate` fire only while the session is running, so they are not enough on their own.
2. **Prove it.** Schedule a one-off wake one minute out (`send_later`) and see it arrive before you name the check-in in your first STATUS.
3. **A wake for each hard deadline.** Schedule a one-off wake shortly before any cutoff the brief names, such as the end of a free model window. Still check the clock before every start.
4. **Keep the session busy between check-ins.** A Claude Cloud session with no harness-tracked background task counts as idle, and its VM can be paused and restored, which ends every process; a process started with `setsid`, `nohup` or `&` does not count as activity ([why](codex-in-claude-cloud.md#arm-the-keep-alive-as-a-tracked-background-task)). While workers run, each worker is itself a background task (step 7), and its exit wakes you. When no worker runs, keep a heartbeat: a background `sleep 1500` with the Bash tool's `run_in_background`. Its exit wakes you; restart it each time. The hourly check-in restarts it if a reclaim killed it. A hosted Codex run uses `codex-hold.sh` instead ([Codex in Claude Cloud](codex-in-claude-cloud.md#start-a-run)).
5. **On every wake:** read notifications until none remain, rebuild anything missing from GitHub (clones, board cursor, open pull requests), restart the heartbeat and any `merge-when-green.sh` waiters, then do the check-in.
6. **On taking over,** verify the predecessor stopped before recreating check-ins from the master document. Only the owner or a replacement with the owner's go can cancel a predecessor's tasks. Never assume a missed fire was caught up. **When the role ends,** cancel its own scheduled tasks and confirm none remain in the closing report.

### Run workers

7. **One card, one worktree, one background task.**
   - Keep one full clone per repository under `~/ember/base/<repo>`, fetched at every check-in. Only the orchestrator or manager touches the base clones.
   - Each card gets a fresh `git worktree` on `task/<PP>/<id>`, cut from the plan branch's current head.
   - Start each worker with the Bash tool's `run_in_background` and a timeout above the worker's own: `scripts/ember_runner.py` for `N` ([Ember workers](../../roles/dispatcher/ember.md)), the brief's `X` runner for `X`, with its own home and spend ledger per attempt (for GLM, the harness the brief names; Codex as in [Codex in Claude Cloud](codex-in-claude-cloud.md#use-codex-for-the-workers-under-a-claude-manager)), or a fresh Opus subagent in the worktree for `S`, checking the model in the tool result.
   - Run as many as the brief's cap and the file clusters allow: one writer per file or function, never two workers in one worktree.
   - When the brief says `- **Programmatic dispatch:** on`, the [dispatcher](../../../docs/task-dispatch.md#from-a-claude-code-cloud-session) starts and records each card instead, with this session as the parent for native `S` handoffs.
8. **Collect, merge, clean.** When a worker exits:
   - It has pushed its task branch, or it has not. If it has, the runner deletes its clean worktree and local branch itself. If it has not (it died, or left changes), push its work to the task branch first, then delete the worktree. Never delete unpushed work.
   - Follow the brief's hosted-CI limits. Where a push would start a run the brief pauses (in astrid-agent and astrid-runtime a push starts workflows), keep the worker's commits in the base clone (`git fetch` from the worktree) and push only when allowed. Never delete them.
   - Review the diff from the pushed branch in the base clone. Merge it into the plan branch with `git merge --no-ff` and push, as [the pipeline](../pipeline.md#branches-and-pull-requests) says. Comment on the issue with the SHA and proof.
   - Keep task branches on GitHub until the plan pull request lands, then delete them.
   - Start the next card at once.

### Disk

9. **Share caches.** Point every worker at shared package caches (`~/ember/cache`: uv for Python, the pnpm store for Node), so a worktree links its dependencies instead of downloading them.
10. **Audit at every check-in.** Run `df -h /`. Compare `git worktree list` in each base clone with the workers running. Delete any worktree with no running worker, after pushing its work, then run `git worktree prune`. Name free disk and the worktree count in STATUS.
11. **Keep a floor.** Start no worker below 15 GB free, or the brief's own floor. If disk runs short, clear the package caches first, then build output. `df` can show 0 available with little used: that is the session's allowance, not a broken machine.

### GitHub and checks

12. **GitHub is REST only** (GraphQL is blocked): open pull requests with `gh api repos/<owner>/<repo>/pulls -F body=@<file>`, never as drafts (REST can't mark one ready), and without auto-merge. Merge on green with [`env/merge-when-green.sh`](../../../env/merge-when-green.sh) `<owner/repo> <number>`, run in the background, only for pull requests this role may land under its brief; restart it for each of them after a restart. A waiter is never a landing path: a release-branch landing is the Lead's decision, and changes to `agent/` or `scripts/` in astrid-dev are merged deliberately. A repository the session needs must be attached to it; ask the owner when an attach is refused.
13. **Run the check CI runs**, not the bare one: with the pinned Otto from `otto.toml` (the environment's setup script creates it at `/opt/otto-venv`; otherwise run [`env/otto-setup.sh`](../../../env/otto-setup.sh)), activate it, then run `python3 scripts/astrid_dev.py check --base $(git rev-parse origin/main) --event <file holding {}>`.
14. **Post to boards** with `python3 scripts/boards.py post`, after setting your identity once with `boards.py whoami`.
15. **A permission refusal stands.** Never retry it another way, or in another session; put the exact command on the release page's Waiting on the owner.

## Completion

The hourly check-in fires from the server and its first fire is confirmed. Every running worker has one worktree and a background task, and no worktree exists without one. Every open pull request has a waiter. Nothing the role needs is only in the container.
