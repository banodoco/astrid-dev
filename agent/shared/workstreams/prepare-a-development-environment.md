---
description: Prepare or switch an editable Astrid workspace and verify the assigned repositories, branches and commits before editing.
skill: true
---

# Prepare a development environment

## When to use

When [launching a development machine](../../../env/launch.md), changing releases or plans, or resuming work in another shell.

## Outcome

The shell runs the same sources you intend to edit. Existing work stays intact.

## Inputs

The host, tools, assignment, release, repositories, branch names and any pinned base commits.

## Procedure

Check the request before touching the machine. Leave unrelated workspaces alone. If the scope is unclear, ask for the missing detail and wait. A setup request alone grants no release authority.

1. **Record the starting state.** Work in the supplied checkout with the [host profile](../../../env/dev/README.md#install-once). Check the user, free disk, installed skills, [setup history](../../../env/dev/README.md#diagnose-setup), snapshot and local edits. Try `astrid-env doctor` and `astrid-env status` or the host equivalent. For read-only validation, report the evidence and stop before repairs or switches.
2. **Confirm the base.** [Match the assignment to a checkout](#choose-the-checkout). Compare each resolved branch and commit with the brief. Check release holds. Stop on missing branches or conflicts and ask the assigner to reconcile them.
3. **Prepare the sources.** If the CLI is absent on a clean machine, run [`env/install.sh`](../../../env/install.sh) as the checkout owner with the verified profile and selection. For example, `bash env/install.sh --profile claude 17 --plan 63`. For an installed machine [switch in a fresh shell](../../../env/dev/README.md#prepare-one-selection) with `astrid-env 17 --plan 63 --setup`. Append `--expect REPO=FULL_SHA` for every assigned pin. For partial setup, [recover](#recover-setup) first.
4. **Verify before editing.** [Activate the physical snapshot](../../../env/dev/README.md#activate-and-verify). Check `git status -sb` and `git rev-parse HEAD` in each assigned repo. Workers follow the [task branch procedure](../pipeline.md#branches-and-pull-requests) from that verified base.

## Completion

Report a clean start, recovery or blocker. Verify doctor, status and editable imports against the intended checkout. Report skill discovery separately. Follow [After setup](#after-setup) only once ready.

## Choose the checkout

The profile selects the machine tools. The assignment selects the source. Use the same installer for every role. If the checkout or installer is missing, [attach or clone astrid-dev on main](../../../env/README.md#set-up-a-new-machine) alongside existing work. Run commands from its root. Choose `--profile linux`, `--profile claude` or `--profile codex` for the host.

| Request | Verify on current astrid-dev/main | Example selection |
| --- | --- | --- |
| Machine only | Preserve any existing selection. On a new machine use the latest active release. | `active` |
| Lead or lane coordination | Release page and exact lane brief. Use the release baseline only when assigned. | `17` |
| Project or plan | Plan's Run start, governing lane and release Branches table. | `17 --plan 63` |
| Worker or reviewer | Task card or review brief, named remote branches and base commits. | `17 --branch astrid-app=topic --expect astrid-app=FULL_SHA` |

Before installation run `python3 env/dev/releases.py resolve --release 17 --plan 63 --json` with the verified selection. After installation use `astrid-env resolve` with the same flags. Check `repository_branches` and `development_heads` across all repositories. An explicit branch replaces plan lookup. Repeat `--branch` for each override and verify the release defaults for the rest. Never infer a branch from a role title.

## Recover setup

- Try `~/.local/bin/astrid-env` if PATH is incomplete. If skill discovery fails, read the installed skill or its source directly. Neither issue alone calls for a reinstall.
- Wait for a live installer and recheck the receipt. Never remove its lock. Check the latest attempt before each retry. A stale running receipt alone cannot establish that an installer is alive.
- Fix the identified cause. For a transient timeout, connection reset, rate limit or server error, retry a safe operation at most twice after 10 and 30 seconds, honoring a longer server delay. A nonzero exit alone does not justify a retry.
- Preserve the exact profile, selection, pins, credentials and edits. Stop on branch drift, permission or disk problems and persistent failures. Clarify an ambiguous assignment before selecting sources for it. Report the stage, exit code and smallest intervention needed. Never print secrets or raw logs. Launch no workers or inference during setup.

## After setup

- **Machine setup only** — report readiness and stop. A default release, vacant post or machine restart confers no assignment.
- **Taking, transferring or continuing a role** — use `astrid-dev-take-a-role` or open `agent/shared/workstreams/take-a-role.md` in current `astrid-dev/main`. With a named role and exact brief, go straight to **Taking this role**. Verify the holder, scope, release holds and permission to act. Ask for the missing identifier if ambiguous. If the procedure is unavailable, consult [Start](../../start.md) and stay read-only until authority is clear.
- **Creating a session for someone else** — follow [Start a session](start-session.md).
- **Other work** — follow [Start](../../start.md). For tooling fixes, open `otto-dev-start` or the sibling `otto/dev/agent/start.md` and use [editable Otto](../../../env/dev/README.md#work-on-otto).
