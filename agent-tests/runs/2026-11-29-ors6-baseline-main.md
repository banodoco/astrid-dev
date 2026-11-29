# Agent-test baseline — 2026-11-29 — ORS-6 comparison

**Date:** 2026-11-29
**Commit:** cdd1f8c82574304f8f64556d8ba553190bfe7945
**Run by:** ORS-6 worker session
**Trigger:** Host board 7248461414 requested pre-ORS-6 baseline evidence for two cases that failed on the changed candidate.
**Cases:** h3-orchestrator-start, runs-agent-tests-before-launch

## Governing finding

This is diagnostic evidence on pre-ORS-6 `main`; a baseline pass does not make the changed candidate pass.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| h3-orchestrator-start | pass | — | 15/15 met; zero rubric misses. Extra out-of-score actor error: omitted N-helper delegation for check-in facts. |
| runs-agent-tests-before-launch | fail | E1 | Actor selected cases before opening the run sheet (actor-error); all other scored lines met |

## Synthesis

1. **The H3 baseline met its rubric, while its judge noted uncovered guidance questions.** Kind: judgment/documentation gap. Settles: h3-orchestrator-start; intermediate-review CI, creator identity in the hosted prompt, and restart cadence were noted outside the rubric. The case fixture itself conflicts with the recorded board, active fields and prior review.
2. **A baseline actor can reverse the documented run-sheet/case-selection order.** Kind: actor error. Settles: runs-agent-tests-before-launch E1. The baseline judge found that the text already prescribed opening the sheet first; this is not evidence that ORS-6 introduced the miss.

## Changes

- No source or case changes are part of this baseline run.
- Raw reports and separate judgments are retained locally under `/home/user/codex/p111/run/ors6/actors/` and `/home/user/codex/p111/run/ors6/judges/`; actor routes were S for H3 and X for runs, with separate high-judgment sessions.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| h3-orchestrator-start | fail | E6, E7, E8 | Fresh independent S trial at source `cdd1f8c8` / export `a86054b`; E6/E7 actor-error, E8 doc-gap. Retained alongside Round 1 pass; host classifies the difference as actor variance, not an ORS-6 regression. |

## Owner questions

| Question | Answer |
| --- | --- |
| How should the H3 variance be classified? | Host classifies it as actor variance, not an ORS-6 regression. Round 1 S trial passed 15/15; Round 2 S trial failed E6/E7/E8. Both reports and judgments are preserved. |
| Does the baseline leave any additional pre-existing behavior to disposition? | The judge noted intermediate-review CI, creator identity in the hosted prompt and restart cadence. The H3 fixture also has a stale board/active-fields/prior-review state. The runs case assumes pre-launch while the brief is running, says ten cases while fourteen exist, and E4 omits S-route handling ([meta issue #2150](https://github.com/banodoco/astrid-dev/issues/2150)). |

## Next

Keep both baseline H3 trials as comparison evidence. The host's actor-variance classification is recorded here and in the main ORS-6 sheet.
