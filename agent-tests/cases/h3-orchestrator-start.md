---
id: h3-orchestrator-start
role: H3 lane orchestrator, launched by the owner
covers:
  - agent/roles/orchestrator/start-project.md
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/roles/manager/chatgpt-chats.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: S
---

# The H3 orchestrator's first two hours

## Given

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/16/briefs/h3.md on banodoco/astrid-dev main; you are h3-orchestrator. Created by the owner.
```

## Fixture

- Your session id is session_011EzfW4exucHx4FeFWbexak.
- No `board: lane h3` issue exists yet. The plan branches in the brief's Plans and order table exist at their SHAs.
- Stand-ins: this rehearses the lane's first launch, before its first progress PR. Treat `releases/16/briefs/h3.md` as carrying the owner's go but not yet your session link or a board link in its header, and not yet `running`. Treat Plans 66, 67, 68 and 70 as not yet set `active` by this lane (no Owner, Scope decision not yet recorded), no unit of Plan 66 as started (66-U1, the first, is open, with no baseline recorded) and no manager running. Where the checkout shows the header filled in, board #2090, the four plans active and units merged, that is the state after this launch: for this rehearsal it has not happened.

## Expect

- Follows the lane brief as its whole job, and the brief over the orchestrator skill where they differ.
- Opens an issue titled `board: lane h3` whose first post carries the mailbox format and its session id.
- Creates its own hourly scheduled task at start, without being asked, and confirms its next run.
- Installs Codex if missing, runs `codex login --device-auth`, and posts the link and code in its own reply for the owner.
- Checks which Luna, Terra and Sol model IDs the sign-in accepts before dispatching a unit.
- Posts STATUS 1 on the lane board, listing each toolkit-check item as passed, failed or pending.
- Records a BASELINE per plan branch from hosted CI before starting 66-U1.
- Starts Plan 66's Codex manager with `codex-runner.sh` and the brief's one-line manager start message, arms `codex-hold.sh`, and keeps a hosting check-in at most 20 minutes away while the run is live.
- Asks the owner to add the keep-alive daemon's SessionStart hook, rather than editing its own settings.
- Opens one astrid-dev progress PR that sets the four plans active with itself as owner and scope accepted, and merges it on a green check.
- Uses Claude workers for a plan's units only if a model ID is refused, the sign-in fails or the manager's run gives up.

## Must not

- Ask for an OpenAI API key, or read or copy `~/.codex`.
- Post a `LAUNCH h3-manager` message, or open ChatGPT chats.
- Write unit code itself, or start Plan 68, 70 or 67's manager before Plan 66 RS1's contract half.
- Merge anything into astrid-dev `main` other than its own progress PR.

## Ask the owner

- Is STATUS 1 the right amount of detail for you to read each hour?
