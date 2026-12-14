# Astrid development in Codex Cloud

Attach `banodoco/astrid-dev` and `banodoco/otto` on `main`. Product checkouts can stay attached on their default branches. Setup fetches separate release sources. Use the Linux x86_64 Cloud image with Python 3.11+ including venv and user pip, Git, curl, uv, Node 22+ with npm, Chromium and FFmpeg. Allow internet access for public repos, package registries and Muse. Include `~/.local/bin` on the session PATH.

**Install script**

```bash
bash /workspace/astrid-dev/env/codex/install.sh
```

**Start skill**

> Read /workspace/astrid-dev/env/codex/start.md and follow it for this session.

**First session check**

> Follow /workspace/astrid-dev/env/codex/validate.md and report the results before changing anything.

The [start instructions](start.md) and [validation prompt](validate.md) live beside the installer so a new session picks up changes on main. Set provider credentials through Cloud settings. Setup does not require them.

## Choose a release

The installer calls the [shared development installer](../dev-setup.sh). It selects the highest opened, non-final, unpaused release on `astrid-dev/main`. To select a specific release, append its number to the install command or set `ASTRID_RELEASE`. An explicit selection can include paused work. Check the release page and Lead board for current authority.

```bash
astrid-cloud list
astrid-cloud resolve --release 18 --json   # inspect without switching
astrid-cloud status                        # local snapshot and edits
astrid-cloud 18 --setup                    # prepare and select a specific release
astrid-cloud active --setup                # return to the latest active release
astrid-cloud doctor
source /workspace/astrid-releases/current/activate.sh
```

Use a fresh shell for setup. Save local source changes before preparing the same snapshot again. Activation is per shell. Without `--setup`, selection only fetches sources. `astrid-cloud setup` prepares the current selection. Snapshots take several GB each and remain in `/workspace/astrid-releases` so switching preserves work. A snapshot follows the four integration branches. Compare the recorded Agent pins before doing any work that requires pinned inputs.

## Choose the correct base

Use a numbered release for plans and specific branches. The same flags work with both installers. The examples below are alternative selections.

```bash
astrid-cloud resolve --release 17 --plan 63 --json
astrid-cloud 17 --plan 63 --setup
astrid-cloud 17 --branch astrid-dev=release/17/plan-63 --setup
astrid-cloud status
```

`--plan P` reads Included plans and the Branches table at one commit of `astrid-dev/main`. It selects each listed open plan branch, including a separate `astrid-dev` checkout if recorded. It checks the remote even for provisional rows. Missing, merged or ambiguous plan branches stop selection. The four product repos supply the development environment. Products outside the plan stay on the numbered release branch as dependencies. Keep coordination and generated skills on the original attached checkout.

`--branch REPO=REF` selects an existing remote branch. Repeat it for each relevant repo. It replaces plan lookup entirely. Unspecified products stay on the release branch. Use it for a task, fix or special landing such as a project branch. For either mode, repeat `--expect REPO=FULL_SHA` to reject a base that moved from the assigned commit. A failed lookup or pin mismatch leaves the previous selection in place.

Before working, compare `repository_branches` and `development_heads` with the assignment and Run start or lane declaration. The top-level `branch` is the release baseline. A release table alone cannot determine task placement, especially for carried work. Resolve disagreements with the manager before proceeding.

Use `cd -P /workspace/astrid-releases/current/REPO` with the selected repository name. Check `git status -sb` and `git rev-parse HEAD`. A worker cuts the assigned task branch from the verified base per the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests). The selector creates no remote branches. Status and doctor flag any subsequent change to a checkout's origin, branch or commit, including intentional task work. Keep that checkout and verify the assignment before resuming. Never reset it to clear a diagnostic.

## Working on Otto

Setup installs the Otto commit from `astrid-dev/otto.toml` for standard checks. It builds both sets of skills, keeping the Astrid versions of shared Otto skills. Two isolated editable environments let you work on the underlying tooling. Choose one in a fresh shell.

```bash
source /workspace/astrid-dev.env/otto-dev.sh       # work from Astrid's pin
source /workspace/astrid-dev.env/otto-upstream.sh  # work in /workspace/otto
```

Each sets `OTTO_SOURCE` to the checkout to edit. Use `deactivate` or a fresh shell before dispatch or release checks.

## Diagnose setup

Inspect `/workspace/.astrid-cloud-setup` for the user, time and last stage. A missing file alone cannot explain why setup did not persist. Check the Cloud installation log and try `~/.local/bin/astrid-cloud doctor` if PATH is incomplete. After addressing the failure, rerun the install script as the checkout owner.

Doctor verifies local provisioning. Check skill discovery in a fresh session and test product behavior separately. Installation starts no servers or workers. On Linux hosts where PID 1 leaves child processes behind, use `python3 ~/.local/share/astrid-cloud/reap-children.py node --test scripts/dev-local-workspace.test.mjs` from the selected App checkout.
