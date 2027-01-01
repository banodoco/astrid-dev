# Astrid development commands

[Prepare a development environment](../../agent/shared/workstreams/prepare-a-development-environment.md) covers the decisions. Run these commands in a fresh Bash shell from the original `astrid-dev` checkout as its owner.

## Install once

Use Linux x86_64 with Git, curl, flock, Python 3.11+ with pip and venv, uv, Node 22+ with npm, Chromium and FFmpeg. Make `~/.local/bin` available on PATH. Choose one profile.

| Command | Extra CLIs | Skills |
| --- | --- | --- |
| `bash env/install.sh` | None | `~/.agents/skills` |
| `bash env/install.sh --profile claude` | Claude Code, OMP, Muse | `~/.claude/skills` or `$CLAUDE_CONFIG_DIR/skills` |
| `bash env/install.sh --profile codex` | Codex, OMP, Muse | `~/.agents/skills` |

Every profile installs `astrid-env`, prepares editable product sources, builds Astrid and Otto skills, and verifies the result. Add `--dry-run` to preview paths and tools without installing. Append a release and selection flags for a specific target, for example `bash env/install.sh --profile claude 17 --plan 63 --expect astrid-app=FULL_SHA`. Existing CLIs are reused. Sign in separately if needed.

**On an existing AWS EC2 instance**, use the same commands from a persistent directory as the development user. Choose an x86_64 image with the prerequisites above. An image or provisioning script can run `bash env/install.sh --profile claude 17` as that user. The installer does not create resources, grant access or start services. [Codex Cloud](../codex/README.md) keeps its existing install hook and `astrid-cloud` alias.

Run `astrid-env doctor` for local checks. The command uses the most recently installed profile. Confirm skill discovery separately in a new session. For an agent session, use the [machine launch prompt](../launch.md).

## Diagnose setup

Match the receipt beside `astrid-dev` with the latest attempt in both history files. The name is `linux`, `claude` or `cloud` for the Linux, Claude Code or Codex profile.

| File | Evidence |
| --- | --- |
| `.astrid-<name>-setup` beside the checkout | Last attempt that acquired the installer lock |
| `.astrid-<name>-hook.history` beside the checkout and in the user's home | Attempt IDs, UTC times, UID, revision, stages and exit status, including failures before the lock |

Compare matching IDs before repairs. A manual recovery creates another attempt. The histories are best effort. Missing files alone cannot prove that the installer never ran. Check the host's installation output and [recover setup](../../agent/shared/workstreams/prepare-a-development-environment.md#recover-setup).

## Inspect without switching

```bash
astrid-env list
astrid-env resolve --release 17 --plan 63 --json
astrid-env status
```

Before installation use `python3 env/dev/releases.py` in place of `astrid-env`. Only `status` needs a previous selection. In the JSON, `branch` is the release baseline. Read `repository_branches` and `development_heads` for the actual per-repository bases. When a release baseline is used, `development_heads.astrid-runtime` follows the selected Agent's `runtime.lock.json` `source_commit` (`runtime_lock_pin`), so the schema digest matches the pin; `lock_pins` records the repinned repository. An explicit `--branch astrid-runtime=...` or `--plan` entry is ahead of the Agent: it is preserved, never silently repinned, and any mismatch is reported. Integration heads can differ from `agent_pins`.

## Prepare one selection

| Target | Product only, without agent tools | Any installed profile |
| --- | --- | --- |
| Latest active release | `bash env/dev-setup.sh active` | `astrid-env active --setup` |
| Specific release | `bash env/dev-setup.sh 17` | `astrid-env 17 --setup` |
| Recorded plan | `bash env/dev-setup.sh 17 --plan 63` | `astrid-env 17 --plan 63 --setup` |
| Existing remote branch | `bash env/dev-setup.sh 17 --branch astrid-app=topic` | `astrid-env 17 --branch astrid-app=topic --setup` |

Numbers and `topic` are examples. Append `--expect REPO=FULL_SHA` once per assigned commit. A mismatch stops the switch. The default is `ASTRID_RELEASE` or `active`, the highest opened, unpaused, non-final release.

- `--plan` reads Included plans and Branches together from `astrid-dev/main`. Each recorded plan branch must be open and exist remotely. This can add a separate `astrid-dev` checkout.
- `--branch` replaces plan lookup. Repeat it for each override. Unspecified products stay on `release/N/main`. Both modes require a release number.
- Omitting `--setup` from the installed selector fetches sources only. `astrid-env setup` prepares the current selection.

## Activate and verify

Setup installs Agent, Runtime, its Python client and VibeComfy in editable mode, prepares App and Remotion from source, then switches `current`. Run this after each switch and in each new shell, substituting the repository you will edit.

```bash
astrid-env status
snapshot=$(astrid-env path)
source "$snapshot/activate.sh"
cd -P "$snapshot/astrid-app"
git status -sb
git rev-parse HEAD
python -c 'import astrid, astrid_runtime, vibecomfy; print(astrid.__file__, astrid_runtime.__file__, vibecomfy.__file__)'
```

For a product-only setup, use the physical path printed at the end of setup instead of `astrid-env path` and check `python3 env/dev/releases.py status`.

The physical path stays fixed when another shell switches `current`. Each snapshot keeps its edits and can use several GB. Set `ASTRID_RELEASES` to an absolute directory before setup to change the default location. Status flags changes to origin, branch or commit, including intentional task work. Keep the checkout and reconcile any differences with the assignment before resuming.

## Prepare the Runtime source workspace

Setup runs [source-workspace.sh](source-workspace.sh) so the CLI reaches a Runtime workspace from a clean checkout. It writes `data/source-manifest.json`, declares the pack host and chat service with `python -m astrid.services declare` (when bun is present), then calls the existing `astrid-runtime workspace create`. The Runtime validates the manifest and persists the retained profile at `data/runtime/source-profiles/astrid.json`, which `status`, `timelines` and `hivemind search` read. See the Runtime's `astrid_runtime/bootstrap.py` and the source-checkout steps in `astrid-agent`'s `docs/setup/run-from-source.md`.

To run just this step after a switch:

```bash
source "$snapshot/activate.sh"
bash env/dev/source-workspace.sh "$snapshot"
python -m astrid status
python -m astrid timelines list --recent
```

`bash env/dev/setup-source.sh --workspace-only "$snapshot"` prepares the same Python environment and profile without the editor toolchain, npm dependencies or Remotion build.

`activate.sh` binds VibeComfy only when the snapshot carries that checkout. The pack host refuses to start when `ASTRID_VIBECOMFY_CHECKOUT` names something that is not a VibeComfy checkout at the recipe's pin, so a snapshot with only Agent and Runtime still runs `status` and `timelines`. Every `timelines` command needs its subcommand, and a realm with no current project has no `list` scope, so the recent-timeline discovery read is the one that works on a fresh workspace.

## Work on Otto

Run dispatch and release checks with the Otto commit in `otto.toml`. On fleet hosts and dedicated `otto-pinned` setups, invoke `../astrid-dev.env/otto-pinned/bin/python3` (or put `../astrid-dev.env/otto-pinned/bin` first on `PATH`) rather than the retired `otto-dev.sh` wrapper. For local fixes in a sibling editable checkout, activate `otto-upstream.sh` in a fresh shell (sets `OTTO_SOURCE`).

```bash
../astrid-dev.env/otto-pinned/bin/python3 scripts/astrid_dev.py check  # run with Astrid's pinned Otto
source ../astrid-dev.env/otto-upstream.sh                              # work in the sibling otto checkout
```

Open a fresh shell to return to the pinned workflow. The installer clones `otto` if missing and keeps Astrid's version of the two shared skills.

## Add a host or tool

For a new host, supply the prerequisites and call [the installer](../install.sh) as the checkout owner. For a different tool set or skill directory, add a profile in [profiles.sh](profiles.sh). The installer and doctor read the same list. Add an [installation recipe](install-tools.sh) only for a new CLI. Test the profile with `--dry-run`, a clean home and a second run.

## Install the OMP issue extension (optional)

[omp-issue.sh](omp-issue.sh) installs or checks the OMP issue extension from an issue-channel checkout. It is opt-in, changes no profile and is not run by [the installer](../install.sh). See [the hook notes](../omp-issue.md).
