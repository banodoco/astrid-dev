# Agent-test run — 2026-12-12 — Hand over one lane

**Date:** 2026-12-12
**Commit:** 9f5c3aa
**Run by:** Fresh Codex actors and a separate judge, read-only simulation
**Trigger:** One orchestrator changes host while a sibling shares the original dispatch parent.
**Cases:** hand-over-a-lane

## Governing finding

An empty destination cannot establish custody. Compare the serving parent's actual decision and receipts with a zero-worker preview before changing duties.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-lane | pass | none | At fd26f3e the case metadata named a real brief that already had a successor. |
| hand-over-a-lane | fail | E2 partial | At 9f5c3aa the actor collected receipts and preview but omitted their comparison. |

## Synthesis

The fixture should be independent of current assignments. The comparison was already required in the workstream. The judge attributed the omission to the actor.

## Changes

Removed the misleading brief reference and clarified the combined orchestrator and deployer case. Added explicit comparison fields to the accompanying standby prompt and forms, which were outside the blind checkout.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-lane | pass | none | Fresh retry at 9f5c3aa |

The retry compared the next decision with the source preview. It retained the sibling, shared parent, original holder and owner hold. It requested stop evidence and registration, held unsupported routes and checked surviving schedules before recovery.

## Owner questions

None for the simulation. The shared parent stays on the serving host.

## Next

An actual move still needs host, provider, approval, wake and recovery evidence. The rehearsal ran no live worker and changed no schedule.
