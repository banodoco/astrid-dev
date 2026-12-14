# Working on Astrid

Start with `astrid-dev-start` and find the work on `astrid-dev/main`. If a skill is missing, read `~/.agents/skills/<name>/SKILL.md` or begin at `/workspace/astrid-dev/agent/start.md`.

Run `astrid-cloud doctor` and `astrid-cloud status` before development. Inspect `/workspace/.astrid-cloud-setup` if setup failed. Check the release page and Lead board for authority and holds. A checkout never authorizes a launch or a resume.

**Verify the base before editing.** Match the assignment, lane brief or Run start, repository, branch and pinned commit. Inspect with `astrid-cloud resolve --release N --plan P --json`. If they agree, select with `astrid-cloud N --plan P --setup`, adding `--expect REPO=SHA` for each pin. For an assigned existing branch use `--branch REPO=REF` instead of `--plan P`. Stop on conflicts or missing branches.

Recheck status and work in the selected physical checkout under `/workspace/astrid-releases/current`. Source its `activate.sh` for product work. Workers branch from the verified base onto their assigned task branch per the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests). Confirm the branch and PR base before pushing.

For shared tooling fixes follow `otto-dev-start` or `/workspace/otto/dev/agent/start.md`. Use [editable Otto](README.md#working-on-otto) for fixes and the pinned package for dispatch and release checks.
