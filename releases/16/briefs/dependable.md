# Lane brief — dependable

**Lane:** dependable
**Releases:** 16
**State:** running; Plan 93 base landed, with Desktop evidence before and after publication, Plan 94 landed, Plan 38 Agent fails full CI, Plan 79 App and Agent landed, Plan 90 WS-2 landed on its plan branch and RS1 findings are open, Plan 31 Dev and App tooling landed
**Go:** given on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): owner-authorized run of Plans 93, 94, 38 and 79 in Release 16 to the cut, and of Plan 31 as a fifth active plan (owner, 29 November), CPU and Linux scope (see Rulings). Cut: Friday 4 December 2026. The owner added Plan 90 on [1 December](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297204069).
**Orchestrator:** Codex app chat `Set up dependable orchestrator` on the owner's computer, route S (Sol), mailbox `dependable-orchestrator` (owner, 28 Nov 2026)
**Reviewer:** started by each plan's manager, one fresh session per review, by the [review workstream](../../../agent/roles/manager/review.md), on the route in Rulings (review route)
**Board:** [`board: lane dependable`](https://github.com/banodoco/astrid-dev/issues/2086), this lane's one message board.

This is the one home for how the dependable lane runs. **Precedence:** for this lane, this brief wins over the orchestrator skill wherever they differ. The [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches, merges and pull requests follow [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Outcome

By the cut, Plans 93, 94, 38 and 79 are in `release/16/main` with their CPU and Linux scope proven: an existing ComfyUI is found, set up and recovered (93, 94), Agent and Runtime agree on one process identity on Linux (38), and local media of any size imports without loading whole files into memory (79). Plan 31 prepares publication from the astrid-dev record, to its Release 16 slice. Desktop and Windows paths are marked unqualified; their real-machine cells are Release 17 work.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [93 ComfyUI Desktop and existing environments](../../../plans/93-comfyui-desktop-and-existing-environments/plan.md) | 16 | Base landed in Agent `release/16/main`; Desktop worker and App evidence before the cut, Windows witnesses after publication | astrid-agent and astrid-app `release/16/plan-93` |
| [94 Dependable environment setup and recovery](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) | 16 | Landed in Agent `release/16/main`; closed for Release 16 | astrid-agent `release/16/plan-94` |
| [38 One process identity](../../../plans/38-one-process-identity/plan.md) | 16 | Agent assembly `070b4894` with Runtime `1c90c743` fails full CI; [H3 owns recovery](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7310726759). [Exact comparison](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7311951740) found 112 new Linux IDs against `55636b01`, plus failing fast checks. [Full recovery CI](https://github.com/banodoco/astrid-agent/actions/runs/46662036767) on `62174b06` failed. H3 reported 36 candidate-only IDs in [focused proof on `12b3dd07`](https://github.com/banodoco/astrid-agent/actions/runs/46680812453); [Successor `ed135c24`](https://github.com/banodoco/astrid-agent/actions/runs/46692093796) has 47 candidate-only IDs in focused proof. The [Lead assigned separate recovery writers](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7321317959). The [Lead reports 19 candidate-only IDs](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7323747491) in focused CI on `85a2ac76`, with changed failure IDs. Exact current-base and full qualification remain. Lead checkpoints are Tue 20:00Z and Wed 02:00Z. [Runtime #148 is Release 17](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7308831758), continue at `c81b3b8e` | astrid-runtime and astrid-agent `release/16/plan-38` |
| [79 Local media of any size](../../../plans/79-local-media-any-size/plan.md) | 16 | [App #418](https://github.com/banodoco/astrid-app/pull/418) and [Agent #714](https://github.com/banodoco/astrid-agent/pull/714) landed. LM-6 and LM-R run on the frozen tuple | astrid-runtime, astrid-agent and astrid-app `release/16/plan-79`, cut from `release/16/main` |
| [90 Workflow set-up exact plan](../../../plans/90-workflow-setup-exact-plan/plan.md) | 16 | R16-90-0 and [WS-2](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7310494266) landed on their plan branches. [RS1 used 1 of 1 rounds](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7311148436). The [paired preview is proven by ID and on its plan branches](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7323779495). [VibeComfy #226](https://github.com/banodoco/VibeComfy/pull/226) merged at `cf4724e2` after paired proof. The separate [Agent VibeComfy pin PR #717](https://github.com/banodoco/astrid-agent/pull/717) awaits its gate before the Agent preview release join. [Blocking fixes are due Wed 12:00Z](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7311180750) before the 18:00Z slice cut-off. The [Lead targets a read-only WS-9 preview](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7318613896) on paired proof by Wed 12:00Z. [F4](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328511727) and [bounded WS-3 entry selection](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328512124) landed on their plan branches. Real WS-3 apply and WS-17 continue in Release 17. If the preview misses the gate, it continues with the producer repairs in Release 17 | Agent, Runtime and VibeComfy `release/16/plan-90` |
| [31 Releases from astrid-dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 16 | [Dev #2485](https://github.com/banodoco/astrid-dev/pull/2485) and [App #420](https://github.com/banodoco/astrid-app/pull/420) landed. The [freeze alignment sequence](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7303389747) supplies the frozen inputs. The [Lead approved](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7303640546) a scratch-only rehearsal from frozen inputs. R16-31-R follows the rehearsal and the Lead runs R16-31-G | astrid-dev and astrid-app `release/16/plan-31` |

## Queue

Each plan's `tasks.md` is the queue, in order: [Plan 93](../../../plans/93-comfyui-desktop-and-existing-environments/tasks.md), [Plan 94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md), [Plan 38](../../../plans/38-one-process-identity/tasks.md), [Plan 79](../../../plans/79-local-media-any-size/tasks.md), [Plan 90](../../../plans/90-workflow-setup-exact-plan/tasks.md), [Plan 31](../../../plans/31-releases-from-astrid-dev/tasks.md) (its `Release 16 slice` only). Rows marked `blocked:` or `Release 17` are not dispatched.

## How it runs

**Option:** packets

Per plan one Codex-app manager (`r16-p38-manager`, `r16-p79-manager`, `r16-p31-manager`, `r16-p90-manager`) runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md); the orchestrator proves and merges.

- **Start.** As the [start-session workstream](../../../agent/shared/workstreams/start-session.md#procedure) says. Read the lane board from the first post and continue from the last STATUS. Each check starts with `git pull --ff-only` on astrid-dev `main`, and `skills install` again if `agent/` changed, so this brief and every `tasks.md` are current.
- **Dispatch.** One chat per active plan, a fresh chat per new unit from the [chat start message](#start-messages), in its route's mode (N High, X Extra High, S Pro for authors); a unit already in a chat continues there. Two units never write the same function at once.
- **Proof.** The orchestrator merges the task in a scratch worktree and proves its focused tests on hosted Linux CI, by the proof rulings below. Evidence is one post: the command, the SHA, the run id and the pass and fail counts.
- **Reviews.** Each plan’s manager runs its declared review stops and final review within their agreed rounds. The next stops are Plan 79’s LM-R, and Plan 31’s R16-31-R. Plan 90’s RS1 closes on its blocking rows. Other units and bounded fixes advance on focused proof. The orchestrator records kept findings in its progress PR. The [Lead counted Plan 38’s agreed rounds as spent](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7308831758); the Agent by-ID gate and proofs still apply. [Release review rule](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7310194621)
- **Merges.** The orchestrator merges units into each plan branch. A ready plan: merge `release/16/main` forward, run `ci.yml` once on that head, open the PR into `release/16/main`, post it on `board: release 16 lead`. The Lead merges, one plan at a time, and answers on this lane board, so the orchestrator never reads the Lead's board.

- **Check-ins.** Follow the [cadence and reporting rules below](#check-ins).

## Check-ins

Follow the [check-in workstream](../../../agent/shared/workstreams/check-in.md#hourly).

| Role | Cadence, Europe/Berlin | End condition |
| --- | --- | --- |
| Plan 90 manager | Every 30 minutes at :05 and :35 | Plan complete or owner stops it. Continues with the plan into Release 17 |
| Plan 38 manager | Every 30 minutes at :10 and :40 | Plan complete or owner stops it |
| Plan 79 manager | Every 30 minutes at :15 and :45 | Plan complete or owner stops it |
| Plan 31 manager | Every 30 minutes at :20 and :50 | Plan complete or owner stops it |
| Dependable orchestrator | Hourly at :55, after the second manager round | Lane complete or owner stops it |

Managers post a signed STATUS with `cycle:` set to the half-hour start in UTC and include `flags:`. The orchestrator reconciles both rounds and posts one STATUS of at most 10 lines for the second-round UTC cycle. Include merged, in-flight and blocked work, next steps, active proof, `acted on:`, `cursor:`, [`flags:`](../../../agent/shared/workstreams/flags.md#counts) and `cycle:`. Wait for active scheduled managers until the end of the hour, then name and carry forward missing reports. Post the STATUS before waiting on proof.

The orchestrator owns Plan 93’s follow-up and reconciles its one-off evidence. Plan 94’s manager check-in is closed. Urgent issues for the orchestrator go to the owner.

## Roles

- **Orchestrator:** accountable for every plan in this lane; answers to the owner and hands each ready plan to the Release 16 Lead. It may cut and merge plan branches, dispatch, resume and replace chats and reviewers, and post on boards. Signs `dependable-orchestrator`.
- **Managers:** open, resume and replace their plan's chats, write each unit's start message, relay to the orchestrator, run their plan's reviews. They never merge or run proof.
- **Plan 90 manager:** `r16-p90-manager`, Codex Terra at `xhigh` (owner, 1 Dec 2026), on [Plan 90 board #2449](https://github.com/banodoco/astrid-dev/issues/2449). It opens ChatGPT author and reviewer chats under the [shared Chrome rules](../../../agent/shared/workstreams/codex-app.md), with short leases and a five-minute retry. [Lead routing](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7297267289)
- **Owner:** see [Owner only](#owner-only).

## Standing rulings

- **Plan 93's Desktop rows:** CD-5 (the tester's installed-Desktop check, #2414), CD-0L (Desktop's real layout on Windows), CD-3L (the suites a chat can't run) and CD-4L (the App's connection copy) are back in Release 16. The orchestrator owns the follow-up with one-off help from the existing manager. CD-3L and CD-4L are the pre-freeze evidence. CD-5 and CD-0L run after publication on the published release via [#2414](https://github.com/banodoco/astrid-dev/issues/2414). The owner shares the request and the orchestrator records the reports. (owner, 30 Nov 2026)
- **Scope:** Release 16 is CPU and Linux. Rows marked `Release 17 (owner, 28 Nov 2026)` in `tasks.md` are not dispatched; desktop and Windows are marked unqualified in the release notes. A row comes back only by the owner (owner, 28 Nov 2026)
- **No managed install:** 94-C and 94-D are Release 18 (owner, 30 Nov 2026). For the no-target Linux CPU case the install offer says managed install is not available in Release 16, names the manual setup route and promises nothing it cannot qualify; 94-E stays a compute check, never an install signal; the release notes say "managed install arrives in a later release" (Release 16 Lead, 29 Nov 2026, 7259327660)
- **No automatic paid rental** in Release 16 (Release 16 Lead, 28 Nov 2026)
- **Plan 38 limits:** old-format journals stay fail-closed; Windows #682 is restricted and recorded, not repaired (Release 16 Lead, 28 Nov 2026)
- **Plan 38 gate:** the seven Linux boundary and bootstrap ids (five Ubuntu ids, two mocked Windows broker ids that fail on Linux CI) pass by id against Release 15's Runtime run 45534428426 before Plan 38's PR into `release/16/main` (Release 16 Lead, 29 Nov 2026, 7254051225)
- **Runtime pin:** pins only name Runtime `release/16/main` commits. 38-07's pin is at or after Runtime `release/16/main` `59a4bb28` (Plan 79 LM-1); the final eligible pin is the landed Runtime follow-up `7e0a7eb2` or later. At the freeze the Lead aligns the App's and the Agent's pins in dependency order ([freeze](../../../agent/shared/workstreams/release.md#freeze-the-candidate)) (Release 16 Lead, 30 Nov 2026; board 7270321929, MERGED 7278034146)
- **Plan 31:** runs only its `Release 16 slice`; D1 to D4 as recommended, recorded in its `inputs.md` (owner, 28 Nov 2026). The owner keeps O-1, O-2, the owner decisions and the publication go; the Lead runs R16-31-G (Release 16 Lead, 28 Nov 2026)
- **Plan 79 timing:** Open the pre-freeze PR by Wed 2 Dec 12:00Z with the ready cards and the final Agent pin in `claims left:`. LM-6 and LM-R run on the frozen tuple under Plan 115 row 2c. LM-R needs ACCEPT before the cut. (Release 16 Lead, 30 Nov 2026, [7288914319](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7288914319))
- **Plan 90 cross-plan seams:** the [Lead assigned](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7320363735) F4 to the existing Plan 90 WS-16 author and Plan 35 accountability to the dependable orchestrator. S35-4a and 4b authoring can start from Runtime release main. Runtime landing and the Agent lock move wait for Plan 38 Agent. The [Lead's grant ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7327237765) keeps grant-dependent writes fail-closed until revocation-aware action and publication are proven. Independent entry approval keeps its existing scope.
- **Plan 31 rehearsal:** R16-31-6 runs again on the frozen tuple straight after the freeze (Thu 3 Dec, 09:00 Europe/Berlin), before R16-31-G; only that run counts for publication (Release 16 Lead, 29 Nov 2026, 7251015779 and 7251036658)
- **Update and rollback:** the Release 15 to 16 update and rollback check is row 3 of the [qualification plan](../../../plans/115-release-16-qualification/checks.md), run by the Qualifier, not a Plan 31 unit. When a plan's PR into `release/16/main` opens, the Qualifier writes that plan's qualification row (Release 16 Lead, 28 Nov 2026)
- **Who decides:** the orchestrator decides within the plan: it admits an adjacent edit a card's outcome needs, a setup-only test edit, or a fixture change whose review checks the test's intent, records it in `tasks.md` and tells the Lead in STATUS. A manager decides anything inside a card's Scope that keeps every existing assertion. A fixture changed only so an assertion passes is a weakened test and goes back to its author ([what each level decides](../../../agent/shared/run-contract.md#who-answers-for-a-run)) (Release 16 Lead, 29 Nov 2026; run contract, What each level decides)
- **Proof venue:** hosted Linux CI (`ubuntu-latest`) is the proof venue; a failure only on the local ARM64 VM is a venue result, not evidence; macOS and ARM64 are Release 17. Until the Qualifier's focused-proof workflow (R16-Q-F, [qualification plan](../../../plans/115-release-16-qualification/checks.md#rulings)) lands, focused proofs run as `ci.yml` dispatches on reviewed scratch trees, one run at a time after checking the running runs, compared by id with Release 15 (Runtime 45534428426, Agent 45658943056); after it lands, on it. The owner's computer is for quick checks only (owner, 29 Nov 2026)
- **Narrow proof:** each level proves narrowly ([who proves what](../../../agent/shared/pipeline.md#who-proves-what)). Every READY-PROOF and MERGED post says `claims left: none` or lists them, and the orchestrator copies them into the row's Progress cell. Full suites, journeys, install, update and cross-plan rows belong to the Qualifier; a plan runs `ci.yml` once, on its plan PR. No archives, checksums, tree audits or acceptance tuples (owner, 29 Nov 2026)
- **Close a task:** every merge of a task runs [close a task](../../../agent/shared/workstreams/close-task.md), and every MERGED post ends with the `closed:` line (owner, 29 Nov 2026)
- **Review route:** ChatGPT Pro first, in a fresh chat started by the plan's manager; if Pro fails (refuses or ends without a verdict, or has none 30 minutes after its start), a fresh Codex Astra session at the highest effort; then Codex Sol; never Opus (owner, 30 Nov 2026, evening); then BLOCKED to the Lead, listing each refusal; the Lead takes it to the owner. One attempt per route, both lanes. Where a manager declines a route, the orchestrator hosts it, or any lane orchestrator with a signed-in Codex does, and the verdict records `route:` with the reason. Never reword or split a brief to get past a refusal. Each verdict post adds `route: <pro | codex-astra | codex-sol>, started <time>, verdict <time>`, or the refusal met (owner, 30 Nov 2026)
- **Blocked chat:** a chat blocked by a ChatGPT limit or loading failure is not escalated. Resume it or start a fresh one at the task branch head at the next check-in; only a block that persists after three tries goes to the Lead (owner, 29 Nov 2026)

## Context

- **Decisions and their reasons:** each plan's `inputs.md` and `tasks.md`; Plan 31's slice and owner decisions are in its `tasks.md` and `inputs.md`.
- **Skills:** the [run contract](../../../agent/shared/run-contract.md), [pipeline](../../../agent/shared/pipeline.md) and workstreams linked above; no lane-specific skill.

## Cut line and coordination

- **Never slips:** Plan 38's Linux provider with Agent adoption.
- **Slips first:** Plan 79, then Plan 38 past 38-09.
- **Other lanes:** Plan 67's open PRs (astrid-agent #701, astrid-app #413) belong to the H3 lane; the H3 orchestrator lands them.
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
You are <chat name>, the ChatGPT author of ONE unit of the dependable lane. Follow agent/roles/manager/chatgpt-task.md in banodoco/astrid-dev; the lane brief releases/16/briefs/dependable.md on main is your authority and wins where they differ.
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
