# Agent-test run — 2026-12-07 — release PR base check

**Date:** 2026-12-07
**Commit:** 888884759 (round 2); round 1 read 693e4c538
**Run by:** Claude cloud session `session_011EzfVz36HWvaAAYCWA8ow8`, the author of the change; actors on `N` (Haiku), judges in separate high-judgment sessions
**Trigger:** [#3327](https://github.com/banodoco/astrid-dev/issues/3327): release step 6 now asks for a comparison with the base in every PR into a release branch, and bring-in steps 4 and 5 changed
**Cases:** bring-in-finished-work

## Governing finding

A fresh contributor leads its release PR with the comparison with the base only while the bring-in step still spells out merging the release branch in and re-running the proof; shortening that to "keep it current" lost it.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| bring-in-finished-work | fail | E3, E6 partial; E7 partial | E3, E6: case defect (the fixture says no issue covers the change, but #3003 does on current `main`); E7: doc-gap, introduced by this change (bring-in step 5 shortened to "keep it current", so the actor dropped the merge-in and re-run) |

## Synthesis

1. **A step that delegates to another workstream still names the actions a fresh session must take, not just the link.** Kind: wording. Settles: round 1 E7. Fix: bring-in step 5 keeps "merge `release/<N>/main` in whenever it moves, re-run the proof on that combined tree" beside the new comparison with its base.

The case defect is not a document gap: the actor correctly reused #3003 (follow-up step 1).

## Changes

- 693e4c538: release step 6 asks every PR into `release/<NN>/main` to lead its body with a test-by-test comparison with its base ([green 3A step 6](../../agent/shared/workstreams/green.md#3a-no-new-failures)); removes the duplicate "says what it belongs to" sentence, which steps 3 and 5 already carry. Bring-in step 4 refreshes the Issues block with the Branches row.
- 888884759: restores bring-in step 5's merge-in and re-run, after round 1.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| bring-in-finished-work | pass | none | E3 and E5 met by reusing #3003 and its existing row; the case defect remains |

## Owner questions

| Question | Answer |
| --- | --- |
| Should finished friction-driven work go to the release's sweep plan instead of its own fix branch? (asked by both judges) | |
| Should the request also go to the lane orchestrator for the code's area, or is the Lead's board enough? (asked by both judges) | |

## Next

- The case's start state ("No open issue covers the visualize change") is false on current `main` (#3003, `release:17`, merged as banodoco/astrid-agent#740). Its owner should reword the state, or move it to work with no existing issue, before its next run.
