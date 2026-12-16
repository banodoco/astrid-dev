# Working on Astrid

## Check the request

A ready workspace gives you no assignment. If it is unclear whether you should work here, [ask the requester for the role and scope](../../agent/shared/workstreams/take-a-role.md#no-assignment-yet) and wait before setup. If the task is elsewhere, leave Astrid Dev untouched. A specific request already defines a limited job. For a health check alone, follow [read-only validation](validate.md) and stop.

## Check the machine first

If the user requests read-only validation, follow [validate.md](validate.md) and stop before repairs.

Otherwise follow the [shared machine launch](../launch.md) using the [development environment workstream](../../agent/shared/workstreams/prepare-a-development-environment.md). Use these Cloud settings throughout.

- The checkout is `/workspace/astrid-dev`. Use the `codex` profile, `/workspace/.astrid-cloud-setup` and the two `.astrid-cloud-hook.history` files.
- Run `astrid-cloud doctor` and `astrid-cloud status`. The shortcut selects the Codex installation even when another profile was installed later. Try `~/.local/bin/astrid-cloud` if needed.
- When the shared procedure calls for installation, run `bash /workspace/astrid-dev/env/codex/install.sh` with the verified selection. Cloud skills live in `~/.agents/skills`.

For Modal inference through OMP, use `PI_CODING_AGENT_DIR=/workspace/modal-omp` and the [installed model selectors](README.md#modal-models-in-omp). For Qwen use `--model modal-qwen4/Qwen/Qwen4-35B-A3B`. If a provider is missing, refresh the catalog from this checkout before trying another model.

Use the shared [handoff after setup](../../agent/shared/workstreams/prepare-a-development-environment.md#after-setup) for role requests and other work.
