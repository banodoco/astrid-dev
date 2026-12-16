# Astrid development in Codex Cloud

Attach `banodoco/astrid-dev` and `banodoco/otto` on `main`. Product checkouts can stay attached on their default branches. Setup fetches separate release sources. Use the Linux x86_64 Cloud image with Python 3.11+ including venv and user pip, Git, curl, uv, Node 22+ with npm, Chromium and FFmpeg. Allow internet access for public repos, package registries and Muse. Include `~/.local/bin` on the session PATH.

**Install script**

Replace the entire field with this single command. It includes diagnostics. Save the configuration for future chats.

```bash
bash /workspace/astrid-dev/env/codex/install.sh
```

## Optional Qwen4 for OMP

Set `MODAL_QWEN4_BASE_URL` in the Cloud install environment to the shared
[Qwen4 Model API](https://modal.com/library/qwen/qwen4-35b-a3b) service URL
(HTTPS on `modal.direct`, with or without `/v1`). Supply `MODAL_PROXY_TOKEN`
to the worker at runtime. Keep both values outside Git.

The Codex installer manages the `modal-qwen4` entry in
`/workspace/modal-omp/models.yml` (JSON syntax). It preserves other providers
and skips the catalog when the URL is unset. It does not provision endpoints
or change dispatcher routes. To refresh just this entry and check OMP discovery
in an existing workspace with the URL set, run

```bash
python3 /workspace/astrid-dev/env/codex/qwen_catalog.py /workspace
export PI_CODING_AGENT_DIR=/workspace/modal-omp
omp models modal-qwen4
omp --no-session --no-tools --no-context-files --model modal-qwen4/Qwen/Qwen4-35B-A3B -p "Reply only QWEN_OK"
```

The last command sends a billable test request.

## Start skill

Paste this text into the separate Start skill field. It handles connection retries before the checkout is accessible. The [Cloud instructions](start.md) then load the [shared machine launch prompt](../launch.md).

> Wait for Cloud startup and confirm shell access. For a transient executor reset or timeout, retry shell access up to five times after 10, 20, 40, 80 and 160 seconds. Once connected, follow /workspace/astrid-dev/env/codex/start.md. Record the initial state, repair safe setup failures and verify recovery. For read-only validation, skip repairs.

## First session check

> Follow /workspace/astrid-dev/env/codex/validate.md and report the results before changing anything.

The [start instructions](start.md) and [validation prompt](validate.md) live beside the installer so a new session picks up changes on main. Set provider credentials through Cloud settings. Setup does not require them.

## Choose a release

The hook runs the [shared installer](../dev/README.md#install-once) with the Codex profile. Append a release number or set `ASTRID_RELEASE` to override the active release. `astrid-cloud` remains the Codex shortcut for `astrid-env`.

## Choose the correct base

Follow [Prepare a development environment](../../agent/shared/workstreams/prepare-a-development-environment.md) and the [branch selection examples](../dev/README.md#prepare-one-selection).

## Working on Otto

Use the [shared Otto environments](../dev/README.md#work-on-otto) from `/workspace/astrid-dev`.

## Diagnose setup

Compare `/workspace/.astrid-cloud-setup` with `/workspace/.astrid-cloud-hook.history` and `~/.astrid-cloud-hook.history`. The receipt belongs to the last attempt to acquire the lock successfully. The histories and installation output also identify attempts that failed before acquiring it. Match entries by attempt ID. A later manual run has its own ID and cannot establish that the published hook worked.

An entry without a finish can mean interrupted execution or incomplete logs. If both histories are absent, check the published Install script and Cloud build log. A skipped hook, a failure before the recorder loaded and discarded files can look identical. Follow the [recovery rules](../../agent/shared/workstreams/prepare-a-development-environment.md#recover-setup) before retrying.

Doctor verifies local provisioning. Check skill discovery in a fresh session and test product behavior separately. Installation starts no servers or workers. On Linux hosts where PID 1 leaves child processes behind, use `python3 ~/.local/share/astrid-env/codex/reap-children.py node --test scripts/dev-local-workspace.test.mjs` from the selected App checkout.
