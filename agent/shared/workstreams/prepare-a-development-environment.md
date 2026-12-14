---
description: Prepare or switch an editable Astrid workspace and verify the assigned repositories, branches and commits before editing.
skill: true
---

# Prepare a development environment

## When to use

When setting up a development machine, changing releases or plans, or resuming work in another shell.

## Outcome

The shell runs the same sources you intend to edit. Existing work stays intact.

## Inputs

The host, tools, assignment, release, repositories, branch names and any pinned base commits.

## Procedure

The host determines what can run. The assignment determines what to check out. A successful install grants no release authority.

1. **Check the workspace.** If the assignment supplies a checkout, verify it in place and use its setup instructions. Otherwise choose a [setup profile](../../../env/dev/README.md#install-once) for a new machine. For an existing installation run `astrid-env doctor` and `astrid-env status`. Preserve local edits and investigate unexpected changes before switching.
2. **Confirm the base.** [Inspect the selection](../../../env/dev/README.md#inspect-without-switching). Compare each repository, branch and commit with the task and lane brief or Run start. Check release holds. Stop on missing branches or conflicts and ask the assigner to reconcile them.
3. **Prepare the sources.** For a new machine, pass the selection to the installer. To switch, use a fresh shell to [select the release, plan or explicit branches](../../../env/dev/README.md#prepare-one-selection). Pass `--expect REPO=FULL_SHA` for every assigned pin. A failed switch leaves the earlier selection in place.
4. **Verify before editing.** [Activate the physical snapshot](../../../env/dev/README.md#activate-and-verify). Check `git status -sb` and `git rev-parse HEAD` in each assigned repo. Workers follow the [task branch procedure](../pipeline.md#branches-and-pull-requests) from that verified base.

## Completion

The checkout paths, branches and commits match the assignment and the editable imports come from those paths.
