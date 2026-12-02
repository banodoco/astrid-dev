# Lane brief — hardening

**Lane:** hardening
**Releases:** 17
**State:** running; launched 2 Dec 2026 on the owner's word, limited to R17-0 and Plan 63's DS-1 to DS-4 until the owner widens it
**Go:** given 30 Nov 2026 by the owner in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I'm happy to go with what you recommend". On 2 Dec 2026: "Can you add these to release 17 if they're not? [plans 80-use-media-in-place, 09-install-and-update-confidence, 11-threejs-pack] ... I want to launch an orchestrator rn for these too" (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
**Orchestrator:** route S; `hardening-orchestrator`; session identity to be recorded at launch
**Reviewer:** the orchestrator starts one per review by the [review workstream](../../../agent/roles/manager/review.md); high-judgment route S
**Board:** [`board: lane hardening`](https://github.com/banodoco/astrid-dev/issues/2428)

This is the orchestrator's master document and the home for this lane's current rulings.

## Outcome

Safe install, update and save journeys preserve lived-in state and refuse harm. Workflow setup gives one approved, repeatable dependency plan.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [63 dependable saving](../../../plans/63-dependable-saving/plan.md) | 17 | After R17-0, DS-1, DS-2, DS-3 and DS-4 start together; DS-3/4 share one outcome fixture with one writer. DS-6 after DS-3; DS-5 after DS-1/2/3. Follow the [Save path ruling](../../17.md#rulings). | Plan `release/17/plan-63` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [04 concurrent edits](../../../plans/04-concurrent-edits/plan.md) | 17 | After the owner widens the first launch: map CE-FINAL selectors; final verdict after retained Release 17 rows and the installed tuple. | Plan `release/17/plan-04` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [09 install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 17 | After the owner widens the first launch: IU-0/IU-1; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-09` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [30 update everywhere](../../../plans/30-update-everywhere/plan.md) | 17 | After the owner widens the first launch: UR-16a/b, UR-17 and eligible LA rows; custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-30` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [10 pinokio qualification](../../../plans/10-pinokio-qualification/plan.md) | 17 | After the owner widens the first launch: PIN-0 and the engine investigation; PIN-1 consumes IU-1 recovery; PIN-3 needs PIN-2 and reviewed custody. Custody-dependent units after 38-06/38-07 merge to `release/16/main`. | Plan `release/17/plan-10` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [80 use media in place](../../../plans/80-use-media-in-place/plan.md) | 17 | R17-0 now — reconcile, and bring the owner D8 (the 5 GiB limit) and D9 (the Runtime pin) with recommendations; Agent and Runtime cards after Plan 79 LM-1 (with its Agent pin), LM-2 and LM-3 land; App card after LM-4, LM-8a and LM-8b. Proof needs a real Mac and Linux ext4. | Plan `release/17/plan-80` in each affected repository; not yet cut, base per the [Early work ruling](../../17.md#rulings). |
| [11 Three.js as a pack](../../../plans/11-threejs-pack/plan.md) | 17 | R17-0 now — scope it by the [plan workstream](../../../agent/shared/workstreams/plan.md) and bring the scope to the owner; nothing is built before the owner accepts it. | Branches to be determined during scoping. |

## Queue

First unit, R17-0: apply [the reconciliation](../evidence/reconciliation/2026-11-30-hardening.md) — re-base each plan and rewrite its stale cards in `tasks.md` before dispatching others.

Execution units are in [Plan 63](../../../plans/63-dependable-saving/tasks.md), [Plan 04](../../../plans/04-concurrent-edits/tasks.md), [Plan 09](../../../plans/09-install-and-update-confidence/tasks.md), [Plan 30](../../../plans/30-update-everywhere/tasks.md), [Plan 10](../../../plans/10-pinokio-qualification/tasks.md), [Plan 80](../../../plans/80-use-media-in-place/tasks.md), [Plan 11](../../../plans/11-threejs-pack/tasks.md). Card missing units before dispatch; do not change a test or check to make it pass.

## How it runs

**Option:** hosted. Under the hosted option, the orchestrator manages each plan itself and runs one Codex worker per card, as described in [lane-orchestrators.md "How it runs"](../../../agent/roles/leader/lane-orchestrators.md). The lane holds save semantics, lived-in state, rollback and landing order. Hosted fits the existing cards; the orchestrator cards the rest before dispatch.

- **Start.** Open the lane board and post STATUS after the owner's go; verify bases, joins and available shared capacity.
- **Dispatch.** Follow the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings); first unit alone, then the lane procedure's parallelism pass (one writer per shared function; up to four per repository). Card missing work before dispatch.
- **Proof.** The orchestrator proves tasks on the merged tree and runs full plan proof on the appropriate hosted or owner-provided machine. Preserve all existing assertions.
- **Reviews.** The orchestrator runs the review stops and final reviews named in each plan's queue, preserving any consumed rounds and reviewed candidate.
- **Merges.** The orchestrator merges tasks to plan branches; the orchestrator accepts finished plans and opens their PRs for the Lead. No Release 17 landing until its branch exists.
- **Check-ins.** Set and run check-ins by [check-in](../../../agent/shared/workstreams/check-in.md); post hourly STATUS on the lane board under the [run contract](../../../agent/shared/run-contract.md#coordination-boards-and-check-ins).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 16 capacity and first-launch limits | lane closes |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for the lane; signs `hardening-orchestrator`.
- **Managers:** the orchestrator holds the plan manager's duties for each plan, including its task queue, task merges and reviews.
- **Reviewer:** the orchestrator starts an independent reviewer per review.
- **Advisor:** the orchestrator takes cross-lane and release calls to the Lead.
- **Owner:** see Owner only.

## Standing rulings

- **First launch scope (owner, 2 Dec 2026):** R17-0 for every plan: re-base and rewrite stale cards, no code. Include a cut pass proposing for the owner’s decision shrinking Plan 63 to what is left, cutting Plan 09 to Linux plus one Windows and one Mac route, and dropping old-systemd support from Plan 30; do not make those cuts without the owner’s decision. Then Plan 63 DS-1 to DS-4 author on branches from `release/16/main`. No hosted product CI (Agent, Runtime, App workflows) and no full test runs until Release 16 is announced; astrid-dev records PRs and their documentation checks are allowed; focused local proof only. Units of Plans 09, 30 and 10 that need process ownership stay blocked on Plan 38’s Agent change even after the owner widens the launch. This ruling limits the other starts and proof below until the owner widens it (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

- **Carried rows from Release 16:** Plan 29's rows Settings, Fully and A, Plan 31's rows O-1 to RL-3 and Plan 38's rows 38-02 to 38-14 stay in Release 16's dependable lane until Release 16's cut; at Release 17's open they are included in Release 17, handed over from `dependable-orchestrator` by the hand-over workstream, and added to this brief's Plans and order, resuming from each row's `continue` ref (owner, 30 Nov 2026).
- **Early work:** Follow the [release rulings](../../17.md#rulings) for bases, capacity and continued branches. (Lead, 30 Nov 2026)
- **38-08U:** Resume Runtime #133 together with its Agent half astrid-agent#697; prove the matched pair on one disposable systemd host. (Lead, 30 Nov 2026)
- **Real machines:** hardening-orchestrator keeps one booking table and batches one session per operating system; from the freeze Release 16’s Linux (LM-6/LM-R), attended GPU (qualification row 2e) and frozen tuple come first. (Lead, 30 Nov 2026)

## Context

- **Decisions:** [Release 17](../../17.md) and each plan's `inputs.md` record the owner's decisions and open questions.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), [move to release](../../../agent/shared/workstreams/move-to-release.md) and each plan's own guides.

## Cut line and coordination

- **Never slips:** No harm on supported install, update and save journeys.
- **Slips first:** Plan 10’s six OS/mode witnesses beyond Linux. (Plan 90 moved to Release 16, owner, 1 Dec 2026; its unlanded cards return here at Release 16's close.)
- **Other lanes:** Plans 09, 30 and 10 coordinate custody work with Plan 38; Plan 63 precedes 04 on shared save semantics. Resume each carried row from its `continue` ref in the release’s Moved in table; use the hand-over workstream at cut.
- **CI:** Follow the [Early work ruling](../../17.md#rulings); Release 16 takes shared capacity first.

## Owner only

- Plan 09’s Windows R0 choice for IU-7; Plan 38 D1 for 38-12. Real Windows, macOS, Linux and Pinokio machines belong to the owner.
- Scope or completion changes, spending, access, machines, credentials and publication. Bring release-level landing order and pins to the Lead.

## Launch

The owner sends this line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure)):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
