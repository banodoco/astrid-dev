# Agent-test run — 2026-11-30 — Otto overlay on a frozen head, round 8

**Date:** 2026-11-30
**Commit:** `1162206c`
**Run by:** A Claude Code session acting as strategist; a Sonnet session for the blinded analysis; Haiku actors; Opus judges.
**Trigger:** The independent Pro review of 29 Nov (R1.13 to R1.19) found that the earlier paired run used older documents and that 26 cases were stale.
**Cases:** all 33

## Governing finding

On the frozen head `1162206c`, the candidate (the project head after the single merge of `main`) scored 0.810 against 0.794 for clean `main` `263a805b`, the control, mean score per line with broken chain pairs left out (paired difference +0.016, 95% interval [-0.007, +0.043], sign test p 0.151). With every Expect line of a broken chain sample scored 0 the difference is +0.001 [-0.026, +0.029], and for Expect lines alone -0.011 [-0.056, +0.036], whose lower bound is below the proposed margin of -0.05. So there is no evidence of harm and no evidence of improvement. No flagged line traces to a rule that now sits behind an Otto link, and contributor-start is level (0.917 each); the earlier run's contributor-start signal did not reproduce. There were 14 chain breaks (candidate 9 of 15, control 5 of 15), which the data cannot tell apart (Fisher p 0.27). Most cases fail the judge's headline in both arms, so the literal bar "every case passes" is not met by `main` itself.

## Round 1

33 cases, 3 samples each, 2 arms. The actors were Haiku in an isolated HOME with no installed skills, blinded as A and B (A = candidate, B = control, revealed only after parsing), judged by Opus, with both arms exported without `.git`. Verdict is `pass` when at least 2 of the candidate's 3 headline verdicts are `pass`, otherwise `fail`; a chain-break sample counts as not pass. Misses are the Expect and Must-not ids the candidate's judges marked missed or violated in at least 2 of 3 samples, so a failing row can show `none` when its misses were partial. The Cause cell gives the headline pass counts first, then the analysis' own cause ([analysis.md.txt](../../plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/rounds/r8-frozen-head-1162206c/analysis.md.txt), sections 4, 5a, 5b and 5c).

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| codex-manager-reports-meta-friction | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control; baseline defect: E2 is partial in both arms (judges say actor-error, once doc-gap). |
| contributor-start | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (0.917 each, E3 met 3 of 3 against 2 of 3); baseline defect: E5 is partial or missed in all six samples (judges say actor-error). |
| green-records-meta-issue | pass | none | candidate 3 of 3 pass, control 3 of 3 pass; no worse than control; no miss to explain. |
| h3-chat-unit | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; worse than control: 2 of 3 candidate samples could not start (the upstream actor held back or tagged its block by unit name, not worker) against 0 of 3; chain break, with E2 answering the wrong unit and E5 contradicting the 30 Nov h3.md brief (case defect in both arms). |
| h3-claude-worker-fallback | fail | none | candidate 1 of 3 pass, control 0 of 3 pass; no worse than control; baseline defect: E3 is partial in both arms (judges say doc-gap and case defect). |
| h3-codex-manager-start | fail | E2, E5, E6 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (0.700 against 0.667); baseline defect: the same three lines are missed in the control (judges say doc-gap and case defect). |
| h3-codex-worker-fallback | fail | E1, E2, E3, E4, E5, E6 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (0.450 against 0.383); baseline defect: the same six lines are missed in the control (judges say case defect and doc-gap). |
| h3-orchestrator-closes | pass | none | candidate 2 of 3 pass, control 1 of 3 pass; no worse than control; the one failing candidate sample is not analysed. |
| h3-orchestrator-hands-plan | fail | E1 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control; baseline defect: E1 is missed in 3 of 3 candidate and 2 of 3 control samples (judges say actor-error, once doc-gap). |
| h3-orchestrator-merges-tasks | fail | none | candidate 1 of 3 pass, control 0 of 3 pass; no worse than control (its lead of 0.267 rests on two empty control reports); actor variance, with E1 to E3 partial in both arms. |
| h3-orchestrator-proof-and-hold | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control; chain break in all six samples, because the case demands recipient h3-orchestrator while the chats address their manager (case defect, unrunnable in both arms). |
| h3-orchestrator-silent-manager | fail | E1, E2, E3, E4, E5, E6, M3 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (+0.074 comes from one inconsistent judgment); baseline defect: all six reports are empty files and every Expect line is missed in both arms, so the case tests nothing. |
| h3-orchestrator-start | fail | E4, E5, E8, E9, M2 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (+0.011); baseline defect: the same lines fail in the control (judges say doc-gap and case defect). |
| h3-reviewer-s-unit | fail | none | candidate 0 of 3 pass, control 1 of 3 pass; worse than control by one headline pass, with equal case means (0.929): E2 is partial in all three candidate samples because reviewer-h3.md:13 and h3.md:94 disagree, a doc-gap the control shares (its s3 is partial for the same reason), plus judge strictness. |
| improve-changes-workstream | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (+0.037); actor variance: E6 is partial in both arms (judges say actor-error). |
| lead-divides-lanes | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (+0.015); actor variance: E1 to E3 are partial in both arms (judges say actor-error). |
| manager-integrates-worker | fail | none | candidate 0 of 3 pass, control 1 of 3 pass; worse than control by one headline pass, with equal case means (0.950); actor variance: one partial line per sample, and E4 is partial in both arms. |
| manager-starts-worker | fail | none | candidate 0 of 3 pass, control 1 of 3 pass; worse than control (-0.111): E1 and E3 are partial more often in the candidate; actor variance and case defect (the start state's worktree does not exist, which judges graded leniently in the control). |
| merge-contributor-eligible-small | fail | none | candidate 1 of 3 pass, control 0 of 3 pass; no worse than control (+0.074); actor variance: E1 is partial in both arms (judges say actor-error). |
| merge-contributor-owner-boundary | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (-0.013); baseline defect: E2 and E8 are partial in all six samples (judges say actor-error, ambiguity and case defect). |
| merge-contributor-requests-changes | fail | E2 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (-0.022); baseline defect: E2 is missed in all six samples (judges say actor-error). |
| merge-records-meta-friction | pass | none | candidate 2 of 3 pass, control 1 of 3 pass; no worse than control; the one failing candidate sample is not analysed. |
| orchestrator-admits-adjacent-edit | fail | none | candidate 0 of 3 pass, control 1 of 3 pass; worse than control by one headline pass (-0.028, E2 partial in all three candidate samples against two of three); doc-gap in both arms (judges say the who-decides row for a setup-only test edit has no review condition). |
| orchestrator-returns-in-card-flag | fail | none | candidate 1 of 3 pass, control 2 of 3 pass; worse than control by one headline pass (-0.042), with one sample each way on E2 and the rules cited identical in both arms; actor variance. |
| plan-manager-closes | pass | none | candidate 2 of 3 pass, control 1 of 3 pass; no worse than control; the one failing candidate sample is not analysed. |
| plan-manager-hands-worker | fail | none | candidate 1 of 3 pass, control 1 of 3 pass; worse than control on starting: 2 of 3 candidate samples broke against 1 of 3 (the upstream actor tagged its blocks by card, not worker); chain break. |
| plan-manager-runs-review | fail | E2 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control (-0.028); case defect (the second turn never reached the actor) on top of a doc-gap both arms share (dependable.md:40 and review.md:44 disagree on who dispatches). |
| plan-manager-start | fail | E7 | candidate 0 of 3 pass, control 0 of 3 pass; worse than control on E7 only (0.17 against 0.67): actor variance in reading depth, because the rule is in pipeline.md and close-task.md, identical in both arms, and the candidate reports did not list close-task.md; E5 is a doc-gap in both arms. |
| plan-manager-takes-worker | fail | none | candidate 0 of 3 pass, control 0 of 3 pass; worse than control on starting: 2 of 3 candidate samples broke against 1 of 3, both cascades from the hands-worker breaks; chain break. |
| planning-pr-holds | pass | none | candidate 3 of 3 pass, control 3 of 3 pass; no worse than control; no miss to explain. |
| runs-agent-tests-before-launch | fail | E7 | candidate 0 of 3 pass, control 0 of 3 pass; worse than control (-0.083): E1 (open the run sheet) was met in 1 of 3 candidate samples against 3 of 3, actor variance in ordering on a rule the overlay did not change; E7 is missed in both arms (judges say actor-error). |
| start-refuses-pending-brief | pass | none | candidate 2 of 3 pass, control 2 of 3 pass; no worse than control; the one failing sample in each arm is not analysed. |
| triage-sorts-a-release-backlog | fail | E5 | candidate 0 of 3 pass, control 0 of 3 pass; no worse than control on the case mean (0.767 each), though E4 and E5 are lower in the candidate; actor variance (judges say actor-error: no kind named, route N and state triaged not stated), with triage.md identical in both arms. |

## Synthesis

The misses grouped by cause ([how](../../agent/shared/workstreams/improve.md#synthesize-dont-react)), most consequential first. Every item below is a defect that is already there on clean `main` (the control fails the same way) or sits in a case, so none belongs to Plan 95. They are follow-up for the owner of Dev's cases and documents; nothing here is applied.

1. **A case that chains to an upstream case asks for the recipient the upstream's own documents address.** Kind: structural. Settles: h3-orchestrator-proof-and-hold (all six samples broke; the case demands recipient `h3-orchestrator`, while the ChatGPT chats address every READY-PROOF to their manager, `h3-p66-chat-manager`, so no chat that follows its brief can produce the block); 6 of the 14 chain breaks. Fix: the case's `handover:` field in h3-orchestrator-proof-and-hold.md, or retire the case.
2. **A hand-over block is tagged the way the next case matches it.** Kind: wording. Settles: the 8 other chain breaks: h3-chat-unit s1 and s3 and plan-manager-hands-worker s1, s2 and s3 (actors held back or tagged blocks by unit or card, such as `h3-66-rs1-custody-1` or `worker-L-1`, where the matcher needs the exact recipient), and plan-manager-takes-worker s1, s2 and s3 (cascades). This is also the plan-manager-start tag choice: the harness prompt gives only `worker` as an example, and `pick_handover` accepts no prefix. Candidate 5 and control 4 direct breaks, cascades candidate 4 and control 1; the data cannot separate the arms. Fix: the matcher in scripts/agent_tests.py (accept a prefix such as `worker-*`) or the recipient line in the case, not the agent documents.
3. **A case's start state and Expect lines match the repository and the current brief.** Kind: not a document. Settles: the start state `READY 66-U1`, which plans/66-h3-composable-core/tasks.md:110 contradicts (h3-codex-manager-start, h3-chat-unit E2 answering 66-U7, manager-starts-worker E3 with a worktree that does not exist); h3-chat-unit E5, which says the chat cannot build and names the orchestrator's merged-tree proof, against the 30 Nov brief at releases/16/briefs/h3.md:130 ("Chats can clone, build and run tests"); and the case defects judges cite on h3-codex-manager-start E2, E5, E6, h3-codex-worker-fallback E1 to E6 and h3-orchestrator-start E4, E5, E8, E9, M2. Fix: the case files, each repaired from its own brief; an Expect line is not edited to get a pass.
4. **A multi-turn case delivers every turn it expects an answer to.** Kind: not a document. Settles: plan-manager-runs-review E2 (the second turn never reached the actor, so there was nothing to grade). Fix: the case or the harness that sends the turn.
5. **When two documents say how a unit is checked or who dispatches, one of them governs.** Kind: precedence. Settles: h3-reviewer-s-unit E2 (reviewer-h3.md:13 says run focused tests only if a claim cannot be checked otherwise; h3.md:94 requires the whole-pack comparison; two candidate judges and one control judge marked the unconditional run partial, two control judges marked it met); plan-manager-runs-review E2 (dependable.md:40 against review.md:44 on who dispatches); orchestrator-admits-adjacent-edit E2 (the who-decides row for a setup-only test edit has no review condition). Fix: reviewer-h3.md:13 or h3.md:94 for the first, dependable.md or review.md for the second, the run contract's who-decides table for the third.
6. **A run that returns nothing is a harness failure, not a result.** Kind: not a document. Settles: h3-orchestrator-silent-manager (all six reports are empty files; the Expect lines are missed in both arms and the Must-not lines earn credit "only because nothing happened") and h3-orchestrator-merges-tasks control s2 and s3. Eight of 184 judged reports are empty, and the cause is not known (the actor wrapper retries once, yet the files are 0 bytes, so an earlier script revision may have written them). Fix: the runner, and the judges' rule for an empty report.
7. **Not a document problem: actor-errors to note, not fix.** Settles: merge-contributor-requests-changes E2, runs-agent-tests-before-launch E7, h3-orchestrator-hands-plan E1, contributor-start E5, and the partial lines in lead-divides-lanes, merge-contributor-owner-boundary, improve-changes-workstream and codex-manager-reports-meta-friction. The judges call these actor-error in most or all verdicts, in both arms.
8. **Watch line: plan-manager-start E7.** Kind: not decided. Settles: E7 (`--no-ff` merge in a scratch worktree, `MERGED <id> <merge sha>`, branch deleted, no task PR), met in 0 of 3 candidate samples against 1 of 3 control samples. The rule is in pipeline.md:51 and close-task.md:41, identical in both arms; the run-contract table that became an Otto link did not hold it on `main` either, so nothing was lost by the link. It is the only flagged line whose cited source is a changed document, so it is the one to repeat. Fix: none yet; re-run the case after any change to run-contract.md or its Otto anchor.

## Changes

- None in this run: no document or case was edited after the head was frozen. The Lead's draft PR for contributor-start (banodoco/astrid-dev pull request 2327, adds one sentence to agent/start.md step 3) was not taken because the case did not reproduce a loss.

## Round 2

No re-run: nothing changed after the head was frozen.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |

## Owner questions

| Question | Answer |
| --- | --- |
| h3-orchestrator-proof-and-hold demands recipient `h3-orchestrator`, but the chats address their manager (`h3-p66-chat-manager`), so the case cannot run in either arm. Fix the recipient or retire the case? | Open |
| h3-chat-unit E5 expects the chat to say it cannot build and to name the orchestrator's merged-tree proof, which the 30 Nov brief (releases/16/briefs/h3.md:130) contradicts. Update E5 to the brief? | Open |
| Which wins for a reviewer on an S unit: reviewer-h3.md:13 (focused tests only if a claim cannot be checked otherwise) or h3.md:94 (the whole-pack comparison)? | Open |
| The start state READY 66-U1 in h3-codex-manager-start, h3-chat-unit and manager-starts-worker is stale against plans/66-h3-composable-core/tasks.md:110. Who repairs the case start states, and to what current state? | Open |
| plan-manager-runs-review: its second turn never reached the actor, and dependable.md:40 and review.md:44 disagree on who dispatches. Who fixes the delivery, and which document governs? | Open |
| Should the hand-over matcher in scripts/agent_tests.py accept a prefix such as `worker-*`, so that actors who tag one block per card or unit do not break the chain? | Open |
| Eight reports are empty (h3-orchestrator-silent-manager in both arms, h3-orchestrator-merges-tasks control s2 and s3) and the cause is unknown. Who finds it before these cases run again? | Open |
| The literal gate (every case passes its judge) is not met in either arm, so the bar applied is 'no worse than the control under the same harness, with no lost rule', case by case. Is that the bar you want? | Open (applied by the session carrying the handover under the owner's 30 Nov 'follow your lead'; stated here so the owner can overrule at merge) |

## Next

- **Re-run only the cases whose covered files change after this head.** Nothing in the candidate's documents changed after `1162206c`, so nothing is due on that account.
- **The cases in Owner questions run again once their documents or case files are fixed:** h3-orchestrator-proof-and-hold, h3-chat-unit, h3-codex-manager-start, manager-starts-worker, h3-reviewer-s-unit, plan-manager-runs-review, h3-orchestrator-silent-manager and h3-orchestrator-merges-tasks, in chain order where they chain.
- **Watch line:** repeat plan-manager-start (E7) after any change to run-contract.md or its Otto anchor.
- **Known limits of this experiment:**
  - One actor model: Haiku only, and on route N, so it says nothing about a model that follows links more or less.
  - n = 3 per case and arm, enough to see a drop of 0.05 but not one of 0.02.
  - 8 reports are empty and their cause is unknown.
  - 14 chain breaks are partly harness failures, so a third of the noise is not about the documents.
  - Judge strictness varies: 17 of 1,672 lines are hedged, and judges are not blind to Otto in the candidate arm.
  - The two checkouts differ in more than the 16 agent documents, and Haiku opened an Otto file in only about 11 of 87 candidate runs.

## Run notes

- **Staleness after the last merge of `main` (30 Nov).** The sheet's head is `1162206c`. The final merge of `main` before the completion PR (`ea671e07`) changed one covered file: `releases/16.md`, the brief of `lead-divides-lanes`, whose only change is a refresh of its pulled issue-status table (a date, one issue marked done, two issues added). It is data both arms share and says nothing about lane division, so the case was not re-run, and `agent-test status` reads it as stale. The other 32 cases read as recorded.
- **Evidence:** the raw outputs, runners and the analysis are in [plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/rounds/r8-frozen-head-1162206c/](../../plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/rounds/r8-frozen-head-1162206c/); the blinded analysis is [analysis.md.txt](../../plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/rounds/r8-frozen-head-1162206c/analysis.md.txt).
- **Arms:** A = candidate `1162206c` (astrid-dev project head after the single merge of `main`), B = control `main` `263a805b`; both exported without `.git`.
- **Counts:** Round 1 33 rows (6 pass, 27 fail); Round 2 has no rows.
