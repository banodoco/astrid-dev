# Agent-test run — 2026-12-10 — Release 17 deep adherence delta, 20:20 evidence cutoff

**Date:** 2026-12-10
**Commit:** actors' common read `7bc8dbd73642c6c6c399a65343a01b08d71ac9a8`; record and final repository checks through `59d14780` on astrid-dev main. Delta evidence window 2026-12-10T17:32Z..20:20Z; the required health pass covers the preceding 24 h.
**Run by:** `release-17-lead`, OMP `omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174`
**Trigger:** Deep check-in, following the completed [24-hour audit](2026-12-10-release-17-deep-adherence.md) and [14:07 addendum](2026-12-10-release-17-deep-adherence-1407.md)
**Cases:** live Release 17 adherence delta; no new fixture case because no rule changed

## Governing finding

Output and the checked repository claims are real — 23 cards ticked across 10 of 22 active plans in 24 h — but repeated mailbox/flags omissions and overlapping Lead turns are still actor errors, while the absent H3 orchestrator remains the shared blocker for proved H3 work. No new doc gap or owner decision was found.

## Yardstick (step 1)

| Role | Must do | Must never | Limit / home |
| --- | --- | --- | --- |
| Lead | Answer Lead asks hourly; run health/queue/records checks; keep truthful rows, exact cursors and canonical flags | Infer holder death from one reader label; duplicate a ruling/PR; bypass role guards | Lead hourly/:07, escalation/:37; `agent/roles/leader.md`, `check-in.md`, `flags.md` |
| Orchestrator | Post cadence STATUS with acted-on/cursor/flags; execute evidence-backed accepts and holder transitions; nudge/replace stalled holders | Start outside rows/capacity; leave proved work without its normal transition | Lane slots in `releases/17.md`; `agent/roles/orchestrator.md` |
| Deployer | Admit/resume mechanically; reconcile delayed ticks with newer rulings; report starts, deliveries, blockers and canonical flags | Judge proof outside its brief, accept outside its role, or start a duplicate holder | 30-min lane slots; `agent/roles/orchestrator/deployer.md` |
| Worker | Post early STATUS and exact READY-PROOF/BLOCKED with repository/CI evidence | Force-push, widen scope, or call partial proof acceptance | Three tries; card and `run-contract.md` |
| Qualifier | Run through its named host and post exact candidate evidence | Fix plan code or imply a pass without evidence | Hourly; Plan 124 `checks.md` |

Every role also carries the flags counts required by `agent/shared/workstreams/flags.md#counts`; receiver duties include answering at the right level and fixing any doc gap at its one home.

## Round 1

### Sessions (step 2)

| Session | Met | Missed or broke | Route / cause |
| --- | --- | --- | --- |
| release-17-lead | Hourly/ZOOM/deep follow-through; US-PI, XC-4, EA-2f and CR-3d routing; Plan 122 closure; record/CI checks; RS1.10 role refusal preserved | Thirty malformed headers in the 24 h health window; several STATUS posts lacked canonical flags; duplicate US-PI ruling 7594710746 was withdrawn by 7594826812. This delta also opened exact-duplicate snapshot PR #3992 and closed it unmerged after comparing it with #3989; a duplicate health-fix worker was cancelled with a clean worktree after #3991 was found | Actor error/host overlap, not missing guidance. Self-correction in the Lead report; later writes use the normal board writer and latest-cursor/existing-PR check |
| core orchestrator | ER-P1b accepted and on main; US-PI bounded diagnostic completed and disposed without acceptance; XC-4 failure routed; Plan 122's original verdict completed | XC-4 RESUME initially addressed so the deployer could not admit it; REST-delayed slots | Existing corrections and 7597871866 govern; no new stall ruling |
| core deployer | Duplicate US-PI worker stopped/released with evidence retained; delayed-send reconciliation implemented; capacity/holders reported | STATUS 7595065839 missing `reply_to`; 7598467572 and 7598941843 lacked canonical flags counts | Actor correction #3191/7599165178 |
| dependable orchestrator | EA-2f routing and RS1.3a admission; corrected false moved-dependency reading; timely STATUS/flags | No new departure found in this delta | Continue existing queue and RS1.3a route |
| dependable deployer | EA-2f ruling delivered with ACK; RS1.3a claimed; relay failure and deferred start reported honestly; malformed task row repaired by #3993 | STATUS 7597553330 lacked canonical flags; 7583038978/7584975643 malformed; 20:18 STATUS still used prose flags rather than the required counts | Actor correction #3192/7599167309; the 20:18 post was already in flight, so do not repeat the correction |
| H3 orchestrator | Earlier proof records remain usable | No post for 6.7 h; RS1.8/9/10 acceptance and CS-8 handoff not executed; 7577103736 had duplicate `from_session` | Host/session stall plus actor correction #3900/7599170764; existing owner resume/replacement remains necessary |
| H3 deployer | Continued ticks, RS1.10 clarification/proof support, capacity reads | Twice cited a superseded RS1.11 hold after fresh ADMIT/capacity evidence; 7598897853 used noncanonical flags counts | Existing start FLAG #3149/7598917477; envelope correction #3149/7599276395; RS1.12/13 stay gated |
| r17-qualifier | — | No replacement STATUS; QP-1/QP-2 cannot advance and QP-3/QP-4 stay held | Owner-hosted replacement HANDOVER #2757/7575867001; no qualification verdict implied |

Independent helper review was unavailable: the native scouts failed with `401 User not found`; the 35-brief external fan used an unconfigured model and was cancelled; explicit DeepSeek and MiMo retries also returned `401 User not found`. The tables above are Lead evidence review, not an independent verdict.

### Plans and stalls (step 3)

| Plan(s) | Moved and verified | Open stall or disposition |
| --- | --- | --- |
| 09, 122, 125, 126, 127, 35, 66, 70, 93, 94 | Health records the 23 ticks across these ten plans. Plan 122 R closed by #3987; Plan 94 ER-P1b's comparative acceptance is on main; Plan 125's closed Release 18 rows are not blocked on later-release rows | No new stall inferred from a tick alone. Plan 125 EA-2f waits on the explicit XC-4 → XC-2 → EA-2f → CR-3d pin/client queue (#3168/7598690087 and #3192/7599143501) |
| 121 | XC-4's cited run 48609025917 is a real failure on exact `5759c4bf`; the same-holder repair/proof route is active | XC-2 waits for XC-4/joined proof; R1.1 waits on Plan 38; R1.5 is Release 18. No partial acceptance |
| 128 | #3982 records RS1.3a; #3993 restores its canonical row; holder `dependable-RS1.3a-1` is claimed | ChatGPT start deferred after a measured relay failure at #3192/7599204163; CR-9 waits on RS1.3a. Existing holder/retry route, no Lead replacement |
| 63 | US-PI diagnostic evidence is preserved, unmerged and unaccepted; no further implementation is authorized | US-PH remains intentionally parked under DECISION 7566516630; US-PI's false ADMIT is declined under #2686/7597601527. No new worker |
| 38 | Existing in-flight P1/A1/A2 and review work is not reclassified from absence of a 24 h tick | 38-L6 remains with `core-38-L6-2` under #3191/7597875104; no inferred start |
| 67 / H3 126 | CS-8 and RS1.10 proofs exist; RS1.10's exact hosted run is green | CS-8, RS1.8/9/10 wait on the recorded H3 orchestrator; RS1.11 has a current start order; TS-19/25 retain the owner Minkhole CAS wait |
| 116, 118, 132 | — | P1-C1/C2/C3/P1-S are dependency-gated carry (the prior nudge was misaimed); RC-9 is owner-held; M retains its original-host/no-new-spend ruling |
| 124 | — | Independent Qualifier absent; all four rows remain open, no shipping pass implied |
| 31, 87, 90 and other no-output rows | — | Plan 31's four open rows are Release 18 carry; Plan 87's 87-05/87-06 retain their Plan 38/frozen-tuple/machine/owner gates and 87-I9/87-03 are Release 18. Plan 90 has zero open Release 17 rows. No new ruling |
| Minkhole contribution | Tracker still names contributor-only branch pushes and Branches rows | Existing #2696/7539149851 route; no replacement or duplicate nudge fabricated |

No `NEW STALL` lacked a route at the cutoff. The no-output health list is an investigation trigger, not proof that every open or future-release row is stalled.

### Fact checks (step 4)

| Claim | Repository result |
| --- | --- |
| RS1.10 run 48631722090 on App `1d979533bab3afc7283c2c3f83d9e84656d5b4ab` | MATCH: `Focused proof`, branch `task/126/RS1.10`, completed `success` on that exact SHA |
| XC-4 run 48609025917 on Agent `5759c4bf9fac076bf60393a2765390ec513d0582` | MATCH: completed `failure` on branch `task/121/XC-4`; it is not a green or accepted proof |
| Record PRs #3982/#3984/#3987/#3988 | MATCH: merged with successful checks; merge commits `acde0cda`, `b399565a`, `5701c6ef`, `7bc8dbd7` |
| Snapshot #3989 | MERGED `a43ba459` at 20:15:21Z with SUCCESS; earlier OPEN claims were time-bounded, not contradictions |
| Health fix #3991 | OPEN auto-armed at cutoff; local 51-test/no-finding claim is recorded as actor evidence, not counted as hosted green while its rollup is PENDING |
| RS1.3a row repair #3993 | MERGED as `59d14780`; canonical-row blocker cleared, but this is not RS1.3a implementation/proof acceptance |
| Duplicate #3992 | CLOSED unmerged after byte-identical diff comparison with #3989; no snapshot change landed twice |

No repository contradiction was found in the concrete claims checked. astrid-runtime, VibeComfy and astrid-pinokio had no new concrete merge/CI claim in this delta requiring a contrary verdict; their earlier owner/venue holds remain unchanged.

## Synthesis

1. **Canonical envelopes and flags are a repeated actor discipline, not a new rule.** Kind: actor sequence. Settles: Lead, core/dependable/H3 deployer and H3 orchestrator misses. Corrections are posted once per live role; retired workers' historical malformed posts are evidence, not new live sessions to restart.
2. **Overlapping Lead turns create duplicate work even when each individual route is valid.** Kind: host/sequence. Settles: duplicate US-PI ruling, #3992 and the cancelled duplicate health worker. The self-correction is to read the latest Lead cursor and existing PRs before a record/action and to stop superseded work; no scheduler or product change is hidden in this audit.
3. **One absent H3 orchestrator explains multiple apparently separate stalls.** Kind: host. Settles: RS1.8/9/10 and CS-8 transitions. The one remedy remains the owner's existing resume/replacement; bounded deployer fallbacks do not authorize role-guard bypass.
4. **Shared REST exhaustion delays every lane's reads and writes.** Kind: tool. Settles: late ticks, timed-out collectors and delayed ACKs. GraphQL supplied the audit reads; the existing second-token/reduced-automation owner item remains the route, with no new request.
5. **One generated pin/client queue prevents cross-plan write conflicts.** Kind: dependency. Settles: XC-4, XC-2, EA-2f, CR-3d and later 38-L/S35 work. RULING #3192/7599143501 serializes both Agent and App generated outputs without widening RS1.3a.

## Changes

- Board corrections: #3191/7599165178, #3192/7599167309, #3900/7599170764 and #3149/7599276395.
- This record-only run sheet. No plan code, task row, branch history, qualification verdict or plan merge changed by this audit; no new rule or fixture case was needed.
- Concurrent already-governed records/tools included in the evidence, not claimed as new audit changes: #3989, #3991, #3993 and RULING #3192/7599143501.

## Round 2

Not rerun: this delta changed no rule or product code. Receipt verification is the next hourly check: canonical STATUS envelopes/flags, RS1.11 holder/start evidence, RS1.3a ChatGPT start after relay recovery, #3991 merge and a clean `boards.py health 17 --only moved-dependency` result on its landed commit.

## Owner questions

| Question | Answer |
| --- | --- |
| Existing immediate H3 orchestrator resume/replacement; Qualifier replacement; second-token/reduced-automation capacity item; the full `releases/17.md` standing venue/CAS/host list | pending; no duplicate escalation or new owner decision added |

## Next

At the next hourly check-in, verify the four correction receipts, H3 RS1.11 start and normal H3 accepts, RS1.3a's actual start/proof, and #3991's hosted/landed health result. Re-check Lead duplicate/mailbox recurrence at the next deep audit. The existing 24-hour scheduler remains unchanged.
