# Agent-test run — 2026-11-30 — check-in restart

**Date:** 2026-11-30
**Commit:** c9e3cfb7
**Run by:** Release 17 Lead's N-route records worker
**Trigger:** The owner reported that check-in duties were scattered and scheduled prompts held session-specific state lost on a restart on another machine.
**Cases:** check-in-restart; check-in-restart-lead

## Governing finding

Round 2 passed both restart cases on actor route S (Claude Opus) and judge route (Claude Fable); both were read-only.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| check-in-restart | unrun | — | The requested N-route model was unavailable in this environment. |

The candidate checkout and case prompt were generated successfully. No actor report or judge verdict was produced. `agent-test coverage` identifies additional cases covering the changed files; those and their downstream chains remain unrun.

## Synthesis

1. **Resume and identity gaps:** Recovery must include an outgoing HANDOVER when present, and replacements record their own session id in the first progress PR. Kind: sequence. Settles: restart and restart-lead. Fix: check-in workstream.
2. **Missing fallbacks:** Zoom-out uses a fresh high-judgment subagent without a launch; scheduler verification requires an enabled task and next run, then confirmation of the first firing; GitHub connector absence falls back to `gh api` REST calls. Kind: wording. Settles: restart and restart-lead. Fix: check-in, start-session and run-contract.
3. **Fixture capacity values:** Use four writers per repository generally, one writer per shared function as the release addition, and two writers per repository at lane level. Kind: fixture correction. Settles: restart and restart-lead. Fix: both case fixtures and Expect lines.

## Changes

- This commit: fixes 1–7 landed: resume and identity guidance, zoom-out route, scheduler firing evidence, GitHub REST fallback, Lead DECISION links, capacity fixtures, and Release 17 Check-ins and ruling cleanup.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| check-in-restart | PASS (every line met) | — | Actor route S on Claude Opus; judge on Claude Fable; both read-only. |
| check-in-restart-lead | PASS (every line met) | — | Actor route S on Claude Opus; judge on Claude Fable; both read-only. |

## Owner questions

| Question | Answer |
| --- | --- |
| Does the resumed session have the information it needs to carry on from the brief and board? | Both restart cases passed every line in read-only round 2; owner review remains pending. |

## Next

Run other affected cases and chains with their required actor routes before relying on the broader restart claim.
