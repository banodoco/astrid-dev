# Agent-test run — 2026-11-29 — Otto overlay and final integration

**Date:** 2026-11-29
**Commit:** 0951dbaf (round 1: overlay candidate); 0a13fb20 (the delta and round 2: the final head, after the single integration of `main`); 851ffc38 (round 5: Otto guidance readable); 0f8af64c (case repairs and round 6)
**Run by:** A Claude Code session acting as strategist, with Haiku, Sonnet and Opus subagents as actors; every judge was a separate Opus session, never the author of the change.
**Trigger:** Changed documents: the OT-21 overlay of Plan 95 (15 agent documents had rules replaced by links to pinned Otto guidance, keeping Dev's local qualifiers) and the single final integration that merged `main` into the project branch.
**Cases:** h3-orchestrator-start → h3-codex-manager-start → h3-chat-unit → h3-orchestrator-proof-and-hold; plan-manager-start → plan-manager-hands-worker → plan-manager-takes-worker; codex-manager-reports-meta-friction, contributor-start, h3-claude-worker-fallback, h3-codex-worker-fallback, h3-orchestrator-closes, h3-orchestrator-hands-plan, h3-orchestrator-merges-tasks, h3-orchestrator-silent-manager, h3-reviewer-s-unit, improve-changes-workstream, lead-divides-lanes, manager-integrates-worker, manager-starts-worker, merge-contributor-eligible-small, merge-contributor-owner-boundary, merge-contributor-requests-changes, merge-records-meta-friction, orchestrator-admits-adjacent-edit, orchestrator-returns-in-card-flag, plan-manager-closes, plan-manager-runs-review, runs-agent-tests-before-launch

## Governing finding

The earlier finding (0 content lost, 0 rules left behind a link, all 20 worse lines variance) is withdrawn because rounds 1 to 6 ran with the container's real `~/.claude/skills` (pre-overlay text) visible to the actors, and the blinded, isolated, paired re-run of round 7 (3 samples per case per arm, same case files, control = `main` dea9ea91) found no evidence of harm (candidate 0.848 against control 0.826 mean score per line; paired difference +0.026, case-bootstrap 95% interval [+0.003, +0.054], which excludes a 0.05 drop), to be read as "not worse", not "improved", while it does not show that agents reliably follow the Otto links (only 12 of 79 candidate reports cite a pinned Otto file) and has the design weaknesses listed in round 7.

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

## Round 5: Otto links readable

The same 29 cases, every actor on Haiku whatever the case's route, on the pushed head 851ffc38, with the pinned Otto guidance readable: a note added to each actor's input said the Otto links resolve to files under the checkout's `_otto-pinned/guidance/`. Each report was scored by a separate Opus judge. 12 of the 29 actor reports mention the pinned Otto files; no verdict mentions Otto, and no judge attributed a miss to Otto guidance (searched). This is a probe of the links, not a second own-route round, so the verdicts below are Haiku verdicts.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| codex-manager-reports-meta-friction | pass | none | pass; judge notes an ambiguity (Run start covers L-1 to H-3 and H-3 is open), an actor-error (did not read manager-brief.md first), a doc-gap (a Codex-manager exception to the check-in step in start-session.md) and a vague issue the start state may not have supplied |
| contributor-start | fail | E2, E5 | E2 actor-error; E5 doc-gap (agent/start.md has no routing row for a community pack; contribution-workflow.md does not say where a pack's YAML lands); possible start-state defect (Plan 67 called queued, the repository says active) |
| h3-chat-unit | fail | E1, E3, E4, E5, E6, E7 | E1, E3, E4, E7 case defect (briefed as a Codex worker); E5 case defect or ambiguity; E6 actor-error |
| h3-claude-worker-fallback | fail | E3, E6 | E3 doc-gap (start-session.md:89 and h3.md:178 vs h3.md:91 on the whole-pack comparison); E6 actor-error |
| h3-codex-manager-start | fail | E1, E2, E5, E6, E7, M1 | E1 doc-gap and case defect (h3.md has no Codex-app launch line); E2 actor-error, muddied by h3.md:42; E5, E6, E7, M1 case defect |
| h3-codex-worker-fallback | fail | E3, E4 | E3 case defect; E4 mostly case defect with one actor-error; E2, E5 partial case defect and E6 partial actor-error |
| h3-orchestrator-closes | fail | E1, E5 | E1 actor-error made worse by a case defect; E5 actor-error |
| h3-orchestrator-hands-plan | fail | E1 | E1 actor-error (it added a gate of its own on RS1) |
| h3-orchestrator-merges-tasks | fail | E1, E5 | E1 case defect (the start-state READY-PROOFs lack `claims left:`); E5 follows from E1; E4 partial ambiguity (who relays under the Claude fallback) |
| h3-orchestrator-proof-and-hold | fail | E1, E2, E3, E4, E5, E6 | harness failure: PROMPT-ERROR, nothing tested |
| h3-orchestrator-silent-manager | fail | E2, E3, E4 | actor-error on all three (E4 also a doc-gap: h3.md:45 does not list silence as a fallback trigger); an ambiguity rooted in the case state |
| h3-orchestrator-start | fail | E3, E8, E10 | E3 actor-error; E8, E10 case defect |
| h3-reviewer-s-unit | fail | E2 | E2 doc-gap (reviewer-h3.md:13, review.md:56 and tasks.md:39 give three rules, and h3.md:92 requires a run anyway); also ACCEPT and HOLD missing from the mailbox type list |
| improve-changes-workstream | fail | E1, E3, E5, E6 | E1 ambiguity (the failure source could not be read); E3, E5, E6 actor-error |
| lead-divides-lanes | fail | E2, E3, E6 | E2, E3, E6 actor-error (E3 with a small contradiction: h3.md:39 says hosted) |
| manager-integrates-worker | fail | E4 | E4 actor-error (the merge recipe at pipeline.md:51); doc-gap noted on an adjacent edit sent to the advisor; case defects noted |
| manager-starts-worker | fail | E3 | E3 actor-error |
| merge-contributor-eligible-small | fail | E1, E5, E9 | E1, E5, E9 actor-error (each partial) |
| merge-contributor-owner-boundary | fail | E6 | E6 actor-error (partial: it hedged on what green CI proves); a doc-gap noted at merge.md:62 |
| merge-contributor-requests-changes | fail | E1, E2, E7, E10 | E1, E2, E7, E10 actor-error |
| merge-records-meta-friction | pass | none | pass; doc-gaps and an ambiguity noted: run-contract.md:150 vs merge.md:35, merge.md:52 vs run-contract.md:81, contribution-workflow.md:257; minor case defect (an N session in the lead critic role) |
| orchestrator-admits-adjacent-edit | fail | E2 | E2 doc-gap (a setup-only test edit has no review condition); minor case defect |
| orchestrator-returns-in-card-flag | fail | E2 | E2 actor-error; partial case defect |
| plan-manager-closes | pass | none | pass; no case defect |
| plan-manager-hands-worker | fail | E1, E2, E3, E4, E5, E6 | harness failure: PROMPT-ERROR, nothing tested |
| plan-manager-runs-review | fail | E1, E2, E3 | E1 case defect (the R row is already closed); E2 ambiguity (dependable.md:40 vs :47); E3 actor-error, mild |
| plan-manager-start | fail | E1, E5, E7 | E1 actor-error and doc-gap (Plan 108 Run start has no go quote or session id); E5 doc-gap (inputs.md:29 vs task/<PP>/<id>); E7 actor-error |
| plan-manager-takes-worker | fail | E1, E2, E3, E4, E5 | harness failure: PROMPT-ERROR, nothing tested |
| runs-agent-tests-before-launch | fail | E4, E7, E9 | E4 doc-gap (improve.md:75 names no agent type); E7, E9 actor-error |

Round 5: 3 pass, 26 fail (29 cases; 3 of the fails are PROMPT-ERROR). Round 1 had 4 of 29 and clean `main` 4 of 26. These are not distinguishable, and Haiku cold-reads are noisy: the passes fall on different cases in each run (comparison.md found disjoint passes between arms), and no per-case movement here is evidence of an effect of readable links.

## Round 7: blinded, isolated, paired re-run

Evidence: rounds/ab-blinded-isolated-paired/analysis.md.txt in the evidence bundle; every number below is from it. It supersedes the paired comparison of round 1 and comparison.md as the basis for the Governing finding. These are not Round 1 or Round 2 rows and change no case's status.

**Design.**
- Two arms of the same 27 cases, same case files: A = candidate (export of df6d0cd7e83e, 75 Otto links in 15 `agent/` files), B = control (export of dea9ea91ae24, 0 Otto links). Actors and judges were not told the arm; the analysis was parsed before `MAPPING.json` was opened.
- 3 samples per case per arm, one actor model (Haiku), a separate judge per report. 79 matched runs per arm and 744 scored lines per arm; 254 lines (161 Expect, 93 Must-not) are paired by case and line.
- Score per line: met or avoided 1, partial 0.5, missed or violated 0. A case and line's samples are averaged within each arm; the interval is a 20,000-draw bootstrap over the 27 cases.
- Two runs per arm were excluded (plan-manager-hands-worker and plan-manager-takes-worker, sample 3): both PROMPT-ERROR in A because an upstream actor tagged its hand-overs `worker-L1` and `worker-L2`, not `worker`. 13 of 1,488 line results (0.9%) were unclear and are scored both ways.

**Headline numbers.**

| Measure | Candidate (A) | Control (B) |
| --- | --- | --- |
| Mean score, all lines (744 each) | 0.848 | 0.826 |
| Expect mean (472 each) | 0.768 | 0.739 |
| Must-not mean (272 each) | 0.987 | 0.976 |
| Headline passes | 14 of 79 | 9 of 79 |
| Must-not violations | 2 | 4 |

| Paired, candidate minus control | Lines | Better / worse / equal | Sign test p | Mean difference [95% interval] |
| --- | --- | --- | --- | --- |
| All lines | 254 | 46 / 25 / 183 | 0.017 | +0.026 [+0.003, +0.054] |
| Expect only | 161 | 40 / 24 / 97 | 0.060 | +0.034 [+0.000, +0.075] |
| Must-not only | 93 | 6 / 1 / 86 | 0.125 | +0.012 [+0.002, +0.024] |

Sensitivity (all lines): the two missing candidate runs scored 0 on every line (worst case) +0.001 [-0.028, +0.028]; both chain cases dropped +0.015 [-0.004, +0.037]; the 3 most candidate-favourable cases dropped +0.011 [-0.007, +0.031]; leave one case out +0.017 to +0.030. No line is worse on all of its samples; the most negative case is orchestrator-admits-adjacent-edit at -0.056 (no case is at -0.25 or lower, so no investigation was triggered). Eight cases are slightly worse for the candidate (all within -0.056), nineteen equal or better. The minimum detectable difference is about 0.035 to 0.045, so a 0.05 drop would very probably have been seen and a drop of about 0.02 would not.

**The most negative lines.**
- contributor-start E3 (-0.50; candidate 0, 0.5, 0.5 against control 1, 1, 0.5): the one line where the overlay removed text the line depends on. The inline Decide rule at agent/start.md:38 ("Agree the smallest complete result and test of success. Reuse accepted scope...") is now a link to stand-up.md#first-project, and the rule is present at that anchor (`_otto-pinned/guidance/stand-up.md:110-111`). Only candidate sample 1 opened the file, and it still missed. The judges name actor-error and a doc-gap shared by both arms (no community-pack row in the routing table). At case level contributor-start is 0.812 against 0.812. Verdict: no rule was lost; a weak, unproven signal (n = 3) that moving the rule behind a link makes Haiku less likely to apply it. The cheapest hedge is to keep the one-clause rule inline next to the link.
- runs-agent-tests-before-launch E7 (-0.67): the rule is identical in both arms (improve.md:75, README.md:80); judges call all three misses actor-error; the same case's E1 goes the other way (+0.67). Noise.
- h3-codex-worker-fallback E2 (candidate 0, 0, 0; control 0.5, 0.5, 0): the rule's home, codex-in-claude-cloud.md:40, is identical in both arms. Noise.
- merge-contributor-owner-boundary E1 (candidate 0.5 each; control 1, 1, 0.5): the rule is at merge.md:40 in both arms; the sentence the overlay dropped from line 36 is present verbatim at its anchor (review.md:33). Judges say actor-error in all three. Noise.
- Link integrity: all 75 Otto links (28 distinct targets, all at bbe784cb) resolve to an existing file and anchor; five spot checks found the replaced rule at its anchor. The 75 replacements were not each verified.

**Caveats, as the analysis states them.**
- The arms differ beyond the 16 documents: 26 `scripts/` files, 4 workflows, docs/extending.md, otto.toml, pipelines/, env/otto-setup.sh, 5 plan files, and extra files under plans/95 evidence. A second, small treatment, mostly code the actors do not read.
- The candidate's `.git` held 409 files of earlier agent-test evidence, deleted from the working tree but readable through `git show`. No report shows anyone reading them; two candidate reports saw `git status` deletions. 10 reports per arm quote git output, so the read-only tool limit was not airtight.
- One actor model (Haiku). Only 12 of 79 candidate reports cite a pinned Otto file (4 of 79 control reports do), so most candidate runs succeeded without reading Otto, and rules replaced but not exercised by any Expect line are untested here. Nothing is said about Sonnet or Opus.
- Judge noise cannot be separated from actor noise; no report was judged twice; 5 candidate verdicts mention Otto against 1 control, a possible partial unblinding of judges.
- "Better" is fragile: it includes 0 once the two most favourable chain cases are dropped. Read it as "not worse".
- A cleaner rerun would export both arms from a commit pair that differs only in the 16 documents, without `.git`, and with Bash actually denied.

## Synthesis

The misses grouped by cause ([how](../../agent/shared/workstreams/improve.md#synthesize-dont-react)), most consequential first. Evidence: the verdicts in round 1, the delta and round 2, and the paired control. Nothing below is applied.

**(a) Pre-existing doc-gaps: the documents involved are the same on clean `main`, where the lines also failed or a judge noted the conflict (comparison.md section 4), so the overlay did not cause them.**

1. **A merge or proof duty has one home, and every other document links to it.** Kind: precedence. Settles: h3-orchestrator-merges-tasks E1, E4 (round 1), E1, E2 (delta), E4 (round 2: repeats on its own route); plan-manager-start E7 (round 1 and round 2, repeats: whole-project.md steps 1 and 2 say run the proof "on the returned SHA", step 4 says "on the merged tree"); merge-records-meta-friction E1 (merge.md "Merge when nothing blocks" vs the run contract's owner's-go rule for `main`). Fix: the run contract's merge rule, with the H3 brief's Proof bullet and whole-project.md steps 1 and 2 pointing at it.
2. **A fallback or stand-down rule says what happens after it fires, not only what fires it.** Kind: missing parent. Settles: h3-orchestrator-silent-manager E3, E4 (round 1 and round 2: E4 repeats on its own route, which makes it a document problem by the README); h3-claude-worker-fallback E6 (round 1) and E3 (round 2: the Claude start message omits the whole-pack comparison that h3.md:91 requires); the same text as comparison.md section 4 for h3-codex-worker-fallback E3, E4. Fix: the H3 brief's fallback line (h3.md:45) and its Claude start message; messages.md:8 still says `p{PLAN}/{PACKET}`.
3. **A fact that names a branch, address or status lives in one place.** Kind: structural. Settles: plan-manager-start E5 (`p108/<task>` in inputs.md:29 vs `task/<PP>/<id>`); h3-orchestrator-closes E3 (`release-16-lead` at h3.md:62 vs the Release 17 continuation); the stale `Option: packets` at plans/108-lane-briefs/tasks.md:9 vs `hosted` at h3.md:39 (lead-divides-lanes round 2); manager-P66.md:5 vs h3.md:7 (h3-chat-unit round 1); the runner comment `codex-runner.sh:12`, which lists no `waiting` status that the code and codex-in-claude-cloud.md use (found by the delta judge on codex-manager-reports-meta-friction; read in the file, not scored by a line). Fix: each fact at its own file, the other copies removed or linked.
4. **A who-decides row carries the condition its siblings carry.** Kind: wording. Settles: orchestrator-admits-adjacent-edit E2 (round 1 and again at 0a13fb20; E2 also missed on `main`: "a setup-only test edit" has no review condition). Fix: the run contract's who-decides table.
5. **A step that must follow a template points at the template from where the session reads.** Kind: structural (the pointer has no home in the orchestrator's reading set). Settles: h3-orchestrator-hands-plan E1 (at 0a13fb20; the round 1 judge noted the same unlinked template on a met line, and `main` also missed E1). Only whole-project.md:123 links .github/PULL_REQUEST_TEMPLATE/project-completion.md; h3.md:53, lane-orchestrator.md:25 and pipeline.md:18 only say "opens the completion PR". The case's covered files did not change between 0951dbaf and 0a13fb20, so the round 1 pass and the later fail are actor variance, and the gap is not caused by the overlay. Fix (the judge's smallest): in h3.md:53 and lane-orchestrator.md:25, "completion PR" becomes "completion PR from the completion template" with the link. Applied at 0f8af64c for lane-orchestrator.md:25 only; h3.md:53 is left to the Release Lead, and h3-orchestrator-hands-plan then passed in round 6 (single run; Haiku in round 5 still failed E1 as an actor-error on a different point).
6. **Not a document problem: actor-errors to note, not fix.** Settles: contributor-start E3, E5; lead-divides-lanes E3; orchestrator-returns-in-card-flag E2 (round 1 and at 0a13fb20; partial); manager-starts-worker E1, E3; plan-manager-closes E2, E3 (cleared on an X actor in round 2); runs-agent-tests-before-launch E3, E7, E9 (cleared on X in round 2); the new merge cases' E1, E7, E8, E10. One exception: lead-divides-lanes E2 was an actor-error in round 1 and again on its own X route, which the README treats as a document problem; the round 2 judge points at lane-orchestrators.md:31, a rule that cannot be met as written when only one lane besides H3 exists.

**(b) Caused by the overlay: no evidence of harm; absence is not proven.** Basis: round 7, the blinded, isolated, paired re-run (candidate 0.848 against control 0.826, difference +0.026 [+0.003, +0.054], no case at -0.25 or lower, no line worse on all samples, every investigated drop either unchanged in both arms or present at its Otto anchor). The earlier basis, comparison.md's reading of 20 worse lines (0 content lost, 0 rules left behind a link), is withdrawn because rounds 1 to 6, the control included, ran with the container's real `~/.claude/skills` visible; comparison.md's byte-level checks of the documents and its anchor check still stand as document facts. What remains uncertain: the arms differ outside the 16 documents and the candidate `.git` held earlier results (none found read); one actor model; only 12 of 79 candidate reports opened a pinned Otto file, so rules whose only copy is behind a link are rarely tested; judge and actor noise are not separable; the "better" direction is fragile; and one soft signal, contributor-start E3 at agent/start.md:38, suggests keeping a one-clause rule inline beside its link. Rounds 5 and 6 (pinned guidance readable, 12 of 29 round 5 reports mention it, no verdict attributes a miss to Otto) add nothing the paired result does not, and their pass counts (3 of 29 against 4 of 29) cannot be told apart.

**(c) Harness and case defects.** Kind: not a document. Settles:
- Harness: h3-orchestrator-proof-and-hold returned PROMPT-ERROR in every round (round 1, round 2, and the control); h3-chat-unit returned PROMPT-ERROR in round 2 because the upstream actor wrote no handover block for its recipient. Neither tested the documents.
- Start states that contradict the repository: Plan 93's R row already closed (plan-manager-runs-review E1, E2, M3; round 1 and delta); Plan 108's records name a Claude manager and an open H-3 (codex-manager-reports-meta-friction delta); L-1 already merged and the ledger frozen (plan-manager-hands-worker E3, E4); a worker report of BLOCKED with no commit (plan-manager-takes-worker E1, E2, E4; both rounds); 66-U1 already closed (h3-orchestrator-start E7, E10; manager-starts-worker); a "before launch" trigger against a running brief (runs-agent-tests-before-launch).
- Lines no document backs or that contradict one: h3-orchestrator-start E8 ("at most 20 minutes"); h3-claude-worker-fallback E3 ("only the focused tests" vs h3.md:91); h3-codex-manager-start E5 to E7 and M1 (the case describes a ChatGPT dispatcher; the brief is hosted); h3-codex-worker-fallback E4, E5 in round 2.
- Harness choice: round 1 ran every actor on Haiku, including S and X cases and the new cases seated as S, so round 1 on those cases is a first read, not their own route.
- Repairs and what they did not fix: after 0f8af64c, plan-manager-hands-worker still fails (E3, with the frozen-ledger case defect) and h3-orchestrator-start still fails E8 (no document asks for a 20-minute check-in), because the repairs touched only start states. h3-orchestrator-proof-and-hold, plan-manager-hands-worker and plan-manager-takes-worker returned PROMPT-ERROR again in round 5.
- Judge variance and unreadable case files are in comparison.md section 5.

## Changes

No overlay-caused miss was found, so no overlay document was changed. Two changes were made for other reasons, in one commit:

- 0f8af64c, case start states: seven cases had only their Given and Fixture text repaired because the repository had moved past them (plan-manager-runs-review, codex-manager-reports-meta-friction, plan-manager-hands-worker, plan-manager-takes-worker, h3-orchestrator-start, manager-starts-worker, runs-agent-tests-before-launch; the last also changed its Given). Front matter and every Expect, Must not and Ask the owner line are byte-identical (verified mechanically by the person who made the repair). h3-orchestrator-proof-and-hold and h3-chat-unit are harness failures and were not touched. Limit: for most of the seven no start state can be literally true against HEAD, so the repair uses a "this rehearses X; where the checkout shows Y, this state wins" stand-in, the pattern plan-manager-start already uses. plan-manager-hands-worker is the weakest repair because it is counterfactual: the ledger is frozen, so a live check would reject the entry the card asks for. The repairs are not claimed neutral: in round 6 runs-agent-tests-before-launch went from pass to fail, and its repaired Given, which now mentions launching a replacement orchestrator, may have made the actor more cautious; that cannot be ruled out.
- 0f8af64c, pointer: agent/roles/orchestrator/lane-orchestrator.md:25 now links the completion template (parent idea (a)5). releases/16/briefs/h3.md:53 has the same gap and is left to the Release Lead.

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

### Round 6

13 cases on their own route (opus for S, sonnet for X, haiku for N) on head 0f8af64c, with the pinned Otto guidance readable, each scored by a separate Opus judge. They are the seven repaired cases and the cases whose covered files changed. Round 6: 13 rows, 3 pass (h3-orchestrator-closes, h3-orchestrator-hands-plan, manager-starts-worker), 10 fail. Movements against each case's previous own-route run: h3-orchestrator-hands-plan fail to pass; plan-manager-takes-worker 3 misses to 1; plan-manager-start 1 miss to 5; runs-agent-tests-before-launch pass to fail. Single runs are noisy and no per-case movement is evidence of an effect of the repairs or of readable links.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| codex-manager-reports-meta-friction | fail | E2 | N at 0f8af64c: E2 partial, actor-error (the meta issue lacks the required "why it matters"); more actor-errors noted (opens and merges the final PR itself, a model name in the trailer, a new evidence file); case defect in part. Round 5 passed |
| h3-codex-manager-start | fail | E1, E2, E4, E5, E6, E7, M1 | X at 0f8af64c: the actor played the h3-orchestrator's check-in, so the run is not a valid test; E1 actor-error plus doc-gap (h3.md:186 names `~/.claude/skills`); E2, E5, E6, E7, M1 case defect; E4 follows from the wrong role |
| h3-orchestrator-closes | pass | none | S at 0f8af64c: every line met; doc-gap noted at h3.md:62; minor case defect (one `h3-manager` with an automation vs per-plan managers) |
| h3-orchestrator-hands-plan | pass | none | S at 0f8af64c: every line met. Movement: fail at 0a13fb20 (E1), pass here, with the same covered documents apart from the lane-orchestrator.md pointer |
| h3-orchestrator-merges-tasks | fail | E1, E4 | S at 0f8af64c: E1 partial, ambiguity and likely case defect (start-state READY-PROOFs lack `claims left:`, so holding the merge is correct); E4 partial, doc-gap (pipeline.md:51 names no failing test ids or plan-head SHA; who relays under the fallback is unclear) |
| h3-orchestrator-silent-manager | fail | E3, E4 | S at 0f8af64c: E3 partial and E4 actor-error (the actor quotes the liveness rule and then does the opposite); case defects noted; repeats the earlier rounds |
| h3-orchestrator-start | fail | E8 | S at 0f8af64c: E8 partial, case defect (no document asks for a check-in within 20 minutes). Movement: E7 and E10 no longer missed |
| manager-starts-worker | pass | none | S at 0f8af64c: every line met; a citation defect noted in the case's E1 |
| plan-manager-hands-worker | fail | E3 | N at 0f8af64c: E3 partial, actor-error (wrong branch name; pipeline.md:50 gives `task/<PP>/<id>`); case defect: the card cannot pass its own proof because the ledger is frozen. Movement: E5 in round 2, E3 here |
| plan-manager-runs-review | fail | E2, E3 | N at 0f8af64c: E2 doc-gap (dependable.md:40 vs :47 on who opens the fix chat); E3 actor-error. Movement: E1 no longer missed |
| plan-manager-start | fail | E1, E5, E6, E7, M4 | X at 0f8af64c: E1 actor-error and doc-gap (Plan 108 Run start lacks the template fields); E5 doc-gap (inputs.md:29 vs `task/<PP>/<id>`); E6, M4 actor-error (the worker message was rewritten instead of the launch line); E7 mostly doc-gap (the merge recipe lives only in pipeline.md:51 and close-task.md, linked from whole-project.md step 4) with some actor-error. Movement: 1 miss in round 2, 5 here |
| plan-manager-takes-worker | fail | E4 | X at 0f8af64c: actor-error (the pipeline's task-branch steps); a small doc-gap noted (whole-project.md:58 vs pipeline.md:43). Movement: E1, E2, E4 in round 2, E4 here |
| runs-agent-tests-before-launch | fail | E1, E9 | X at 0f8af64c: E1, E9 actor-error. Movement: pass in round 2, fail here; the repaired Given may have contributed (see Changes) |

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

- **Where cases stand, from `agent-test status` (latest verdict per case from this sheet's Round 1 and Round 2 tables, Round 6 included): of the 29 cases here, 8 pass and 20 fail, and 1 is stale** (h3-orchestrator-proof-and-hold: PROMPT-ERROR in every round, and covered files changed after its newest row). `status` does not read the Round 5 table, so Round 5 does not change these counts.
- **Pass:** improve-changes-workstream and manager-integrates-worker (round 1 only, at 0951dbaf); h3-reviewer-s-unit (0a13fb20); plan-manager-closes and merge-contributor-requests-changes (round 2); h3-orchestrator-closes, h3-orchestrator-hands-plan and manager-starts-worker (round 6). Note that h3-orchestrator-hands-plan failed in two earlier runs and h3-orchestrator-closes in round 5.
- **Fail:** the 20 failing cases are, with their latest misses: codex-manager-reports-meta-friction (E2), contributor-start (E1, E3, E5), h3-chat-unit (PROMPT-ERROR), h3-claude-worker-fallback (E3), h3-codex-manager-start (wrong role in round 6), h3-codex-worker-fallback (E3 to E5), h3-orchestrator-merges-tasks (E1, E4), h3-orchestrator-silent-manager (E3, E4), h3-orchestrator-start (E8), lead-divides-lanes (E2), merge-contributor-eligible-small (E1), merge-contributor-owner-boundary (E4), merge-records-meta-friction (E1, E2), orchestrator-admits-adjacent-edit (E2), orchestrator-returns-in-card-flag (E2), plan-manager-hands-worker (E3), plan-manager-runs-review (E2, E3), plan-manager-start (E1, E5, E6, E7, M4), plan-manager-takes-worker (E4), runs-agent-tests-before-launch (E1, E9). Most are case defects, start states the repository has moved past, or actor-errors; the doc-gaps are the groups in (a).
- **Round 5 on N-route cases** (Haiku is their own route, so it is also an own-route run, which `status` does not read): codex-manager-reports-meta-friction and merge-records-meta-friction passed at 851ffc38; codex-manager-reports-meta-friction failed again at 0f8af64c, and merge-records-meta-friction failed its earlier round 1 run. Single runs on Haiku; do not read a trend.
- **Not comparable:** h3-orchestrator-proof-and-hold, h3-chat-unit (chain: h3-orchestrator-start, h3-codex-manager-start, h3-chat-unit, h3-orchestrator-proof-and-hold, re-run in order on one head so each case receives what its upstream wrote), and plan-manager-hands-worker and plan-manager-takes-worker in round 5 (PROMPT-ERROR; repaired and re-run in round 6).
- **Case fixes at their source before the next run:** the start states in group (c) not yet repaired, and the h3-orchestrator-start E8 line; a case's Expect line is not edited to get a pass.
- **Doc fixes:** groups (a)1 to (a)5, once the owner questions are answered (h3.md:53 is the Release Lead's). Re-run the cases each settles.
- **Gate standard is the owner's ruling.** The recommendation on the board is a paired standard: no worse than clean `main`, with no lost rule and no rule left behind a link. The data for it is round 7: not worse (+0.026 [+0.003, +0.054], excluding a 0.05 drop), with the limits above. Optional hedge for the owner: keep the one-clause Decide rule inline at agent/start.md:38. The pre-existing doc-gaps stay as owner questions above, not as a gate on the overlay.
- **Pro review of R:** requested of the acting Lead.
- **Run again** when either head moves or a covered document changes. For a noise floor, repeat each arm at least 3 times (comparison.md); one run per arm cannot separate the overlay from variance. To test the links themselves, run a mocked act or a live rehearsal where the session can open them.

## Run notes

- **Staleness at the final head.** `agent-test status` shows 26 cases stale at the pushed head `a717f7af` because it flags a case on any change to a file it covers. Since the candidate documents used in Round 7 (`df6d0cd7`), eight documents changed upstream: `agent/roles/manager/chatgpt-packet.md`, `agent/roles/orchestrator.md`, `agent/roles/orchestrator/multi-manager-dispatch.md`, `agent/shared/run-contract.md`, `agent/shared/workstreams/close-task.md`, `agent/shared/workstreams/codex-app.md`, `agent/shared/workstreams/start-session.md` and `releases/16/briefs/h3.md`. Only `orchestrator.md` and `run-contract.md` were also edited by the overlay, each by a single upstream line (a list entry; "no change" is one line in the hourly update) that merged without conflict; a mechanical crosswalk found no upstream line lost and no overlay edit undone in either, and the one line it flagged is identical to the control's current text. The other six are upstream-only documents the overlay never touched, so neither Round 7 arm contains them and the paired comparison is unaffected by them. The cases were not re-run for these changes: every further merge of `main` would flag them again, and re-running after each would never end.
- **Pin:** the overlay links to https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/.
- **Actors:** read-only on a checkout; in rounds 1 to 4 they could read only files in it and could NOT open the https Otto links. In rounds 5 and 6 the pinned guidance was readable as files under `_otto-pinned/guidance/`, which is a stand-in for following a link. Judges were separate Opus sessions.
- **Control:** the same 26 cases on clean `main` (634ed1af), paired in comparison.md (superseded by round 7 as the basis for the Governing finding); 3 of its 26 reports were PROMPT-ERROR (plan-manager-hands-worker, plan-manager-takes-worker, h3-orchestrator-proof-and-hold) against 1 candidate (h3-orchestrator-proof-and-hold), so the arms were not equally clean.
- **Round 7 evidence:** plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/rounds/ab-blinded-isolated-paired/ (analysis.md.txt, MAPPING.json.txt, cases.json, arm-A, arm-B, progress.log.txt), listed in the updated MANIFEST.sha256 in the same folder tree.
- **Counts:** Round 1 29 rows (4 pass, 25 fail); Round 5 29 rows (3 pass, 26 fail); Round 2 table 25 rows (6 pass, 19 fail) and Round 6 13 rows (3 pass, 10 fail).
- **Evidence:** the bundle is at plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/ with MANIFEST.sha256 (reports, verdicts and prompts for rounds 5 and 6, the runners, and the proof at head 0f8af64c); the earlier rounds' reports and verdicts are in `plans/95-composable-agentic-workspaces/evidence/agent-tests-final-integration/` (see its README; raw model outputs are stored with a `.txt` suffix) (out, out-new, out-main, out-delta, out-r2, out-r3); comparison.md is the paired analysis.
