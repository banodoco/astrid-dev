# Astrid development in Codex Cloud

Attach `banodoco/astrid-dev` and `banodoco/otto` on `main`. Product checkouts can stay attached on their default branches. Setup fetches separate release sources. Use the Linux x86_64 Cloud image with Python 3.11+ including venv and user pip, Git, curl, uv, Node 22+ with npm, Chromium and FFmpeg. Allow internet access for public repos, package registries and Muse. Include `~/.local/bin` on the session PATH.

**Install script**

Replace the entire field with this single command. It includes diagnostics. Save the configuration for future chats.

```bash
bash /workspace/astrid-dev/env/codex/install.sh
```

## Modal models in OMP

The Codex installer builds the Astrid and Otto skills in `~/.agents/skills` and
installs all four providers from [modal-models.json](modal-models.json) into
`/workspace/modal-omp/models.yml`. It refreshes these providers on every install,
retires the old single-model Qwen 3.8 entry and preserves unrelated providers.
Setup needs no model variables, credentials or inference calls. Supply
`MODAL_PROXY_TOKEN` to OMP at runtime. Never store its value in the catalog.

| Model | OMP selector |
| --- | --- |
| GLM 5.4 | `modal/zai-org/GLM-5.4` |
| Kimi K3.1 Pro | `modal-kimi/moonshotai/Kimi-K3.1-Pro` |
| DeepSeek V4.1 Flash 1214 | `modal-deepseek/deepseek-ai/DeepSeek-V4.1-Flash-1214` |
| Qwen4 35B A3B | `modal-qwen4/Qwen/Qwen4-35B-A3B` |

New Cloud sessions can restore the published filesystem without repeating
the installation. The [start instructions](start.md) refresh the workspace
catalog from the checkout. After updating the setup checkout and running
the installer, publish a new snapshot so future sessions inherit the changes.
Already running machines keep their existing files.

The Astrid OMP launcher uses the workspace catalog by default. It checks
the installed provider definitions on launch and repairs a stale or missing
catalog, even when the start instructions did not run. An explicit
`PI_CODING_AGENT_DIR` still takes precedence. For an independently installed
OMP, set `PI_CODING_AGENT_DIR=/workspace/modal-omp` for the command.

To refresh just the catalog and check discovery, run

```bash
python3 /workspace/astrid-dev/env/codex/modal_catalog.py /workspace
omp models find modal --no-extensions
```

Discovery checks local configuration. For a billable Qwen test in the same shell, run

```bash
omp --no-session --no-tools --no-context-files --model modal-qwen4/Qwen/Qwen4-35B-A3B -p "Reply only QWEN_OK"
```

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
