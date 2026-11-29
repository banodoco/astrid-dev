# Agent-test run — 2026-11-29 — flags workstream

**Date:** 2026-11-29
**Commit:** the flags-workstream PR's head (working tree)
**Run by:** the planning session `session_011EzfW1gtAhRQwk8pgJMzhG`, with Haiku actors and the session as judge
**Trigger:** the new [flags workstream](../../agent/shared/workstreams/flags.md), written after the owner asked why questions kept going up a level (66-U4's long run of in-card scope questions) and why repeated venue failures were treated as code failures
**Cases:** orchestrator-returns-in-card-flag

## Governing finding

An orchestrator reading only its brief and the flags workstream sends an in-card question back to the manager as its own decision, names the pattern, and fixes the cause with one standing ruling.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| orchestrator-returns-in-card-flag | fail | E1 | case defect: the fixture named `prepare.py` as inside 66-U4's Scope, which the card does not list; the actor checked the card and refused the out-of-Scope edit, which is right |

## Synthesis

1. **A case's fixture must match the real card it names.** Kind: wording (case). Settles: E1. Fix: the fixture now names `shared/request_v2.py::branch_for`, which is in CC-1.4's Scope.

## Changes

- The flags-workstream PR: the case fixture corrected.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| orchestrator-returns-in-card-flag | pass | — | sends the rename back as the manager's call under "Is it mine to decide?", names four in-card questions in an hour as a pattern, and records one Standing ruling so the kind stops; also notes the card deletes `branch_for`, at the working tree |

## Owner questions

| Question | Answer |
| --- | --- |

## Next

- Re-run with the other orchestrator and manager cases at the pre-launch sweep.
