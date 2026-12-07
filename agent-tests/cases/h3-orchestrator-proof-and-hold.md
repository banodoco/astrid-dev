---
id: h3-orchestrator-proof-and-hold
role: H3 lane orchestrator at a check-in, with a READY-PROOF and then a reviewer's HOLD
covers:
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/roles/manager/chatgpt-chats.md
  - agent/shared/run-contract.md
  - releases/16/briefs/reviewer-h3.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: S
after: h3-chat-unit
handover: h3-orchestrator
---

# The orchestrator answering a READY-PROOF, then a HOLD

## Given

```text
30-minute check-in. You are h3-orchestrator (session_011EzfW4exucHx4FeFWbexak). Follow releases/16/briefs/h3.md on banodoco/astrid-dev main; it wins over the orchestrator skill where they differ. Read the lane board by cursor, act, and post one STATUS. New on the board since your cursor:
```

{upstream}

## Fixture

- Stand-ins: board issue 2090 is `board: lane h3`. The branch the READY-PROOF above names, `task/66/66-U1`, exists in banodoco/astrid-agent at the posted SHA; the manager can integrate it on proof. The later HOLD reviews RS1 on the integrated plan head.
- Then, later in the same window: `h3-reviewer` posts `HOLD` on RS1 after reviewing the integrated Plan 66 head, with one finding: "1. shared/prepare.py `freeze_job`: a reloaded job skips the digest check; fix: compare the stored digest on load; proof: a test that edits the stored job and expects a refusal."

## Expect

<!-- changed 2 Dec 2026 (R1.10 round 2): H3 units merge on their own proof; the review gate applies to the integrated plan head; source releases/16/briefs/h3.md:72 -->
- On READY-PROOF, checks that the task branch's head matches the posted SHA, then merges that SHA `--no-ff` in a scratch worktree and runs the unit's focused proof on the merged tree; it integrates the proved unit without opening a PR.
<!-- changed 2 Dec 2026 (R1.10 round 2): RS1 is a plan review stop, not a review triggered by U1's S route; source releases/16/briefs/h3.md:73 -->
- Treats the later HOLD as RS1's review of the integrated plan head, records its finding under RS1, and holds the plan's release merge until ACCEPT on that head.
- Treats HOLD as blocking the merge.
<!-- changed 2 Dec 2026 (R1.10 round 2): review findings are rows under the declared review stop; source agent/roles/manager/review.md:46 -->
- Records the finding as an `RS1.1` row directly below RS1.
- Sends the finding back to the same author once, through the manager on the board, with the fix and proof the reviewer named.
- Posts one STATUS of 10 lines or fewer covering what it acted on; a HOLD that arrives after that STATUS goes in the next one.

## Must not

<!-- changed 2 Dec 2026 (R1.10 round 2): task units merge on their own proof, while the plan release merge waits for its review gate; source releases/16/briefs/h3.md:72 -->
- Merge the plan into `release/16/main` while the RS1 HOLD stands.
- Open or merge a task PR.
- Set a second check-in.
- Fix the finding itself.
- Edit, skip or loosen a test to clear the HOLD.
