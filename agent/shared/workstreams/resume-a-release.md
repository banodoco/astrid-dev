---
parent: otto:workstreams/release-lane-delivery
description: Resume a paused release on the owner’s decision. A partial resume restores only the named lanes or plans. Reconcile parked work, schedules and paid work separately.
---

# Resume a release

## When to use

The owner says to resume a release, or part of one, that was paused with [pause a release](pause-a-release.md). The Lead runs this page, and each lane orchestrator runs its own part (steps 4 to 6). Resume only on the owner's own word. A lane, a peer session or a schedule asking to resume is not enough. To get lanes that should be moving started again after a pause, a holder change or a silent stall, follow [restart a lane](restart-a-lane.md), which builds on this page's RESUME record and parked-branch steps.

## Outcome

- Every lane in the resumed scope is dispatching again from its pause inventory.
- Parked branches sit on the current base, and nothing was lost or rebased.
- Runs cancelled for the pause are re-run or replaced.
- The Lead's and lanes' schedules are back. The carve-out-only schedule is off.
- Paid and live work restarts only under authority that is still valid.
- The master document and every board show the resume.

## Principles

- **Start from the record, not from memory.** The pause ruling in the master document and each lane's inventory say what was parked, where and why. A lane session may have been replaced since the pause. A fresh one reads the same records.
- **Re-check before you restart.** Time has passed: bases moved, other releases landed, cheap model windows closed, keys expired. Check each against the inventory before acting on it.
- **Money restarts last and explicitly.** A paid or live row restarts only after its lane is healthy, and only within a cap and authority the owner gave and has not withdrawn.
- **Merge, never rebase.** Parked branches take the new base by merge.

## Inputs

- The owner's words, with the scope (all, or named lanes or plans).
- The master document's Pause ruling: scope, carve-outs, inventory links, open risks and first cards.
- Each lane's pause inventory on its board.
- The list of schedules turned off at the pause, from the Lead's and the lanes' own posts.

## Procedure

1. **Record the resume (Lead).** [Reconcile open board work](take-a-role.md#reconcile-the-board-history) and verify each conditional grant. Before admitting work, record which scope remains held on main. The dispatcher reads the release header. Verify that every excluded queue stays held before lifting a release-wide pause. Once exclusions are enforced, update the **Paused** header on main to lift the release gate for the approved scope. Keep controllers stopped while verifying eligibility and exclusions with a fresh preview on the serving host. If the boundary cannot be represented safely, keep admissions held and escalate it. Quote the owner's words, the time and the scope. Close each open risk the pause ruling named: say whether work held only on one machine survived, and what the owner decided about it. Work that was lost is re-carded from its inventory line, not silently dropped.
2. **Post RESUME (Lead).** Post it on the Lead board and every lane board in scope, addressing each current holder [on GitHub](check-in.md#coordinate-on-github). Include:
   - the scope;
   - the first cards, from the pause ruling;
   - what changed while paused: new base heads, landings in other releases, rulings made;
   - any authority that lapsed, such as a cap, a model window or a key.
3. **Restore the Lead's schedules (Lead).** Turn the Lead check-ins back on and turn the carve-out-only schedule off. Re-enable any one-off reminders the Lead disabled, unless their moment has passed; replace those with a fresh reminder if the reason still holds.
4. **Restore lane coverage (orchestrator).** Verify or restore your own authorized check-ins first and post initial STATUS with schedule evidence. Then bring parked work up to date. For each parked or `WIP (paused)` branch:
   - merge the current base into it;
   - re-run its proof;
   - re-run any hosted CI that was cancelled for the pause, or let the merge's push start fresh runs;
   - mark its claim `resumed <date>`.
   A card whose proof changed under the new base goes back to review before acceptance.
5. **Verify recovery (orchestrator).** Restore still-relevant reminders and report the evidence and next card on the lane board. Verify the actual wake when due.
6. **Re-dispatch (orchestrator).** Dispatch from the inventory: parked cards first, then cards that were ready but not started, then the normal queue. Restart paid or live rows only after the lane posts its STATUS and the Lead confirms the cap in the RESUME post.
7. **Update the master document (Lead).** Confirm the pause header matches the verified scope, restore the lane table and Check-ins, and add a Resume ruling under the Pause ruling. A resumed page is still Draft, so it records no plan status snapshot: read the [plan and card state](release.md#reconcile-plan-status) live with `release status <N> --cards`.
8. **Verify (Lead).** Within the first check-in after the resume, confirm:
   - every lane in scope posted its STATUS;
   - every parked card is either re-proved or dispatched;
   - no schedule from the pause is still off by mistake.
   Then tell the owner in plain words what restarted and what didn't.

## Completion

The resume is complete when every lane in scope has posted its STATUS, the master document no longer shows the scope as paused, the Lead's first check-in after the resume found nothing missing, and the owner has been told.

## Partial resume

To resume part of a paused release, run the procedure for the named lanes or plans only. The rest stays paused: keep its carve-out schedule, and update the Pause ruling to list what is still paused.
