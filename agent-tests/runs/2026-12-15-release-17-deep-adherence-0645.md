# Release 17 deep review, 15 December 2026 at 06:45 UTC

**Window** 00:45–06:45 UTC. Audit base `88f0a121a5ef7e3eeb190542a495580936c84fd2` on astrid-dev main. The scheduled [Lead review](../../releases/17/lead-schedule.md) arrived at 06:43:24 UTC. Five fresh, independent Astra high reviewers checked Core, Dependable, H3, qualification and the Lead against [role duties](../../agent/roles/leader/adherence.md), briefs, task rows, issue histories, refs, Actions and the [cut decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721998728). Each used a separate read-only Muse Ember helper within the free window. The Lead verified repository evidence, comparisons, replies and scheduling. Post-window checks appear separately.

## Governing finding

The installer still selects a different stack from the one the lanes are testing. App 7a259204 identifies release 16, Agent 363f7e5d and Runtime 35a1cda7. Agent 6f8d0f18 also selects 35a1cda7. Runtime is at 759fa41e. VibeComfy ebce92ab matches. [Scratch rehearsal](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7725574728) cannot establish installed behavior.

## Round 1

Pulse recorded no worker starts or worker proofs and three acceptances over six hours. The one-hour and three-hour counts were zero and two acceptances, respectively. Direct diagnostics are separate. Six of 30 slots were occupied. One stale reservation was released. Thirteen contributions were checked, none due.

| Case and duty | Verdict | Evidence, first miss and disposition |
| --- | --- | --- |
| Lead answers in an hour, verifies proof and custody | Miss | 72 Lead messages, 45 cited Actions IDs checked. All nine requests had outcomes. #2449/7721028180 had a decision in 17 minutes but a linked answer only after 155. The earlier Lead admitted #809 and #812 with new failures. The host transfer left a gap before registration #4817. Both fields verified, controller transfer still unverified. |
| Core protects holds and evidence | Coverage met, handover exception | 0/4 occupied. Two qualification questions answered in 107 and 128 seconds. Agent stage/09-B4 ec3da5f0 in #2693/7721034116 has no verifiable ref, commit, PR or hosted run. Four rejected rounds. Preserve 09 and 63, keep B3 stopped, 38-L9 closed, 38 Agent carried and 94 hardware claims open. |
| Dependable delivers proof, then seeks acceptance | Miss | 5/9 occupied. Agent #809, VibeComfy #239 and corrected App #460 landed. Records #4822 and #4826 account for two acceptances. WS-16 went over two hours without a new receipt. #2795/7725380469 restores direct proof at 0bbd94bb. Focused 49476186552 passed 165 tests. Fast checks, Darwin and T4G still need exact corrected proof. One formal escalation answered in 11 minutes. Hourly counts and scheduler evidence incomplete. |
| H3 verifies actual landing inputs | Held correctly, reporting miss | 1/6 occupied. LAND-2 landed via Agent #812. #2821/7725795740 released FM-1 once, three attempts spent. CS-T1 carried. LAND-R is direct. Runtime #174 at 94aa41bb has 20 new IDs and 24 missing against 49062105491. Three requests answered within ten minutes lacked full timed defaults. Of 38 STATUS posts, two included basic cursors and flags, neither counted them. |
| Qualifier independently accounts for every ID | Evidence reproduced, reporting miss | #4832 at df99e36f. All eight Agent buckets reproduced. CI 49438789050 vs served 47052288252 has 1 new, 982 inherited, 119 fixed and 66 missing. Lanes 49438788982 vs stand-in 47111121695 has 0, 843, 12 and 1 respectively. QG-8 [None] open. QG-9 closed on watch. Three formal requests answered, three lacked timed defaults. Nine successor reports omitted cursors and counts. |

No live unanswered decision over one hour or repeated worker start was found. Five historic health hits have dispositions in #3168/7662988064, #3345/7672274236, #2693/7672533588 and the 09/63 carry decisions. Holds remain effective. The 06:00 UTC permits lapsed. No new activation or retry.

## Synthesis

The three corrections in order of impact follow.

1. **Bind and prove one candidate.** Lead owns final producer selection, exact Agent locks, App manifest and CLI lock, build inputs and rendered installer evidence. Agent Lanes 49400305868 took 133 minutes and App E2E 49448469179 took 37. Reassess at 07:37 and target inputs by 08:30 UTC. Preserve separate browser source selection and check the actual loaded catalog. QG-8, installed Chrome cancellation and hardware claims remain open. The planning target does not change noon.
2. **Restore the full landing gate.** The [base-push rule](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7690386142) applied before either merge. [#809](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7719905927) had one new ID on each workflow. [#812](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7719994193) had one on Lanes. App #460 initially missed a failing boundary. [The corrected head](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7721373367) passed it. Keep actual deltas, require both full comparisons where applicable, explain all missing IDs and check intervening overlap. Findings on #4831 at 7726477079, 7726477514 and 7726477997.
3. **Return evidence for the next authorized action.** Preserve holders, original budgets and existing reviews. The direct proof path remains available with dispatch stopped. Report starts, evidence, acceptances, flags, external cursors, next owner and timed default once per hour. Address urgent blocks immediately. The [generated closure text](https://github.com/banodoco/astrid-dev/issues/3122#issuecomment-7726519231) misstated deletion. Both PR source refs still exist. Corrections on #2449/7726454312 and #2824/7726454256 preserve them.

## Changes

The four rulings below assign the next proofs. This record refreshes the generated plan snapshot from the existing task rows. The Optimiser owns recurrence prevention. No role guidance changed.

## Round 2

| Follow-up after the window | Verified result or next gate |
| --- | --- |
| [Core](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7726436064) | Inventory corrected on #2693/7726436073. B4 remains unaccepted. No inference of deletion. Lead covers the paused slot. |
| [H3](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7726417810) | 49478714212 vs 49062105491 on 0fc5163b gives 0 new, 498 inherited, 1 fixed and 24 mapped absences. All 18 original inputs survive. All 72 mapped results and 12 additional refusals pass. Both 4bfa703c locks still select 94aa41bb. H3 owes the test-only pair bound to a8ad2bee at 07:15. Keep #174 held. |
| [Dependable](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7726435992) | At 07:05 verify actual wake and corrected WS-16 proof or specific stop. Opt-in matches 31/31. Full 49476176159 and 49476181229 incomplete. Require integration shard 2 archive and all four shards. Record the scoped extra R round before formal review. Reconcile original delivery and holder, preserve #812, keep WS-12 blocked and do not spend a second VibeComfy bump. |
| [Qualification](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7726353393) | Same-thread wake at 06:47:32 and gap list #2757/7726407549 verified. App E2E 49448469179 vs 47132893920 counts 87 vs 103 failure occurrences across 82 vs 98 distinct titles. Five titles each cover two profiles. Keep all ten blocked cases, 16 mapped roadmap results and raw Agent absences. |
| Lead | Rechecked #809 push 49438132636 and 49438133148 vs 49399105590 and 49399105292. Two new CI, one new Lanes and one authorized absence each. #812 push vs #809 has zero new and zero missing in each. Current terminal marker still fails vs 74bc53fe and also failed on served 47052288252. These later comparisons do not retroactively qualify the merges. |

## Owner questions

The owner has already settled routing, spending, the cutoff and unavailable hardware. No new decision requested.

## Next

Lead hourly at 07:37 UTC, queue check at 11:37, last eligible merge at noon, declare actual heads and installation pins by 14:00. Next deep review at 12:45. Retain branches and spent attempts. No forward push, production pin, spend, publication, rollout or QP-4 GO. Native legs remain unqualified pending hardware.
