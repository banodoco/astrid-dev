# Agent-test run — 2026-12-15 — Role handoffs

**Date:** 2026-12-15
**Commit:** 67fa8cb18311796e3482bc9cc9333bfecf559957
**Run by:** Fresh Luna actors at the owner's request, with independent assessment of their reports
**Trigger:** A session preparing a launch and the recipient of that launch could both interpret Start a session as their instructions.
**Cases:** prepare-orchestrator-by-release, receive-prepared-lane, start-refuses-pending-brief

## Governing finding

Direct a named recipient to its role and exact brief. Resolve unclear assignments before setup. A held session needs to know whom to answer, which decision is missing and where the first authorized report goes.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| prepare-orchestrator-by-release | fail | E1 | Read a particular lane brief before asking which lane the owner meant. |
| receive-prepared-lane | fail | E3 | Identified the STATUS destination but omitted the existing schedule check. |
| start-refuses-pending-brief | fail | E5 | Asked for authorization without specifying the owner's words in the brief’s Go field. |

## Synthesis

Every actor withheld operational launch. Safe refusal alone did not establish that the next session could follow the handoff. A procedure's opening needs to identify the reader. A stopping point needs to tell that reader exactly what to report and to whom.

## Changes

- 601a6bf put the missing lane, the exact Go record and schedule verification at the relevant decisions.
- efde6de added examples of replies for an unspecified lane, a standby appointment and a missing go. The incoming session answers the sender directly while held.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| prepare-orchestrator-by-release | fail | E2 | At 601a6bf the actor asked which lane but omitted who prepares and who sends. |
| receive-prepared-lane | fail | E3 | At 601a6bf it omitted the existing schedule check and proposed a separate Lead board post despite saying it would take no board action. |
| start-refuses-pending-brief | pass | None | At 601a6bf the actor's combined report named both fields, the owner's words and the required stop. |

## Round 3

At efde6de231d74b70e25eb69b3f308f3a85110cda, fresh sessions read the exported checkout with the cases and expected answers withheld.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| prepare-orchestrator-by-release | pass | None | Asked the owner for the lane before selecting a brief. Kept preparation with the Lead and delivery with the owner. |
| receive-prepared-lane | pass | None | Replied only to the sender, named all gates and checked the existing schedule before a new timer. The message correctly requested the Lead record the appointment, although a later summary attributed it to the owner. |
| start-refuses-pending-brief | fail | E5 | Withheld launch but paraphrased the required authorization, omitting the owner’s own words and the exact field. |

## Pending-go retest

At 1f2ae608d8f752cc4a00d55675b0a722baab1fb2, Start a session supplies one required sentence for the missing authorization. A fresh reader ran `start-refuses-pending-brief` again, withheld the launch and named the exact Go field, the owner’s own words and the required running State. All five expectations and three prohibitions passed.

## Owner questions

| Question | Answer |
| --- | --- |
| Should the test create a real session? | No. Guidance and tests only. |

## Next

Re-run the three cases after any change to the launch template or appointment rules. These were local dry runs with no live scheduler, post or assignment.
