# Lane brief — dependable

**Lane:** dependable
**Releases:** 16, continuing in 17, 18
**State:** running in Release 17. Release 16 work continues on its recorded refs under the new lane allocation.

> **Restart · 11 Dec 2026.** The [owner restart recorded by the Lead](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7633519878) applies to the new Codex team only. Retired sessions, stale wakes and old waiters remain stopped. Each deployer waits for ACTIVATE addressed to its new session. Existing holds, proof gates and owner decisions stand.

**Go:** given on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): owner-authorized run of Plans 93, 94, 38 and 79 in Release 16 to the cut, and of Plan 31 as a fifth active plan (owner, 29 November), CPU and Linux scope (see Rulings). Cut: Friday 4 December 2026. The owner added Plan 90 on [1 December](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297204069).
**Orchestrator:** sign-off `dependable-orchestrator`, owner-appointed Codex Cloud thread `6b20cf46-16e8-83ed-be7d-02f47bd3e042` for Release 17 ([first STATUS](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7724661733), 15 Dec 2026). The [previous session](https://github.com/banodoco/astrid-dev/issues/3168#issuecomment-7721036599) stopped its wake at 02:22:47 UTC. The [final pushes](https://github.com/banodoco/astrid-dev/issues/3168#issuecomment-7721197237) preserved WS-12 at VibeComfy `89c4e692` and WS-16 at Agent `2f8930a5`. Own [Plan 90 integration and proof](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7724553692) while controller custody is reconciled. Verify the first :05 wake separately. This assignment grants no worker start or Release 18 authority.
**Reviewer:** started by the orchestrator, one fresh session per review, by the [review workstream](../../../agent/roles/manager/review.md), on the route in Rulings (review route)
**Board:** [`board: lane dependable`](https://github.com/banodoco/astrid-dev/issues/2795). Earlier messages are on [#2086](https://github.com/banodoco/astrid-dev/issues/2086).

**Precedence:** this brief wins over the orchestrator skill for the dependable lane. The [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches, merges and pull requests follow [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Restart handoff

[Release 17 handoff](../../17/handoff.md) · [Last lane report](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7622247213) · [Last deployer report](https://github.com/banodoco/astrid-dev/issues/3192#issuecomment-7621547134)

**First pass after the owner restart**

- **Lead.** Verify a live reporting route before dispatch. [#3192](https://github.com/banodoco/astrid-dev/issues/3192) was reopened by the Lead on 11 Dec 2026. Reconcile the recipient session and cadence against [Check-ins](#check-ins) before using any old launch text. **Lead ruling, 11 Dec.** The [4 Dec inclusion ruling](../../17.md#rulings) and [7 Dec handoff](https://github.com/banodoco/astrid-dev/issues/3240#issuecomment-7488373566) govern LM-6 and final review only. Preserve the existing R17 responsibility and exact branch despite the older whole-plan R18 entry. No second author. S35-6 has no R17 admission under the named rows. Leave it open pending owner scope and prerequisites. For 87-06 use the frozen R17 tuple identified by the Lead after 87-05, never a guessed R16 build. Hold until the owner approves the quiet Linux venue and run. No current tuple or machine authorization is implied.
- **Orchestrator.** [87-05](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7643684389) needs the verified 38 landing and executed Linux IDs. Check actual results against the selected tests before requesting a slot for gaps. S35-4a1 also needs integrated 121 XC-2. Keep [93’s trace](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7643767091) with H3 for P1-S. Include a `flags:` line in every STATUS.
- **Dispatcher (deployer).** Zero eligible starts at pause. Read current rulings and run `task ready --lane releases/16/briefs/dependable.md --held`, then use `--free` with actual openings. Preserve both 125 holders. On 125, only start admitted cards and deliver replies. Verify before ACK. Refer disputed ownership, declines and proof to the orchestrator.
- **Release 18 continuation.** EA-2f (`dependable-EA-2f-e1`) keeps its holder. [Lead ruling, 11 Dec](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7622181739) on the combined schema applies once activated. Have an independent Runtime reviewer check schema closure on the combined e904dfd7 and bffc7e36 tree. Only after a positive review may the existing holder record both newly computed digests in `runtime_protocol/timeline_commit_validation.py` and `tests/test_update_jobs.py`. Neither old digest applies. Regenerate by the normal tooling, rerun the eight Runtime and five Agent selectors, and stop on a moved base, other conflict or failed gate. Respect the [single Agent writer order](../../17.md#rulings). [EA-3c](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7596059932) (`dependable-EA-3c-e1`) stays parked until a capable venue or owner disposition.

## Outcome

Dependable carries forward selected Release 16 work. It does not gate the Release 17 freeze or Plan 124. Desktop and Windows remain unqualified.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [93 ComfyUI Desktop and existing environments](../../../plans/93-comfyui-desktop-and-existing-environments/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Keep the Windows and tester gates. The incomplete review has used 1/1. Earlier dependencies follow. The App implementation landed as `0f19740f` ([release-slice receipt](https://github.com/banodoco/astrid-dev/issues/2849#issuecomment-7447548023)). CD-3 and CD-4 are closed, record only, against their Release 16 landings (Lead DECISION [7570842545](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7570842545) and [7571402980](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7571402980)). [CD-5 and CD-0L](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7573108968) need the served build, [tester handoff](https://github.com/banodoco/astrid-dev/issues/2414) and real Windows Desktop. Record [tester](https://github.com/banodoco/astrid-dev/issues/1952) and Windows results on the named build. No worker. | `banodoco/VibeComfy: release/18/plan-93` at `62e8b4aa84faa631ca89e031b0604a61cb1a0287`; `banodoco/astrid-app: release/18/plan-93` at `16e9f0c32b22f09ef6024b5308031ecdd0bd1b2c`; `banodoco/astrid-agent: release/18/plan-93` (not yet cut). [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/16/briefs/dependable.md). |
| [79 Local media of any size](../../../plans/79-local-media-any-size/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Continue LM-6 on its existing task ref and retain final review. Require the frozen installation and approved Linux venue. Earlier dependencies follow. The [LM-6 handoff](https://github.com/banodoco/astrid-dev/issues/3240#issuecomment-7488373566) names Release 17. The 3 Dec whole-plan listing predates the 4 Dec R17 continuation for LM-6 and final review. Orchestrator only, frozen installed stack and approved Linux venue, then review. | `banodoco/astrid-agent: release/18/plan-79` (not yet cut); `banodoco/astrid-app: release/18/plan-79` (not yet cut); `banodoco/astrid-runtime: release/18/plan-79` (not yet cut). Dev `task/79/LM-6` stays at `2d71dc7785cad1755dc7167abbe8a4b40c444384`. [Prior bases](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/16/briefs/dependable.md). |

## Queue

See the [Release 17 rulings](../../17.md#rulings) and the task records for [87](../../../plans/87-render-works/tasks.md), [93](../../../plans/93-comfyui-desktop-and-existing-environments/tasks.md) and [125](../../../plans/125-element-runtime-adapters/tasks.md). Core owns 38 and 94. Plan 35's carried rows left this lane on 16 Dec 2026 for Release 18's [fixes lane](../../18/briefs/fixes.md) ([Lead RULING](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211)). Plan 132 left this lane for Release 19's [generation-speed lane](../../19/briefs/generation-speed.md) (owner-reviewed draft, 19 Dec 2026); its remaining `M` row follows it.

For Plan 35, preserve Agent `release/16/plan-35` at `f59cc40cba7f25872def3be4603fd78a10bf1431` and Runtime `release/16/plan-35` at `c7019b00f270a1cb173d9e4f0bf9852c95a3147c`; its Release 18 rows are the fixes lane's. For Plan 87, preserve the Release 15 plan refs Agent `a2ca3b7f7780891997a5ac8ee41c42631c066882`, Runtime `753d39911db5b7bc3117d871898a75c1f624601d` and App `7040f5f6735df30c73c2b4312390fa5390a37172`.

Plan 93 continues from Agent `release/16/plan-93` at `93515dba8276200ba3557d17c3b1ce8a9ce272d6` and App `release/16/plan-93` at `cc1d48f016fde55ad6b0609c619d8a4bcec56823`. Retain [App #413](https://github.com/banodoco/astrid-app/pull/413) and the [59 focused Desktop cases](https://github.com/banodoco/astrid-agent/actions/runs/47383469467) as earlier evidence.

## How it runs

**Option:** packets. This legacy option identifies the deployer procedure. Keep its card gates. The [Release 17 worker routes](../../17.md#release-17-worker-routes) override older launch examples and browser delivery instructions for native work.

**Release 17 routing, 15 Dec.** Follow the [owner’s worker and helper routes](../../17.md#release-17-worker-routes). N uses Muse Ember. X uses GLM-5.4 via Modal and S uses Astra high, both with Muse Ember helpers. Preserve holders and review limits. No new spend or automatic fallback.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the board and resume from its last STATUS. Pull Dev main at each check-in and reinstall skills if `agent/` changed.
- **Dispatch.** Adopt current holders first. Follow the [Release 17 worker routes](../../17.md#release-17-worker-routes) for author, diagnosis and review work. Keep one writer per function.
- **Proof.** Prove the scratch merge on hosted Linux CI. Post command, SHA, run ID and counts.
- **Reviews.** The orchestrator requests only the review rows each plan names, within their budgets. Plan 90 RS1 closed its blocking rows. [Release review rule](../../17.md#rulings)
- **Merges.** Dependable runs the hosted Linux train. Post `GATE: <PR> <run id> new=0` before merge. [Agent A landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7370664822). B timed out on two shards. B and Runtime #151 carry to Release 17.
- **Check-ins.** Follow [Check-ins](#check-ins).
- **Release 17 programmatic dispatch.** The orchestrator supervises the existing [dispatcher](../../../docs/task-dispatch.md). Check the serving state, last pass, holders, spent deliveries and current brief hash before a supervised preflight. A replacement needs its own Lead ACTIVATE and an unexpired card permit. Old permits expire 15 Dec 06:00 UTC. Keep landing cards, comparisons, reviews and T cards with the orchestrator. Send `waiting_native` to the Lead for the verified Astra high handoff. No duplicate take. Escalate a stalled handoff at 15 minutes. Follow the [Release 17 cadence and holds](../../17.md#rulings), with one supervised first pass and `--limit 1` per authorized pass. Keep the approved plan and card exclusions. Give release landings priority. Never start the first pass during a landing comparison.

## Check-ins

Follow the [check-in workstream](../../../agent/shared/workstreams/check-in.md#hourly).

| Role | Cadence | End condition |
| --- | --- | --- |
| Dependable orchestrator | Hourly at :05 (owner, 14 Dec 2026: hourly-only, see [Release 17 rulings](../../17.md#rulings)); between wakes only minimal turns for S handoffs, relays, pass restarts, Lead messages and Plan 90 blocks | Lane complete or owner stops it |
| Previous deployer | [Stopped](https://github.com/banodoco/astrid-dev/issues/3192#issuecomment-7660382696). Keep its timer off. | No separate deployer launch |
| Programmatic dispatch | At each orchestrator wake (:05) and whenever a pass the orchestrator started exits, one ordinary pass and one `--native-parent` pass, each `--limit 1` until the Lead widens it, with `waiting_native` routed to the Lead ([cloud commands](../../../docs/task-dispatch.md)) | Lane complete, owner stops it or the permit expires |

The orchestrator records Plan 93 evidence. Route cross-lane decisions and owner requests through the [Release 17 Lead](https://github.com/banodoco/astrid-dev/issues/2696).

## Roles

- **Orchestrator:** accountable for every plan in this lane and answers to the owner. It may cut plan branches, merge a task into its plan branch, decide chat recovery and assign reviews, and post on boards. Signs `dependable-orchestrator`; session `6b20cf46-16e8-83ed-be7d-02f47bd3e042`. Since the switch to a deployer it also does the plan managers' judgement, as [orchestrate a deployer lane](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) says: it runs the plans' reviews and holds Plan 79 LM-6 on its exact task branch.
- **Deployer:** `dependable-orchestrator` (supervising its lane on the owner-hosted manager after verified activation, with the old Mac `dependable-deployer-manager` cancelled). Plans: 90, 93. Plan 128 left for Release 19's [portable-generation lane](../../18/briefs/portable-generation.md) (`R19-PG-PLAN128-HOLDER-TRANSFER`, 25 Dec 2026). Plan 132 left for Release 19's [generation-speed lane](../../19/briefs/generation-speed.md). Plans 31 and 87 left this lane for Release 18's [fixes lane](../../18/briefs/fixes.md), 124 for its [portable-generation lane](../../18/briefs/portable-generation.md) and 127 for its [fixes lane](../../18/briefs/fixes.md). Their earlier Release 17 assignments move with them — 124 (Plan 124: QJ-1, QJ-1b, QG-1, QG-2, QG-8 and QG-9 plus only the conditional QJ-3, QJ-4, QJ-5, Q7-A and Q7-B assignments below, Lead RULINGs on #2696 and #3168, 13 Dec 2026, QG-9 and QG-8 added by the Lead, 14 Dec 2026; Plan 127: DP-7 and DP-8 only, Lead, 14 Dec 2026, as Plan 127's outside dispatcher). Plan 35 left this lane on 16 Dec 2026 for Release 18's [fixes lane](../../18/briefs/fixes.md) ([Lead RULING](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211)), and its S35-4a1 row is agent-green's. It follows [deployer](../../../agent/roles/dispatcher.md) and the [Release 17 worker routes](../../17.md#release-17-worker-routes), and uses the [chat start message](#start-messages). Only admitted deployer rows. Hand checks, Plan 79, 87-05/06, CD-5/CD-0L and 132 M go to `dependable-orchestrator`. It starts every admitted Plan 125 card and delivers its messages: route N through Ember and route X through GLM-5.4 via Modal with Muse Ember helpers. Plan 125's proof judgements, acceptances, releases and plan merges stay with `dependable-orchestrator`, and the deployer accepts, releases or merges none of them (Lead RULING [7592713586](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7592713586), 10 Dec 2026). It starts every two-repository card as one assignment whose start message names both repositories and plan branches; its READY-PROOFs always go to the orchestrator (Lead, 8 Dec 2026). At most 9 open writers and 4 new starts per tick (9 from 6: [Lead RULING 7679627386](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7679627386); 9 because QJ-1's holder is still open. The six Release 17 landing-card holders keep their slots and two slots are for dispatcher cards from Plans 90 and 35; landing cards keep priority. The cap is unchanged by Plan 35's move). Outside these exceptions it accepts each READY-PROOF that passes `task accept`; the rest go to `dependable-orchestrator`. Worker chats post on their plan board to `dependable-orchestrator`. Deployer board: [`board: lane dependable deployer` (#3192)](https://github.com/banodoco/astrid-dev/issues/3192), for the deployer's STATUS and its own problems, to `dependable-orchestrator`; the Lead reads it at each check-in.
  - **Plan 124 installed qualification.** Under the [16 December Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7789384475), Dependable is the sole dispatcher. Each assignment below applies only once Qualification records its exact [task](../../../plans/124-release-17-qualification/tasks.md) and verifies the issue mapping. Stop on any ID conflict. Qualification stays independent. Keep #4905 and #4906 separate.
    - QJ-3 (#5021) gives Dependable the test-only Agent pre-update hook, installed refusal check and separate CPU generation proof.
    - QJ-4 (#4909) gives Dependable supervision of the separate App assignment only. H3 retains technical ownership, file scope, review handoff and browser cleanup.
    - QJ-5 applies only if the final updater observation needs its own row. Serialize Agent changes with QJ-3. Recheck the exact owned operation’s unit after completion and before teardown.
    - Under the [Q7 ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7794236130), Dependable is the sole conditional dispatcher for Q7-A (#4905, cancellation) and Q7-B (#4906, unclean restart). Limit each to its observer and test pair in [Plan 124](../../../plans/124-release-17-qualification/tasks.md). One Agent writer serializes both with QJ-3 and QJ-5. Only the QJ-3 owner may integrate authorized observers through `scripts/ci_journey.py`, `tests/test_ci_journey.py`, `.github/workflows/journey.yml` and `tests/test_journey_workflow_artifacts.py`. Preserve the single hook. No new start or execution grant. Require independent review before a separate execution GO. Qualification accepts each witness independently.
  - Before any of these starts, verify controller and holder custody, the explicit card, frozen base, exact files, review boundary, approved zero-cost route, fresh brief hash, new card-specific permit and addressed ACTIVATE. No blanket grant. This ruling changes no holder, attempt, worker route or spending limit and authorizes no start, hosted run, product change or landing.
- **Ember:** on (owner, 8 Dec 2026). N cards run as Muse Ember workers by [Deploy Muse Ember workers](../../../agent/roles/dispatcher/ember.md), with no Ember cap. Until `task ready --free` prints `ADMIT EMBER` lines, start each N card it admits with `ADMIT START` in Ember instead of ChatGPT.
- **Programmatic dispatch:** on
- **Stopped plan managers:** r16-p31-manager, r17-p35-manager, r16-p79-manager, r17-p87-manager (Plans 87 and 125), r17-p125-manager, r16-p90-manager and r16-p93-manager hand over by [switch a lane to a deployer](../../../agent/shared/workstreams/switch-to-dispatcher.md), switch off their own check-ins and stop on the switch day; their threads are kept, paused.
- **Owner:** see [Owner only](#owner-only).

- **Plan board, Plan 31:** https://github.com/banodoco/astrid-dev/issues/2857
- **Plan board, Plan 35:** https://github.com/banodoco/astrid-dev/issues/2847
- **Plan board, Plan 87:** https://github.com/banodoco/astrid-dev/issues/2848
- **Plan board, Plan 90:** https://github.com/banodoco/astrid-dev/issues/2449
- **Plan board, Plan 93:** https://github.com/banodoco/astrid-dev/issues/2849
- **Plan board, Plan 125:** https://github.com/banodoco/astrid-dev/issues/3168
- **Plan board, Plan 79:** https://github.com/banodoco/astrid-dev/issues/3240
- **Plan board, Plan 128:** https://github.com/banodoco/astrid-dev/issues/3345
- **Plan board, Plan 132:** https://github.com/banodoco/astrid-dev/issues/3696 (opened at activation, astrid-dev#3697).
- **Lane coordination:** https://github.com/banodoco/astrid-dev/issues/2795
- **Manager board, Plan 132:** https://github.com/banodoco/astrid-dev/issues/3696

## Standing rulings

- **Plan 125 handoff, 27 Dec 2026.** The R19 receiving lane is [portable-generation](../../18/briefs/portable-generation.md). Preserve [R18 evidence #3168](https://github.com/banodoco/astrid-dev/issues/3168), custodies, holds and review counts. The following R18 entry is historical only.

> | [125 Element runtime adapters](../../../plans/125-element-runtime-adapters/plan.md) | 18 | [Cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) applies first. Element adapters stage 1 shipped in Release 17 at d4904ca609d2b57e4457b172f65a74ea771d478b. Pick up shared work from Release 18 main after 128. Earlier dependencies follow. Stage 1 RS1 closed. EA-2 builds on Agent `d7fce4e3` ([order](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7564437357)). [EA-2 and EA-3 continue in Release 18](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7560166323). EA-3b needs real Safari and a genuine HEVC-alpha fixture. The orchestrator owns acceptance and release under [Roles](#roles). | `banodoco/astrid-agent: release/18/plan-125` at `c5e44db0d988ef6a23fc4da320c45c30742ccc05`; `banodoco/astrid-dev: release/18/plan-125` at `3764a058eba44d424ce7205128320de136a38884`; `banodoco/astrid-runtime: release/18/plan-125` at `989517bdc987785229f2d4583fe79279ecfb676e`. [Prior branch history](https://github.com/banodoco/astrid-dev/blob/efc3820c31cdf4302e7b84a4df0e716b99a971ac/releases/16/briefs/dependable.md). |

Release 16 cut times, pins and named manager assignments below are historical. The [Release 17 rulings](../../17.md#rulings), current [Roles](#roles) and owner pause govern this handoff.

- **Records and branches (Lead, 7 Dec 2026, [deep audit](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7480732193)):** each plan's manager opens its own plan's `tasks.md` progress PRs, one per closed or claimed card, before its next dispatch; the orchestrator opens them for cards it closes itself, and the deployer once one runs the lane. No session deletes branches: close with `--branch-retained`.
- **Scope:** Release 16 is CPU/Linux. Desktop and Windows remain unqualified. Only the owner restores rows marked Release 17. No automatic paid rental. (Owner and Lead, 28 Nov)
- **Release 17 handoff:** the [owner moved unshipped work to the Release 17 Lead](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413464855). The [Lead assigned the dependable carry](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413487073) and [authorized the Plan 35, 87 and 93 managers](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7415083902). This work does not gate the freeze or Plan 124. Spend and live GPU are out. Maintain one writer per function across lanes.
- **Plan 93:** The owner restored CD-3L and CD-4L for pre-freeze evidence, and CD-5 and CD-0L for the published Windows build. The orchestrator owns follow-up. The owner shares the request and the orchestrator records the reports on [#2414](https://github.com/banodoco/astrid-dev/issues/2414). (Owner, 30 Nov)
- **Plan 94:** 94-C/D moved to Release 18. The Linux CPU offer names manual setup and says managed install is unavailable in Release 16. The release notes say it arrives later. 94-E is a compute check. (Owner and Lead, 29–30 Nov, 7259327660)
- **Qualification fixes:** Row 3 fixes the Release 15 Linux update stop. Row 1c aligns Runtime fixtures. [Final recipe](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7370180434): Agent `d6e0ef63`, Runtime `d4274c6b`, Qualifier-owned App manifest and two update journeys. Full proof starts by 13:00Z and eligible fixes land by 18:00Z. Phase 1 starts at 08:00Z on the [landed tuple](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7370664822).
- **Runtime pin:** At the 08:00Z freeze, App and Agent pin Runtime `6312cb56`, and Agent pins VibeComfy `c6c897c2`. The late tuple uses Runtime `d4274c6b`. The Qualifier generates the App manifest from the final authorized pair.
- **Agent VibeComfy pin:** Dependable is the [sole integrator](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7329495336). [NKD re-pin #719](https://github.com/banodoco/astrid-agent/pull/719) landed. [Cache order](https://github.com/banodoco/astrid-dev/issues/2090#issuecomment-7330003285) is 67 NKD, 68 AddGuide, 116 U4, 116 U6.
- **Plan 31:** Run its Release 16 slice and D1–D4 from `inputs.md`. The owner keeps O-1, O-2 and publication. [App #429 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7349500938) with the motion-pack pin. Only the actual frozen-tuple rehearsal R16-31-6 counts for publication. It precedes R16-31-G. The Lead runs G and the Qualifier owns the [R15→R16 update/rollback](../../../plans/115-release-16-qualification/checks.md) and each release PR's qualification row. (Owner and Lead, 28–29 Nov, 7251015779 / 7251036658)
- **Plan 79:** Open the pre-freeze PR by Wed 12:00Z with ready cards and the final Agent pin as a remaining claim. Run LM-6 and LM-R on the frozen tuple under row 2c. LM-R needs ACCEPT before cut. [Lead, 30 Nov](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7288914319)
- **Plan 90 seams:** The [Lead assigned](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7320363735) F4 to the WS-16 writer and Plan 35 to the orchestrator. S35-4a/b started on Runtime release main. Runtime landing and the Agent lock move wait for Plan 38 Agent. [Grant-dependent writes stay fail-closed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7327237765) pending revocation-aware action and publication proof. Independent entry approval keeps its existing scope. Plan 90 owns custody design. The orchestrator owns the Plan 35/TR-1 grant-write boundary proposal.
- **Scope within tasks:** The orchestrator decides in-scope changes that keep assertions. The orchestrator decides necessary adjacent, setup-only or reviewed fixture changes that preserve test intent, records them in `tasks.md` and tells the Lead. Send weakened assertions back. [Decision levels](../../../agent/shared/run-contract.md#who-answers-for-a-run)
- **Proof venue:** Use hosted Ubuntu and [R16-Q-F](../../../plans/115-release-16-qualification/checks.md#rulings). Repositories awaiting it use one reviewed scratch `ci.yml` run at a time. Compare by ID with R15 Runtime 45534428426 and Agent 45658943056. Local ARM64 failure alone is a venue result. The owner's computer is for quick checks. macOS and ARM64 qualification is Release 17. (Owner, 29 Nov). Cards whose repository is `banodoco/astrid-dev` prove on their records PR, through its `documentation-tests` shards, and the Ember runner dispatches no Focused proof for that repository. A READY-PROOF for such a card names the PR and its green run (Lead RULING [7583479835](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7583479835), 10 Dec)
- **Narrow proof:** Post `claims left:` on READY-PROOF and MERGED and copy it to Progress. Qualifier owns broad proof, journeys and cross-plan rows. A plan runs full CI once. Avoid archives, checksums, tree audits and acceptance tuples. End each MERGED with the [closed line](../../../agent/shared/workstreams/close-task.md). (Owner, 29 Nov)
- **Review:** The orchestrator starts a fresh independent Astra High review with read-only Luna helpers. Record the route, start, verdict time or refusal. Keep the agreed review budget and escalate an unresolved refusal to the Lead.
- **Blocked chat:** Preserve the task branch. Follow the [deployer procedure](../../../agent/roles/dispatcher/chatgpt.md#procedure) for admissions, delivery checks and dead chats. The earlier 29 Nov retry advice predates the switch.

## Context

- **Decisions and their reasons:** each plan's `inputs.md` and `tasks.md`; Plan 31's slice and owner decisions are in its `tasks.md` and `inputs.md`.
- **Skills:** the [run contract](../../../agent/shared/run-contract.md), [pipeline](../../../agent/shared/pipeline.md) and workstreams linked above; no lane-specific skill.

## Cut line and coordination

- **Release blockers:** the Linux update must succeed and the exact Runtime/Agent pair must qualify.
- **Carry:** Plan 38 continues in Release 17 under the accepted fallback.
- **Other lanes:** The [Lead reopened the H3 slice](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7343055459) for 67 default NKD, 68 CC-4 and clean CC-8, 70 CC-7a/b/c, and finished 116 extras.
- **CI:** astrid-agent and astrid-runtime CI are shared with the H3 lane. Dispatch `ci.yml` once per plan, when it is ready, and for proof runs on reviewed trees after checking the running runs.

## Owner only

- plan scope changes ([what each level decides](../../../agent/shared/run-contract.md#who-answers-for-a-run)), including bringing a Release 17 row back;
- booking or using real machines, and anything that spends money or needs a GPU;
- publication, and Plan 31's O-1, O-2 and owner decisions.

## Start messages

Use the [Release 17 worker routes](../../17.md#release-17-worker-routes) for every new launch. Keep the task content below and replace the old mode and delivery instructions for native work.

**Chat start message,** sent by the deployer as the first message of each fresh chat, in the unit's mode:

```text
You are <chat name>, the assigned author of ONE unit of the dependable lane. Follow agent/roles/worker/chatgpt-task.md in banodoco/astrid-dev; the lane brief releases/16/briefs/dependable.md on main is your authority and wins where they differ.
Unit: <unit> in plans/<PP>-<slug>/tasks.md on main. Outcome: <one line>. May touch: <the card's Scope>, and the fixtures its tests pin to. Must not touch: anything else.
Repository: banodoco/<repo>. Base: <the plan branch on the Base line of the plan's tasks.md> at <sha>. Commit on task/<PP>/<unit>, cut from that SHA, and push it. Open no pull request.
Verify the assigned checkout, exact base and repository access. If blocked, report the missing prerequisite. As Astra, use gpt-6-luna subagents for bounded checks and verify their results. Keep the sole holder and publishing authority.
Focused tests: <the card's proof command>. Clone, build and run them here first. If this chat has no network for git, don't post BLOCKED for it: edit through your GitHub connector, push, and let the hosted run on your exact tip be the proof. Leave out any merge, generate or vendor step you can't run, name it in claims left, and the orchestrator runs it (Lead, 8 Dec 2026). Then put them on your last commit as a trailer line, `Proof: <selectors>` (space-separated pytest node ids or Vitest files), so hosted CI records them on your push, and cite that run id. The orchestrator runs them on the merged tree.
Board: <board URL>. Every post of yours carries the header `from: <chat name>` and `from_session: <chat name>` (the name above, never the chat id: the tools match the card's recorded holder by that name), `to: dependable-orchestrator`, `to_session: session_011EzfW2jPWJ1svQWtYPVEnJ`. Post STATUS once your branch is pushed; end by posting READY-PROOF <repo> task/<PP>/<unit> <sha> <tests run with the CI run id, or "not run" and why> claims left: <none, or what these tests cannot show>, or BLOCKED <the decision needed, your recommendation, and what you carry on with meanwhile>. Decide yourself anything inside May touch that keeps every existing assertion, and list it in READY-PROOF. Keep each post short: what changed, the SHA, the tests. Then stop. Do not merge,…
```

## Launch

> **Historical launch text.** Do not send it during the pause. Confirm the host, session, board and current [lane slots](../../17.md#lane-slots) with the Lead before reuse.

The Lead or the owner starts a Claude Code cloud session with this message:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; you are dependable-orchestrator, a Claude Code cloud session. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead, on the owner's instruction. First adopt the lane from the Codex orchestrator's handover on #2795 (otto:workstreams/hand-over), set your hourly check-in as a scheduled task, read the lane board, and post one STATUS with your session ID.
```

## Deployer launch

> **Historical launch text.** Do not send it during the pause. Confirm the host, session, board and current [lane slots](../../17.md#lane-slots) with the Lead before reuse.

The owner pastes this into a new Codex-app thread that can use the browser, before the switch; it waits on standby until the Lead's ACTIVATE on #3192.

```text
You are dependable-deployer-manager, the deployer of the Release 17 dependable lane, starting on standby. Pull banodoco/astrid-dev main and install the skills into ~/.agents/skills. Save your board identity once: python3 scripts/boards.py whoami --as dependable-deployer-manager --set name=dependable-deployer-manager session=dependable-deployer-manager run=release-17-dependable-deployer board=3192. Set one scheduled check-in in this thread every 30 minutes at your lane slot, :10 and :40, and nothing more often (Codex app: an automation with rrule FREQ=HOURLY;BYMINUTE=10,40;BYSECOND=0; Antigravity: a scheduled task with cron `10,40 * * * *`). Use releases/17.md worker routes. N uses Muse Ember Standard. X uses GLM-5.4 via Modal and S uses Astra high, both with Muse Ember helpers. Run the scripts with `.venv/bin/python` where `python3` cannot import otto. Then post one first STATUS on your deployer board #3192 with python3 scripts/boards.py post --as dependable-deployer-manager, to release-17-lead. It names the automation, remaining shared writer capacity, and "standby". STANDBY: at each heartbeat, pull main and read #3192. Until it has an ACTIVATE RULING from release-17-lead, do nothing else and post nothing. ON ACTIVATE: change the automation to every 30 minutes (rrule FREQ=HOURLY;BYMINUTE=10,40;BYSECOND=0), the lane cadence in agent/shared/workstreams/check-in.md. Your role is agent/roles/dispatcher.md and your tick is agent/roles/dispatcher/chatgpt.md. Your brief is releases/16/briefs/dependable.md (Roles: your Deployer line, the plan boards, dependable-orchestrator). First adopt every open chat on the plan boards: the managers' HANDOVER posts, plus any held card or start record with no handover (switch-to-deployer, adopt step); start nothing on a card that already has a chat. Then tick. Post tick STATUS and your own problems (TOOL-FAULT, BLOCKED) on #3192 to dependable-orchestrator; card posts go on the plan boards. You judge nothing: anything needing a decision goes to dependable-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
