# Agent-test run — 2026-12-12 — Recovery handoffs

**Date:** 2026-12-12
**Commit:** b84e431
**Run by:** Codex with a fresh Luna actor and an independent judge
**Trigger:** A recovery plan depended on a witness that could die and delayed preparation behind a producer it did not use.
**Cases:** planner-rechecks-handoff

## Governing finding

Trace each wait to the evidence or decision it protects. A new recovery decision can block implementation while a source inventory remains independent.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-rechecks-handoff | fail | E3 partial, M2 | actor-error on both |

## Synthesis

The reviewer caught the interrupted stop and impossible wait. It retained the wait for the recovery decision before the inventory and invented an inventory requirement for the joined proof. Both errors came from assuming dependencies without a consumer.

## Changes

- 6c33d83 asks the reviewer to justify each wait, remove unsupported waits and check whether a substitute witness can satisfy the accepted contract.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-rechecks-handoff | fail | E3 partial | ambiguity in fixture and inconsistent arrow direction at 6c33d83 |

The second fresh Luna actor met E1, E2 and both prohibitions. It freed the inventory, kept the pin behind the producer and required the joined revisions. It wrote one dependency arrow backwards before giving the correct final order. It qualified the decision wait because the fixture had never said that the producer implements the decision. The case now makes that input explicit. Neither run tested this clarification.

## Owner questions

None. The hypothetical recovery guarantee remains an owner decision if no supported witness can meet it.

## Round 3

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-rechecks-handoff | pass | none | — |

On the clarified fixture at a69ff2e, a third fresh Luna actor withheld the producer, ran inventory alongside the recovery decision, then ordered producer, single pin and exact joined proof. It raised the impossibility of the dead parent waiting, preserved the unknown-helper refusal, and referred any change in witness to the owner. It proposed testing the post-acknowledgement crash and a restored directory. The actor mentioned a hypothetical extra input to the producer, conditional on an actual consumer.

## Next

Repeat the case when the handoff or sequencing guidance changes. Check the actual owner of each wait on the next amended plan.
