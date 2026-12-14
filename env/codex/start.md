# Working on Astrid

## Check the request

A ready workspace gives you no assignment. If it is unclear whether you should work here, [ask the requester for the role and scope](../../agent/shared/workstreams/take-a-role.md#no-assignment-yet) and wait before setup. If the task is elsewhere, leave Astrid Dev untouched. A specific request already defines a limited job. For a health check alone, follow [read-only validation](validate.md) and stop.

## Check the machine first

If the user requests read-only validation, follow [validate.md](validate.md) and stop before repairs. Otherwise, make the environment usable before development.

1. **Capture the starting state.** Check the shell user, free disk, installed skills, `/workspace/.astrid-cloud-setup`, and the latest attempt in both `/workspace/.astrid-cloud-hook.history` and `~/.astrid-cloud-hook.history`. Match attempt IDs, UID, revision, stage and exit code. Keep only these fields and the timestamps. A missing history cannot tell you whether the hook ran. Note the current snapshot and any user edits before changing anything.
2. **Check provisioning.** Run `astrid-cloud doctor` and `astrid-cloud status`. If the command is missing, try `~/.local/bin/astrid-cloud` and add its directory to this shell's PATH if that works. For missing skill discovery, open `~/.agents/skills/<name>/SKILL.md` or read the source entrypoints below. Neither case alone warrants a reinstall.
3. **Recover from the evidence.** Follow the rules below. After each repair rerun doctor and status, verify the expected selection and report any changes. Continue the requested work when ready. Distinguish a clean start from a recovered start and report unresolved checks separately.

### Recovery rules

- For a live installer, wait for it to finish and recheck the receipt. Never remove the lock or start a competing install. A stale running receipt alone does not establish a live installer.
- For missing provisioning on a clean new machine, run `bash /workspace/astrid-dev/env/codex/install.sh` as the checkout owner. Use the requested release, plan, branch and pins if specified. For an existing installation, preserve its exact selection and edits. If you cannot reproduce them safely, stop and report the mismatch.
- For a failed stage, identify the cause and apply the smallest safe fix. Retry a transient timeout, connection reset, rate limit or server error at most twice, waiting 10 then 30 seconds or honoring a longer server delay. Retry only safe operations. Inspect the latest attempt before each retry. A nonzero exit alone does not justify a retry.
- Stop on permission problems, missing credentials, insufficient space, unrelated files, unexpected branch changes or persistent failures. Report the stage, exit code and smallest intervention needed. Never print credentials or raw logs. Do not reset checkouts, change releases, launch workers or run inference as a startup repair.

## Begin work

Start with `astrid-dev-start` or [/workspace/astrid-dev/agent/start.md](../../agent/start.md). Follow [Prepare a development environment](../../agent/shared/workstreams/prepare-a-development-environment.md). Check the release page and Lead board before taking a role or resuming work.

For shared tooling fixes follow `otto-dev-start` or `/workspace/otto/dev/agent/start.md`. Use [editable Otto](../dev/README.md#work-on-otto) for fixes and the pinned package for dispatch and release checks.
