# Agent-test run — 2026-11-28 — planning PR holds

**Date:** 2026-11-28
**Commit:** working tree after ORS-7 documentation changes
**Run by:** ORS-7 worker
**Trigger:** Changed `agent/shared/workstreams/plan.md` and `docs/contribution-workflow.md`
**Cases:** planning-pr-holds

## Governing finding

The case actor repeatedly treated open decisions in an already queued plan as a reason to hold its PR, despite the new explicit rule.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planning-pr-holds | fail | E1, E2, E3, M1 | actor-error per judge; the actor retained the old broad interpretation despite both documents' exception |

## Synthesis

1. **State first that pending decisions inside an existing queued plan are not grounds to hold its planning PR.** Kind: wording. Settles: planning-pr-holds E1, E2, E3, M1. Fix: put the exception before the hold criteria in both the Plan workstream and contribution workflow.

## Changes

- ORS-7 working changes: make the pending-decision exception the opening sentence in both canonical references, then list the four changes that do require a hold.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planning-pr-holds | fail | E1, E2, E3, M1 | repeated actor-error per judge; the actor again quoted the earlier rule and treated open decisions as a hold reason |

## Owner questions

| Question | Answer |
| --- | --- |
| None. | — |

## Next

The case remains a failed cold read after the documented rerun; stop after this second round and retain the failure as evidence for a later run. No further wording changes in this task.
