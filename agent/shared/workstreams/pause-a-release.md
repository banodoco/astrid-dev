---
description: At the owner's word, pause all or part of a running release so nothing new starts, work in flight stops safely, no paid machine runs, carve-outs continue and a resume can start from an inventory.
---

# Pause a release

## When to use

The owner asks to pause a running release, or part of one (some lanes, some plans). The Lead runs this page; each lane orchestrator runs its own part (steps 3 to 5). To stop a release for good, or to move work out of it, use [move to release](move-to-release.md) instead.

## Outcome

- Nothing new starts in the paused scope.
- Work in flight ends at a safe point, pushed, with nothing lost.
- No paid machine or live row in the scope is running.
- Schedules that only serve the paused scope are off.
- The carve-outs (work that also serves another release) carry on as normal.
- The master document and every board show the pause.
- There is an inventory that a resume can start from.

## Principles

- **A pause stops starting, not finishing.** A card that will reach a pushed, proven branch within 30 minutes finishes. Anything longer stops at its next safe point and pushes what it has as WIP. Never kill a worker mid-write, and never discard work.
- **Carve-outs are named, not assumed.** Work that serves another release keeps going:
  - its rows;
  - its cut or qualification steps;
  - harm fixes it ships;
  - merge-forward duties it depends on.
  Each lane lists its carve-outs; the Lead confirms them.
- **Money stops first.** Paid and live runs stop before anything else, apart from a call already running on a GPU: it finishes to its own timeout and is torn down.

## Inputs

- The owner's words, the time and the scope.
- The master document `releases/<N>.md`, its lane table and its Check-ins section.
- Each lane's live state: sessions, workers, claims, open PRs, live rows.
- The Lead's own schedules, merge waiters and worker sessions.

## Procedure

1. **Record the scope (Lead).** Quote the owner's words. List the lanes and plans that pause, and the carve-outs you know of, such as other releases' rows, cut steps and harm fixes.
2. **Post PAUSE (Lead).** Post a RULING on the Lead board and on every affected lane board, and send it to each lane orchestrator by `send_message`. It gives:
   - the effective time;
   - the scope and the known carve-outs;
   - the rule for work in flight (finish within 30 minutes, otherwise park);
   - what to report back.
3. **Stop starting (orchestrator).** Dispatch nothing new in the scope, and cancel queued dispatches. Keep claims, marked `paused <date>` in the claim note.
4. **Bring work in flight to rest (orchestrator).** For each live worker:
   - **Finishing within 30 minutes:** let it finish, review it as usual, and record the acceptance.
   - **Otherwise:** tell it to stop at its next safe point and push to its task branch with a `WIP (paused)` commit.
   - Push nothing anywhere else, and never suppress CI on a WIP push (no `[skip ci]`): let its runs finish. Work that exists only on one machine is lost when that session ends, so if a push is refused, stop and name the branch and SHA in the inventory, and the Lead takes it to the owner.
   - Then stop the worker.
   - Stop paid and live rows at once and tear them down, checking with the provider's own listing (`modal app list`, `modal container list`, the RunPod pod list).
5. **Report the inventory (orchestrator).** Post on the lane board and send to the Lead:
   - each card's id, state (done, parked or not started), branch, SHA and claim;
   - open PRs;
   - spend so far;
   - the carve-outs that continue, each with the release it serves;
   - confirmation that no worker or machine in scope is running.
   Then pause the lane's own schedules, except those a carve-out needs.
6. **Pause the Lead's own work (Lead).**
   - Merge nothing new into the release branches in scope. Records PRs that record finished state may still merge.
   - Stop merge waiters for code in scope.
   - Stop or park worker sessions the Lead created in scope, as in step 4.
   - Disable the release's check-in schedules, keeping only what the carve-outs need.
7. **Record it (Lead).** Under Check-ins in the master document, add the date, the owner's words, the scope, the carve-outs, links to the lane inventories, and how to resume. Mark the paused lanes in the lane table.
8. **Verify and tell the owner (Lead).** Every lane has acknowledged and posted its inventory. No worker in scope is running. No paid machine is running. The schedules are off. Post a final PAUSED STATUS on the Lead board and report to the owner in plain words: what stopped, what carries on, the spend, and what a resume needs.

## Completion

The PAUSED STATUS is posted and the master document records the pause. Every affected lane has posted an inventory and confirmed that nothing in scope is running. The owner has been told.

## Resume

When the owner says resume:
- The Lead posts RESUME on the same boards and turns the schedules back on.
- The Lead merges the latest base into each parked plan branch (merge, never rebase).
- Each orchestrator re-dispatches from its inventory, starting with the parked cards.
