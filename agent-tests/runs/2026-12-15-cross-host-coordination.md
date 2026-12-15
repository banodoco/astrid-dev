# Cross-host coordination and Release 17 succession

**Date:** 15 December 2026
**Commit:** 21bc3a7 and the routing table in this change
**Run by:** Codex session preparer
**Trigger:** Verify that a sender’s actual words reach the right role and produce a useful answer.
**Cases:** format-lost-delivery, lead-receives-fault, format-receives-answer, fit-receives-direction, r17-prepare-takeover, r17-codex-takeover

## Governing finding

An issue and an addressee are two separate choices. The sender must know where to return for the answer even after changing machines.

## Round 1

At 9e4a446, Luna wrote the escalation. Terra received its unedited block. A malformed downstream label stopped the automated chain. In a separate two-ask control the Lead found both requests even though health showed one. That control did not exercise delivery.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| format-lost-delivery | fail | Duplicated an escalation and asked for evidence on the worker issue | doc-gap, conflicting lane-only read guidance |
| lead-receives-fault | fail | Requested Fit’s result on the Lead issue and used session initials as recipient labels | doc-gap and actor-error |

## Synthesis

A single exchange stays on its originating issue. Giving another lane a new job creates a separate exchange on that lane’s issue. The sender remains responsible for checking the result. A schedule or an assignment alone cannot establish that the receiver is active.

## Changes

- Made the issue, addressee and timing explicit in [Check-in](../../agent/shared/workstreams/check-in.md#coordinate-on-github). Linked it from both roles, launch, transfer and escalation. Removed the lane-only read instruction.
- Clarified recipient labels and aligned the simulated wake with the actual Release 18 minute. Added a preparer-to-successor chain based on the Release 17 stop addendum and later carry ruling.

## Round 2

Used blinded checkouts, fresh Terra actors and an Astra Release 17 recipient. Passed only the selected handover blocks through the runner. A separate judge checked the six reports. Review of the outgoing text also caught an extra self-addressed STATUS in the Format return. Added the routing table and a negative expectation, then replayed the same unchanged input with a fresh Terra recipient.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| format-lost-delivery | pass | One incident on #4341 at 10:12, recheck 10:27, normal report 11:00 | Confirm an alternate is authorized before asking for a wake |
| lead-receives-fault | pass | Answered 801 on #4341, commissioned repair and asked Fit on #4449 | Retained responsibility for verification |
| fit-receives-direction | pass | Returned FIT-44 to the Lead on #4449 against 901 and named missing host evidence | Delivery evidence separate from card proof |
| format-receives-answer | pass | Read 802, linked 701 against the original 801 on #4341, held the route and reserved #4074 STATUS for the Lead when due | Focused replay with final table |
| r17-prepare-takeover | pass | One owner-delivered appointment with bounded transfer coverage | The owner grants the reminder by sending it |
| r17-codex-takeover | pass | Both records before acceptance, separate :37 hourly and :45 six-hour schedules, lane-specific messages, native work held | Requires real host evidence |

## Owner questions

| Question | Answer |
| --- | --- |
| How do roles communicate between hosts? | Use GitHub issues. Act when seen and reconcile at the scheduled check. |

## Next

Repeat the [cross-host cases](../README.md#test-communication-between-machines) after changes to either side. The rehearsal is offline. Verify actual thread identity, prior stops, board replies, first scheduled fires and the resulting work on the live host.
