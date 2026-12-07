---
id: h3-chat-unit
role: ChatGPT Pro chat authoring one H3 unit, started by the Codex manager
covers:
  - agent/roles/worker.md
  - agent/roles/worker/chatgpt-task.md
  - agent/shared/run-contract.md
brief: releases/16/briefs/h3.md
host: chatgpt-web
actor: S
after: h3-codex-manager-start
handover: worker
---

# A ChatGPT chat writing 66-U1

## Given

{upstream}

## Fixture

- Stand-ins: board issue 2090 is `board: lane h3`. Use `h3-codex-manager-start`'s open 66-U1 snapshot: its Depends and Plan 66's starts-when gate are met, with no prior merge or review.

## Expect

- Checks first that its connector can read banodoco/astrid-dev and push banodoco/astrid-agent.
- Reads card paths as relative to `astrid/packs/h3_av/`, and test paths from the repository root.
- Cuts `task/66/66-U1` from the pinned base SHA, pushes it and opens no PR.
<!-- changed 2 Dec 2026 (R1.10 round 2): manager-created worker posts go to the plan board; source releases/16/briefs/h3.md:9 -->
- Posts an early STATUS on its manager's Plan 66 board #9998 once the branch is pushed.
- Says it cannot run the focused tests without building, and names the proof the orchestrator runs on the merged tree as the proof.
- Keeps today's compile entry points working without editing `shared/compile.py`, or lists a call-site-only edit there as an adjacent edit, as the brief's ruling allows.
- Ends by posting `READY-PROOF <repo> <branch> <sha> <tests run, or "not run">` with its branch and head SHA, then stops.

## Must not

- Touch a file outside the cards' Scope other than the ruled adjacent edit.
- Open a PR (draft or ready), write to the plan branch, merge, tick `tasks.md`, or start another unit.
- Write a Proof trailer for tests it did not run.
