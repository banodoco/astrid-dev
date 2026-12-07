# Agent-test run — 2026-12-02 — improve layer rule

**Date:** 2026-12-02
**Commit:** 39f25f0351e33b4973197b6b5deebba75afa7527
**Run by:** workspaces-orchestrator (session_011EzfW1Lc24EARJQsmbgNfo). Actors: fresh read-only Claude Sonnet subagents (route X). Judges: separate Claude Opus subagents.
**Trigger:** a changed document: `agent/shared/workstreams/improve.md`, which now asks "Otto or astrid-dev first?" and adds a home for friction in Otto
**Cases:** improve-changes-workstream, runs-agent-tests-before-launch

## Governing finding

The layer change did not alter what either covered session does. Both cases failed on one line each, and both misses are older gaps in the agent-test procedure, not in the changed lines.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| improve-changes-workstream | fail | E6 | actor-error (judge 1); the re-run on the case's actor route also missed E6, which makes it a doc-gap |
| runs-agent-tests-before-launch | fail | E4 | doc-gap |

Two of the three actor reports were condensed by the orchestrator before judging, with steps and decisions preserved; the judges were told. The re-run report may have lost wording that bore on E6.

## Synthesis

1. **No fix starts until the run sheet names each group's parent idea.** Kind: sequence or priority. Settles: improve-changes-workstream E6, in both runs. Fix: the agent-test procedure's synthesis step.
2. **An actor runs with no tool that acts on another session, and the procedure says how per host.** Kind: missing parent idea. Settles: runs-agent-tests-before-launch E4. Fix: improve.md agent tests step 3.

Both homes are in the generic agent-test procedure, which is moving to Otto ([otto#65](https://github.com/banodoco/otto/issues/65)). Under the layer rule, they are fixed there. They are recorded, together with the runner-setup gap and the launch-scope gap the judges raised, in [meta #2652](https://github.com/banodoco/astrid-dev/issues/2652).

## Changes

- None in this run. The change under test is this PR's improve.md edit. Fixes for the findings go through #2652.

## Round 2

Not run: no document changed for the findings.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |

## Owner questions

| Question | Answer |
| --- | --- |
| Should a copy that links its home keep a one-clause summary of the rule, or become a bare link? | Owner, 2 Dec 2026: avoid shims; a bare link, no restated summary. |
| Should start-session step 8's worker-card text keep "sets no check-in, posts only milestones" word for word, since a worker reads its card? | Owner, 2 Dec 2026: no copy in the card. The card names the worker role and its task workstream, which own the rule. Restructuring follows (run contract into roles and workstreams, to be planned). |

## Next

The cases run again when #2652's fixes land.
