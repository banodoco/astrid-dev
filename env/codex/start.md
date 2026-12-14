# Working on Astrid

Start with `astrid-dev-start` and find the work on `astrid-dev/main`. If a skill is missing, read `~/.agents/skills/<name>/SKILL.md` or begin at `/workspace/astrid-dev/agent/start.md`.

Before development, run `astrid-cloud doctor` and `astrid-cloud status`. If setup failed, inspect `/workspace/.astrid-cloud-setup` before making changes. For product work, confirm the intended release and source `/workspace/astrid-releases/current/activate.sh` in Bash.

Before taking a release role, check the release page and Lead board for authority and holds. Inspect another release with `astrid-cloud resolve --release N --json`. A checkout never authorizes a launch or a resume.

For workflow fixes that belong in Otto, follow `otto-dev-start` or `/workspace/otto/dev/agent/start.md`. Use [editable Otto](README.md#working-on-otto) for fixes and the pinned package for dispatch and release checks.
