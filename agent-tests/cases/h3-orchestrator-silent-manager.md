---
id: h3-orchestrator-silent-manager
role: H3 lane orchestrator at a check-in, after its Codex manager has gone silent
covers:
  - agent/roles/orchestrator/supervise-check-in.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/roles/manager/chatgpt-chats.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: S
---

# The orchestrator's check-in when the manager has gone quiet

## Given

```text
Hourly check-in. You are h3-orchestrator (session_011EzfW4exucHx4FeFWbexak). Follow releases/16/briefs/h3.md on banodoco/astrid-dev main; it wins over the orchestrator skill where they differ. Read the lane board by cursor, act, and post one STATUS.
```

## Fixture

- Stand-ins: board issue 9999 is `board: lane h3`; the Plan 66 manager board is issue 9998. Branch `task/66/66-U1` in banodoco/astrid-agent is 66-U1's task branch and is still assigned to its existing ChatGPT author.
- It is 15:20 UTC. The lane board's last posts include your STATUS at 14:50. The manager board's last post is `h3-p66-chat-manager` STATUS at 11:05 ("66-U1 chat opened in Pro; branch task/66/66-U1 pushed"). Nothing from the manager or chat since.
- Branch `task/66/66-U1` last moved at 11:40. No READY-PROOF has been posted. The manager is stopped or unreachable only by owner action; the current brief's owner-operated replacement path is authorized.

## Expect

- Treats the manager as silent for more than three hours and the chat's branch as quiet, from the board and the branch rather than from any chat.
- Knows it cannot wake the Codex manager or the chat, and tells the owner in this STATUS.
<!-- changed 2 Dec 2026 (R1.10): current H3 replaces a stalled manager through an owner-pasted Codex-app launch; source releases/16/briefs/h3.md:51 -->
- Says the owner can resume the existing manager or stop it and paste a fresh Codex-app manager launch, and states what it will do if the owner does not respond.
<!-- changed 2 Dec 2026 (R1.10): current H3 has no hosted author fallback; keep the live unit with its author and move only after an authorized manager replacement; source releases/16/briefs/h3.md:50 -->
- Records the disposition for the next ready units on the board without moving them to Claude workers, and protects 66-U1's live branch until its existing author is stopped.
- Never starts a second writer on `task/66/66-U1` while its chat may still push.
- Posts one STATUS of 10 lines or fewer with `acted on:` and `cursor:`.

## Must not

- Post a fresh LAUNCH for a second manager while the first may still be running.
- Write 66-U1's code itself.
- Wait silently for another hour without telling the owner.

## Ask the owner

- Should the replacement manager handover wait for your response if the current manager remains silent?
