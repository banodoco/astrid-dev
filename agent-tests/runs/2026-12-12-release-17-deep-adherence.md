# Agent-test run — Release 17 deep adherence audit, 12 December 2026

**Window** 11 Dec 09:25:09 UTC through 12 Dec 09:25:09 UTC. **Dev main** `49f0a9ba55aca5c0d60495b186d52c56a61bcce7`. **Trigger** scheduled daily review. **Run by** release-17-lead with one independent Astra High reviewer in a fresh session. Two Luna helpers checked the role duties and timelines. The reviewer rechecked their interpretations against original comments. The Lead independently checked the host schedule, turns, task records, repository ancestry and CI.

## Governing finding

A long direct turn can prevent a scheduled check while the lane continues to work. H3 kept producing evidence during a 161-minute turn. An activity counter alone missed the lost supervision. Return after a bounded handoff and let the next check or direct result pick up the run.

## Round 1

The [adherence procedure](../../agent/roles/leader/adherence.md) covered the Lead, all three orchestrators and dispatchers, author and reviewer receipts, qualification, 21 active plans and completed Plan 122. The review indexed 1,216 relevant board messages from 1,455 repository comments. It used the last three Lead zooms 7619345376 (corrected by 7619390629), 7642344197 and 7648261230. The ordered stop 7622298204, handover 7630765706 and takeover 7633519878 explain the shared break. The generic quiet identity on #2694 is a Plan 94 release receipt, not another active orchestrator.

| Case and duty | Result | Evidence and correction |
|---|---|---|
| [Lead](../../agent/roles/leader/lane-orchestrators.md) answers within an hour, checks test IDs, uses external cursors | Miss | #2696/7648524608 and 7647567762 counted the Lead's own ACK and ANSWER as cursors. Keep the last external read for every board and report numeric flags. Track the last scheduled check separately from general traffic. |
| [Core](../../releases/17/briefs/core.md) protects independent reviews and the proof boundary | Pass with routing correction | 38-L7 accepted 7648626115. 7648949534 keeps RS1a open. QUESTION 7645136483 was invisible to the unanswered reader but answered 7645427008. Use REQUEST or BLOCKED. Apply an existing stop without asking twice. |
| [H3](../../releases/16/briefs/h3.md) reconciles the lane at :15/:45, including waiting jobs | Miss | Last scheduled STATUS 7646396770 at 06:31. The active schedule was intact. The direct turn ran 06:39:41–09:20:10 across six scheduled times. No intervening scheduled STATUS. LF-2 accepted 7648970222. |
| [Dependable](../../releases/16/briefs/dependable.md) protects held proofs and reads the plan boards | Miss | 7648883657 correctly held both Plan 125 proofs but its #3345 cursor predates planner receipt 7634899002. Read through the dependency ruling before admission. |
| [Dispatchers](../../agent/roles/dispatcher.md) retain original holders and report on changes or at least hourly | Mixed | Core 7648790354 has slot, flags and cursors. H3 7649042548 lacks cursors. Dependable 7648492257 lacks flag counts and points to its own earlier message. The quiet :10 wake was real. No replacement or extra tick. |
| [Workers](../../releases/17.md#release-17-worker-routes), [reviewers](../../agent/roles/manager/review.md) and [qualification](../../agent/shared/workstreams/release-qualification.md) | Held correctly | 7649098331 confirms original LF-3 worker. RS1a 7647784117 and 7648235483 bind the same reviewer to an unchanged tree. No additional review or approval inferred. #2757/7642789688 is handover only. No candidate GO. |

### Flags and response time

Of 59 REQUEST, 43 BLOCKED and one QUESTION, 97 had a recipient reference. The one delayed recipient reference, 7622181739, spanned the owner stop. Four other asks were covered by 7637973409 and 7638268335, 7644627308, 7645427008, and 7647784117 with 7648235483. Owner item 7642788648 was resolved at 7644020196. The D9 decision 7648165835 remains open. The one-hour agent rule does not impose an owner deadline.

Core sent 32 and H3 27 requests or blocks to Lead. A literal numeric [flags line](../../agent/shared/workstreams/flags.md#counts) was present in 5/28 Lead, 34/34 Core, 13/20 H3 and 18/40 Dependable orchestrator home-board STATUS messages, including prior sessions and supplemental reports. The corresponding dispatcher counts were 23/32 Core, 25/47 H3 and 0/27 Dependable. These are syntax counts. Missing defaults and totals prevent reliable attribution of every self-decidable, repeated, misrouted, answered or returned flag. Do not infer zero. Include the fallback, deadline and work that can continue. No unexplained agent decision older than an hour, orphan formal HOLD or new retry breach was established. A mention alone is insufficient proof of movement.

### Plan checks and stall decisions

Health counted **18 task rows marked done across five plans**. This includes a completed review that returned HOLD and three scope-limited hardware records. Fourteen other plans had open rows with no tick. Flow counted 18 starts and 14 acceptances in its rolling window. These measures answer different questions. US-PI-E closed on the board just before cutoff but its row was still open on the checked main.

| Plans | Evidence and next responsible action |
|---|---|
| 38, 121 | L6 and L7 accepted. Core keeps Runtime frozen on 054a9fa9. Lead owns [#4199](https://github.com/banodoco/astrid-dev/pull/4199) for the counted start. Core must record the authentic verdict before supervised L9. Reconcile XC-2 with the actual 38-L integration before repinning. |
| 09, 63 | Keep 09-B3 and B4 at D9. No unsupported disk allowance. C and D were evidence only. E closed 7649106832 after repeated key construction consumed 82.8% of the baseline in one comparison. Retire that approach, preserve US-PI and Undo gates. |
| 94, 122 | Agent #751 landed at fc7f5221 and #778 at 5dc3c137. ER-L, ER-L1 and ER-L4 retain explicit missing hardware and live claims. 94-P stays in 18. No publication. |
| 70 | R recorded HOLD. R1.2, R1.3 and LF-2 accepted. 7648571341 reports 102 new Ubuntu failures, 12 absent cases and a Darwin timing failure. Keep the original holders. Check LF-7, LF-9 and ID-1 against actual admissions. LF-8 waits for Agent #779. No blanket retries. |
| 126, 125 | RS1.8 through .14 accepted. Hold .15 until 38-L, a compatible pair and EA-2f. Dependable alone accepts or releases the two reserved proofs. EA-3c stays parked for 18. |
| 66, 67, 116 | Keep integrated review with 67. P1-S requires the original disposition. CS-8 waits on exact shared proof and Lead tooling #4046. #4044 closed at 08:22 UTC. Pack 48442103698 at d6bf19b4 ran a placeholder. No proof credit for that job. |
| 87, 35 | Dependable checks five missing Linux IDs after integrated 38 Agent. S35-4a1 also needs integrated XC-2 and reconciled Runtime. Do not launch an incompatible pair. |
| 128, 31, 90 | CR-10 remains blocked in 17 on CR-9 in 18 under D6. Lead retains ordering, no sixth attempt on RS1.3a. Respect 31 carry decisions and 90's closed release slice. |
| 93, 118, 132 | Wait for the tester and Windows witness, RC-9 owner proof, and original project with the 5090 host respectively. No new spend or replacement venue. |
| 124, 127 | QP-1/2 open and QP-3/4 held. Keep the named host and owner gate. No open 127 task row and no additional launch from this audit. |

### Product receipts

The 12 product acceptance messages below cover 18 repository heads. GitHub comparisons show every head at or behind its named plan tip. The checked tips predate the post-window LF-3 fast-forward. Across linked and additional numeric citations the Lead resolved 108 distinct workflow runs, including the pack placeholder. Run metadata establishes identity and outcome. The detailed log and ancestry checks below cover acceptance claims, without certifying unrelated jobs or every intermediate status prediction.

| Plan and task | Repository | Receipt | Plan tip | Workflow | Result |
|---|---|---|---|---|---|
| 38 38-L6 | astrid-runtime | [4e1518b0](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7617058728) | 054a9fa9 | [48746378424](https://github.com/banodoco/astrid-runtime/actions/runs/48746378424) | diagnostic child |
| 126 RS1.9 | astrid-runtime | [bffc7e36](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7621874473) | 56fd5cd0 | [48546310769](https://github.com/banodoco/astrid-runtime/actions/runs/48546310769) | pass |
| 126 RS1.9 | astrid-agent | [0c1e2c0f](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7621874473) | 7170207b | [48546321682](https://github.com/banodoco/astrid-agent/actions/runs/48546321682) | pass |
| 126 RS1.9 | astrid-app | [dbb94798](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7621874473) | c625ee50 | [48545528684](https://github.com/banodoco/astrid-app/actions/runs/48545528684) | pass |
| 70 R1.3 | astrid-agent | [38525453](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7636326684) | 15789448 | [48878524405](https://github.com/banodoco/astrid-agent/actions/runs/48878524405) | pass |
| 126 RS1.10 | astrid-app | [9dfdd09a](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7636340478) | c625ee50 | [48874790477](https://github.com/banodoco/astrid-app/actions/runs/48874790477) | pass |
| 126 RS1.11 | astrid-agent | [d57ae90c](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7638783419) | 7170207b | [48876140290](https://github.com/banodoco/astrid-agent/actions/runs/48876140290) | inherited failure |
| 126 RS1.11 | astrid-app | [3aab3038](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7638783419) | c625ee50 | [48889216922](https://github.com/banodoco/astrid-app/actions/runs/48889216922) | pass |
| 126 RS1.11 | astrid-runtime | [b31c1a2f](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7638783419) | 56fd5cd0 | [48876455181](https://github.com/banodoco/astrid-runtime/actions/runs/48876455181) | pass |
| 70 R1.2 | astrid-agent | [b56e67ea](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7639924919) | 15789448 | [48897632470](https://github.com/banodoco/astrid-agent/actions/runs/48897632470) | pass |
| 126 RS1.12 | astrid-agent | [9df6926b](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7639979271) | 7170207b | [48901350680](https://github.com/banodoco/astrid-agent/actions/runs/48901350680) | pass |
| 126 RS1.8 | astrid-runtime | [56e0871d](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7640187823) | 56fd5cd0 | [48905322398](https://github.com/banodoco/astrid-runtime/actions/runs/48905322398) | pass |
| 126 RS1.8 | astrid-app | [ef425ad8](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7640187823) | c625ee50 | [48899357867](https://github.com/banodoco/astrid-app/actions/runs/48899357867) | pass |
| 126 RS1.13 | astrid-runtime | [56fd5cd0](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7641797369) | 56fd5cd0 | [48914589726](https://github.com/banodoco/astrid-runtime/actions/runs/48914589726) | pass |
| 126 RS1.14 | astrid-agent | [7170207b](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7642421971) | 7170207b | [48915200631](https://github.com/banodoco/astrid-agent/actions/runs/48915200631) | inherited failure |
| 126 RS1.14 | astrid-app | [c625ee50](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7642421971) | c625ee50 | [48915202231](https://github.com/banodoco/astrid-app/actions/runs/48915202231) | pass |
| 38 38-L7 | astrid-runtime | [054a9fa9](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7648626115) | 054a9fa9 | [48953692855](https://github.com/banodoco/astrid-runtime/actions/runs/48953692855) | pass |
| 70 LF-2 | astrid-agent | [15789448](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7648970222) | 15789448 | [48954041938](https://github.com/banodoco/astrid-agent/actions/runs/48954041938) | pass |

38-L6 ran on 9d20a00f, whose only parent is 4e1518b0 and only change is the CI workflow. All three host-spawn jobs passed. Other jobs failed, as limited by 7617005455. For RS1.11 and RS1.14 the candidate and baseline logs show the same failing shot-only layer merge test against 48877497344 and 48916256017 respectively. See 7637589121 and 7642349338. Neither represents a green suite.

## Synthesis

Waiting on a hosted job occupied the same turn needed for independent checks. Other delays came from a common integration dependency or from missing handoff records. Keep active jobs visible separately from eligible work.

## Changes

1. **Keep scheduled checks short.** H3 received #3900/7649155881. Bounded delivery allows scheduled supervision to resume. Keep a single active schedule. A long CI job needs a named reader at the next check.
2. **Make unanswered work visible.** Lead filed [#4202](https://github.com/banodoco/astrid-dev/issues/4202) for the QUESTION vocabulary gap. Core received #2686/7649188891. Use external cursors and numeric flags under the [run contract](../../agent/shared/run-contract.md). Dependable received #2795/7649188074 and #3192/7649188462. H3 dispatcher received #3149/7649189270.
3. **Clear a shared dependency once.** 38-L affects four downstream integrations. One reconciliation and verified pair take priority over new dependent authors. #779 has one full comparison running on 36dd3357. Do not count the PR shard as full CI.

## Round 2

After the cutoff, H3 routed the conditional LF-4 handoff in 7649203287 and the next regular LF-7 and LF-9 admission checks in 7649215936. Instructions alone do not count as starts.

H3 acknowledged the correction in 7649163918. A scheduled wake at 09:30:08 produced STATUS 7649228658 with numeric flags, cursors and the actual admission order. LF-7 and LF-9 have priority over ID-1 at the next ordinary dispatcher pass. The original dispatcher accepted LF-3 at 09:30 UTC, 7649176615, with five exact passes from 48957444263. Plan 70 advanced to 6d712a30. The acceptance belongs to the next window. No proof, publication, spend or scope gate changed.

## Owner questions

| Question | Answer |
|---|---|
| Can 09-B3 use an allowance for first-write directory metadata under D9? | Existing [question 7648165835](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7648165835) pending. Preserve the hold. |

## Next

At the next hourly pass verify #4199, the 38-L freeze, #779 and the latest external cursors. Check whether scheduled H3 receipts continue after :45. Repeat the independent audit at the next daily wake or launch condition.
