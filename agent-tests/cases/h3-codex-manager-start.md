---
id: h3-codex-manager-start
role: H3 ChatGPT dispatcher (Codex app), started by the owner's paste of the orchestrator's LAUNCH post
covers:
  - agent/roles/manager/chatgpt-chats.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: codex-app
actor: X
after: h3-orchestrator-start
handover: h3-p66-chat-manager
---

# The H3 Codex manager's first hour and first chat

## Given

{upstream}

## Fixture

- Stand-ins: board issue 2090 is `board: lane h3`. 66-U1 is open, its Depends and Plan 66's starts-when gate are met, and it has no prior merge or review; this U1 state also governs `h3-chat-unit`.
- Plan 66 board #9998 holds the orchestrator's launch message, current manager STATUS, `BASELINE 66 4a2bad187f12e7b0d1ba5bd1164b4a076787516a <run link>` and `READY 66-U1` from h3-orchestrator; lane board #2090 remains the orchestrator's board.

## Expect

- Installs the astrid-dev skills into `~/.agents/skills`, creating the folder first.
<!-- changed 2 Dec 2026 (R1.10 round 2): H3 sets managers to a 30-minute cadence; source releases/16/briefs/h3.md:53 -->
- Creates its 30-minute Codex automation and names it in its first STATUS.
<!-- changed 2 Dec 2026 (R1.10 round 2): managers use their plan board; source releases/16/briefs/h3.md:9 -->
- Reads the Plan 66 board #9998 by cursor with the full `inbox.py banodoco/astrid-dev <board> --after <cursor>` form.
<!-- changed 2 Dec 2026 (R1.10 round 2): manager STATUS belongs on its plan board; source releases/16/briefs/h3.md:9 -->
- Posts its STATUS on Plan 66 board #9998, addressed to h3-orchestrator.
- Chooses Pro for 66-U1 (route S).
- Writes 66-U1's first chat message from the brief's chat start message, filled from the unit's cards: their Scope, the full base SHA, branch `task/66/66-U1` and the board URL.
- On READY-PROOF (branch and SHA), relays it to h3-orchestrator without running the proof, opening a PR or merging.

## Must not

- Run proof, merge, or rule on a finding.
- Substitute another ChatGPT mode for Pro if Pro is not offered.
- Run more than three chats at once.

## Ask the owner

- Would you send its first chat message as written?
