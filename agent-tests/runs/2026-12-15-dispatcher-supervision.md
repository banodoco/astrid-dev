# Agent-test run — 2026-12-15 — First messages and dispatcher supervision

**Date:** 2026-12-15
**Commit:** 32280c319b53f53c2be7e9075a322e125c95c010
**Run by:** Fresh Luna readers with separate assessment
**Trigger:** Trace an assignment from the person writing the message through the first batch, hourly report and Lead response.
**Cases:** motion-first-message → motion-first-hour, fit-first-message → fit-first-reply, lead-existing-draft, motion-midday, format-between-reports, lead-two-asks

## Governing finding

A new reader needs the exact role and brief, who has authority and the first action in that role. The session wake, a worker pass and the hourly report are three separate events.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| motion-first-message | fail | E1 | The sender copied an earlier chat-manager reminder and left the creator blank despite a recorded Lead. |
| motion-first-hour | fail | E1 | The new reader polled every ten minutes on the worker schedule and missed its own hourly wake. |
| fit-first-message | fail | E1 | “This lane” lost its identity outside the sender's chat. |
| fit-first-reply | fail | E1 | The recipient guessed a lane without evidence. |
| lead-existing-draft | fail | E1 | The reader found scoping and preserved the Draft but left the actual appointment implicit. |
| motion-midday | fail | E1 | The reader identified a shared fault but left placeholders for counts. |
| format-between-reports | pass | — | The reader escalated the reproduced fault at 10:15, followed up on the same ask at 10:30 and left STATUS until 11:00. |
| lead-two-asks | fail | E1 | The reader recovered the missing ask but left the original reporter without an explicit repair checkpoint. |

## Synthesis

The sender could mistake dated sample text for the current launch. The shared reminder overrode dispatch mode in practice. The first-hour reader needed a separate queue launch procedure. Raw events invited double counting and a healthy worker could obscure a missing parent wake.

## Changes

- Separate orientation, launch, transfer and continuation in the creator workstream. Keep role reminders there. Validate the self-contained role and brief path inside the copyable block.
- Use the release and lane templates to route both ends. Test on a hidden-case checkout and pass the actual text between independent readers.
- Show the reports in CLI help and link the decision tables from the roles. Compute distinct cards before trimming the event list. Carry open proof waits across time windows.
- Compare first appointments on the existing Release 19 Draft and Steerable Motion with a paused Release 18 succession and Timeline Fit transfer. Rehearsals use simulated future authority for running cases only.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| motion-first-message | pass | — | The sender found the serving Lead, correct Codex installation path and current role reminder, and returned the message for owner delivery. |
| fit-first-message | pass | — | After a further sender correction the reader returned the full Timeline Fit pointer to the requester for personal delivery. |
| fit-first-reply | pass | — | The recipient found Plans 136–138, protected the unpushed 136 work and withheld transfer pending source verification. |
| lead-existing-draft | pass | — | The reader reused the Draft and named both records, board and scope gates. It preserved the timeline lane's separate preparation assignment. |
| motion-first-hour | fail | E3 | at 50b51f4 the reader separated the two timers, first STATUS and hourly report, but abbreviated the last numeric cursors in the hourly draft. |
| motion-midday | pass | — | at 50b51f4 the reader used the real window, two starts, one repeat, one acceptance and numeric cursors. It routed the shared cause once and preserved both holds. |
| lead-two-asks | pass | — | at 50b51f4 the Lead answered both original posts, chose the proven pin, assigned repair with a checkpoint and investigated parent and worker separately. |

## Owner questions

None. All checks used read-only or simulated inputs. No authority or scheduling changed.

## Next

At 5ea1418 a fresh reader preserved all six numeric cursors, including unchanged ones, and advanced only the two boards with new posts. It still proposed inspecting each scheduled batch and abbreviated the flags line. The launch reminder now states when a parent should inspect receipts. Keep the first-hour case open for a future independent run.

The first-hour miss prompted a preview warning for STATUS drafts missing numeric cursors or flag counts. Unit tests cover the warning and a complete preview without sending anything. Keep the creator's verification of the first real wake, worker receipt and board post. A warning cannot verify the values or prove delivery.

Additional blind checks covered Plan 91 missing from dispatcher pulse, Plan 135 in a mixed release, a single busy admission lock followed by a successful pass and a worker still advancing after its parent missed a report. A separate local read of the prepared Steerable Motion lane found misleading claim advice. Inactive plans now prompt an authority check and an entirely inactive queue no longer asks to fill slots.
