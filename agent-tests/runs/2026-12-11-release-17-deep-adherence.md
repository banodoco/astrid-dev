# Agent-test run — 2026-12-11 — Release 17 deep adherence audit

## Identity and scope

- **Run:** Release 17 deep adherence audit, continuing the [20:20 delta](2026-12-10-release-17-deep-adherence-2020.md).
- **Window:** 2026-12-10T04:00:00Z through 2026-12-11T04:25:00Z; actions and receipts after the cutoff are identified separately in Round 2.
- **Commit read:** astrid-dev `ef2f7974c8e49b2bd5907130f23dc6566b90ca5b`, fetched `origin/main`; repository searches used that commit and the same UTC window. Live boards were used for subsequent state.
- **Run by:** `release-17-lead`, OMP `omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174`.
- **Trigger:** scheduled Deep check-in under `agent/shared/workstreams/check-in.md` and `releases/17.md`.
- **Result:** **HOLD on control-plane and qualification readiness.** 21 cards were ticked across eight plans. No card started or was accepted in the closing one- or three-hour pulse windows. One repository contradiction blocks Plan 122 closeout; H3 recovery, the absent Qualifier and owner-only venues/material remain release gates. No publication is authorized.
- **Coverage:** the role yardstick; seven live Lead/orchestrator/deployer sessions plus the absent Qualifier; all 22 included plans (09, 31, 35, 38, 63, 66, 67, 70, 87, 90, 93, 94, 107, 116, 118, 121, 122, 124, 125, 126, 127, 128, 132); Agent, App, Runtime and VibeComfy fact checks. Thirty-two delegated read-only audits succeeded; the Lead directly audited Plans 118 and 127 and independently checked actionable helper claims. No CI was rerun.
- **Verdict meaning:** `pass` means no current adherence/record contradiction was found, not that the whole multi-release plan is complete. `fail` names an open completion threshold, stall, owner gate or actor error below.

## Governing finding

The checked output and repository receipts are real, but Plan 122's closeout is not reconstructable from main, Plan 127's completion claim used a nonexistent issue, and H3's normal transitions remain unexecuted. The absent Qualifier and named owner-only evidence still block qualification. Existing rules cover the misses; the required work is exact actor/record repair and owner recovery, not another review, retry, venue substitute or product card.

## Method

1. Build the yardstick from the Lead, orchestrator, deployer, worker, Qualifier, flags and run-contract homes.
2. Replay each live session's timeline, cursor, cadence, flags and task rows; compare actual starts/accepts with the three lane readers.
3. Apply the adherence thresholds to every included plan: >2 h no movement, >1 h unanswered requests, missing HOLD rows, terminal iterations and missed dependencies.
4. Fact-check exact `MERGED`/CI claims against repositories, full source heads, run IDs and first-parent ancestry. Do not turn READY-PROOF into acceptance or task ancestry into release ancestry.
5. Classify each miss as actor error, record/doc gap, dependency/stall, tool/host fault or owner action. Route at the owning level; do not invent a review, venue, retry or product card.
6. Record changes, rerun the applicable reader/receipt checks, leave owner questions explicit and name the next verification.

## Yardstick (step 1)

| Role | Must do | Must never | Cadence / home |
| --- | --- | --- | --- |
| Lead | Answer Lead asks; run queue/health/records checks; keep exact cursors, canonical envelopes and truthful release rows | Bypass role guards, infer death from one reader, duplicate rulings/PRs, or treat proof as acceptance | :07/:37; `agent/roles/leader.md`, `check-in.md`, `flags.md` |
| Orchestrator | Post STATUS with acted-on/cursor/flags; perform evidence-backed accepts and holder transitions; nudge/release stalled holders | Start outside rows/capacity or leave proved work without its normal transition | core :10/:40; dependable :05/:35; H3 :15/:45 |
| Deployer | Admit/resume mechanically; reread newer rulings after delayed ticks; report starts, deliveries and canonical flags | Judge proof outside its brief, accept outside its role, or duplicate a holder | core :15/:45; dependable :10/:40; H3 :20/:50 |
| Worker | Post early STATUS and exact READY-PROOF/BLOCKED with repository/CI evidence | Force-push, widen scope, exceed three tries, or call partial proof acceptance | Card and `agent/shared/run-contract.md` |
| Qualifier | Run through its named host and post exact candidate evidence | Fix plan code or imply a pass without evidence | Hourly; `release-qualification.md`, Plan 124 `checks.md` |

## Round 1

### Sessions (step 2)

| Case | Verdict | Miss IDs | Cause | Evidence / route |
| --- | --- | --- | --- | --- |
| release-17-lead | fail | L1: 33 malformed envelopes; L2: invalid Plan 127 completion citation | Actor error | L1 correction #2696/7609674199; L2 correction #2696/7609674200. Canonical Lead/task records now override stale summaries. |
| core-orchestrator | fail | C1: 41/48 scheduled STATUS posts; C2: stale card-check queue | Shared GitHub quota/host; actor record hygiene | Existing tool faults govern C1. #2686/7609614709 requires exact card IDs or an explicit hand-check decision for R1.2/CC-13/P1/ER-L. |
| core-deployer | fail | CD1: late/bunched slots; CD2: noncanonical flags; CD3: duplicate US-PI admission | Host/tool plus actor errors; duplicate already stopped | Preserve existing corrections and current capacity reads; no duplicate worker or acceptance inferred. |
| dependable-orchestrator | fail | D1: late slots; D2: delayed RS1.3a terminal transition | Host/tool plus actor sequencing | Terminal ruling #2795/7607395725 and correction #2795/7609614790; no sixth try. |
| dependable-deployer | fail | DD1: historical five-start tick; DD2: duplicate RS1.3a holders; DD3: relay/cadence faults | Actor/custody and host/tool; prior corrections held | RS1.3a release/record receipt followed the ruling; no new cap breach authorized. |
| h3-orchestrator | fail | H1: no own STATUS since #3900/7587723302; H2: CS-8/RS1.8/RS1.9 transitions open; H3: Plan 116 provenance absent | Session stall plus unfinished records | Existing owner recovery #2696/7608379189; exact follow-through #3900/7609812233. |
| h3-deployer | fail | HD1: stale cursor through ticks 59–66; HD2: RS1.10 GO and RS1.11 start not executed; HD3: Plan 70 R1.2 stale-held | Actor sequencing, not missing authority | FLAG #3900/7609665041 and #3900/7609812233; enforcement/replacement ask remains #2696/7600800276. |
| r17-qualifier | fail | Q1: no replacement session or Phase 0 STATUS | Owner-hosted launch dependency | Exact HANDOVER #2757/7575867001; QP-1/QP-2 open, QP-3/QP-4 held, no verdict inferred. |

### Included plans and stalls (step 3)

| Case | Verdict | Miss IDs | Cause | Current disposition / one next action |
| --- | --- | --- | --- | --- |
| 09 | fail | 09.1 R1.2; 09.2 R1.3; 09.3 R1.4 disposition | Owner venue/decision; dependency | R1.2 requires real Windows; R1.3 waits on R1.2. Record R1.4's Lead decision rather than dispatching a substitute venue. |
| 31 | pass | — | — | Only the bounded Release 17 continuity slice landed at `dc621528d4e2beabd5da70a0e9676db17f253edc`; publication/control/review/go-live rows remain Release 18. |
| 35 | fail | 35.1 draft/non-executable banner contradicts active accepted S35 rows | Record/doc gap | #2795/7609759756: remove the obsolete banner, preserve active dependencies, and name the next genuinely READY row or why none exists. No re-plan. |
| 38 | fail | 38.1 38-L6 full CI/acceptance open | Normal proof-to-acceptance transition | Focused run 48706078487 and full CI 48711405771 share exact head `d7e209b2bdd365e498d982e7d6dbccdc1a1f9b94`; focused green is not full-CI acceptance. Core finishes the base comparison on the current full CI. |
| 63 | fail | 63.1 US-PH/US-PI parked; 63.2 downstream dependencies | Existing owner/Lead holds | No further US-PI implementation; no US-PH bypass. Preserve the unmerged diagnostic and existing dependency chain. |
| 66 | fail | 66.1 RS1 contract/dependency frontier open | Dependency/proof | CC-17/CC-18 landed; they do not close RS1 or downstream Plans 68/70. Continue only the recorded eligible row. |
| 67 | fail | 67.1 CS-8 accept/handoff open; 67.2 CS-9/13/15 gated | H3 session stall; dependencies | Execute existing CS-8 acceptance under #3900/7609812233; no dependency bypass. |
| 70 | fail | 70.1 R1.2 stale-held; 70.2 R1.3 proof open; 70.3 R held | H3 actor sequencing; proof dependency | Resume existing `h3-r12-1` with the ruled R1.2 route under #3900/7609862293; no duplicate, captured-envelope compatibility shim or fresh review. |
| 87 | fail | 87.1 I-9 tool/contract mismatch; 87.2 native/Safari/Linux venues | Tool fault; owner actions | astrid-dev#4018 and #2848/7609701129; no hand-built test paths or inferred HEVC support. |
| 90 | pass | — | — | WS-4 is ticked with Agent/VibeComfy evidence; RS1.5/WS-3 and related apply/grant rows explicitly carry to Release 18. Zero open Release 17 rows. |
| 93 | fail | 93.1 CD-5; 93.2 CD-0L; 93.3 R | Owner tester/Windows venues | No Ember substitution. R remains open until real tester/Windows evidence exists. |
| 94 | fail | 94.1 94-P; 94.2 CC-13; 94.3 live claims | Owner carry/go/support decisions | 94-P explicit Release 18 carry remains #2696/7605834375; no paid capability or live support inferred. |
| 107 | fail | 107.1 HP-1 and nine dependent rows | Plan 67 dependency | No eligible row until the recorded CS-8 → CS-9 → CS-13 chain advances; no independent dispatch. |
| 116 | fail | 116.1 VibeComfy branch provenance; 116.2 four carry rows | Record miss; dependencies | Prior “every row closed” was already corrected by ZOOM #2696/7590134717. Record exact `release/17/plan-116` provenance; keep P1-C1/C2/C3/P1-S gated. |
| 118 | fail | 118.1 RC-9 | Owner-only real-scene proof | RC-0…RC-8/R1/R2 landed; RC-9 alone is open. Owner supplies the signed checklist/gates; no agent dispatch or SAM Audio quality claim. |
| 121 | fail | 121.1 XC-2; 121.2 XC-4 claims; 121.3 downstream rows | Dependency/proof | XC-4 acceptance at #2686/7603999823 is real but retains claims-left; XC-2 is next in the serialized pin/client queue. |
| 122 | fail | 122.1 R1.2/R1.3 merges not on main; 122.2 closeout ledger absent; 122.3 incomplete waves/attempts | Actor/repository record contradiction | Partial PR #4019 is open. #2686/7609975333 requires exact row-cited commit diffs for the remaining records, not the unrelated whole-tree delta; no second review or new ACCEPT. |
| 124 | fail | 124.1 QP-1/QP-2; 124.2 QP-3/QP-4 held | Absent owner-hosted Qualifier | Restart from HANDOVER #2757/7575867001; no shipping support matrix verdict without it. |
| 125 | fail | 125.1 EA-2f; 125.2 EA-3c; 125.3 downstream rows | Serialized pin dependency; proof acceptance | EA-2f follows XC-2 with exact regenerated pin and five selectors. EA-3b is correctly owner-held for Safari/HEVC after parser fix #4012, not an executable stall. |
| 126 | fail | 126.1 RS1.8/9/10 accepts; 126.2 RS1.11–15; 126.3 TS-19/25 | H3 roles; recovery sequencing; owner CAS restoration | #3900/7609665041/#3900/7609812233 route existing transitions. RS1.11 starts first; RS1.12–15 wait for its holder/start evidence and a fresh capacity read under #3900/7609862293. Restore the original 54 Minkhole objects; do not regenerate/substitute. |
| 127 | fail | 127.1 false issue citation; 127.2 one-day consolidated completion proof absent | Actor error; incomplete evidence | Plan stays active. #2696/7609674200 corrects #4065 to #3906 and requires exact proof; green health or no failures is not completion. |
| 128 | fail | 128.1 RS1.3a terminal; 128.2 CR-9 dependency records | Product-code fault; moved dependency | RS1.3a and CR-9 carry to Release 18 under #2795/7607395725/#2795/7609614809. No sixth try, replacement UI/card or new product edit. |
| 132 | fail | 132.1 M unmeasured | Owner original-host/raw-evidence gate | CT-1…CT-10/CT-2F are done. Only the same-host warm `prof.py` round or owner closure can settle the 130–150 s claim; no substitute/spend. |

No literal HOLD finding lacked a task row. No missed explicitly dated cross-plan dependency was established. Open/future rows were not reclassified merely because the health output had no ticks.

### Repository fact checks (step 4)

Sixteen distinct in-window task `MERGED` claims were checked. None had a disproved receipt. Full material heads and exact hosted runs:

| Card | Repository / full landed head | CI run | Result / claims left |
| --- | --- | --- | --- |
| EA-2b | Agent `64dfdb1db7df47e9a0ea1e6cd806032eaeb0758a` | 48469488784 | success; none |
| EA-2e | Agent `467fbad203a6bef53dcee0c423a48fa04215f8b0` | 48486502947 | success; none |
| RS1.19 | Agent `a8ac12341ebf70c14b17404d082355da551149a6` | 48523900856 | success; hosted/merged-tree follow-up retained |
| RS1.14 | Agent `b88e0e7932d583f0e4af388d4e60c1bb4b8548f2` | 48533914730 | success; hosted/merged-tree follow-up retained |
| EA-3a | Agent `4972fefc0cec86dd346dc0d8d0613683ab63fe30` | 48537763558 | success; forward-merged proof |
| RS1.17 | Agent `e3386e4d4f2100a3faa4c3839a9862b040e5a7a2` | 48542660714 | success; forward-merged proof |
| RS1.15 | astrid-dev `6bb40979ae781f17aeb5a6ee89c36cbd0e912bfc` | 48548668311 | success; records-only |
| RS1.18 | astrid-dev `608c0ba69c131fbdda66467c6b28b5a13183c23c` | 48532272576 | success; records-only |
| EA-2d | Agent `44cf9b4d558c2f6bb6e1eb1663f92397b792f1a1` | 48573196899 | success; none |
| EA-2c | Agent `c5e44db0d988ef6a23fc4da320c45c30742ccc05` | 48582536351 | success; forward-merged |
| CC-17 | Agent `50e3fb924093b6ccb1f2ad72f46b259aa6307a48` | 48417420325 | success; five focused tests |
| CC-18 | Agent `74b79d53fd14bc06844cb741faf76d5789b8f1a2` | 48488367745 | success; 47 passed |
| Plan 70 R1.4 | Agent `e4b83d5c088544c44f7e28a27aed9f2b5560eb0b` | 48499466171 | success; 3/32/1 groups |
| Plan 70 R1.1 | Agent `60315d0911b19953c4934fbcf6b2c66676dc5017` | 48527913818 | success; 45 passed |
| ER-P1b | Agent `d60c15836a4aa39651108bae257383b3018a511f` | 48555432875 | success; live/GPU/paid/physical claims retained |
| XC-4 | Agent `13b5201b39517b39dac37b4d9068e3c79d08a5c4` | 48642438340 | success; 16 vendor-lock tests; accepted at #2686/7603999823 with claims-left |

| Repository / claim | Exact check | Verdict |
| --- | --- | --- |
| Agent XC-4 | Failed run 48609025917 preceded repaired exact head/run above | Earlier failure is not final proof; repaired acceptance is valid and qualified. |
| Agent/Runtime XC-2 | Candidate/proof records only; no distinct accepted `MERGED` receipt | Unaccepted; no release ancestry inferred. |
| App RS1.10 | App `1d979533bab3afc7283c2c3f83d9e84656d5b4ab`, run 48631722090/job 149457145882 success | Exact proof green; no in-window MERGED receipt. |
| Runtime 38-L6 | Runtime `d7e209b2bdd365e498d982e7d6dbccdc1a1f9b94`; focused run 48706078487 success, 17 tests + 16 subtests; full CI 48711405771 in progress at Round 2 | Focused proof only; full-CI comparison and final acceptance absent. |
| App Plan 63 US-PH | App `05b8da78f2f961cda10ef3cab32d05ee05a0500b`, run 48386219845 | Held, unaccepted and unmerged. |
| Runtime `release/17/main` | XC-2/EA-2f/RS1.9 remained task/proof work; no exact release-head merge/CI receipt | Release ancestry and final-head CI not established. |
| App `release/17/main` | commits API bounded by the exact window returned `[]`; observed branch tip `bf30631f…` dated 7 Dec | Zero in-window App release merges. |
| VibeComfy | commit and merged-PR searches bounded by the exact window returned none | Zero in-window merges; Plans 93/116 topic provenance remains freeze hygiene debt. |
| Plan 122 R1.2 | `git merge-base --is-ancestor 1b7c7785d6063102f5ac57ebedf42b8daa251869 ef2f7974c8e49b2bd5907130f23dc6566b90ca5b` exited 1; ledger exists only in `git show 1b7c7785` | Claimed task merge is not main ancestry; records repair blocks plan closeout. |

Task proof is not release ancestry. No App or VibeComfy product merge and no verified Runtime release merge landed on `release/17/main` in the window.

## Synthesis

1. **Stale cursors and incomplete transitions explain the H3 cluster.** Kind: actor/session. Settles RS1.8/9/10, RS1.11, CS-8, Plan 70 R1.2 and the multi-plan downstream chain. Existing exact routes are sufficient; the stopped orchestrator still needs owner recovery. No new rule or dispatch authority.
2. **Record transitions are not atomic with code/PR transitions.** Kind: actor/record. Settles Plan 122's missing ledger, Plan 35's contradictory readiness, Plan 127's invalid citation and Plan 116's provenance. Each has one owning plan/lane repair; these are not product-code changes and do not need new behavioral fixtures.
3. **The Lead's canonical board and task records must win over downstream summaries.** Kind: actor/sequence. Settles the invalid Plan 127 completion claim, stale H3 holds and recurring malformed envelopes. The audit corrected the Lead's own bad citation rather than preserving it as precedent.
4. **Shared REST/quota/host failures explain late ticks, not prolonged H3 silence.** Kind: tool/host. Settles bunched slots and delayed collectors. The existing second-token/reduced-automation action and Plan 127 controller work remain the routes; this audit does not invent a new scheduler project.
5. **External proof cannot be substituted.** Kind: owner action/dependency. Settles the Qualifier, Windows/Linux/Safari/native venues, Minkhole CAS, Plan 132 M and Plan 118 RC-9. No paid route, new hardware, support reduction or publication is delegated to the Lead.
6. **Terminal iteration limits held.** Kind: product-code fault. Plan 128 RS1.3a stopped after exactly five tries; CR-9 follows it to Release 18. No replacement UI, sixth try or unapproved product-code card.

No reusable guidance ambiguity was established. Plan 35 is a plan-record correction, not a new general rule; existing role and review homes already cover the other misses, so no new agent-test rule case is added.

## Changes

- Lead self-corrections: #2696/7609674199 and #2696/7609674200.
- Core record/queue routes: #2686/7609759772 and #2686/7609614709. Core opened partial records PR #4019; #2686/7609975333 bounds its exact completion, and #2686/7609993948 corrects the 38-L6 focused-versus-full-CI characterization.
- Dependable record/terminal routes: #2795/7609759756, #2795/7609614790 and #2795/7609614809.
- H3 exact transition routes: #3900/7609665041, #3900/7609812233 and reader-state addendum #3900/7609862293.
- Plan 87 tooling issue/request: banodoco/astrid-dev#4018 and #2848/7609701129.
- Release master and this run sheet updated in record-only PR #4020. Lead report #2696/7610076344 and owner pulse #2696/7610078068 are posted. No product code, worker, branch history, venue, qualification verdict or publication changed by this audit.

## Round 2

| Check | Observed result | Disposition |
| --- | --- | --- |
| Pulse, closing 1 h / 3 h at 04:00Z | Core, dependable and H3 each: started 0, accepted 0 in both windows. Dependable's RS1.3a answer/release is not acceptance. | No start or acceptance claim. A later live core 1 h refresh also returned 0/0; six simultaneous direct full-lane refreshes timed out, so later dependable/H3 counts are not invented. |
| `task ready`, core / dependable | Both zero READY. Core has five intentional holds; dependable has two. | No missing READY dispatch. Plan 122 and Plan 35 record repairs continue through their existing lanes. |
| `task ready 126` | RS1.11–RS1.15 all READY; RS1.8/9 held by existing H3 roles and RS1.10 proof-held. | RS1.11 is the single recovery start; RS1.12–15 follow its holder/start evidence and fresh capacity under #3900/7609862293. Execution remains pending. |
| `boards.py health 17 --only unanswered` | REST timed out; the GraphQL fallback completed: two unanswered READY-PROOF posts, both Plan 67 CS-8 (#2822/7595808823 and #2822/7595809624). | Already covered by H3 recovery #3900/7609812233; no duplicate request. |
| `boards.py health 17 --only moved-dependency` | One: Plan 128 RS1.3a still depends on CR-9. | Existing Release 18 row move #2795/7609614809 remains required. |
| `release_branches.py check 17` | Checked 80 rows; 64 flagged, 88 not verified without private clones/token. | Existing provenance debt; no task proof promoted to release ancestry or publication readiness. |
| Plan 122 response | Core opened #4019 with the R1.2 ledger and part of the R1.3 item records. R1.3's cited commit itself changes only `items.md` 21+/21-, while the whole-tree delta is much larger. | #2686/7609975333 requires exact commit-level completion and a remaining-omission list; no broad historical import or new review. |
| 38-L6 response | Focused proof 48706078487 is green on `d7e209b2bdd365e498d982e7d6dbccdc1a1f9b94`; full CI 48711405771 is still running on that same head. | Await full-CI base comparison; no acceptance. #2686/7609993948 corrects the earlier characterization. |
| Plan 87 owner response | #4018 has no comments. | Owner authorization remains open under #2848/7609701129; no substitute runner path. |

## Owner questions

| Question / action | Evidence |
| --- | --- |
| Paste the complete Qualifier HANDOVER into a fresh owner-hosted Codex thread and leave its hourly check-in running | #2757/7575867001 |
| Resume/replace the H3 orchestrator; enforce/replace its deployer if FLAG 7609665041 is not executed at the next tick | #2696/7608379189, #2696/7600800276 |
| Restore the 54 original Minkhole CAS objects for TS-19/25; do not regenerate or substitute | #2696/7560981362 |
| Supply Plan 132's original host/project warm evidence or close the claim; no substitute/spend | #2696/7590653132 |
| Decide Plan 94 94-P's explicit Release 18 carry and CC-13 owner go; retain paid-safety limits | #2696/7605834375 |
| Provide/withhold the named Windows, Linux, Safari/HEVC, tester and native venues; supply Plan 118 RC-9's signed real-scene proof | standing `releases/17.md` owner ledger |
| Authorize the bounded #4018 runner fix; choose a protected browser sentinel host or preserve `example.com` | #2848/7609701129, #2795/7609561878 |
| Provide a second GitHub token/account or approve reducing concurrent automation; retain the standing security/history actions | standing `releases/17.md` owner ledger |

## Next

At the next hourly check, verify the H3 receipts, Plan 122/35/127/116 records, #4018 owner disposition and Plan 128 CR-9 row. Re-run `boards.py health 17 --only unanswered`, the three `task ready` readers and `release_branches.py check 17`; do not mistake reader repair for card acceptance. Re-check cadence and malformed-envelope recurrence at the next deep audit. The scheduler remains unchanged.
