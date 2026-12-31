# Shared worker environment

## Multi-repository development

[Prepare a development environment](../agent/shared/workstreams/prepare-a-development-environment.md) on a workstation or a cloud host. The [shared installer](dev/README.md) supports Linux, Claude Code and Codex. Use the [Codex Cloud settings](codex/README.md) for the managed install hook and startup instructions.

### Set up a new machine

For a new agent on any host, copy the [machine launch prompt](launch.md) and supply the checkout location, host profile and requested work. The [shared workstream](../agent/shared/workstreams/prepare-a-development-environment.md) covers verification, recovery and the next step for an assigned role. For Codex Cloud, paste the [Start skill](codex/README.md#start-skill) instead. It handles executor startup before loading the same prompt.

On a Linux x86_64 host with the [prerequisites](dev/README.md#install-once), run these commands as the developer who will own the workspace. Skip the clone if the host already supplies `astrid-dev`. If an existing checkout lacks `env/install.sh`, use a separate clean checkout of `main` and preserve the original. [Choose the checkout for the assignment](../agent/shared/workstreams/prepare-a-development-environment.md#choose-the-checkout) before installing.

```bash
git clone https://github.com/banodoco/astrid-dev.git
cd astrid-dev
export PATH="$HOME/.local/bin:$PATH"
bash env/install.sh --profile claude --dry-run
bash env/install.sh --profile claude
astrid-env doctor
```

This example adds Claude Code to an existing machine. Use `--profile linux` for the shared tools alone or `--profile codex` for Codex. [Select the assigned base](dev/README.md#prepare-one-selection) before editing.

Keep the same workflow Python when switching profiles in one checkout. If Otto reports `expected canonical repo link` after a Python change, its generated skills may still point to the earlier installation. Retry with the original interpreter or use a clean checkout with the new interpreter. Preserve existing work and skill links.

See the [Otto adoption inventory](otto-adoption.md) before replacing local setup or skill installation.

## Single-repository workers

Setup and test scripts that any Astrid project's worker can run in a **single-repository cloud session**. Plans reference these scripts instead of keeping their own copies.

### Rules for single-repository scripts

- **Run from the product checkout root.** The script builds `<checkout>.env/` next to the checkout, never inside it.
- **Other repositories come only from git,** at the commit the product checkout pins (for example `runtime.lock.json` or `VIBECOMFY_ENGINE_REVISION`), and each fetch checks the SHA. Nothing downloads a GitHub archive: a cloud session's GitHub proxy only serves archives for its attached repository.
- **Public repositories and PyPI only.** Nothing private, no credentials, no cloud resources.
- **Exit 3 means an environment problem,** never a test result.

## Simplest: let the cloud environment run them

Set the workers' cloud environment's setup script (Settings, Environments, Edit) to this one line, once:

```bash
git clone -q --depth 1 https://github.com/banodoco/astrid-dev /opt/astrid-dev && bash /opt/astrid-dev/env/cloud-setup.sh; exit 0
```

It runs before Claude starts, so no permission check applies. It installs four commands:
- `astrid-agent-pytest`;
- `astrid-agent-pytest-pod`;
- `vibecomfy-pytest`;
- `astrid-baseline-diff`.

Each builds `<checkout>.env/` on its first run, from the checkout root, then runs pytest. A slow setup script is stopped (one was stopped at 5 minutes), so the build happens on the first test run, not at start-up.

A worker runs no setup, and repositories need no copies of these scripts. Changes reach every new session through astrid-dev `main`.

## Copy them into the product repository (when the environment can't run them)

A single-repo cloud worker in auto mode refuses scripts cloned from another repository, even with an allow rule. Each product repository therefore carries its own copy under `scripts/worker-env/` (astrid-agent first, on Plan 33's integration branch), and workers call those copies. This folder is the canonical source; keep the copies in step.

## How a worker calls them

Create the worker session on the product repository's integration branch, in **auto** or **Accept edits** mode. Prefer auto: it doesn't stall on harmless unlisted commands. Call each in-repo copy by its **literal** path from the checkout root. The repository's committed `.claude/settings.json` allows exactly these commands, and a path built from a variable doesn't match an allow rule.

```text
bash scripts/worker-env/agent-setup.sh                  # astrid-agent checkout
bash scripts/worker-env/agent-pytest.sh -q <selectors>
bash scripts/worker-env/agent-pytest-pod.sh <selectors>
bash scripts/worker-env/smoke.sh agent <one selector>
bash scripts/worker-env/smoke.sh app <one App test file>   # astrid-app checkout
```

What a permission stress test showed (three auto-mode workers, astrid-agent int/33 at 187d692, 8 Nov 2026):
- **Ran without a prompt:** the in-repo scripts, the allow-listed git commands, pipes, an env-var prefix, and harmless unlisted commands.
- **Denied by the deny list:** force-push.
- **Refused every time, despite the allow rule:** a script run from a `/home/user/astrid-dev` clone ("Code from External").
- **Never use `cd`:** a `cd` changes the working directory for every later command in the session, so later literal paths fail.

| File | What it does |
|---|---|
| `agent-setup.sh` | Builds a Python 3.13 venv with `-e .[dev]`, then git-fetches the Runtime (installed `--no-deps` editable from the checkout, with its Python client) and VibeComfy at the checkout's pins. Needs `uv`, `git` and `ffmpeg`. |
| `agent-pytest.sh` | Runs `pytest` in that environment with a wiped caller environment. Its arguments go to `pytest` verbatim. |
| `agent-pytest-pod.sh` | The same run for selectors that need a RunPod pod (through `lifecycle/`, pinned in `astrid/packs/runpod/pins.json`). Installed as `astrid-agent-pytest-pod`. |
| `app-setup.sh` | App worker setup: checks Node 20.19.x, runs `npm ci --legacy-peer-deps` in the checkout, and exits 3 on an environment problem. `smoke.sh app <file>` runs it, then `node --test <file>`. |
| `cloud-setup.sh` | The cloud environment's setup script (see above). It installs the commands listed above and `astrid-baseline-diff`. Not run by workers. |
| `runtime-fixture-preflight.py` | Internal: `cmp-run.sh` runs it before pytest on the Runtime custody selections, to check the fixture imports. Nothing else calls it. |
| `vc-setup.sh`, `vc-pytest.sh` | The same pair for a VibeComfy checkout. |
| `runtime-setup.sh`, `runtime-pytest.sh` | Builds a Python 3.13 Runtime test environment, installs `.[test]` and `packages/python`, then fetches and SHA-verifies the Agent commit in `tests/astrid-agent.pin`. |
| `baseline-diff.py` | Sorts a candidate's test results against one or more baselines into regression, no-baseline, preexisting, fixed and missing. A **regression** ran and passed on at least one baseline and fails on the candidate. Feed it pytest logs run with `PYTEST_ADDOPTS=-rA`, for example `astrid-baseline-diff --baseline served-11=base.log --candidate cand.log --out <dir>`. It exits 1 when there are regressions, and with `--fail-on-missing` also when any test that passed on a baseline did not run on the candidate (the `missing` bucket otherwise only reports). `--fail-on-no-baseline` also blocks on a new failing test that ran on no baseline, and `--strict` sets both; a gate uses `--strict`. From each log it reads only the job's own last `= short test summary info =` section before the final result line (pytest output that a test prints from an inner run is not counted), counts failed subtests from their `SUBFAILED(...)` progress lines, and checks each of a log's own runs' ids against its own result line (a run that reports tests but prints no id for them, such as `-q` without `-rA`, is bad input, never a silent zero-id pass); a log with that section but no final result line is bad input (exit 2), and GitHub's timestamp prefix is ignored. Given GitHub job logs, it also checks that both sides tested the same base: a `pull_request` job tests a merge into its base as of when it was triggered (`HEAD is now at … Merge <head> into <base>`), so when that base is not the commit the baseline ran on it prints `STALE BASE: candidate merged into <sha>, baseline ran on <sha>; …` first and, under `--strict`, exits 3 without listing regressions (update the PR branch, or compare against a baseline run on that base; `--allow-base-mismatch` compares anyway), and says `base unknown` when a log does not show its commit. `--ceiling FILE` reads a ceiling TSV (`job_family`, `id`; Phase 0's sealed known reds, `ci/agent-ceiling.tsv`) as an extra side where every row is failed, so a candidate failure not on the ceiling is a reintroduced red that blocks; `--family NAME` limits it to one job family, and the gate calls the comparison once per family so one platform's pass cannot mask another's failure of the same id. It writes `summary.md` and one id list per bucket, with one node id per line (the format of Plan 02's `shared-failure-exceptions.txt`). Stdlib only. Installed as `astrid-baseline-diff` by `cloud-setup.sh`, or copied to `scripts/worker-env/baseline-diff.py`. |
| `cmp-run.sh` | Runs one Agent test set at one commit in its own worktree, with `-rA`, for a before/after comparison. Run one per commit in parallel, then compare the logs with `baseline-diff.py`. Falls back to these `env/` copies for commits without `scripts/worker-env/`. |
| `scripts/ci_compare.py` | `ci compare`: `python3 scripts/ci_compare.py <proof-run-id or run URL> [--repo owner/name] [--base <run-id>] [--known <file>] [--json]`. Compares a proof's GitHub Actions run with a base run and prints which failing tests are new, already failing, fixed or missing, with a final `ci compare: proof … vs base …: new N, already failing N, fixed N, missing N` line for a RULING. The base is `--base`, else a completed run of the same workflow on the head commit's first parent, else the newest such run on an ancestor (REST compare); it says which and why. Each run's result is the union of its test jobs (shards), read with `baseline-diff.py` (which also takes passes from pytest's verbose progress lines, so logs run without `-rA` work). Only the base must cover the proof: a proof job the base lacks is "proof-only" when the base ran no sibling of it, and a refusal when the base ran only some shards. Classification is per job group (the job name with shard numbers dropped, so macOS and Ubuntu stay apart): a proof job is compared with the base jobs of the same group, and a proof-only group with the union of the base's test jobs; a failure there that the base had only on other jobs is reported as "already failing elsewhere" (with both job lists, never blocking). Every new and missing id lists the jobs it failed on, with a "new by job" count line (also in `--json`). Exit 2 also for an in-progress run or a truncated log. "New" is a regression or a no-baseline failure; `--known` (test ids, one per line, `#` comments) moves those that are listed to "known red". Exit 0 nothing new or missing, 1 new failures or missing tests, 2 refusal or bad input. Logs are cached under `$TMPDIR/ci-compare/`. Stdlib plus `gh api` (REST only). Tests: `python3 -I scripts/test_ci_compare.py`. |
| `scripts/landing_verdict.py` | The one `landing / no-regressions` evaluator: `python3 scripts/landing_verdict.py --repo <owner/repo> --pr <N> [--candidate-run <id>]... [--base-run <id>]... [--shadow] [--out evidence.json]`. Pins `(repo, PR, base ref, B, H, T, policy, run ids, attempts)`, proves coverage against `ci/required-checks.json`, compares by `(job family, test id)` read from `-rA` logs or the structured artifacts named in the inventory (`scripts/landing_artifacts.py`: JUnit, Vitest, Playwright, parity, strict-ready) and enforces `ci/*-ceiling.tsv` when present. Exit 0 ok, 1 refused, 2 bad input, 3 waiting for evidence. `--shadow` publishes nothing. See [Landing verdict](../agent/shared/workstreams/green.md#landing-verdict). |
| `scripts/publish_landing_verdict.py` | The trusted publisher: `python3 scripts/publish_landing_verdict.py --evidence evidence.json [--shadow]` re-verifies the evidence, its pin, the protected policy and its runs (a moved pin, a changed policy or a newer run is posted as a refusal) and posts the `landing / no-regressions` check run (`success` only for a clean pass, otherwise `failure`). Never runs candidate code; it runs from the dispatch-only, main-only workflow `.github/workflows/publish-landing-verdict.yml` on a schedule, `repository_dispatch` or `workflow_dispatch` (a dry run unless the publisher App is configured). |
| `scripts/sweep_landing_verdicts.py` | Re-evaluates every open pull request into a landing branch and posts `landing / no-regressions` only when the result changed (same binding, conclusion and evidence digest), so a stale success is withdrawn by a failure on the same head: `python3 scripts/sweep_landing_verdicts.py [--shadow]`. Run by `.github/workflows/publish-landing-verdict.yml` on a schedule. |
| `scripts/workflow_paths.py` | Reads a workflow file's `on:` triggers and their `branches` / `paths` filters and says whether a pull request would start it; the landing evaluator uses it to tell a legitimately skipped path-filtered workflow from one that should have run. |
| `smoke.sh` | Setup plus one named test: `agent`/`vc`/`runtime` take one pytest selector, `app` takes one App test file (run with `node --test`). A manager runs it in one throwaway worker per repository before a run's first task, so environment problems surface once, in minutes. |

`cmp-run.sh` recognizes selectors that include Runtime custody fixture tests (the D40 source and orchestrator custody tests, plus the stage1 external-orchestrator test that can reuse D40's fixture loader). For those selections only, it installs that checkout's already pinned Runtime source in editable mode and checks that `runtime_protocol` and both producer fixture modules import from that source tree before pytest starts. A failed or incomplete fixture setup exits 3 as an environment error. Older worktrees with no matching test file simply skip this preflight; the general Agent setup installed by `agent-setup.sh` now also installs the Runtime editable from its own checkout, so `runtime_protocol` imports from a source tree rather than a copied wheel.

Plan 02's original copies stay frozen in `plans/02-consistent-generation/env/` for its recorded proof. Use the copies here for new work.

For App work, the App checkout carries `scripts/worker-env/{app-setup.sh,smoke.sh}` (copies of these `env/` files). From the App root, `bash scripts/worker-env/app-setup.sh` checks Node 20.19.x and installs the locked npm dependencies (`npm ci --legacy-peer-deps`); `bash scripts/worker-env/smoke.sh app <one test file>` runs that one file with `node --test`. The disposable-copy variant, `env/app-test.sh`, copies the current checkout (including uncommitted edits) next to it, installs the locked npm dependencies there, and runs only the named Vitest files. Node, npm (plus rsync for `app-test.sh`) and npm registry access are required; setup failure exits 3. This is a focused cloud check, not a substitute for the live editor proof.
