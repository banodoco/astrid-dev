# Agent-test run — 2026-12-10 — Release 17 deep adherence addendum, 14:07 pointer

**Date:** 2026-12-10
**Commit:** `e6834061` (astrid-dev main). Evidence window 2026-12-10T04:05Z..17:32Z; actions through 17:38Z.
**Run by:** `release-17-lead`, OMP `omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174`
**Trigger:** scheduled Deep check-in, following the completed 24-hour audit in [2026-12-10-release-17-deep-adherence](2026-12-10-release-17-deep-adherence.md)
**Cases:** live Release 17 adherence delta; no new fixture case because no rule changed

## Governing finding

The proof and landing evidence checked is real, but accepted H3 work remains unclosed and several holders are stalled. The Lead also made three bad stopgap calls by treating reader labels as sufficient evidence; all three were withdrawn and no replacement implementation is authorized on those routes.

## Yardstick (step 1)

| Role | Must do | Must never | Limit |
| --- | --- | --- | --- |
| Lead | Answer asks hourly; run queue/health checks; keep truthful rows, flags and cursors; route each finding | Infer a dead holder or wrong venue from a reader label alone; order extra reviews | Lead hourly/:07; answers within 1 h |
| Orchestrator | Post cadence STATUS; accept or name the smallest next step; nudge at 2 h and replace at 3 h | Leave accepted work without its normal transition; start outside rows/capacity | Lane slots in `releases/17.md` |
| Deployer | Admit/resume mechanically; report quiet, acted-on and blockers; preserve exact routes | Judge proof, accept outside its brief, or start a duplicate holder | 30 min lane slots |
| Worker | Post early STATUS, then exact READY-PROOF/BLOCKED; preserve history and scope | Force-push, widen scope, or treat partial proof as completion | Three tries; liveness rule |
| Qualifier | Run through its named host and post exact candidate evidence | Fix plan code or imply a pass without evidence | Hourly |

## Round 1

### Sessions (step 2)

| Session | Met | Missed or broke | Cause |
| --- | --- | --- | --- |
| release-17-lead | Hourly/escalation reports, route and capacity rulings, PR queue action, owner host flags | Wrong US-PI reroute, RS1.8 replacement and EA-2f venue correction; all relied on incomplete reader evidence and were withdrawn (#2686/7594567149, #3162/7594631823, #3168/7594454286). A concurrent duplicate US-PI diagnosis ruling was consolidated to one pass at #2686/7594826812 | actor-error, repeated; existing liveness/STATUS rules sufficient |
| core orchestrator/deployer | ER-P1b comparative acceptance landed; current 17:11–17:13 STATUS; XC-4 released/replaced; US-PI failed iteration returned with exact evidence | XC-4 had no implementation/branch for about 10 h; US-PI's required reproduction still fails; US-PI worker reported one unauthorized self-force-with-lease | actor-error/host; one diagnosis pass governed by #2686/7594687408 and duplicate correction 7594826812 |
| dependable orchestrator/deployer | EA-2c/EA-2d accepted; Plan 125 start responsibility corrected; EA-2f's two-repository X-route start prepared; PRs #3974/#3975 auto-armed | EA-3c and CR-9 remain old proof/stale reader states; Plan 125 route correction and EA-2f start waited for Lead intervention | actor-error; reconciliation FLAG #2795/7594740649 |
| H3 orchestrator/deployer | RS1.9 and CS-8 exact proofs are green; RS1.8 acceptance route exists; deployer continued ticking | Orchestrator has not executed RS1.8/RS1.9 acceptance or CS-8 holder handoff and missed repeated slots; RS1.10/RS1.11 capacity waits on resume | host/session; existing owner resume FLAG remains |
| r17-qualifier | — | No replacement STATUS after the 05:14 HANDOVER; qualification remains an open shipping gate | owner host action |

### Plans and stalls (step 3)

| Lane/plan | Moved and verified | Open stall and route |
| --- | --- | --- |
| core 94 | ER-P1b accepted on exact `d60c1583`; record #3976 merged | No new run required; comparative evidence governs |
| core 121 | XC-2 Runtime-only proof retained; XC-4 stopped holder released and `core-121-XC-4-2` reserved | XC-2 still needs XC-4, Agent half and joined proof; no partial acceptance |
| core 63 | US-PI ordinary-page latency improved; focused/full by-id comparisons clean | Unchanged reproduction failed later steps; one bounded cause-diagnosis pass ruled, no acceptance/merge; US-PH stays held |
| dependable 125 | EA-2c/EA-2d accepted; EA-2f claimed with exact two-repo start | EA-2f delivery waits Browser Relay; EA-3c needs acceptance/next-step reconciliation |
| dependable 128/132 | Existing holds preserved | CR-9 stale reconciliation flagged; M remains original-host/no-spend owner hold |
| H3 67/126 | CS-8 and RS1.9 exact branches match successful CI; RS1.8 proof previously ruled sufficient | Normal accepts not executed; CS-8 proof-only replacement ruled; RS1.10 first under fresh capacity, RS1.11 conditional |

### Fact checks (step 4)

| Claim | Result |
| --- | --- |
| ER-P1b run 48555432875 | `failure` on exact `d60c1583`, not an all-green claim; orchestrator's 0-new/0-missing comparison against runs 48336546033 and 48503394984 is the controlling evidence |
| CS-8 run 48543788616 | `success` on exact Agent `dab5b8b4`; remote branch matches; poms_packs head `d6bf19b4` named in proof |
| RS1.9 runs 48546310769 / 48546321682 / 48545528684 | All `success`; Runtime/Agent/App branches exactly match `bffc7e36` / `0c1e2c0f` / `dbb94798` |
| XC-2 run 48377882865 | `success` on exact partial-proof `53e75baa`; does not satisfy the complete card |
| Record PRs #3974/#3975 | Open, auto-merge armed, no failed checks; six documentation shards pending in each, so snapshot `--check` remains stale until #3975 lands |
| Queue/tools | `task flow` and three pulses exhausted shared REST and timed out; per-lane `task ready` retries later succeeded. No timed-out result is counted as evidence |

## Synthesis

1. **Reader state is an investigation trigger, not replacement authority.** Kind: actor sequence, not a missing rule. Settles: US-PI, RS1.8 and EA-2f. Existing run-contract item 8 already requires last-post/branch checks; the corrections restored latest STATUS and prior rulings as controlling evidence. Recurrence is recorded for the next audit rather than adding a duplicate rule.
2. **Acceptance is incomplete until the task transition and record land.** Kind: actor sequence plus host. Settles: RS1.8/RS1.9 and CS-8. The accept CLI fix is already on main; H3's resumed orchestrator must execute the existing evidence route.
3. **Shared hosts explain the cross-lane idle time.** Kind: host/tool. Browser Relay page RPCs block ChatGPT starts; Claude orchestrator silence blocks H3 transitions; repeated REST exhaustion invalidates long collectors. Owner reload/resume actions and shorter per-lane reads are the routed remedies.

## Changes

- Board rulings/corrections: #3191/7594195429 and 7594195332; #3168/7594454286; #3162/7594558668, 7594558670 and 7594631823; #2686/7594567149, 7594687408 and 7594826812; #2795/7594740649.
- This record-only run sheet. No product code, task row, branch history or plan merge changed by this audit; no new rule or fixture case was needed.

## Round 2

Not rerun: this delta audit changed no rule or product code. Round 2 is the next-hour receipt check for the named board actions and the next scheduled deep audit.

## Owner questions

| Question | Answer |
| --- | --- |
| Existing Browser Relay reload and H3 orchestrator resume/replacement requests; Qualifier replacement HANDOVER #2757/7575867001 | pending; no duplicate escalation added |
| Prior Plan 132 M original-host evidence, Qualifier venues, Minkhole CAS and other release waits | carried from the 04:05 audit and current release page; no new question |

## Next

At the next hourly check-in, verify RS1.8/RS1.9 task-row acceptance, CS-8's proof handoff, XC-4's replacement ACK, US-PI's single diagnosis result, EA-3c/CR-9 next steps, and #3974/#3975 merged checks. Re-check repeated Lead reader-label errors at the next deep audit.
