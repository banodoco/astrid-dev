# Lane brief — dependable

**Lane:** dependable
**Releases:** 16, continuing in 17, 18
**State:** running in Release 17. Release 16 work continues on its recorded refs under the new lane allocation.

> **Restart · 11 Dec 2026.** The [owner restart recorded by the Lead](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7633519878) applies to the new Codex team only. Retired sessions, stale wakes and old waiters remain stopped. Each deployer waits for ACTIVATE addressed to its new session. Existing holds, proof gates and owner decisions stand.

**Go:** given on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): owner-authorized run of Plans 93, 94, 38 and 79 in Release 16 to the cut, and of Plan 31 as a fifth active plan (owner, 29 November), CPU and Linux scope (see Rulings). Cut: Friday 4 December 2026. The owner added Plan 90 on [1 December](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297204069).
**Orchestrator:** Claude Code Cloud session `session_011EzfW2jPWJ1svQWtYPVEnJ`, signing `dependable-orchestrator` (owner, 12 Dec 2026; Codex 01a266c8-8249-7923-b184-49fc9dfcf5f1 is stopped). The orchestrator dispatches this lane itself on its Cloud machine; the Mac dispatcher 01a266c5-679e-7ac2-b156-b8cfb77a64ac (`dependable-deployer-manager`) is cancelled ([DECISION](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7659522568)).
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
| [93 ComfyUI Desktop and existing environments](../../../plans/93-comfyui-desktop-and-existing-environments/plan.md) | 17 | The App implementation landed as `0f19740f` ([release-slice receipt](https://github.com/banodoco/astrid-dev/issues/2849#issuecomment-7447548023)). CD-3 and CD-4 are closed, record only, against their Release 16 landings (Lead DECISION [7570842545](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7570842545) and [7571402980](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7571402980)). [CD-5 and CD-0L](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7573108968) need the served build, [tester handoff](https://github.com/banodoco/astrid-dev/issues/2414) and real Windows Desktop. Record [tester](https://github.com/banodoco/astrid-dev/issues/1952) and Windows results on the named build. No worker. | astrid-agent: `release/17/plan-93`; astrid-app: `release/17/plan-93` cut at `3fa332ac`; banodoco/vibecomfy: `release/17/plan-93` cut at `62e8b4aa84faa631ca89e031b0604a61cb1a0287`. |
| [79 Local media of any size](../../../plans/79-local-media-any-size/plan.md) | 18 | The [LM-6 handoff](https://github.com/banodoco/astrid-dev/issues/3240#issuecomment-7488373566) names Release 17. The 3 Dec whole-plan listing predates the 4 Dec R17 continuation for LM-6 and final review. Orchestrator only, frozen installed stack and approved Linux venue, then review. | astrid-agent: `release/16/plan-79` (head `5b7400774a4f81328d31130ab7925197dcb2be8f`, merged to release/16/main by [#714](https://github.com/banodoco/astrid-agent/pull/714) at `cf0708b1`); astrid-app: `release/16/plan-79` (head `e84afc570a09845c162260ab86fbaca23ac2c72a`); astrid-runtime: `release/16/plan-79` (head `8b504c8310c43b45cf6b7f0cfbc8f5a3a39a899d`); Dev `task/79/LM-6` at `2d71dc7785cad1755dc7167abbe8a4b40c444384` |
| [90 Workflow set-up exact plan](../../../plans/90-workflow-setup-exact-plan/plan.md) | 17 | The read-only WS-9 witness landed on Release 17 Agent in [#733](https://github.com/banodoco/astrid-agent/pull/733). Plan 94 uses the preview only. Grant-dependent apply stays disabled under the [Release 17 ruling](../../17.md#rulings). | astrid-agent: `release/17/plan-90`, cut at `d34703a3ed757d6847a62292ea900f766c8c3728`; joined `5661a4790748536121365a5b7e6eba4ea5e2da3f` as `e3fa5ed7cea090738bd308496f8e0459ecdca8af` (tree `5844b19b4c0f3b6d3a33b5a902382c253c74bf8d`; focused proof 22 pass, 5 inherited, new=0; [join receipt](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7443930152)). Retained task branch `task/90/ws9-preview-r2` at `d575aa83f1df22d6b219a2c365d407b9f459dc21`; VibeComfy: `release/17/plan-90`, cut at `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` (prior RS1.4 producer merge `cf4724e2`). Dev `task/90/ws-9-evidence-r1` at `6f9507a094599dd0aeab7c2cce3e501dd583596b` is evidence only |
| [31 Releases from astrid-dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 17 | Done in Release 17: every row of its Release 17 table is closed, and `R17-31-RL-1a` merged as `dc621528` on 5 Dec 2026. The App half landed on `release/17/main` as `703c851a` by astrid-app [#453](https://github.com/banodoco/astrid-app/pull/453) (squash, 13 Dec 2026; Lead merge; S review ACCEPT WITH CONDITIONS, 0 new by job and vitest name against the push runs at `97f68364`). RL-0 and the RL-1a remainder are Release 18 rows in its Historical table, and O-1 and O-2 remain owner work in Release 18 (Lead, 8 Dec 2026). | astrid-dev: `release/17/plan-31`, landed on main by [#2969](https://github.com/banodoco/astrid-dev/pull/2969) on 5 Dec 2026 and [#3527](https://github.com/banodoco/astrid-dev/pull/3527) on 8 Dec 2026, and no longer on the remote; astrid-app: `release/17/plan-31` at `9c0d3e3b788c1f26f5a4b011e3124e55212e75a3` per the [manager handoff](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7446051712). |
| [35 One home for user state](../../../plans/35-one-home-for-user-state/plan.md) | 17 | [S35-4a1](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7579927077) is an orchestrator client and lock update from integrated Runtime. Reconcile its older source pin first. S35-6 is open in the task file but absent from the inclusion list and depends on Release 18 rows and a native Pinokio venue. Do not dispatch it under R17 authority. | astrid-agent: `release/17/plan-35`; astrid-runtime: `release/17/plan-35`; astrid-app: `release/17/plan-35` cut at `3fa332ac`. |
| [87 The renderer works end to end](../../../plans/87-render-works/plan.md) | 17 | Orchestrator proof only. After 87-05, confirm the Lead’s frozen R17 tuple for 87-06 (its row still names Release 16) and obtain the approved quiet Linux machine with ≥35 GiB free. Run the 23-clip smoke before the film comparison. Standalone 87-03 and 87-I9 were carried. | astrid-dev: `release/17/plan-87` cut at `50ba2777`; astrid-agent: `release/17/plan-87`; astrid-runtime: `release/17/plan-87`; astrid-app: `release/17/plan-87` cut at `3fa332ac`, with the [film witness](https://github.com/banodoco/astrid-dev/issues/2848#issuecomment-7435268116) at `6a17ab1d`. |
| [125 Element runtime adapters](../../../plans/125-element-runtime-adapters/plan.md) | 17 | Stage 1 RS1 closed. EA-2 builds on Agent `d7fce4e3` ([order](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7564437357)). [EA-2 and EA-3 continue in Release 18](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7560166323). EA-3b needs real Safari and a genuine HEVC-alpha fixture. The orchestrator owns acceptance and release under [Roles](#roles). | astrid-agent: `release/17/plan-125` cut at `3280b4d652d3842ea8ba9bd2c7548d06dbfa2a46`, stage 1 at `d008045f720acab92d956c6ff2a0ffa8c606c9d0`; EA-2 source `d7fce4e35ece5bbc618c51fbf279a8f984b1157a`; astrid-dev: `release/17/plan-125` at `3764a058eba44d424ce7205128320de136a38884` ([#3855](https://github.com/banodoco/astrid-dev/pull/3855)).; banodoco/astrid-runtime: `release/17/plan-125` cut at `958814ba037c217d4b8435e45a26f330b316a4b5` (10 Dec 2026). |
| [128 Pack renderers, assembled by FFmpeg](../../../plans/128-pack-renderers-assembled/plan.md) | 17 | [RS1.3a and CR-9 carried to Release 18](https://github.com/banodoco/astrid-dev/pull/4021). No sixth attempt. | astrid-agent: `release/17/plan-128`, cut from `release/17/main` at `84602b4d3dc2978f15691ace1acf5449fbe2b5d9` (7 Dec 2026); astrid-app: `release/17/plan-128`, cut from `release/17/main` at `bf30631f044350cb0d787000d384cd15fe1775af` (7 Dec 2026); astrid-runtime: `release/17/plan-128`, cut from `release/17/main` at `def73d7c7042cda2d533c5a0756cdd20d897c5cc` (8 Dec 2026, for CR-3's Runtime half). |
| [132 Faster cloud takes](../../../plans/132-faster-cloud-takes/plan.md) | 17 | [One warm M round already approved](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7555580243). The owner runs it or supplies the original RTX 5090 host and project at `f7b2a7df`. Record the `prof.py` phase table and median against 290 s. No substitute rental or extra round. | astrid-agent: `release/17/plan-132`, cut from `release/17/main` at activation |

## Queue

See the [Release 17 rulings](../../17.md#rulings) and the task records for [35](../../../plans/35-one-home-for-user-state/tasks.md), [87](../../../plans/87-render-works/tasks.md), [93](../../../plans/93-comfyui-desktop-and-existing-environments/tasks.md), [125](../../../plans/125-element-runtime-adapters/tasks.md) and [132](../../../plans/132-faster-cloud-takes/tasks.md). Core owns 38 and 94.

For Plan 35, preserve Agent `release/16/plan-35` at `f59cc40cba7f25872def3be4603fd78a10bf1431` and Runtime `release/16/plan-35` at `c7019b00f270a1cb173d9e4f0bf9852c95a3147c`. For Plan 87, preserve the Release 15 plan refs Agent `a2ca3b7f7780891997a5ac8ee41c42631c066882`, Runtime `753d39911db5b7bc3117d871898a75c1f624601d` and App `7040f5f6735df30c73c2b4312390fa5390a37172`.

Plan 93 continues from Agent `release/16/plan-93` at `93515dba8276200ba3557d17c3b1ce8a9ce272d6` and App `release/16/plan-93` at `cc1d48f016fde55ad6b0609c619d8a4bcec56823`. Retain [App #413](https://github.com/banodoco/astrid-app/pull/413) and the [59 focused Desktop cases](https://github.com/banodoco/astrid-agent/actions/runs/47383469467) as earlier evidence.

## How it runs

**Option:** packets. This legacy option identifies the deployer procedure. Keep its card gates. The [Release 17 worker routes](../../17.md#release-17-worker-routes) override older launch examples and browser delivery instructions for native work.

**Worker routing, 12 Dec.** N (normal) goes to Muse Ember Standard. X (extra hard) goes to native Astra Low. S (super hard) goes to native Astra High. Instruct both Astra efforts to use Luna subagents and verify their findings. Keep the existing holders, proof and review limits. No new ChatGPT or Pro worker starts.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the board and resume from its last STATUS. Pull Dev main at each check-in and reinstall skills if `agent/` changed.
- **Dispatch.** Adopt current holders first. Follow the [Release 17 worker routes](../../17.md#release-17-worker-routes) for author, diagnosis and review work. Keep one writer per function.
- **Proof.** Prove the scratch merge on hosted Linux CI. Post command, SHA, run ID and counts.
- **Reviews.** The orchestrator requests only the review rows each plan names, within their budgets. Plan 90 RS1 closed its blocking rows. [Release review rule](../../17.md#rulings)
- **Merges.** Dependable runs the hosted Linux train. Post `GATE: <PR> <run id> new=0` before merge. [Agent A landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7370664822). B timed out on two shards. B and Runtime #151 carry to Release 17.
- **Check-ins.** Follow [Check-ins](#check-ins).
- **Programmatic dispatch (owner direction, 13 Dec 2026, relayed by release-17-lead).** `dependable-orchestrator` runs [`scripts/task_dispatch.py`](../../../docs/task-dispatch.md) from its Cloud session, once the per-route bindings ([#4683](https://github.com/banodoco/astrid-dev/pull/4683)) are on main and the Lead has posted ACTIVATE on #2795. Its first permit covers only Plans 90 and 35, in the order set by the Lead's [RULING](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7678924582) and [DECISION](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7679045981). Release 17 landing cards keep slot priority until the cut. Existing holders stay on the chat check-in. Routes follow the [Lead schedule](../../17/lead-schedule.md), through the permit's `routes`. N runs on Muse Ember in ordinary passes. X runs on GLM on Modal by `codex exec` in ordinary passes (`transport: cli`, the Codex unit runner's config, `key_env: MODAL_PROXY_TOKEN`). S is a native handoff in the orchestrator's `--native-parent` pass, which the orchestrator takes and runs on a fresh Opus subagent. T cards and reviews stay with the orchestrator. The first live pass is `--limit 1`, supervised by the Lead.

## Check-ins

Follow the [check-in workstream](../../../agent/shared/workstreams/check-in.md#hourly).

| Role | Cadence | End condition |
| --- | --- | --- |
| Dependable orchestrator | Every 30 min at :05 and :35 ([lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence); owner, 7 Dec 2026) | Lane complete or owner stops it |
| Deployer | Every 30 min at :10 and :40 ([lane cadence](../../../agent/shared/workstreams/check-in.md#lane-cadence); owner, 7 Dec 2026); STATUS on the confirmed successor or reopened #3192 when something changed, at least hourly | Lane complete or owner stops it |
| Programmatic dispatch | At each orchestrator wake (:05 and :35) and whenever a pass the orchestrator started exits, one ordinary pass and one `--native-parent` pass, each `--limit 1` until the Lead widens it, and every `waiting_native` handoff taken at once ([cloud commands](../../../docs/task-dispatch.md)) | Lane complete, owner stops it or the permit expires |

The orchestrator records Plan 93 evidence. Route cross-lane decisions and owner requests through the [Release 17 Lead](https://github.com/banodoco/astrid-dev/issues/2696).

## Roles

- **Orchestrator:** accountable for every plan in this lane and answers to the owner. It may cut plan branches, merge a task into its plan branch, decide chat recovery and assign reviews, and post on boards. Signs `dependable-orchestrator`; session `session_011EzfW2jPWJ1svQWtYPVEnJ`. Since the switch to a deployer it also does the plan managers' judgement, as [orchestrate a deployer lane](../../../agent/roles/orchestrator/orchestrate-deployer-lane.md) says: it runs the plans' reviews and holds Plan 79 LM-6 on its exact task branch.
- **Deployer:** `dependable-orchestrator` (dispatching its own lane on Claude Code Cloud since 12 Dec 2026; the Mac `dependable-deployer-manager` is cancelled). Plans: 31, 35, 87, 90, 93, 125, 128, 132, and 124 (QJ-1, QJ-1b, QG-1 and QG-2 only; Lead RULINGs on #2696 and #3168, 13 Dec 2026). It follows [deployer](../../../agent/roles/deployer.md) and the [Release 17 worker routes](../../17.md#release-17-worker-routes), and uses the [chat start message](#start-messages). Only admitted deployer rows. Hand checks, Plan 79, S35-4a1, 87-05/06, CD-5/CD-0L and 132 M go to `dependable-orchestrator`. It starts every admitted Plan 125 card and delivers its messages: route N through Ember and route X through Astra Low with Luna. Plan 125's proof judgements, acceptances, releases and plan merges stay with `dependable-orchestrator`, and the deployer accepts, releases or merges none of them (Lead RULING [7592713586](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7592713586), 10 Dec 2026). It starts every two-repository card as one assignment whose start message names both repositories and plan branches; its READY-PROOFs always go to the orchestrator (Lead, 8 Dec 2026). At most 6 open writers and 4 new starts per tick. Outside these exceptions it accepts each READY-PROOF that passes `task accept`; the rest go to `dependable-orchestrator`. Worker chats post on their plan board to `dependable-orchestrator`. Deployer board: [`board: lane dependable deployer` (#3192)](https://github.com/banodoco/astrid-dev/issues/3192), for the deployer's STATUS and its own problems, to `dependable-orchestrator`; the Lead reads it at each check-in.
- **Ember:** on (owner, 8 Dec 2026). N cards run as Muse Ember workers by [Deploy Muse Ember workers](../../../agent/roles/deployer/ember.md), with no Ember cap. Until `task ready --free` prints `ADMIT EMBER` lines, start each N card it admits with `ADMIT START` in Ember instead of ChatGPT.
- **Programmatic dispatch:** on
- **Stopped plan managers:** r16-p31-manager, r17-p35-manager, r16-p79-manager, r17-p87-manager (Plans 87 and 125), r17-p125-manager, r16-p90-manager and r16-p93-manager hand over by [switch a lane to a deployer](../../../agent/shared/workstreams/switch-to-deployer.md), switch off their own check-ins and stop on the switch day; their threads are kept, paused.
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
- **Blocked chat:** Preserve the task branch. Follow the [deployer procedure](../../../agent/roles/deployer/chatgpt.md#procedure) for admissions, delivery checks and dead chats. The earlier 29 Nov retry advice predates the switch.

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
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; you are dependable-orchestrator, a Claude Code cloud session. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead, on the owner's instruction. First adopt the lane from the Codex orchestrator's handover on #2795 (agent/shared/workstreams/hand-over.md), set your hourly check-in as a scheduled task, read the lane board, and post one STATUS with your session ID.
```

## Deployer launch

> **Historical launch text.** Do not send it during the pause. Confirm the host, session, board and current [lane slots](../../17.md#lane-slots) with the Lead before reuse.

The owner pastes this into a new Codex-app thread that can use the browser, before the switch; it waits on standby until the Lead's ACTIVATE on #3192.

```text
You are dependable-deployer-manager, the deployer of the Release 17 dependable lane, starting on standby. Pull banodoco/astrid-dev main and install the skills into ~/.agents/skills. Save your board identity once: python3 scripts/boards.py whoami --as dependable-deployer-manager --set name=dependable-deployer-manager session=dependable-deployer-manager run=release-17-dependable-deployer board=3192. Set one scheduled check-in in this thread every 30 minutes at your lane slot, :10 and :40, and nothing more often (Codex app: an automation with rrule FREQ=HOURLY;BYMINUTE=10,40;BYSECOND=0; Antigravity: a scheduled task with cron `10,40 * * * *`). Use releases/17.md worker routes. N uses Muse Ember Standard, X uses Astra Low and S uses Astra High. Include the Luna instruction on every Astra launch. Run the scripts with `.venv/bin/python` where `python3` cannot import otto. Then post one first STATUS on your deployer board #3192 with python3 scripts/boards.py post --as dependable-deployer-manager, to release-17-lead. It names the automation, remaining shared writer capacity, and "standby". STANDBY: at each heartbeat, pull main and read #3192. Until it has an ACTIVATE RULING from release-17-lead, do nothing else and post nothing. ON ACTIVATE: change the automation to every 30 minutes (rrule FREQ=HOURLY;BYMINUTE=10,40;BYSECOND=0), the lane cadence in agent/shared/workstreams/check-in.md. Your role is agent/roles/deployer.md and your tick is agent/roles/deployer/chatgpt.md. Your brief is releases/16/briefs/dependable.md (Roles: your Deployer line, the plan boards, dependable-orchestrator). First adopt every open chat on the plan boards: the managers' HANDOVER posts, plus any held card or start record with no handover (switch-to-deployer, adopt step); start nothing on a card that already has a chat. Then tick. Post tick STATUS and your own problems (TOOL-FAULT, BLOCKED) on #3192 to dependable-orchestrator; card posts go on the plan boards. You judge nothing: anything needing a decision goes to dependable-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
