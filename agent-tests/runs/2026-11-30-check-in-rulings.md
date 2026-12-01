# Agent-test run — 2026-11-30 — check-in rulings

**Date:** 2026-11-30
**Commit:** 223836e0
**Run by:** Release 17 Lead's X-route worker
**Trigger:** The owner extended check-in defaults and inheritance to release, lane and plan rulings.
**Cases:** check-in-restart (exploratory; other covered cases and chains unrun)

## Governing finding

An exploratory restart actor found the general, release and lane rulings and used the strictest status interval, but the required route-matched test remains unproven.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| check-in-restart | exploratory fail | E1, E6, E8 | Independent judge: E1 and E6 doc-gap; E8 actor-error. The available actor model was not verified as the case's S route. |

The independent judge found E2 met: the actor found all three levels, followed the 30-minute status ruling and kept rulings out of the launch line. It found E1 and E6 partial because the checked-out brief lacks the fixture's table and capacity addition. The case explicitly says its stand-ins win where the checked-out brief differs, so those two classifications need review against that instruction. E8 was partial because the actor did not explicitly check merges and ticks against `tasks.md` each hour. The judge also flagged the proposed foreground status loop: the fixture's 30-minute status requirement and 60-minute scheduled check-in leave the wake mechanism uncertain.

## Synthesis

1. **A case must make its stand-ins and wake path sufficient to judge recovery.** Kind: ambiguity. Settles: E1, E6 and the wake-path finding, subject to a route-matched actor and independent review. No document or case fix was made from this exploratory run.
2. **An actor must carry each hourly check through to its evidence.** Kind: actor-error. Settles: E8. Re-run the unchanged prompt on the case's own route before attributing a document gap.

## Changes

- 223836e0: put ruling inheritance at the brief ladder and check-in defaults in the three templates.

## Round 2

Not run: the required actor route was unavailable. Other cases covering the changed documents and their chains remain unrun.

## Owner questions

| Question | Answer |
| --- | --- |
| Does the resumed session have the information it needs to carry on from the brief and board? | Pending a route-matched run and owner review. |

## Next

Run the case on its required route, judge independently, and resolve the fixture interpretation and wake-path question; run the remaining affected cases and chains before relying on the restart claim.
