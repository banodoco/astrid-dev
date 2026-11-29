# Agent-test run — 2026-11-29 — review workstream

**Date:** 2026-11-29
**Commit:** the review-workstream PR's head, before its last fix
**Run by:** the planning session `session_011EzfW1gtAhRQwk8pgJMzhG`, with a Haiku actor and the session as judge
**Trigger:** the new [review workstream](../../agent/roles/manager/review.md), written after the owner found that Plan 93's final review was being run by the Lead and that review packets told reviewers to fix their own findings
**Cases:** plan-manager-runs-review

## Governing finding

A plan manager who reads only its brief and the workstream runs the review itself, in Pro, and turns findings into task rows; the one gap was how a review row closes once its round limit is spent.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| plan-manager-runs-review | pass, with one gap | E3 partly: asked the orchestrator whether a second round runs once R1.1 merged | doc-gap: the workstream said "stop at ACCEPT" and "up to the limit" but not how the row closes when the limit is reached without an ACCEPT |

## Synthesis

1. **At the round limit, a review row closes on its kept blocking rows merging, not on another review.** Kind: missing parent. Settles: E3. Fix: step 6 of the review workstream.
2. The old review packets still carry their "fix any BLOCKING finding" lines under the new banner; the actor followed the banner. Kept as history.

## Changes

- The review-workstream PR: step 6 added (the row closes on its rows at the limit).

## Round 2

Not run: the fix states the rule the actor asked for, and the rest of the case passed on `N`.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |

## Owner questions

| Question | Answer |
| --- | --- |

## Next

- Re-run this case at the pre-launch sweep with the other review-touching cases (h3-reviewer-s-unit, h3-orchestrator-proof-and-hold), which are stale after this change.
