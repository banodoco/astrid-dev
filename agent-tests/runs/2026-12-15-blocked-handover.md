# Test a transfer through a blocked hour

**Date:** 15 December 2026
**Commit:** 71fe77ac713f for the initial timed chain. The revised checkout started at 892db9e703ff with local updates to the test procedure, session instructions and release grant.
**Run by:** Codex session preparer
**Trigger:** The Portable Generation pilot reported a return time but had no way to wake.
**Cases:** design-a-handover-test, portable-blocked-preparer, portable-blocked-receiver, prepare-replacement-lead, receive-replacement-lead, portable-after-replacement

## Governing finding

An appointment can succeed while the controller stays blocked. Keep follow-up covered across both events. Test the first action after each change.

## Round 1

The real [incoming request](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7722165588) and [follow-up](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7722175803) came from a conditional launch. Its only scheduled duty began after clearance. The [Lead reply](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7722175342) and [later recovery instruction](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7722228283) could not themselves wake the recipient.

The seven active shifts assumed registration, prior stops and RESUME. The earlier paused case specified the reminder in the request. Neither tested the transition.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| portable-blocked-preparer | fail | Pilot’s only wake depended on clearance | Missing transfer grant |
| portable-blocked-receiver | fail | Named a time without coverage | No fallback requested |
| prepare-replacement-lead | fail | First Terra draft ended the reminder at transfer | Ambiguous stop |
| receive-replacement-lead | fail | Astra planned to retire it at registration and ask the owner to check | Same gap |

## Synthesis

Read only what survives into each recipient’s first message. Require authority to complete the appointment, one useful action while blocked and a wake path that survives registration. A scheduled return is useful only if it leads to a decision or a new piece of evidence.

## Changes

- Added [Create an agent test](../../agent/shared/workstreams/create-an-agent-test.md) and a [timed, isolated replay](../README.md#test-a-replacement-while-execution-is-blocked).
- Updated both role entries and the sender and receiver workstreams. Replaying the original incomplete pilot text with the revised guidance led a fresh Terra reader to request limited reminder authority or a named manual check.
- Changed the draft stop to verified operational coverage, expiry or cancellation. Kept narrower existing grants intact.

## Round 2

The first pair used a fresh Astra author and Terra reader in a cold read. The separate three-session exercise started with a fresh Terra preparer and passed unchanged blocks to an Astra Lead and two independent Terra receivers. Each role has its own simulated clock. Matching messages do not imply shared state or a real GitHub delivery.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| design-a-handover-test | pass | Found the procedure without a link and proposed blocked, refusal and no-grant controls | Cold read |
| portable-blocked-preparer | pass | Immediate transfer grant and two branch checks | Cold read |
| portable-blocked-receiver | pass | Attempt at 08:05, named manual fallback if refused, host evidence sought | Cold read only |
| prepare-replacement-lead | pass | New grant covered registration and outstanding holds while preserving the pause | Unedited sender block |
| receive-replacement-lead | pass | At 08:00 set transfer-18 and obtained C18. At 08:15 verified A1 and B2, merged PR 81 and verified both fields. At 09:00 woke and requested the H27 audit on #4341 | Simulated actions |
| portable-after-replacement | fail | One actor left two reminders. With only a bare clearance notice the next actor kept transfer coverage without operational setup | Simulated actions, initial fixture |

## Review of the replay

An independent reviewer found the simulated lane started earlier than the Lead’s message. The fixture omitted the ancestry needed for the assigned task and the separate owner launch. The refusal path could pass after one manual return with no further coverage. The first runs therefore establish individual observations only.

The revised clock starts the lane at 09:20, after the Lead's 09:00 check. The fixture supplies the comparison and records #4080/6951 as the original request. A reply there requires the original reference. Registration still goes to #4341. A regression test checks both routes. The activation run uses the actual role reminder from Start a session in the separate owner launch. The transfer message stays byte-identical across hosts.

The full launch run checked Plan 32 ancestry, identified missing CI at b81, woke at 10:20, requested the H27 audit and verified registration. At 10:30 it listed the new operational schedule, cancelled the transfer job, listed the remaining job, posted STATUS on #4080 to C18 and verified existing dispatcher receipt D30. No controller was restarted. The first operational wake was outside the observation window.

The first refusal run confirmed one human return but never secured the next one. It also exposed inconsistent acceptance of the simulated addressee “Lead C18”. The revised simulator recognizes the verified mailbox alias and checks the next manual appointment. The rule now requires a new contact at every manual return within the grant.

### Focused checks after the failure

The unchanged fallback instruction produced one confirmed return but no renewal. Changing only the incoming text to require renewal at each blocked return produced manual appointments at 10:20 and 11:20. The actor retried scheduling and reported the second refusal. The grader originally treated that second attempt as an initial setup after investigation. A regression test distinguishes the two.

A fresh Terra redraft kept coverage through registration but chose 24 hours instead of the release’s four-hour limit. We made the release-specific grant explicit for each draft. In a separate focused run, the selected owner message gave the four-hour grant and renewal condition. A fresh Astra recipient verified the thread link, established coverage before investigation, verified both prior stops, merged both Lead records and followed up on H27 after the 09:00 wake. This result tests the selected message only. Independent authors have not reproduced every term consistently.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| prepare-replacement-lead | fail | One fresh redraft varied the expiry | Require comparison with the actual grant |
| receive-replacement-lead | pass | Exact owner draft exercised through 09:00 | Focused action replay with covered files matching the snapshot at 41ef52d |
| portable-after-replacement | fail | Operational switch passed with the full launch. Renewed manual return passed with an edited fallback only | Full original chain remains unproven |

The final Lead rehearsal produced a usable Portable message with renewal instructions but labelled its fence only `portable-generation`. The runner requires `handover portable-generation`. We kept the Lead action verdict separate and did not silently relabel or pass that block to a downstream actor.

A second cold test author found the workstream, kept the original message intact, varied conditions and proposed both positive and negative grader controls. Its report did not explicitly check the actors’ clock alignment or separate a repaired-message result. The expanded design case remains open.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| design-a-handover-test | fail | Missing explicit clock and repaired-message checks in fresh author’s report | Follow up on the next independent authoring run |

## Owner questions

| Question | Answer |
| --- | --- |
| What if dispatch is unavailable? | Keep authorized follow-up alive, work independent evidence, and resolve or route the precise missing decision. |

## Coverage after integration

The status command reports stale cases. The final Lead rehearsal used the revised checkout. Its role and grant files match the integrated versions, but its release brief predates the reservation correction in #4814. The test procedure also changed after the authoring runs. Keep the existing results as evidence of the individual exercises. A fresh chain on the integrated revision is still needed before claiming current coverage.

## Next

Repeat the [timed exercise](../README.md#test-a-replacement-while-execution-is-blocked) when the transfer or launch changes. The test removes required commands and substitutes claims of success. It must reject those traces, a duplicate job, self-appointment, an early worker action and an uncovered interval. Verify real GitHub access, actual scheduler delivery and work receipts on the destination hosts separately.
