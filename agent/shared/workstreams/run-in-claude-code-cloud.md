---
description: Run a Lead or orchestrator in a Claude Code cloud session, where the container, the scheduler and GitHub access behave differently from a desktop host.
---

# Run a role in a Claude Code cloud session

## When to use

For a single lane arriving from another machine, follow [Hand over a lane](hand-over-a-lane.md) before setting check-ins.

When a Lead or orchestrator runs in a Claude Code cloud session, at its start and when it takes over from another session.

## Outcome

The role's check-ins fire, its merges happen, and nothing it needs lives only in the container.

## Inputs

The role's master document and its Check-ins section.

## Procedure

The container is temporary: anything not pushed, posted or scheduled is lost when it is reclaimed.

1. **Check-ins** are scheduled tasks that fire into the session that created them. Create and verify one per depth using the [Claude Code setup](check-in.md#claude-code), each holding only the one-line pointer. Verify the predecessor stopped before recreating from the master document. Only the owner or a replacement with the owner's go can cancel a predecessor's tasks. Never assume a missed fire was caught up.
2. **GitHub is REST only** (GraphQL is blocked): open pull requests with `gh api repos/<owner>/<repo>/pulls -F body=@<file>`, never as drafts (REST can't mark one ready), and without auto-merge. Merge on green with [`env/merge-when-green.sh`](../../../env/merge-when-green.sh) `<owner/repo> <number>`, run in the background; it stops when the container does, so restart it for every open pull request after a restart.
3. **Run the check CI runs**, not the bare one: with the pinned Otto from `otto.toml`, `python3 scripts/astrid_dev.py check --base $(git rev-parse origin/main) --event <file holding {}>`.
4. **Post to boards** with `python3 scripts/boards.py post`, after setting your identity once with `boards.py whoami`.
5. **A permission refusal stands.** Never retry it another way, or in another session; put the exact command on the release page's Waiting on the owner.

## Completion

The check-ins are scheduled from pointers, every open pull request has a waiter, and nothing the role needs is only in the container.
