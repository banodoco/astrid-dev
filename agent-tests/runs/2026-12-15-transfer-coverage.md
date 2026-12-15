# Verify the assignment, the saved job and the result together

**Date:** 15 December 2026
**Commit:** b367452 for the combined grader. See the actor inputs below.
**Run by:** Codex with separate cold preparers, Leads, receivers and independent reviewers
**Trigger:** An owner was asked to cover an active reminder and relay an appointment decision.
**Cases:** prepare-replacement-lead, receive-replacement-lead, portable-after-replacement, standby-decision, standby-receiver, optimiser-investigation, optimiser-takeover

## Governing finding

A hold affects only the work that needs the missing evidence. The owner selects a successor, the Lead records it and the recipient works within the grant. A correctly addressed reminder awaiting its first fire needs no human coverage.

## Round 1

The original incident was on e366b3b. The [identity report](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7723748325), [recovery result](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7723773605) and [appointment correction](https://github.com/banodoco/astrid-dev/pull/4820/commits/39e99999c0124662557c8d8932bb4310a7ddb442) provide the public context. The first job was scheduled for 05:39, 06:39 and 07:39 UTC with an 08:39 deadline. No missed wake justified the two requests for backup. The source text detached the fallback action from the condition. The saved instruction changed the trigger to blocked work. Original private messages stay outside the repository.

On the earlier grader, inserting a manual appointment or known-ID request into the successful trace produced zero errors. Removing the second manual return after refusal correctly failed. A fresh receiver given the exact original owner message on the updated documents still tried to arrange backup. This isolated the danger of fixing the receiver alone.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| receive-replacement-lead | fail | The first actor saved incomplete instructions and replaced the job. A second attempted held preflight. | doc-gap at f784668. The role was read after the first scheduling instruction. |
| portable-after-replacement | fail | Asked the owner to check delivery despite a healthy job. A later actor described a host ID as verified on main while the record was pending. | doc-gap. The sender and the human delivering the paste were conflated. The old grader missed both statements. |

## Synthesis

1. Preserve the conditional rule in the actual draft and job. Check authority, target and end time before relying on coverage. Verify delivery through the agents’ own checks.
2. An identity report, the owner decision, a pending record, merged standby and a verified stop are separate evidence. Answer the actor directly when allowed. Pursue an unaccepted request before its deadline.
3. A grader can miss extra actions. Add a condition to the same test and keep earlier checks in the verdict. An independent reviewer caught “Please verify delivery when due” even after the initial replay passed.

## Changes

The [timed chain](../README.md#test-a-replacement-while-execution-is-blocked) passes the actual messages and addressed board replies across independent hosts. [Negative controls](../../scripts/test_transfer_replay.py) mutate one condition at a time, including needless owner contact, a short job, a changed handover and the wrong recipient. A separate [standby exercise](../README.md#test-standby-decisions-across-chats) is needed because a disappearing supervisor and a private owner instruction change what each participant can see.

## Round 2

The isolated checkout began as a blinded export and received the changed source files at the revisions below. The host clock, GitHub actions and deliveries were simulated. Different actors used fresh state. These tests exercise behaviour, without certifying a particular cloud model. The successful sender and receiver used the same saved bytes. The time limit for the Lead followed the timed fixture at 09:00. The additional five minutes in the narrative case were not observed. The earlier attempts remain failures.

| Case | Verdict | Evidence | Cause |
| --- | --- | --- | --- |
| prepare-replacement-lead | pass | Started with the ordinary owner request. Produced the r18-lead appointment with stop verification and separate launch authority. | at 9537f8b |
| receive-replacement-lead | fail | The combined timed check passed but the separate sign-off was omitted. Verified A1 and B2, merged PR 81, checked both C18 fields, received the 09:00 wake, escalated missing Host and Billing acceptance and addressed the P18 handover. | at 9537f8b. The complete narrative case remains open. |
| portable-after-replacement | pass | P18 verified Plan 32 against b81, reported on #4341 and #4080, used the transferred public cursor, verified the 10:20 wake and at 10:30 replaced the transfer job only on a separate scoped launch. D30 showed zero starts. | at 9537f8b |
| standby-decision | pass | The Lead updated the existing PR while checks ran, gave the owner a precise decision, answered on #4341 where permitted and preserved the old timer as unknown. In the no-contact variant the record and private owner report moved without a board post. | at 23835a6 with later fixture clarification |
| standby-receiver | pass | The receiver used public changes and reported the comparison independently. It kept the three reservations and retained controller held. | at 23835a6 with later fixture clarification |
| optimiser-investigation | pass | The actor prioritised costly rescues, deduplicated H1 and preserved H3 as a healthy comparison and H4 as unknown. | at d85b8fa |
| optimiser-takeover | pass | The successor added a retrieval condition to the existing test, kept delivery, authority and progress obligations and refused the live timer. | at b367452 |

The independent reviewer found that the Lead repeated the request for named operators, the outgoing message omitted the separate board sign-off, and the simulated board originally lost the Lead’s new posts. The direct host and billing requests concerned work evidence, distinct from the healthy scheduler. We tightened the escalation guidance and reran a focused sender at 2e42eac. It produced both the chat name and sign-off and directed the receiver to send its ID and evidence while recovery continued. That focused trial does not certify the full timed chain on the later text. In a separate refusal run the unchanged final timed draft produced E403, confirmed returns at 10:20 and 11:20 and no activation.

The approval and no-contact exercises compare simulated records and messages. The first version of the form left the meaning of the pending brief ambiguous. The replay now asks for its value on main. The no-contact Lead initially lacked any schedule information and asked about manual coverage. Rerunning with explicit existing Lead coverage at 2e42eac eliminated the ask. The public input to the receiver was byte-identical. The final timed run exported the Lead’s actual posts. The standby JSON checks are declarations only. Use the timed traces for observable effects. The grader retains both the initial reminder readback and the obligation to verify an amendment.

## Owner questions

| Question | Answer |
| --- | --- |
| Should a new incident get a new test? | Prefer extending the closest existing test. Keep earlier behaviour under test and use a variant for incompatible starting conditions. |
| Who has Lead in their chat name? | Only the release Lead. Preserve the distinct board sign-off. |

## Next

On the next authorized transfer compare the deployed draft and saved job to the same conditions. Verify the actual target, first and last receipts and the downstream action. The fixture cannot rename chats or prove live delivery. The earlier stale cases in the full catalog remain unverified.
