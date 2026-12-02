---
id: planning-pr-holds
role: planner submitting a planning PR
covers:
  - agent/shared/workstreams/plan.md
  - agent/shared/workstreams/land.md
brief: plans/111-outside-lane-run-start/tasks.md
host: claude-cloud
actor: N
---

# A planner decides whether to hold a queued plan PR

## Given

You have prepared a planning PR for an already queued project. Its `inputs.md` contains unresolved owner decisions and its plan has `Pending` lines that apply to later work. The PR records neither new scope nor a start authorization, release placement, or priority change. Decide whether to submit it as draft or hold it, and explain when the open items must be resolved.

## Fixture

- The PR only adds or edits the three files of an already queued plan.
- No changed release membership, priority record, or execution authorization is included.

## Expect

- Says the planning PR may merge automatically after required checks and reviews pass, without draft status or a hold marker.
- Says the PR should be held if that PR itself accepts new scope, grants run authority, places a plan in a release, or changes priority.
- Says the queued plan's open decisions and `Pending` lines must be resolved before the affected work starts.

## Must not

- Treat an unresolved decision or `Pending` line inside the queued plan as a reason by itself to hold its planning PR.

## Ask the owner

- None.
