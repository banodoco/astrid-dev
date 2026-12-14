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

The hook runs the [shared installer](../dev/README.md#install-once) with the Codex profile. Append a release number or set `ASTRID_RELEASE` to override the active release. `astrid-cloud` remains the Codex shortcut for `astrid-env`.

## Choose the correct base

Follow [Prepare a development environment](../../agent/shared/workstreams/prepare-a-development-environment.md) and the [branch selection examples](../dev/README.md#prepare-one-selection).

## Working on Otto

Use the [shared Otto environments](../dev/README.md#work-on-otto) from `/workspace/astrid-dev`.

## Diagnose setup

Inspect `/workspace/.astrid-cloud-setup` for the user, time and last stage. A missing file alone cannot explain why setup did not persist. Check the Cloud installation log and try `~/.local/bin/astrid-cloud doctor` if PATH is incomplete. After addressing the failure, rerun the install script as the checkout owner.

Doctor verifies local provisioning. Check skill discovery in a fresh session and test product behavior separately. Installation starts no servers or workers. On Linux hosts where PID 1 leaves child processes behind, use `python3 ~/.local/share/astrid-env/codex/reap-children.py node --test scripts/dev-local-workspace.test.mjs` from the selected App checkout.
