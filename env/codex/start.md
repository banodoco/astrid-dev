# Working on Astrid

## Check the machine first

If the user requests read-only validation, follow [validate.md](validate.md) and stop before repairs.

Otherwise follow the [shared machine launch](../launch.md) using the [development environment workstream](../../agent/shared/workstreams/prepare-a-development-environment.md). Use these Cloud settings throughout.

- The checkout is `/workspace/astrid-dev`. Use the `codex` profile, `/workspace/.astrid-cloud-setup` and the two `.astrid-cloud-hook.history` files.
- Run `astrid-cloud doctor` and `astrid-cloud status`. The shortcut selects the Codex installation even when another profile was installed later. Try `~/.local/bin/astrid-cloud` if needed.
- When the shared procedure calls for installation, run `bash /workspace/astrid-dev/env/codex/install.sh` with the verified selection. Cloud skills live in `~/.agents/skills`.

Use the shared [handoff after setup](../../agent/shared/workstreams/prepare-a-development-environment.md#after-setup) for role requests and other work.
