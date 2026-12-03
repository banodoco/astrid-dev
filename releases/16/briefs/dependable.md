# Lane brief — dependable

**Lane:** dependable
**Releases:** 16
**State:** running; Plan 93 base landed, with Desktop evidence before and after publication, Plan 94 landed, Plan 38 Agent fails full CI, Plan 79 App and Agent landed, Plan 90 WS-2 landed on its plan branch and RS1 findings are open, Plan 31 Dev and App tooling landed
**Go:** given on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): owner-authorized run of Plans 93, 94, 38 and 79 in Release 16 to the cut, and of Plan 31 as a fifth active plan (owner, 29 November), CPU and Linux scope (see Rulings). Cut: Friday 4 December 2026. The owner added Plan 90 on [1 December](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297204069).
**Orchestrator:** Codex app chat `Set up dependable orchestrator` on the owner's computer, route S (Sol), mailbox `dependable-orchestrator` (owner, 28 Nov 2026)
**Reviewer:** started by each plan's manager, one fresh session per review, by the [review workstream](../../../agent/roles/manager/review.md), on the route in Rulings (review route)
**Board:** [`board: lane dependable`](https://github.com/banodoco/astrid-dev/issues/2086), this lane's one message board.

**Precedence:** this brief wins over the orchestrator skill for the dependable lane. The [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches, merges and pull requests follow [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Outcome

By the cut, Plans 93, 94, 38 and 79 are in `release/16/main` with their CPU and Linux scope proven: an existing ComfyUI is found, set up and recovered (93, 94), Agent and Runtime agree on one process identity on Linux (38), and local media of any size imports without loading whole files into memory (79). Plan 31 prepares publication from the astrid-dev record, to its Release 16 slice. Desktop and Windows paths are marked unqualified; their real-machine cells are Release 17 work.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [93 ComfyUI Desktop and existing environments](../../../plans/93-comfyui-desktop-and-existing-environments/plan.md) | 16 | Base landed in Agent `release/16/main`; Desktop worker and App evidence before the cut, Windows witnesses after publication | astrid-agent and astrid-app `release/16/plan-93` |
| [94 Dependable environment setup and recovery](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) | 16 | Release 16 landed. [ER-0 inventory and venue preparation](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7363345914) before handoff | astrid-agent `release/16/plan-94` |
| [38 One process identity](../../../plans/38-one-process-identity/plan.md) | 16 | [At 18:00Z the Lead confirmed triage as sole writer](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7353859291) from `749066e5`. Dependable keeps the gate and merge. [Owner continued triage](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7362469876) from Runtime `f3c87aff` and Agent `50a9fa64` on current release main. Triage applies the [larger sample and independent safety review](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7362486592). Require the strict witness and full by-ID CI with `new=0`. Dispatch full CI by Thu 13:00Z and land by 18:00Z. Otherwise carry the work straight into Release 17 and keep Release 15 custody behaviour in Release 16. [Runtime #148 is Release 17](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7308831758) | astrid-runtime and astrid-agent `release/16/plan-38` |
| [79 Local media of any size](../../../plans/79-local-media-any-size/plan.md) | 16 | [App #418](https://github.com/banodoco/astrid-app/pull/418) and [Agent #714](https://github.com/banodoco/astrid-agent/pull/714) landed. LM-6 and LM-R run on the frozen tuple | astrid-runtime, astrid-agent and astrid-app `release/16/plan-79`, cut from `release/16/main` |
| [90 Workflow set-up exact plan](../../../plans/90-workflow-setup-exact-plan/plan.md) | 16 | [WS-2 and paired preview](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7323779495) landed on plan branches. [RS1 used 1 of 1 rounds](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7311148436). [F4](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328511727) and [bounded entry selection](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328512124) landed there too. [WS-9 preview #722 landed at `31dd6c69`](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7347693947). [Reinstated WS-4 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7362694090) in VibeComfy #232 and Agent #730. Apply and WS-17 continue for [provisional Release 18](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7363204657) | Agent, Runtime and VibeComfy `release/16/plan-90` |
| [31 Releases from astrid-dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 16 | [Dev #2485](https://github.com/banodoco/astrid-dev/pull/2485) and [App #420](https://github.com/banodoco/astrid-app/pull/420) landed. The [freeze alignment sequence](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7303389747) supplies the frozen inputs. The [Lead approved](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7303640546) a scratch-only rehearsal from frozen inputs. R16-31-R follows the rehearsal and the Lead runs R16-31-G | astrid-dev and astrid-app `release/16/plan-31` |

## Queue

Each plan's `tasks.md` is the queue, in order: [Plan 93](../../../plans/93-comfyui-desktop-and-existing-environments/tasks.md), [Plan 94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md), [Plan 38](../../../plans/38-one-process-identity/tasks.md), [Plan 79](../../../plans/79-local-media-any-size/tasks.md), [Plan 90](../../../plans/90-workflow-setup-exact-plan/tasks.md), [Plan 31](../../../plans/31-releases-from-astrid-dev/tasks.md) (its `Release 16 slice` only). Rows marked `blocked:` or `Release 17` are not dispatched.

## How it runs

**Option:** packets. Each plan's Codex-app manager runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md). The orchestrator proves and merges.

- **Start.** Follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure), read the board and resume from its last STATUS. Pull Dev main at each check-in and reinstall skills if `agent/` changed.
- **Dispatch.** A new unit gets a fresh chat using its [launch](#start-messages). N uses High, X Extra High, S Pro. Continue active chats. Replace a silent writer after 90 minutes. Keep function ownership disjoint.
- **Proof.** Prove the scratch merge on hosted Linux CI. Post command, SHA, run ID and counts.
- **Reviews.** Managers run the declared stops and final reviews. Plan 79 LM-R and Plan 31 R16-31-R are next. Plan 90 RS1 closed its blocking rows. [Plan 38 spent its review rounds](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7308831758) and still needs the by-ID gate. Bounded fixes use focused proof. Record retained findings. [Release review rule](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7310194621)
- **Merges.** Dependable runs the release train on hosted Linux CI. Post `GATE: <PR> <run id> new=0` before merging. Carry passing proof across disjoint changes and batch overlaps. [Train priority applies to overlapping PRs](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7346362284). #726 and #722 landed. [Plan 67 #724 landed at `aeedd681`](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7352648975). [H3 content closes Wed 22:00Z](https://github.com/banodoco/astrid-dev/issues/2090#issuecomment-7354997192). [Combined Agent freeze](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7363609202): migration by 02:30Z or exclusion at 03:00Z; tree by 03:15Z, one full CI by 03:30Z, land by 08:00Z. #151 carries to Release 17.
- **Check-ins.** Follow [Check-ins](#check-ins).

## Check-ins

Follow the [check-in workstream](../../../agent/shared/workstreams/check-in.md#hourly).

| Role | Cadence, Europe/Berlin | End condition |
| --- | --- | --- |
| Plan 90 manager | Every 30 minutes at :05 and :35 | Plan complete or owner stops it. Continues with the plan into Release 17 |
| Plan 38 manager | Closed by the [owner](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7360780415) | Release 16 triage reports on change |
| Plan 79 manager | Every 30 minutes at :15 and :45 | Plan complete or owner stops it |
| Plan 31 manager | Every 30 minutes at :20 and :50 | Plan complete or owner stops it |
| Dependable orchestrator | Hourly at :55, after the second manager round | Lane complete or owner stops it |

Checks retain their times. [Owner reporting rule](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7332938492): quiet plans post on change plus the six-hour zoom. Live managers post hourly. [Plan 90 posts on change](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7337267084). Plan 38 triage posts on change. The orchestrator reconciles both rounds in one STATUS, at most 10 lines, with `acted on:`, `cursor:`, [`flags:`](../../../agent/shared/workstreams/flags.md#counts) and UTC `cycle:`. Wait only for live reports through hour end. Edit the [Chrome slot](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7333405720) in place. Retry a busy slot in five minutes.

The orchestrator owns Plan 93’s follow-up and reconciles its one-off evidence. Plan 94’s manager check-in is closed. Urgent issues for the orchestrator go to the owner.

## Roles

- **Orchestrator:** accountable for every plan in this lane and answers to the owner. It may cut and merge plan branches, dispatch, resume and replace chats and reviewers, and post on boards. Signs `dependable-orchestrator`.
- **Managers:** open, resume and replace their plan's chats, write each unit's start message, relay to the orchestrator, run their plan's reviews. They never merge or run proof.
- **Manager:** Plan 90 `r16-p90-manager`, Codex Terra at `xhigh` (owner, 1 Dec 2026), on [Plan 90 board #2449](https://github.com/banodoco/astrid-dev/issues/2449). It opens ChatGPT author and reviewer chats under the [shared Chrome rules](../../../agent/shared/workstreams/codex-app.md), with short leases and a five-minute retry. [Lead routing](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297267289)
- **Owner:** see [Owner only](#owner-only).

## Standing rulings

- **Scope:** Release 16 is CPU/Linux. Desktop and Windows remain unqualified. Only the owner restores rows marked Release 17. No automatic paid rental. (Owner and Lead, 28 Nov)
- **Plan 93:** The owner restored CD-3L and CD-4L for pre-freeze evidence, and CD-5 and CD-0L for the published Windows build. The orchestrator owns follow-up. The owner shares the request and the orchestrator records the reports on [#2414](https://github.com/banodoco/astrid-dev/issues/2414). (Owner, 30 Nov)
- **Plan 94:** 94-C/D moved to Release 18. The Linux CPU offer names manual setup and says managed install is unavailable in Release 16. The release notes say it arrives later. 94-E is a compute check. (Owner and Lead, 29–30 Nov, 7259327660)
- **Plan 38:** Old journals stay fail-closed. Windows #682 is restricted and recorded. Before the release PR, gate all seven Linux boundary/bootstrap IDs against Release 15 Runtime run [45534428426](https://github.com/banodoco/astrid-runtime/actions/runs/45534428426). Five are Ubuntu IDs and two are mocked Windows broker IDs run on Linux. (Lead, 28–29 Nov, 7254051225)
- **Runtime pin:** [Agent #726 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7347693947) to align both locks to `1c90c743`. [Runtime #149 and #150 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7351115997); Runtime is now `6312cb56`. [App #430 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7362694090) with Runtime `6312cb56`; combined Agent takes #728 pins for Runtime and VibeComfy `c6c897c2`. Generate the App manifest from the frozen pair. Qualify Runtime with `agent_sha` on the chosen Agent head. Plan 38 takes the pin at rebase. [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7343108580)
- **Agent VibeComfy pin:** Dependable is the [sole integrator](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7329495336). [NKD re-pin #719](https://github.com/banodoco/astrid-agent/pull/719) landed. [Cache order](https://github.com/banodoco/astrid-dev/issues/2090#issuecomment-7330003285) is 67 NKD, 68 AddGuide, 116 U4, 116 U6.
- **Plan 31:** Run its Release 16 slice and D1–D4 from `inputs.md`. The owner keeps O-1, O-2 and publication. [App #429 landed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7349500938) with the motion-pack pin. Only the actual frozen-tuple rehearsal R16-31-6 counts for publication. It precedes R16-31-G. The Lead runs G and the Qualifier owns the [R15→R16 update/rollback](../../../plans/115-release-16-qualification/checks.md) and each release PR's qualification row. (Owner and Lead, 28–29 Nov, 7251015779 / 7251036658)
- **Plan 79:** Open the pre-freeze PR by Wed 12:00Z with ready cards and the final Agent pin as a remaining claim. Run LM-6 and LM-R on the frozen tuple under row 2c. LM-R needs ACCEPT before cut. [Lead, 30 Nov](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7288914319)
- **Plan 90 seams:** The [Lead assigned](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7320363735) F4 to the WS-16 writer and Plan 35 to the orchestrator. S35-4a/b started on Runtime release main. Runtime landing and the Agent lock move wait for Plan 38 Agent. [Grant-dependent writes stay fail-closed](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7327237765) pending revocation-aware action and publication proof. Independent entry approval keeps its existing scope. Plan 90 owns custody design. The orchestrator owns the Plan 35/TR-1 grant-write boundary proposal.
- **Scope within tasks:** The manager decides in-scope changes that keep assertions. The orchestrator decides necessary adjacent, setup-only or reviewed fixture changes that preserve test intent, records them in `tasks.md` and tells the Lead. Send weakened assertions back. [Decision levels](../../../agent/shared/run-contract.md#who-answers-for-a-run)
- **Proof venue:** Use hosted Ubuntu and [R16-Q-F](../../../plans/115-release-16-qualification/checks.md#rulings). Repositories awaiting it use one reviewed scratch `ci.yml` run at a time. Compare by ID with R15 Runtime 45534428426 and Agent 45658943056. Local ARM64 failure alone is a venue result. The owner's computer is for quick checks. macOS and ARM64 qualification is Release 17. (Owner, 29 Nov)
- **Narrow proof:** Post `claims left:` on READY-PROOF and MERGED and copy it to Progress. Qualifier owns broad proof, journeys and cross-plan rows. A plan runs full CI once. Avoid archives, checksums, tree audits and acceptance tuples. End each MERGED with the [closed line](../../../agent/shared/workstreams/close-task.md). (Owner, 29 Nov)
- **Review:** The manager starts a fresh ChatGPT Pro review, then highest-effort Codex Astra, then Codex Sol. One attempt per route, no Opus. A refusal, no verdict, or 30 minutes without a verdict moves to the next route. The orchestrator or a signed-in peer hosts a declined route. Record route, start, verdict time or refusal. Keep the brief intact on refusals. Escalate a failed final route to the Lead, then owner. (Owner, 30 Nov evening)
- **Blocked chat:** Retry loading or resume at the same task-branch head at check-in. Escalate after three failed tries. (Owner, 29 Nov)

## Context

- **Decisions and their reasons:** each plan's `inputs.md` and `tasks.md`; Plan 31's slice and owner decisions are in its `tasks.md` and `inputs.md`.
- **Skills:** the [run contract](../../../agent/shared/run-contract.md), [pipeline](../../../agent/shared/pipeline.md) and workstreams linked above; no lane-specific skill.

## Cut line and coordination

- **Never slips:** Plan 38's Linux provider with Agent adoption.
- **Slips first:** Plan 79, then Plan 38 past 38-09.
- **Other lanes:** The [Lead reopened the H3 slice](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7343055459) for 67 default NKD, 68 CC-4 and clean CC-8, 70 CC-7a/b/c, and finished 116 extras.
- **CI:** astrid-agent and astrid-runtime CI are shared with the H3 lane. Dispatch `ci.yml` once per plan, when it is ready, and for proof runs on reviewed trees after checking the running runs.

## Owner only

- plan scope changes ([what each level decides](../../../agent/shared/run-contract.md#who-answers-for-a-run)), including bringing a Release 17 row back;
- booking or using real machines, and anything that spends money or needs a GPU;
- publication, and Plan 31's O-1, O-2 and owner decisions.

## Start messages

**Manager launch** for a replacement manager, posted by the orchestrator for the owner to paste into a new Codex thread (`<PP>` is 38, 79 or 31):

```text
You are r16-p<PP>-manager, the ChatGPT manager for Plan <PP> in the dependable lane; sign comments r16-p<PP>-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session <orchestrator session id>, signing dependable-orchestrator. Board: <board URL>. Use the Codex-app steps in the TOOLKIT comments on banodoco/astrid-dev#2030 for automation and for opening and resuming chats. First: create your automation at the times in Check-ins, read the board, and post one STATUS.
```

**Chat start message,** sent by a manager as the first message of each fresh chat, in the unit's mode:

```text
You are <chat name>, the ChatGPT author of ONE unit of the dependable lane. Follow agent/roles/worker/chatgpt-task.md in banodoco/astrid-dev; the lane brief releases/16/briefs/dependable.md on main is your authority and wins where they differ.
Unit: <unit> in plans/<PP>-<slug>/tasks.md on main. Outcome: <one line>. May touch: <the card's Scope>, and the fixtures its tests pin to. Must not touch: anything else.
Repository: banodoco/<repo>. Base: release/16/plan-<PP> at <sha>. Commit on task/<PP>/<unit>, cut from that SHA, and push it. Open no pull request.
First check that your GitHub connector can read banodoco/astrid-dev and read and push banodoco/<repo>; if not, post BLOCKED.
Focused tests: <the card's proof command>. Clone, build and run them here first. Then put them on your last commit as a trailer line, `Proof: <selectors>` (space-separated pytest node ids or Vitest files), so hosted CI records them on your push, and cite that run id. The orchestrator runs them on the merged tree.
Board: <board URL>. Post STATUS once your branch is pushed; end by posting READY-PROOF <repo> task/<PP>/<unit> <sha> <tests run with the CI run id, or "not run" and why> claims left: <none, or what these tests cannot show>, or BLOCKED <the decision needed, your recommendation, and what you carry on with meanwhile>. Decide yourself anything inside May touch that keeps every existing assertion, and list it in READY-PROOF. Keep each post short: what changed, the SHA, the tests. Then stop. Do not merge, tick tasks.md or start another unit.
```

## Launch

The owner pastes this into a new thread in the Codex app, with Chrome signed in to the owner's ChatGPT account:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; you are dependable-orchestrator. Created by the owner. First: create your hourly automation, read the lane board, and post one STATUS.
```

## Status

Read `python3 scripts/astrid_dev.py release status 16` and this lane's board. Do not keep a second copy here.
