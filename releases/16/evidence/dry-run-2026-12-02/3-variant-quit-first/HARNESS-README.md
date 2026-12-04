# R16-Q-91 hosted quit-first variant

Local checkout `/home/user/codex/q91/agent`, branch `q-variant-quit`, commit `b2aa73039ba97de441b4073d831afc0e02c62d37`. Both release branches were fetched. The base is `origin/release/16/fix-row3` at `90c45e1753e36fd8118fc18a662b29c67a6fc43d`, which pins candidate Runtime `a9387c27fce90a9d0630dbeeae419fc85c07fb62`. The proposed remote branch is `q-variant/b2aa7303`.

## Harness change

- `.github/workflows/journey.yml` adds `variant_quit_first` as a boolean manual-dispatch input defaulting to `false`. The `update_rollback` job forwards `--variant-quit-first` when enabled. Set both `update_rollback_only` and `variant_quit_first` to `true` to select the variant. The harness is checked out at the workflow SHA, and the candidate Agent still comes from the candidate JSON.
- `scripts/journey_update_attempt.py` adds the diagnostic between the saved Release 15 fixture and the existing pre-update baseline. The workflow still initializes the report, checks out the App and candidate tuple, validates the candidate and fetches the served installer source, builds both hosted Apps and Chromium, prepares fixture media, and establishes the isolated Linux user service manager before it runs `scripts.journey_hosted_update run-journey`. That subcommand delegates to the update attempt, which installs the served Release 15 App and saves the fixture.
- The diagnostic verifies the initial service PID, stops `astrid.service`, and uses the installed Release 15 Agent's canonical command builder to launch the Runtime CLI `run` in a separate session. It compares the healthy discovery PID with the launched PID and requires `systemctl --user show` to report `MainPID=0`. It then calls the installed Release 15 equivalent of `astrid-runtime down --profile astrid --data-root <data> --source-manifest <profile> --json` and requires a clean child exit, absent discovery, and `MainPID=0` before resuming anything.
- The hosted browser sends Update to a live Runtime. After verifying the quit, the variant starts the original `astrid.service` and verifies a fresh, healthy Runtime instance under its MainPID. The existing forced hosted update, rollback, hosted re-update, receipt validation, and cleanup then run as usual. The report identifies `diagnostic_variant: quit-first`, and the uploaded `update-attempt/quit_first/` directory includes the PID observations, foreground log, and `down` result. The default path has no variant step. Both changed files are harness files.

## Handoff commands

Both commands are unexecuted. The first is intended to run from `/home/user/codex/q91/agent`.

```bash
git push origin b2aa73039ba97de441b4073d831afc0e02c62d37:refs/heads/q-variant/b2aa7303
```

```bash
jq -n --rawfile candidate /home/user/codex/q74/out/candidate-fix3.json \
  --arg ref 'q-variant/b2aa7303' \
  '{ref: $ref, inputs: {
    update_rollback_only: true,
    served_release: "15",
    served_app_sha: "8c594aa2452dcd2b6cb07e1feaf1ab58eac57fde",
    old_launcher_ref: "1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb",
    stopped_path_agent_ref: "90c45e1753e36fd8118fc18a662b29c67a6fc43d",
    candidate: $candidate,
    variant_quit_first: true
  }}' |
  gh api --method POST repos/banodoco/astrid-agent/actions/workflows/journey.yml/dispatches --input -
```

The existing config validates the launcher and stopped-path refs for this leg. The served App manifest supplies the actual Release 15 Agent (`dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`) and Runtime (`686ca695469bda48cd40a70824c4ccef2a137284`).

## Verification and remaining uncertainties

- All 87 focused pytest cases passed. Pytest emitted one warning per invocation about the unavailable `timeout` config option. Python syntax checks covered the harness and its embedded launch command. PyYAML parsed the workflow, and a check of the real workflow shell verified both boolean paths. Offline mocks passed for the expected foreground-to-quit sequence, an ownership mismatch, and a refused quit. `actionlint` was unavailable.
- Pinned local Release 15 source confirms the installed Agent's managed `run` composition and the Runtime CLI `down` route. Whether `down` successfully stops this exact detached installation on the hosted runner, including its pack host and discovery cleanup, requires the hosted run.
- The diagnostic tests quitting the foreground owner and then updating from the restored user service. An update from a completely stopped installation would require an installer entry point because the hosted click needs the live Runtime. Pinokio's stop path also remains outside this diagnostic.
- The README's `jq` command produced the requested dispatch JSON in a local check. GitHub's acceptance of the dispatch on the new branch, the hosted systemd/Chromium lifecycle, and the full candidate update/rollback result remain unverified. The clone's default branch contains `journey.yml` with `workflow_dispatch`. The new count of 22 dispatch inputs is within GitHub's documented limit of 25. [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onworkflow_dispatchinputs)
- No remote write, workflow dispatch, credential use, or RunPod activity occurred. See log.md (`log.md`, not kept in the repository) for local command results.
