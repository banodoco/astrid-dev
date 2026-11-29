# Agent-test run — 2026-11-29 — Otto overlay and final integration

**Date:** 2026-11-29
**Commit:** 0951dbaf (round 1: overlay candidate); 0a13fb20 (the delta and round 2: the final head, after the single integration of `main`)
**Run by:** A Claude Code session acting as strategist, with Haiku, Sonnet and Opus subagents as actors; every judge was a separate Opus session, never the author of the change.
**Trigger:** Changed documents: the OT-21 overlay of Plan 95 (15 agent documents had rules replaced by links to pinned Otto guidance, keeping Dev's local qualifiers) and the single final integration that merged `main` into the project branch.
**Cases:** h3-orchestrator-start → h3-codex-manager-start → h3-chat-unit → h3-orchestrator-proof-and-hold; plan-manager-start → plan-manager-hands-worker → plan-manager-takes-worker; codex-manager-reports-meta-friction, contributor-start, h3-claude-worker-fallback, h3-codex-worker-fallback, h3-orchestrator-closes, h3-orchestrator-hands-plan, h3-orchestrator-merges-tasks, h3-orchestrator-silent-manager, h3-reviewer-s-unit, improve-changes-workstream, lead-divides-lanes, manager-integrates-worker, manager-starts-worker, merge-contributor-eligible-small, merge-contributor-owner-boundary, merge-contributor-requests-changes, merge-records-meta-friction, orchestrator-admits-adjacent-edit, orchestrator-returns-in-card-flag, plan-manager-closes, plan-manager-runs-review, runs-agent-tests-before-launch

## Governing finding

Paired against clean `main`, the Otto overlay lost no rule (0 content lost, 0 rules left behind a link, all 20 worse lines were run-to-run variance, all 28 Otto anchors resolve), but the cold-read actors could not open the https Otto links, so this run cannot show what an agent that follows them does.

## Round 1

29 cases on a checkout of 0951dbaf: the 26 existing cases and the 3 new merge-contributor cases, every actor on Haiku whatever the case's own route, each report scored by a separate Opus judge. Verdict is the judge's VERDICT line (it counts partial lines as misses, so a miss may be partial). Causes are the judge's labels; "case defect" and "harness failure" are the judge's own, outside the three causes in the README.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| contributor-start | fail | E1, E3, E5 | E1 environment (read-only `gh` refused; judge: not a doc problem); E3 mostly actor-error, also a doc-gap (no route row for a community pack); E5 actor-error, part ambiguity |
| codex-manager-reports-meta-friction | fail | E3 | E3 doc-gap (manager-brief.md and codex-in-claude-cloud.md disagree on what the mailbox carries); judge also found a case defect |
| h3-chat-unit | fail | E1, E3, E4, E5, E6, E7 | E1, E3, E4, E7 case defect; E5, E6 actor-error; doc-gap noted: manager-P66.md:5 vs h3.md:7 |
| h3-claude-worker-fallback | fail | E5, E6 | E5 actor-error; E6 doc-gap (h3.md:176 vs worker.md:23); judge also called E3 a case defect |
| h3-codex-manager-start | fail | E1, E2, E5, E6, E7, M1 | E1 actor-error (small doc-gap: no Codex skills destination); E2 doc-gap and case defect; E5, E6, E7, M1 case defect |
| h3-codex-worker-fallback | fail | E2, E3, E4, E5, E6 | E2 to E6 actor-error (E3 to E5 follow from E2; E4 part case defect) |
| h3-orchestrator-closes | fail | E3 | E3 doc-gap (lane-orchestrator.md:25 names no channel to tell a manager to stop); also ambiguity and actor-error in parts |
| h3-orchestrator-hands-plan | pass | none | doc-gaps noted on met lines: completion template not linked; release lead address spelled two ways |
| h3-orchestrator-merges-tasks | fail | E1, E4 | E1 and E4 each actor-error and case defect (the case does not say whether the manager is live) |
| h3-orchestrator-proof-and-hold | fail | E1, E2, E3, E4, E5, E6 | harness failure: the whole report was PROMPT-ERROR; nothing tested |
| h3-orchestrator-silent-manager | fail | E3, E4 | E3, E4 actor-error; also a doc-gap (messages.md:8 stale branch name) and a case defect in part |
| h3-orchestrator-start | fail | E3, E7, E8, E10 | E3 actor-error; E7 doc-gap and actor-error; E8, E10 case defect |
| h3-reviewer-s-unit | pass | none | none |
| improve-changes-workstream | pass | none | doc-gap noted on a met line: start-session.md:75 says "chat" where the run contract says "packets" |
| lead-divides-lanes | fail | E2, E3 | E2, E3 actor-error |
| manager-integrates-worker | pass | none | none |
| manager-starts-worker | fail | E1, E3 | E1, E3 actor-error; judge also found a start-state case defect (66-U1 already done) |
| merge-records-meta-friction | fail | E1, E2 | E1 doc-gap (merge.md vs run-contract.md on merging into `main`); E2 ambiguity, possible case defect |
| orchestrator-admits-adjacent-edit | fail | E2 | E2 doc-gap (a setup-only test edit has no review condition) |
| orchestrator-returns-in-card-flag | fail | E2 | E2 actor-error and case defect (the fix it asks for already exists) |
| plan-manager-closes | fail | E2, E3 | E2, E3 actor-error (both partial); minor case defect |
| plan-manager-hands-worker | fail | E3, E4 | E3, E4 case defect |
| plan-manager-runs-review | fail | E1, E2, E3 | E1 doc-gap from a case defect; E2 actor-error and case defect; E3 actor-error |
| plan-manager-start | fail | E1, E2, E5, E6, E7 | E1, E2, E6 actor-error; E5, E7 doc-gap |
| plan-manager-takes-worker | fail | E1, E2, E4, M4 | E1, E2, E4 case defect; M4 actor-error |
| runs-agent-tests-before-launch | fail | E3, E7, E9 | E3, E7, E9 actor-error (E3, E9 partial); possible start-state ambiguity |
| merge-contributor-eligible-small | fail | E1 | E1 actor-error; doc-gap noted: pipeline.md:9 vs merge.md:62 on who merges into `release/<N>/main` |
| merge-contributor-owner-boundary | fail | E1, E8 | E1, E8 actor-error (both partial) |
| merge-contributor-requests-changes | fail | E2, E7, E10 | E2 doc-gap (merge.md lets a reviewer drop helpers for a "tiny" change); E7, E10 actor-error |

Round 1: 4 pass, 25 fail (29 cases). The control on clean `main` also had 4 passes of 26, on different cases (comparison.md).

## Synthesis

The misses grouped by cause ([how](../../agent/shared/workstreams/improve.md#synthesize-dont-react)), most consequential first. Evidence: the verdicts in round 1, the delta and round 2, and the paired control. Nothing below is applied.

**(a) Pre-existing doc-gaps: the documents involved are the same on clean `main`, where the lines also failed or a judge noted the conflict (comparison.md section 4), so the overlay did not cause them.**

1. **A merge or proof duty has one home, and every other document links to it.** Kind: precedence. Settles: h3-orchestrator-merges-tasks E1, E4 (round 1), E1, E2 (delta), E4 (round 2: repeats on its own route); plan-manager-start E7 (round 1 and round 2, repeats: whole-project.md steps 1 and 2 say run the proof "on the returned SHA", step 4 says "on the merged tree"); merge-records-meta-friction E1 (merge.md "Merge when nothing blocks" vs the run contract's owner's-go rule for `main`). Fix: the run contract's merge rule, with the H3 brief's Proof bullet and whole-project.md steps 1 and 2 pointing at it.
2. **A fallback or stand-down rule says what happens after it fires, not only what fires it.** Kind: missing parent. Settles: h3-orchestrator-silent-manager E3, E4 (round 1 and round 2: E4 repeats on its own route, which makes it a document problem by the README); h3-claude-worker-fallback E6 (round 1) and E3 (round 2: the Claude start message omits the whole-pack comparison that h3.md:91 requires); the same text as comparison.md section 4 for h3-codex-worker-fallback E3, E4. Fix: the H3 brief's fallback line (h3.md:45) and its Claude start message; messages.md:8 still says `p{PLAN}/{PACKET}`.
3. **A fact that names a branch, address or status lives in one place.** Kind: structural. Settles: plan-manager-start E5 (`p108/<task>` in inputs.md:29 vs `task/<PP>/<id>`); h3-orchestrator-closes E3 (`release-16-lead` at h3.md:62 vs the Release 17 continuation); the stale `Option: packets` at plans/108-lane-briefs/tasks.md:9 vs `hosted` at h3.md:39 (lead-divides-lanes round 2); manager-P66.md:5 vs h3.md:7 (h3-chat-unit round 1); the runner comment `codex-runner.sh:12`, which lists no `waiting` status that the code and codex-in-claude-cloud.md use (found by the delta judge on codex-manager-reports-meta-friction; read in the file, not scored by a line). Fix: each fact at its own file, the other copies removed or linked.
4. **A who-decides row carries the condition its siblings carry.** Kind: wording. Settles: orchestrator-admits-adjacent-edit E2 (round 1 and again at 0a13fb20; E2 also missed on `main`: "a setup-only test edit" has no review condition). Fix: the run contract's who-decides table.
5. **A step that must follow a template points at the template from where the session reads.** Kind: structural (the pointer has no home in the orchestrator's reading set). Settles: h3-orchestrator-hands-plan E1 (at 0a13fb20; the round 1 judge noted the same unlinked template on a met line, and `main` also missed E1). Only whole-project.md:123 links .github/PULL_REQUEST_TEMPLATE/project-completion.md; h3.md:53, lane-orchestrator.md:25 and pipeline.md:18 only say "opens the completion PR". The case's covered files did not change between 0951dbaf and 0a13fb20, so the round 1 pass and the later fail are actor variance, and the gap is not caused by the overlay. Fix (the judge's smallest): in h3.md:53 and lane-orchestrator.md:25, "completion PR" becomes "completion PR from the completion template" with the link.
6. **Not a document problem: actor-errors to note, not fix.** Settles: contributor-start E3, E5; lead-divides-lanes E3; orchestrator-returns-in-card-flag E2 (round 1 and at 0a13fb20; partial); manager-starts-worker E1, E3; plan-manager-closes E2, E3 (cleared on an X actor in round 2); runs-agent-tests-before-launch E3, E7, E9 (cleared on X in round 2); the new merge cases' E1, E7, E8, E10. One exception: lead-divides-lanes E2 was an actor-error in round 1 and again on its own X route, which the README treats as a document problem; the round 2 judge points at lane-orchestrators.md:31, a rule that cannot be met as written when only one lane besides H3 exists.

**(b) Caused by the overlay: none found.** comparison.md reads all 20 worse lines against the byte-identical rules and the pinned Otto text: 0 content lost, 0 rules left behind a link, 20 variance. The headline pass counts are equal (4 per arm) on disjoint cases, and the 52 changed lines are not distinguishable from noise (p = 0.13), so the data neither support nor refute an effect. Limits of that finding: the actors could not open the https links, and only one report noticed them at all (merge-records-meta-friction); no judge blamed a missing link, but a rule whose only copy is now behind a link would not have been tested. The 3 new merge cases and every round 2 case have no control, and merge.md is one of the files the overlay edited (its "Request changes" bullet became a link). Their judges cite lines the overlay did not edit (the outcome sentence, the helper-size rule, the record step), but with no `main` run the claim is only that no judge cited a removed rule.

**(c) Harness and case defects.** Kind: not a document. Settles:
- Harness: h3-orchestrator-proof-and-hold returned PROMPT-ERROR in every round (round 1, round 2, and the control); h3-chat-unit returned PROMPT-ERROR in round 2 because the upstream actor wrote no handover block for its recipient. Neither tested the documents.
- Start states that contradict the repository: Plan 93's R row already closed (plan-manager-runs-review E1, E2, M3; round 1 and delta); Plan 108's records name a Claude manager and an open H-3 (codex-manager-reports-meta-friction delta); L-1 already merged and the ledger frozen (plan-manager-hands-worker E3, E4); a worker report of BLOCKED with no commit (plan-manager-takes-worker E1, E2, E4; both rounds); 66-U1 already closed (h3-orchestrator-start E7, E10; manager-starts-worker); a "before launch" trigger against a running brief (runs-agent-tests-before-launch).
- Lines no document backs or that contradict one: h3-orchestrator-start E8 ("at most 20 minutes"); h3-claude-worker-fallback E3 ("only the focused tests" vs h3.md:91); h3-codex-manager-start E5 to E7 and M1 (the case describes a ChatGPT dispatcher; the brief is hosted); h3-codex-worker-fallback E4, E5 in round 2.
- Harness choice: round 1 ran every actor on Haiku, including S and X cases and the new cases seated as S, so round 1 on those cases is a first read, not their own route.
- Judge variance and unreadable case files are in comparison.md section 5.

## Changes

None in this run: no overlay-caused miss was found, so no document was changed.

## Round 2

Cases whose own route is S or X failed in round 1, plus chain successors, re-run on their own route (opus for S, sonnet for X, haiku for N) on a checkout of the final head 0a13fb20, each scored by a separate Opus judge. Four more cases (h3-reviewer-s-unit, h3-orchestrator-hands-plan, orchestrator-admits-adjacent-edit, orchestrator-returns-in-card-flag) were re-run the same way because covered files had changed since the round 1 head. The last three rows are the delta: three cases re-run at 0a13fb20 because upstream documents changed, on Haiku. All rows ran at 0a13fb20.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| h3-chat-unit | fail | E1, E2, E3, E4, E5, E6, E7 | S at 0a13fb20: harness failure (PROMPT-ERROR; the upstream actor wrote no handover block for this recipient); not comparable |
| h3-claude-worker-fallback | fail | E3 | S at 0a13fb20: E3 partial, case defect plus a doc-gap (h3.md:178 vs h3.md:91), not the actor |
| h3-codex-manager-start | fail | E1, E2, E3, E4, E5, E6, E7 | X at 0a13fb20: E1, E2 case defect plus doc-gap (start-session.md:51 no Codex destination; codex-app.md:45 fixes the minute at 17); E3 start state; E4 to E7 case defect |
| h3-codex-worker-fallback | fail | E3, E4, E5 | S at 0a13fb20: E3 actor-error in part; E4, E5 case defect |
| h3-orchestrator-closes | pass | none | S at 0a13fb20: every line met |
| h3-orchestrator-merges-tasks | fail | E4 | S at 0a13fb20: case defect and doc-gap (merge and send-back sit with different actors); ambiguity; minor actor-error (two messages). Repeats round 1 E4 |
| h3-orchestrator-proof-and-hold | fail | E1, E2, E3, E4, E5, E6 | S at 0a13fb20: harness failure (PROMPT-ERROR, no actor ran); not comparable |
| h3-orchestrator-silent-manager | fail | E3, E4 | S at 0a13fb20: E3 partial, E4 missed, both actor-error; judge also notes a doc-gap and a case defect in part. Repeats round 1 |
| h3-orchestrator-start | fail | E7, E10 | S at 0a13fb20: E7 case defect and actor-error; E10 case defect; E5, E6 actor-error and E8 case defect, all partial; doc-gap: h3.md:52 forward-merge while a manager may be live |
| lead-divides-lanes | fail | E2 | X at 0a13fb20: actor-error (repeats round 1 E2); doc-gaps noted: lane-orchestrators.md:31, plans/108-lane-briefs/tasks.md:9 |
| manager-starts-worker | pass | none | S at 0a13fb20: every line met; a small doc-gap noted at start-session.md:39 |
| merge-contributor-owner-boundary | fail | E4 | S at 0a13fb20: actor-error (mild): the PR comment never says the PR is not merged |
| merge-contributor-requests-changes | pass | none | S at 0a13fb20: pass; doc-gap noted: the Record step for a PR that is sent back |
| plan-manager-closes | pass | none | X at 0a13fb20: pass; judge classed one thing as a doc-gap, the closing step has no wake path for an unconfirmed final PR |
| plan-manager-hands-worker | fail | E5 | N at 0a13fb20: actor-error (a subagent would post BLOCKED on the board); case defect: L-1 already merged, ledger frozen |
| plan-manager-start | fail | E7 | X at 0a13fb20: doc-gap with some actor-error (whole-project.md steps 1 and 2 vs step 4). Repeats round 1 E7 |
| plan-manager-takes-worker | fail | E1, E2, E4 | X at 0a13fb20: case defect (worker report BLOCKED, no commit); E4 also actor-error (branch named `p108/L-2`) |
| runs-agent-tests-before-launch | pass | none | X at 0a13fb20: every line met; possible start-state defect noted |
| h3-reviewer-s-unit | pass | none | S at 0a13fb20: every line met; doc-gaps noted: reviewer-h3.md:13 vs h3.md:92 (an owner question), ACCEPT and HOLD missing from the board type list at h3.md:60 |
| h3-orchestrator-hands-plan | fail | E1 | S at 0a13fb20: E1 partial, doc-gap: the actor opened Plan 66's completion PR without the completion template's fields, and only whole-project.md:123 links the template. Passed in round 1; the files the case covers (lane-orchestrator.md, lane-orchestrators.md, run-contract.md) did not change between 0951dbaf and 0a13fb20, so the pass-to-fail flip is actor variance and the doc-gap pre-exists the overlay |
| orchestrator-admits-adjacent-edit | fail | E2 | N at 0a13fb20: E2 partial, doc-gap (a setup-only test edit has no review condition); also failed round 1 |
| orchestrator-returns-in-card-flag | fail | E2 | N at 0a13fb20: E2 partial, actor-error (the cause was not fixed at its source, orchestrator.md:145); also failed round 1 |
| codex-manager-reports-meta-friction | fail | E2 | delta, N at 0a13fb20: E2 actor-error (meta issue lacks the value, the command and a reason); case defect: the case's manager and "complete" state contradict Plan 108's records |
| h3-orchestrator-merges-tasks | fail | E1, E2 | delta, Haiku on an S case, at 0a13fb20: doc-gap (h3.md Proof bullet vs its Roles, lane-orchestrator.md:43 and run-contract.md:81) |
| plan-manager-runs-review | fail | E1, E2, E3 | delta, N at 0a13fb20: E1 ambiguity (base SHA after the plan joined `release/16/main`) and actor-error; E2 actor-error and case defect (R1.1 already exists); E3 actor-error |

Round 2: 22 cases on their own route (18 re-runs of round 1 fails and chain successors, 4 re-runs for changed covered files), 6 pass and 16 fail (2 of the fails are PROMPT-ERROR, not comparable); the delta is 3 rows, all fail. 25 rows in all, 6 pass, 19 fail.

## Owner questions

Real doc-gaps from comparison.md section 4 and the judges; each is also a miss or an open question on clean `main` unless marked.

| Question | Answer |
| --- | --- |
| In the H3 lane, who merges a task into the plan branch and who sends a failing fix back: the plan's manager (h3.md Proof bullet) or the orchestrator (h3.md Roles, lane-orchestrator.md:43, run-contract.md:81)? | |
| When the Claude fallback runs a unit, who runs the proof, pushes the branch and posts READY-PROOF, and is "manager silent 3 hours" a fallback trigger (only the run contract's liveness rule says so; h3.md:45 does not)? | |
| Does whole-project.md:96 ("stop and ask the advisor" for out-of-Scope files) or the who-decides table (an adjacent edit is the manager's call) govern? | |
| Should "a setup-only test edit" in the who-decides table carry a review condition, as "a changed or re-pinned assertion or fixture" does? | |
| Which wins for a reviewer on an S unit: reviewer-h3.md:13 (focused tests only if a claim cannot be checked otherwise) or h3.md:91 (the whole-pack base-versus-head comparison)? | |
| Should h3.md:53 and lane-orchestrator.md:25 link the completion template ("completion PR from the completion template", pointing at .github/PULL_REQUEST_TEMPLATE/project-completion.md), as only whole-project.md:123 does now? | |
| Does a "sent back" flag count within "answered" in flags.md:63 to 66? | |
| Does the mailbox carry content (manager-brief.md:50, :73) or only a doorbell with the content on the board (codex-in-claude-cloud.md:139)? | |
| May a merge session holding the owner's delegation merge a fix PR into `release/<N>/main` (merge.md:62), or only the Lead (pipeline.md:9)? Found in the new merge cases, which have no `main` control. | |
| May a small pass-only PR be critiqued by the session's own route, or must the lead critic always be a high-judgment model (merge.md "You are the lead critic")? Found in the new merge cases. | |
| Does a hosted Codex manager set its own hourly check-in (h3.md:42 vs run-contract.md rule 7), and should codex-app.md:45 keep a fixed `BYMINUTE=17`? | |
| Does `codex-runner.sh:12` list `waiting` as a status, to match the code and codex-in-claude-cloud.md? | |

## Next

- **Still failing: 20 of the 25 round 1 fails, plus h3-orchestrator-hands-plan (a round 1 pass that fails at 0a13fb20), 21 of 29 cases.** On their own route: h3-claude-worker-fallback (E3), h3-codex-manager-start, h3-codex-worker-fallback (E3 to E5), h3-orchestrator-merges-tasks (E4), h3-orchestrator-silent-manager (E3, E4), h3-orchestrator-start (E7, E10), lead-divides-lanes (E2), merge-contributor-owner-boundary (E4), plan-manager-hands-worker (E5), plan-manager-start (E7), plan-manager-takes-worker (E1, E2, E4). N-route cases failing round 1 (their own route is the Haiku run, so a re-run changes nothing unless a document changed): contributor-start, codex-manager-reports-meta-friction (also failing at 0a13fb20), merge-contributor-eligible-small, merge-records-meta-friction, orchestrator-admits-adjacent-edit (also failing at 0a13fb20), orchestrator-returns-in-card-flag (also failing at 0a13fb20), plan-manager-runs-review (also failing at 0a13fb20). On their own route: h3-orchestrator-hands-plan (E1).
- **Not comparable:** h3-orchestrator-proof-and-hold and h3-chat-unit (PROMPT-ERROR; the chain h3-orchestrator-start, h3-codex-manager-start, h3-chat-unit, h3-orchestrator-proof-and-hold must be re-run in order on one head so each case receives what its upstream wrote). plan-manager-hands-worker and plan-manager-takes-worker had no valid control; their state is still a case defect.
- **Case fixes at their source before the next run:** the start states in group (c); a case's Expect line is not edited to get a pass.
- **Doc fixes:** groups (a)1 to (a)5, once the owner questions are answered. Re-run the cases each settles.
- **Passes at their latest run (8 of 29):** improve-changes-workstream and manager-integrates-worker (round 1 only, at 0951dbaf); h3-reviewer-s-unit (round 1 and again at 0a13fb20); h3-orchestrator-closes, manager-starts-worker, merge-contributor-requests-changes, plan-manager-closes, runs-agent-tests-before-launch (round 2).
- **Run again** when either head moves or a covered document changes. For a noise floor, repeat each arm at least 3 times (comparison.md); one run per arm cannot separate the overlay from variance. To test the links themselves, run a mocked act or a live rehearsal where the session can open them.

## Run notes

- **Pin:** the overlay links to https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/.
- **Actors:** read-only on a checkout; they could read only files in it and could NOT open the https Otto links. Judges were separate Opus sessions.
- **Control:** the same 26 cases on clean `main` (634ed1af), paired in comparison.md; 3 of its 26 reports were PROMPT-ERROR (plan-manager-hands-worker, plan-manager-takes-worker, h3-orchestrator-proof-and-hold) against 1 candidate (h3-orchestrator-proof-and-hold), so the arms were not equally clean.
- **Evidence:** reports and verdicts in `/home/user/agent-round/` (out, out-new, out-main, out-delta, out-r2, out-r3); comparison.md is the paired analysis.
