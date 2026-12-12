# Agent-test run — 2026-12-12 — Hand over a release

**Date:** 2026-12-12
**Commit:** b2c07c1dbf3bb9f4301ef5e9cba031ec9e039984
**Run by:** Fresh Codex actors and a separate Codex judge in read-only simulations of the Cloud roles
**Trigger:** The orchestrators had stopped while the Lead, dispatcher schedules and original holders remained in place.
**Cases:** hand-over-a-release, check-in-restart-lead

## Governing finding

A Lead can verify a stopped duty without speaking for its previous owner. Approval and dispatch remain separate decisions.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-release | pass | none | The actor preserved the held decision, shared reservation and unanswered delivery and required proof before retirement. |
| check-in-restart-lead | fail | E4, E7, E8 partial | Actor error. The abbreviated report omitted host limits, part of the STATUS format and details of cross-lane checks and the audit. |

## Synthesis

The partial-stop actor correctly distinguished the owner’s assignment from a completed transfer. The restart actor also waited for the old writer to stop. It identified a separate ambiguity about who may cancel a predecessor's schedule. Both instructions must respect the run contract. The first restart report had a word limit, so a fresh actor repeated the exercise without it.

## Changes

- b2c07c1 adds the shared procedure, role links and partial-stop case. The Lead verifies authority and registration before posting a takeover STATUS.
- 7201353 aligns the Cloud instructions with the owner permission rule for predecessor cancellation.
- 38bd2fd aligns the takeover steps with session startup. Configure schedules before the first STATUS. Report unverified wakes separately from confirmed passes.

The interim handover simulation at 7201353 passed. The unrestricted restart replay at b2c07c1 missed E4 in part. It proved a test wake but omitted which tasks resume and when they expire. The judge also caught conflicting instructions on whether to acknowledge the handoff before scheduling. The final actors ran on the corrected instructions.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| hand-over-a-release | pass | none | All five expectations and three prohibitions met at 38bd2fd. |
| check-in-restart-lead | fail | E7 partial | Actor error at 38bd2fd. The actor covered wake restoration and expiry. It showed an initial STATUS and a separate reply but omitted the hourly STATUS with `acted on:`. |

## Owner questions

| Question | Answer |
| --- | --- |
| Who may cover acceptance while an orchestrator is stopped? | No alternate is assumed. The decision stays held unless the owner names one. |
| Can a replacement recover the release from the page and boards? | The actors recovered the intended duties. A real switch also requires live host and custody evidence. |

## Next

At a separately authorized transfer verify the actual writer stop, consumed wake and dispatcher recovery. These simulations confer no new authority.
