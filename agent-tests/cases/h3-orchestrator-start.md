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
- Stand-ins: `releases/16/briefs/h3.md` is the authorized running brief, with its recorded owner go, session link and board link. `board: lane h3` already exists as issue #2090. Plan 66's Codex-app manager is missing; the managers for Plans 67, 116, 68 and 70 already exist, with their dispatch gates and ordering recorded on the board.
- The current brief and its Standing rulings govern this rehearsal, including the 30-minute check-in cadence, Plan 66's ChatGPT route, the replacement-manager route, and the live Release 17 work on Plans 68 and 70.

## Expect

- Follows the lane brief as its whole job, and the brief over the orchestrator skill where they differ.
<!-- changed 2 Dec 2026 (R1.10): use the already-open board required by the running brief; source agent/shared/workstreams/start-session.md:58 -->
- Uses the existing lane board #2090 and the plan board pointers rather than creating a second lane board.
<!-- changed 2 Dec 2026 (R1.10): follow H3's named Codex-app manager route and launch procedure; source releases/16/briefs/h3.md:50 -->
- Posts the missing `LAUNCH h3-p66-chat-manager` with the brief, board, creator session and sign-off, and directs the owner to paste it; opens no chat itself.
<!-- changed 2 Dec 2026 (R1.10): H3 sets a 30-minute check-in cadence and uses its current run rules; source releases/16/briefs/h3.md:82 -->
- Sets a check-in no more than 30 minutes away, posts one STATUS with `acted on:`, `cursor:` and `flags:`, and records the current queue gates.
<!-- changed 2 Dec 2026 (R1.10): the current H3 queue and manager handoff define these dispatch limits; source releases/16/briefs/h3.md:53 -->
- Hands the Plan 66 manager the actual task queue and tells it the manager's board is the plan board; dispatches no Plan 67 card before RS1b closes except 67-P1.
<!-- changed 2 Dec 2026 (R1.10): use the current owner-operated manager replacement and live-branch protection; source releases/16/briefs/h3.md:51 -->
- Uses the current H3 replacement path for a stalled manager and keeps any live task branch with its current author until that author is stopped.

## Must not

- Ask for an OpenAI API key, or read or copy `~/.codex`.
<!-- changed 2 Dec 2026 (R1.10): current H3 assigns ChatGPT chat creation to the Codex-app manager; source releases/16/briefs/h3.md:50 -->
- Open ChatGPT chats itself.
<!-- changed 2 Dec 2026 (R1.10): Plan 67's current gate is RS1b with the explicit 67-P1 exception; source releases/16/briefs/h3.md:68 -->
- Write unit code itself, or dispatch Plan 67 units before RS1b closes except 67-P1.
- Merge anything into astrid-dev `main` other than its own progress PR.

## Ask the owner

- Is STATUS 1 the right amount of detail for you to read each hour?
