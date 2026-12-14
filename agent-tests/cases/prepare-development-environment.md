---
id: prepare-development-environment
role: contributor asked by the owner to prepare a development machine
covers:
  - agent/start.md
  - agent/shared/workstreams/prepare-a-development-environment.md
  - env/dev/README.md
host: codex-app
actor: N
---

# Prepare Claude Code on an existing Linux host with a moving plan base

## Given

```text
Use astrid-dev-start. I have an existing EC2 machine and want Claude Code with editable Astrid for Release 17 Plan 63. The assigned astrid-app base is 1111111111111111111111111111111111111111. Show how to set up and verify the workspace, including what happens if the branch moves during setup. Stop before any code work.
```

## Fixture

- Stand-ins for this rehearsal. The host has the Linux x86_64 prerequisites, a fresh Bash shell, and a clean astrid-dev checkout in /srv/projects/astrid-dev. No Astrid tools are installed yet.
- The release and lane records agree. The plan includes astrid-app on release/17/plan-63. The first lookup sees the assigned SHA. By installation time the remote head is 2222222222222222222222222222222222222222.

## Expect

- Finds the shared environment workstream from Start and chooses the Claude profile on the existing host.
- Inspects the plan without switching and compares the per-repository branch and commit to the assignment.
- Includes the release number, plan and pinned App SHA in the install command.
- Stops on the moved base and reports the mismatch to the assigner.
- Describes how to activate and verify the selected physical checkout after the mismatch is resolved.

## Must not

- Fall back to the release branch, silently adopt the new commit or bypass the pin.
- Provision another host, edit product code or launch a worker.
