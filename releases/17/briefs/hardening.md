# Lane brief — hardening

**Lane:** hardening
**Releases:** 17
**State:** running; launched 2 Dec 2026 on the owner's word, limited to R17-0 and Plan 63's DS-1 to DS-4 until the owner widens it
**Go:** given 30 Nov 2026 by the owner in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I'm happy to go with what you recommend". On 2 Dec 2026: "Can you add these to release 17 if they're not? [plans 80-use-media-in-place, 09-install-and-update-confidence, 11-threejs-pack] ... I want to launch an orchestrator rn for these too" (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
**Orchestrator:** route S; `hardening-orchestrator`; session identity to be recorded at launch
**Reviewer:** each manager starts an independent reviewer at the plan’s declared review rows by the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane hardening`](https://github.com/banodoco/astrid-dev/issues/2428)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Safe install, update and save journeys preserve lived-in state and refuse harm. Workflow setup gives one approved, repeatable dependency plan.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | DS-1 to DS-3 now; DS-4 after Release 16's #2576 fix lands; then as [the scope review](../../../plans/63-dependable-saving/evidence/2026-12-02-scope-review.md) orders | Plan `release/17/plan-63` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | proof-only: R17-0 maps cases; the independent verdict sits beside DS-R in the existing exact-tuple review budget; Plan 63 owns repairs | No Plan 04 product branches; historical compose and promote instructions are retired. |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | After the owner widens the first launch: IU-0/IU-1; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-09` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | After the owner widens the first launch: UR-16a/b, UR-17 and eligible LA rows; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-30` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [10 pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | After the owner widens the first launch: PIN-0 and the engine investigation; PIN-1 consumes IU-1 recovery; PIN-3 needs PIN-2 and reviewed custody. Custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-10` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [80 use media in place](../../../plans/80-use-media-in-place/plan.md) | 17 | R17-0 now — reconcile, and bring the owner D8 (the 5 GiB limit) and D9 (the Runtime pin) with recommendations; Agent and Runtime cards after Plan 79 LM-1 (with its Agent pin), LM-2 and LM-3 land; App card after LM-4, LM-8a and LM-8b. Proof needs a real Mac and Linux ext4. | Plan `release/17/plan-80` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [11 Three.js as a pack](../../../plans/11-threejs-pack/plan.md) | 17 | scope accepted 2 Dec; R17-0 cards steps 0–4 | Branches to be determined during scoping. |

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-hardening.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 63](../../../plans/63-dependable-saving/tasks.md), [Plan 04](../../../plans/04-concurrent-edits/tasks.md), [Plan 09](../../../plans/09-install-and-update-confidence/tasks.md), [Plan 30](../../../plans/30-update-everywhere/tasks.md), [Plan 10](../../../plans/10-pinokio-qualification/tasks.md), [Plan 80](../../../plans/80-use-media-in-place/tasks.md), [Plan 11](../../../plans/11-threejs-pack/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** chatgpt. The route-as-named Claude cloud orchestrator writes no code; it supervises, proves, merges records, accepts plans and reports. Follow [How it runs](../../../agent/roles/leader/lane-orchestrators.md#how-it-runs) and [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md).

- **Start.** Open the lane board and post STATUS. When each plan's Starts-when is met, open `board: lane hardening plan <PP>` and post the [manager launch message](../../../agent/roles/manager/chatgpt-chats.md#manager-launch-message) there as `LAUNCH r17-p<PP>-manager`, with review rows and limits filled in. The owner pastes it into a new Codex-app thread on their computer. Start only eligible managers to keep open threads few.
- **Dispatch.** Each manager opens one fresh ChatGPT chat per task in its route mode. First R17-0, then DS-1 to DS-3 under the first-launch limit; DS-4 follows Release 16's #2576 fix; retain one writer per shared function and up to four per repository. Card missing work before dispatch.
- **Chrome.** Follow the [shared lease](../../../agent/shared/environments/codex-app.md#share-chrome): lease briefly, release after use; if busy, wait five minutes and retry. Hold only for a real dependency, a same-branch collision or an owner decision.
- **Fallback.** Codex only when ChatGPT refuses or withholds a response, or for a critical-path fix loop that must run tests; the post names the exception. The orchestrator hosts it by [Codex in Claude cloud](../../../agent/shared/environments/codex-in-claude-cloud.md).
- **Proof.** Chats prove their cards; managers prove the merged tree by the [pipeline](../../../agent/shared/pipeline.md#who-proves-what). The orchestrator runs full plan proof on the appropriate machine. Preserve all assertions and release capacity limits.
- **Reviews.** Managers run only the plan's declared review rows, preserving their limits, consumed rounds and reviewed candidate: ChatGPT Pro first, then Codex Astra at highest effort; follow the [Release 16 review ruling](../../16/briefs/dependable.md#standing-rulings) for the route order.
- **Merges.** Managers merge proved tasks to plan branches by the pipeline. The orchestrator accepts plans and opens plan PRs; the Lead merges them into `release/17/main` when it exists.
- **Check-ins.** Managers and orchestrator post hourly STATUS on their boards under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 16 capacity and first-launch limits | lane closes |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for the lane; signs `hardening-orchestrator`.
- **Managers:** one Codex-app `r17-p<PP>-manager` per plan runs its queue, task merges and reviews; each signs its name and uses its own plan board. The first launch has the two managers in the ruling below as an exception.
- **Reviewer:** independent of the work reviewed; started by the manager at each declared review row.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **First launch managers:** `r17-hardening-records-manager` runs R17-0 for Plans 63, 04, 09, 30, 10, 80 and 11 in ChatGPT chats, including the Plan 63 and Plan 09 cut proposals below, Plan 11 scope by the [plan workstream](../../../agent/shared/workstreams/plan.md), and Plan 80 D8/D9 recommendations; it lands only astrid-dev records PRs. Then `r17-p63-manager` starts DS-1 to DS-3; DS-4 follows Release 16's #2576 fix. Other plan managers start when the owner widens the launch and their Starts-when is met. This needs two Codex-app threads instead of seven for the owner’s attention.

- **First launch scope (owner, 2 Dec 2026):** R17-0 for every plan: re-base and rewrite stale cards, no code. Include a cut pass proposing for the owner’s decision shrinking Plan 63 to what is left and cutting Plan 09 to Linux plus one Windows and one Mac route; do not make those cuts without the owner’s decision. Then Plan 63 DS-1 to DS-3 author on branches from `release/16/main`; DS-4 follows Release 16's #2576 fix. No hosted product CI (Agent, Runtime, App workflows) and no full test runs until Release 16 is announced; astrid-dev records PRs and their documentation checks are allowed; focused local proof only. Units of Plans 09, 30 and 10 that need process ownership stay blocked on Plan 38’s Agent change even after the owner widens the launch. This ruling limits the other starts and proof below until the owner widens it (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

- **Plan 30 keeps old-systemd support:** Ubuntu 22.04 and Debian 12 run systemd below 254 and are common installs, so their update path stays in scope (Lead, 2 Dec 2026, under the owner's direction to use the Lead's judgment).
- **Carried rows from Release 16:** Plan 29's rows Settings, Fully and A, Plan 31's rows O-1 to RL-3 and Plan 38's rows 38-02 to 38-14 stay in Release 16's dependable lane until Release 16's cut; at Release 17's open they are included in Release 17, handed over from `dependable-orchestrator` by the hand-over workstream, and added to this brief's Plans and order, resuming from each row's `continue` ref (owner, 30 Nov 2026).
- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)
- **38-08U:** Resume Runtime #133 together with its Agent half astrid-agent#697; prove the matched pair on one disposable systemd host. (Lead, 30 Nov 2026)
- **Real machines:** hardening-orchestrator keeps one booking table and batches one session per operating system; from the freeze Release 16’s Linux (LM-6/LM-R), attended GPU (qualification row 2e) and frozen tuple come first. (Lead, 30 Nov 2026)

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- Plan 11 reserves specific shared host functions with Plans 13 and 83 when touched, under the shared-execution-host ruling.
- **Never slips:** No harm on supported install, update and save journeys.
- **Slips first:** Plan 10’s six OS/mode witnesses beyond Linux. (Plan 90 moved to Release 16, owner, 1 Dec 2026; its unlanded cards return here at Release 16's close.)
- **Other lanes:** Plans 09, 30 and 10 coordinate custody work with Plan 38; Plan 63 precedes 04 on shared save semantics. Resume each carried row from its `continue` ref in the release’s Moved in table; use the hand-over workstream at cut.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- Plan 09’s Windows R0 choice for IU-7; Plan 38 D1 for 38-12. Real Windows, macOS, Linux and Pinokio machines belong to the owner.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Records manager launch message

Open `board: lane hardening records` and post the following as `LAUNCH r17-hardening-records-manager`, filling in the session and board URLs. The owner pastes it into a new Codex-app thread.

```text
You are r17-hardening-records-manager, the ChatGPT manager for R17-0 across Plans 63, 04, 09, 30, 10, 80 and 11 in the hardening lane; sign comments r17-hardening-records-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session <orchestrator session id>, signing hardening-orchestrator. Board: <records board URL>; your orchestrator's board: https://github.com/banodoco/astrid-dev/issues/2428. Run R17-0 in fresh ChatGPT chats under the first-launch ruling: re-base and rewrite stale cards, propose the cut pass, scope Plan 11 via the plan workstream, and recommend Plan 80 D8/D9. Land only astrid-dev records PRs; no product code. Use agent/shared/environments/codex-app.md for automation and for opening and resuming chats. Run only review rows declared for this work, with their limits and rounds used from the plans. First: create your hourly automation, read the board, and post one STATUS.
```

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
