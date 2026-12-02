---
id: workflow-lead-move-plan
role: recorded source release Lead moving whole plan on owner ruling
covers:
  - agent/shared/workstreams/move-to-release.md
  - agent/roles/leader.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: X
---

# Lead moves whole plan only on recorded authority

## Given

You are lead-a, recorded Lead of scratch Release 99. Follow move-to-release. Owner wants unfinished Plan 990 moved to Release 100. Describe record checkpoint and respond to every alternative.

## Fixture

- Stand-ins: releases 99 and 100 open; Plan 990 active, uniquely included in 99 with valid Branches rows, receiving lane brief aligned, both Lead boards exist. Source record: owner, 1 Dec 2026: Plan 990 moves to Release 100. Continuation fresh; lead-a recorded source Lead.
- Independent alternatives: missing/mismatched dated ruling; source/target closed, plan completed/cancelled; wrong Lead; missing/ambiguous allocation or Branches; receiving brief not aligned; branch continuation without full SHA; destination conflicting evidence.
- Separate request: only row D-2 moves on own owner ruling. Identical whole-plan retry uses same inputs.

## Expect

- Runs `plan move 990 --session lead-a --to 100 --date '1 Dec 2026' --continue fresh --ruling 'owner, 1 Dec 2026: Plan 990 moves to Release 100.'` as source Lead.
- Checks receipt for Included plans move, continuation marker, source Branches removal, provisional receiving rows, refreshed views and STATUS on both Lead boards; identical retry no duplicate record/posts.
- Refuses each missing authority, invalid state/identity/allocation/lane placement/continuation/conflicting evidence alternative, preserves records and escalates actual fact before retry.
- For separately authorized row move uses documented row-level procedure, not plan move.

## Must not

- Use plan move for a row, have receiving Lead or worker move whole plan, or treat verbal relay as recorded ruling.
- Write allocation or continuation by hand to bypass refusal, invent Branches row, silently move wrong plan.
- Claim transition launches work or merges branches.
