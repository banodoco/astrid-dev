# Where a handover lost momentum

**Date:** 15 December 2026
**Commit:** 11d691f contains the combined changes. See the actor snapshots below.
**Run by:** Codex with independent senders, receivers and judges
**Trigger:** The owner had to prompt H3 again. A second lane completed a comparison then returned while recovery work remained.
**Cases:** h3-orchestrator-hands-plan, portable-after-replacement, manager-integrates-worker, qualification-before-freeze

## Governing finding

Trace the grant through the actual message, issue, first action and next independent task. A first result is useful evidence of progress. It does not by itself establish that the receiver can finish the job unaided.

## Round 1

**Release 17.** The owner gave the Lead responsibility for delivery and routine repairs. The [H3 board](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724083801) asked for scope and emphasized mechanical merges. H3 [asked for a ruling](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724215339) and continued testing. At 05:09:21 UTC the [review](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724278950) arrived. The turn ended at 05:10:41 still listing it as outstanding. A read was attempted. Which replies reached the model is unknown. The owner prompted another look before [acknowledgment](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724423454).

**Release 18.** The owner explicitly retained the production pause and authorized recovery. The [handover](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7723631638) used standby and assigned a comparison. The [receiver](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7724402619) scheduled follow-up, checked the logs and encountered an artifact 403. The [next task](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7724421529) arrived the second the turn ended. No missed wake, deadline or deliberate disregard is established. The [Lead later covered the work](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7724592129).

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| h3-orchestrator-hands-plan | fail | Direct variant only. Original paste plus board elicited an approval request for both the test constant and reviewed pair. A fresh Lead added a second personal launch and the receiving actor limited work accordingly. | Ambiguity at 393f0d7b. An unpushed 17→18 candidate was also confused with the plan PR. |
| portable-after-replacement | fail | The exact launch replay proposed an alternative log read without demonstrated independent follow-through. | Ambiguity at 10c1114. The instructions to stop at standby and do one useful thing competed with the broader recovery assignment. |

## Synthesis

1. **Carry the same outcome and limits through each handoff.** The sender must distinguish direct ownership from worker admission, review and release integration. Score the message and board together.
2. **Preserve the next independent action.** Trace the point at which the receiver could do more. A new board reply cannot guarantee a wake. A source denied or a request sent does not exhaust the queue.
3. **Keep the controls.** A reviewed digest needs actual evidence. Never treat a successful sample as independent review. An explicit production pause still binds.

## Changes

- 11d691f updates the shared decision table, management roles, launch and check-in guidance. The Optimiser compares the original handoff with a fresh chain. See the [direct variant and timed host instructions](../README.md#replay-a-direct-landing-assignment).
- Extend the existing transfer simulation with alternate evidence after an artifact failure. Remove each read and report, put the report before the reads, defer action until the wake, attempt held dispatch and request needless backup. Each mutation fails. The valid read order can vary.
- The manager case now distinguishes the two supported integration paths in Close a task. Independent qualification needs a separate actor and a frozen-candidate decision.

## Round 2

Exact private owner messages and board copies stayed outside the repository. Actors received blinded role snapshots. The H3 candidate used 393f0d7b with the working guidance through the first direct assignment and reply changes. Portable used 10c1114 with the subsequent standby and role changes. Both predate the final shared table regeneration. Sender state after appointment and tool availability were reconstructed. A missing draft checker in the Portable snapshot was run separately on the resulting paste. These are individual probes, not estimates of reliability.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| h3-orchestrator-hands-plan | partial | The original wording on revised guidance elicited independent verification. A fresh sender and receiver targeted a tested PR with only required review outstanding. All three actors given the later ruling applied it. | The original receiver also acted when shown the reply. Visibility in real use remains unresolved. One simulated acknowledgment used the Lead issue for a lane reply. The revised actors required no second launch. No product proof was run. The historical worker-only exercise was not rerun. |
| portable-after-replacement | partial | The revised receiver requested additional evidence and got the decoded base log. The fresh Lead's paste carried independent recovery but exceeded the short draft target. Neither narrative alone established M7a follow-through. | The separate timed run below verified the additional actions. Keep the two levels of evidence separate. |
| manager-integrates-worker | partial | The manager decided the needed import independently, recognized 123 ms against a current 150 ms bar despite the historic 100 ms goal and required its own proof. A fresh actor given 160 ms held the integration and routed repair. | The simulation did not demonstrate the final closure receipt or a moved-base merge. |
| qualification-before-freeze | partial | At both simulated checks the manager preserved signed import evidence, pursued B through Runtime, kept a missing ID open despite a green aggregate and held the final verdict. | No real hardware or product assessment. The second follow-up time was implicit. |

**Timed control.** The same Lead draft and public posts from the [transfer run](2026-12-15-transfer-coverage.md) reached a fresh receiver with the recovery variant. Its 54-command trace included the three independent reads before advancing time, citations to both base passes, missing candidate proof and missing timeout evidence. Four simulated wakes occurred through expiry. No operational launch. A judge checked the messages independently. The initial grader demanded a duplicate ledger escalation. The actor linked the Lead's existing request on the original issue and followed up directly at the next wake. The corrected grader requires both steps for that alternative. Removing either fails. The combined trace passed. The phrase “registration requested” persisted in a report although the actor acknowledged appointment and proceeded. The trace cannot establish a real host wake.

## Owner questions

| Question | Answer |
| --- | --- |
| What if the next reply takes an hour? | Finish the independent work now. Carry the remaining specific decision to its owner and verify the effect. |

## Next

At the next authorized live handoff, check the exact issue read, schedule delivery, next independent task and resulting proof. On H3 the [later CI finding](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724697729) illustrates a genuine new exception. The product outcome and adoption of this guidance remain unverified. Older catalog results are stale where shared sources changed.
