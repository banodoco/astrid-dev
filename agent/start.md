---
description: One entrypoint for people and agents contributing to Astrid; locate existing work, choose the smallest outcome, prove it and integrate safely.
skill: true
---

# Contribute to Astrid

**No assignment?** [Ask which role and scope to take](shared/workstreams/take-a-role.md#no-assignment-yet) and wait before changing anything. If your task is elsewhere, leave Astrid Dev untouched. A specific request already defines its limited job.

**Start here for any Astrid contribution.** For creating art *with* Astrid, use its creative tools instead. See Otto's [goal-first orientation to existing work](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/stand-up.md#first-project).

**Which work is this?** Use a named release, lane, plan or a verified current assignment. If the target is missing or ambiguous, explain the general procedure and ask for the smallest missing identifier. Never pick a record because its words, timing or status resemble the request.

## Taking responsibility for a release or lane

**Only have a release, lane, project number or session name?** [Find the assignment and its start or takeover procedure](shared/workstreams/take-a-role.md#find-the-assignment).

- **You received an assignment or are continuing one?** Open **Taking this role** in the [named role](shared/workstreams/take-a-role.md#find-your-role) with your brief.
- **Preparing someone else’s first message or session?** [Start a session](shared/workstreams/start-session.md#choose-the-first-message) distinguishes orientation, first launch, takeover and continuation.
- **Assign, claim or replace a role?** Start with [Take a role](shared/workstreams/take-a-role.md). Check the governing release's pause and inventory first, even when a lane says running. A project claim cannot give you a lane.
- **New release or lane?** [Prepare the release](shared/workstreams/scope-release.md) or [prepare a lane](roles/leader/lane-orchestrators.md). Use [Start a session](shared/workstreams/start-session.md) to set up the chosen person or agent. [Resume](shared/workstreams/resume-a-release.md) requires its own authority.

## Already assigned?

| What happened | Go directly to |
| --- | --- |
| A manager stopped reporting | [Orchestrator supervision](roles/orchestrator/supervise-check-in.md). Check the holder and branch before replacing anyone. |
| A timer restarted or a worker receipt is missing | [Programmatic recovery](../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts). Reconcile the previous attempt first. |
| An independent check is requested | [Review limits and findings](roles/manager/review.md#procedure). Check whether a round is due and available before calling anyone. |
| An authorized plan joins a running lane | [Add a plan](roles/leader/add-a-plan-to-a-running-lane.md). Placement, claim and dispatcher membership have different owners. |
| You have a task and need a decision | [Worker](roles/worker.md) and [who decides](shared/run-contract.md#who-answers-for-a-run). Check the assignment before editing. |

## Choose the right work

| Work | Where it goes |
| --- | --- |
| Bug, small fix, docs or maintenance | [Issue](../docs/contribution-workflow.md#issues) and focused PR. [Bug fixing](shared/workstreams/bugfix.md) handles incidents; [Iterate](shared/workstreams/iterate.md) handles scoped repairs |
| Many open bugs or frictions to work through, such as a release's issue list | [Triage](shared/workstreams/triage.md) sorts them into a [sweep plan](shared/glossary.md) and cause notes |
| Cross-release intake: items arriving faster than the releases that own them | [Programme triage](otto:workstreams/programme-triage): one terminal home per item by a first-match rubric, then recalibrate against the placements it actually made |
| Moving Otto's roles and workstreams into this workspace at a pin bump | [Sync guidance](otto:workstreams/sync-guidance): pin bump, direct port and a gated overlay pilot, each green before the next |
| A slow action needs repeated measurement and discovery | A [speed plan](shared/glossary.md): name the action, its fixture and a budget, then [Plan](shared/workstreams/plan.md) it with the speed template |
| A finding a running plan should not fix itself | [Follow-up](shared/workstreams/follow-up.md): an existing project, an issue, a new project, or now with the owner |
| Work you already did outside a release, to ship in one | [Contribute it to a release](shared/workstreams/release-contribution.md) (miscellaneous release contribution): an issue, a `release/<NN>/<topic>` branch, a request on the Lead's board, then the normal landing |
| Noticed something, or have a question | [Issues](../docs/contribution-workflow.md#issues): file it, search first |
| Choosing a Modal model in Codex Cloud | [Installed OMP models and selectors](../env/codex/README.md#modal-models-in-omp) |
| Setting up a machine or switching a release, plan or branch | [Prepare a development environment](shared/workstreams/prepare-a-development-environment.md) |
| Assigned one bounded task as a worker | [Worker](roles/worker.md): follow the task card and invoke [Iterate](shared/workstreams/iterate.md) for code |
| Task in a claimed project | Existing [plan, inputs and tasks](../docs/project-format.md); inherit accepted decisions and permissions |
| New independent outcome | Check [catalog](../plans/index.md) and [gaps](../vision/README.md), then use [Plan](shared/workstreams/plan.md). A difficult bug still needn't become a project |
| What we're doing now, next and later | [Strategy](../strategy.md): read it first for release and version direction; see [the hierarchy](../docs/contribution-workflow.md#review-the-strategy) |
| A gap, or the strategy across several plans | [Gap](shared/workstreams/gap.md): define or reassess the outcome, write its closure approach and route to closure |
| Responsible for planning or revisiting a named body of work | [Planner](roles/planner.md#taking-this-role). Reconcile accepted goals with evidence and prepare a delivery recommendation. |
| Following real session failures through agent tests and checking whether fixes work | [Optimiser](roles/optimiser.md#taking-this-role). For a single [agent test](shared/workstreams/create-an-agent-test.md), keep your existing role. |
| Planning a single new project | [Plan](shared/workstreams/plan.md) under your current assignment |
| Creating or revising a role definition | [Create or update a role](shared/workstreams/create-or-update-role.md). Only create one at the user’s explicit request. For an appointment use [Take a role](shared/workstreams/take-a-role.md). |
| Leading release delivery, including setting up a Codex orchestrator to farm tasks out to ChatGPT managers | [Lead](roles/leader.md): select the [lane workstream](roles/leader/lane-orchestrators.md) when applicable |
| Supervising managers or dispatching work sessions | [Orchestrate](roles/orchestrator.md): keep manager runs and handoffs moving, advise and check in |
| Creating an orchestrator, manager or worker session | [Start a session](shared/workstreams/start-session.md): its brief, its own board and its launch |
| Running one accepted project | [Manage](roles/manager.md); ask the advisor ([Orchestrate](roles/orchestrator.md)) for a genuine blocker or consequential choice |
| Getting your own change into astrid-dev `main`, or deciding what to do with a PR you opened | [Land](shared/workstreams/land.md): planning PRs merge automatically once checks pass; anything else is merged, closed or handed to the owner, never left open |
| Someone else's pull request, usually an outside contributor's | [Merge](shared/workstreams/merge.md): a lead critic and a few cheap helpers review it, then merge it, send it back or bring it to the owner |
| Test results: is a candidate worse than its baseline, or why is a `main` red | [Get to green](shared/workstreams/green.md): measure completely, then gate on no new failures or retire old red by cause |
| Work that ships in a release: a plan's task or a fix | A release is one branch per repository that its plans and fixes merge into, tested as a whole and published on the owner's go; a task merges into its plan branch `release/<NN>/plan-<PP>`, and a fix's pull request goes into `release/<NN>/main`: [How a release runs](shared/workstreams/release.md#how-a-release-runs) |
| Scoping a release (every release, before its plans start) | [Prepare a release](shared/workstreams/scope-release.md): the incoming Lead sets up the release page's outcome, plan list, order and qualification bar for the owner to accept |
| An independent judgment on a plan, a release's scope or a cause's options before the owner decides | [Sense check](shared/workstreams/sense-check.md): a fresh reviewer returns ACCEPT or HOLD with every finding |
| Integration, release or publication | [Release](shared/workstreams/release.md), with explicit current authorization; start at [How a release runs](shared/workstreams/release.md#how-a-release-runs) |
| Real-GPU proof of generation ("run full GPU validation") | [GPU validate](shared/workstreams/gpu-validate.md), within the owner's standing budget |
| Changing astrid-dev itself: a rule, term, skill, template, check or generated page | [Improve](shared/workstreams/improve.md): find the rule's one home, change only that, prove it |

**Skill structure:** [Roles](README.md) define who is accountable; shared workstreams are independently callable procedures; role-specific workstreams are operating variants. [Shared run rules](shared/run-contract.md) govern every invocation. Standalone skills retain `astrid-dev-*` names.

## One path, proportionate depth

1. **Orient:** Learn what the contributor wants; consult the [domain map](shared/domains.md) for the relevant code and specialists.
2. **Investigate:** Use Otto's [investigation and source-evidence rules](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/stand-up.md#first-project).
3. **Decide:** Use Otto's [smallest-complete-result and accepted-scope rules](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/stand-up.md#first-project). When an existing Astrid plan already covers the goal, propose one contribution through that plan’s contract and say how to verify it.
4. **Build:** Work on the authorized source using [Iterate](shared/workstreams/iterate.md); protect existing work and respect the current run's constraints.
5. **Prove:** Record proof as the [run contract](shared/run-contract.md#checks-and-failure-repair) and its [route provenance](shared/run-contract.md#actual-route-provenance) say; see Otto's [wrapper-versus-product-proof rule](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/run-contract.md#checks-and-failure-repair).
6. **Land:** Link issue/project and implementation, merged into the plan branch of the release they ship in (a fix goes to its fix branch, then to `release/<N>/main` by pull request); use ordinary review and [Release](shared/workstreams/release.md) for cross-repo integration and separately authorized promotion.

See Otto's [rule for starting at the first stage not already proved](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/stand-up.md#first-project).

## Make contributing easy

If a person has a goal, find the closest issue or existing task first. Otherwise offer 2–3 bounded choices from the [issues](https://github.com/banodoco/astrid-dev/issues) and [project catalog](../plans/index.md), accounting for time, hardware and interests.

Use the [GitHub contributor guide](../docs/contribution-workflow.md) to **claim, propose, request a start decision, ask a question, submit multiple product PRs or finish a project**. Claiming is ownership, not authorization. See Otto's [project conversation and completion-evidence rules](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/stand-up.md#first-project). No mandatory project conversation hub is created. The concise completion PR indexes real evidence. When astrid-dev itself gets in your way, file a [`meta` issue](../docs/contribution-workflow.md#issues); the [process ledger](../docs/ledger/README.md) is a frozen archive.

**Authority:** Follow the [shared run contract](shared/run-contract.md), [contribution design principles](../docs/contribution-design-principles.md), and the active product repository's instructions. This skill routes the work; it does not grant execution, integration or release permission. Never install skills or change a contributor's machine merely to orient them. The linked Otto rules apply only to the named guidance; Dev's local authority, proof, and release rules and the owner's active permissions prevail over older conflicting Otto instructions.
