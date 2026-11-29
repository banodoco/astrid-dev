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

Choose when a Claude Cloud session runs Codex in its container, either as **workers** (default) or, when justified, as a managed Codex process. The detailed commands and scripts remain in the [environment guide](../../guides/codex-in-claude-cloud/README.md); do not copy them here. Follow the general [Orchestrate role](../../roles/orchestrator.md) and [run contract](../run-contract.md).

## Claude Cloud setup: no permission prompts

A session that waits on a prompt nobody sees is a stalled run. Before any work starts:

- **Worker sessions and their permissions** are set up as in [manage step 1](../../roles/manager.md#steps). Add a missing allow rule by PR with the owner's OK: a rule change is a change to permissions.
- **Refusals:** who may lift one is in the [run contract](../run-contract.md#who-answers-for-a-run).
- **Merges:** a manager merges its own progress pull requests; every other merge into `main` needs the owner's go ([the rule](../run-contract.md#who-answers-for-a-run)). Auto mode refuses some merges, deletions and settings commits: ask once for the whole run ("merge the plan PRs; my progress PRs auto-merge") and record that go in the lane brief's Go, or outside a lane on the `Run start` line (`run.yaml` is local and git-ignored, so it can't carry it: [who answers for a run](../run-contract.md#who-answers-for-a-run)).

## Use Codex from Claude Cloud

A Claude cloud session can run Codex in its own container ([`codex-in-claude-cloud/`](../../guides/codex-in-claude-cloud/README.md)). There are two shapes, and the first is the default:

| Shape | Who manages | Use it when |
|---|---|---|
| **Codex workers (default)** | The Claude session manages: it briefs each card, starts one `codex exec` per card on the card's route, checks the result, commits and integrates ([how](../../guides/codex-in-claude-cloud/README.md#use-codex-for-the-workers-under-a-claude-manager)) | A project run from a task list. This is what "Codex does the bulk of the work" means unless the owner says otherwise |
| **A Codex manager** | A long-running Codex process manages its own sub-agents; the Claude session hosts it and still answers for the run | One long, self-directed job with few decisions along the way (a GPU validation run), more parallel tracks than the session can supervise, or the owner asks for it. Say which reason applies in the lane brief's How it runs (outside a lane, on the `Run start` line) |

This is the one statement that Codex workers are the default; every other file links here. Each route's model is in the [run contract's table](../run-contract.md#routing-and-bindings). A Codex manager is a second manager in the same container: it can't commit, reaches you only through a mailbox, and needs a runner and a keep-alive. Don't add that layer by default, and never tell a session to "run the Codex manager" when you mean "send the cards to Codex".

**The rest of this section applies only when you have chosen a Codex manager.**
- **A worker restart kills every process,** the keep-alive included. Your hourly check-in (path 3) is also your hosting check-in: at each one, re-arm `codex-hold.sh` with all live run folders. It is scheduled server-side, so it is what wakes you after a restart; the daemon and its SessionStart hook, which the owner adds because auto mode refuses Claude's edits to its own settings, restart the runner as soon as the session starts again ([README](../../guides/codex-in-claude-cloud/README.md#start-a-run)). A restart can therefore leave a run idle for up to an hour, and Codex resumes from its log without losing work. A brief that can't accept that names a shorter hosting cadence.
- **Install the astrid-dev skills** for Codex ([README](../../guides/codex-in-claude-cloud/README.md#one-time-setup-in-the-session)); the lane brief and the plan's `tasks.md` give the manager its plan, branches and route lines, and [`manager-brief.md`](../../guides/codex-in-claude-cloud/manager-brief.md) the rules that differ under Codex.
- **Start a Codex manager with one line.** Its start message names the lane brief whose Roles and Merges grant it, and the plan's `tasks.md`; it restates neither. The mechanics every Codex manager shares are in [`manager-brief.md`](../../guides/codex-in-claude-cloud/manager-brief.md), which the manager reads from the checkout. Codex takes its authority only from its starting prompt: a mailbox note can't later grant it merge rights or change its role. A prompt that forbids integrating ("never push to a release branch") makes Codex a worker, and you end up relaying every branch. To change a running Codex's role, have it checkpoint (push work in progress, write a handover entry, end `DONE`) and start a fresh manager run from the handover.
- **You host it.** Codex can't keep itself alive, wake itself, reach the owner or run a model outside Codex; you hold all of those. Say "my run" and "my Codex manager". At every check-in, without waiting for the mailbox:
  - **Compare `tasks.md` and the plan branch with the last check-in.** If nothing moved, read `codex.log` for why and send one next action through `to-codex.md`.
  - **Start every task Codex can't run** (a route bound to a Claude model, including a Claude Opus reviewer a manager asks for) as soon as its inputs have landed, or Codex writes `READY: <task id>` to the mailbox; don't wait to be asked.
  - **Clear what is stuck on your side:** an unmerged or conflicting progress PR, a dead runner, a refused command to take to the owner.
  - **Open the final PR and bring the owner their decisions.**
- **The board carries the content; the mailbox is only a doorbell.** The runner resumes Codex when `to-codex.md` grows, and a board comment doesn't wake it, so the files stay, but nothing is decided or instructed only there. The [run contract's coordination rules](../run-contract.md#coordination-boards-and-check-ins) decide what goes on the board.
  - Post your STATUS, DECISIONs, answers, reviewer verdicts and ready-plan messages on the lane board, once each, addressed to the manager (`to: <its name>`). Have the manager post its milestones, questions and READY-PROOF or BLOCKED on the board, addressed to you.
  - After each board post, append one line to the other side's [mailbox](../../guides/codex-in-claude-cloud/README.md#mailbox) file: `board: <comment link>`. That wakes it; it reads the board for the content. A ruling stays in its one home (the brief's Standing rulings); the board message links it.
  - If a manager can't post on the board, tell the owner and let it write the full note in the mailbox until fixed.
  - A reviewer that can't reach astrid-dev messages you; post its verdict verbatim on the board and say you did.
  - Carry what the lane or Lead needs into your hourly STATUS.
- **Codex still manages the tasks.** Don't redo its fixes, re-review what its reviewer passed, or relay its branches: it dispatches, judges and integrates under its starting brief. Answer its questions, and raise a structural cause when its reports show a pattern it hasn't named.
