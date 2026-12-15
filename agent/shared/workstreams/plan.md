---
description: Define independently useful new Astrid project scope by reusing prior art, challenging consequential choices, and recording a verifiable end state.
skill: true
---

# Plan a new Astrid project

## When to use

When defining a new project outcome that cannot reasonably be handled as an existing issue or task.

## Outcome

An agreed, independently useful project scope with a verifiable end state and executable tasks.

## Inputs

The proposed outcome, prior art, current strategy and gaps, design constraints, reviewer input and owner authority.

## Procedure

Investigate existing work, challenge consequential choices, define acceptance evidence and write the project plan and task records.

## Completion

The agreed plan is testable and sufficiently decomposed for another agent to run without reopening accepted decisions.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md).

Terms follow the [glossary](../glossary.md).

## The answer

Use this procedure to produce an agreed, testable end state and tasks another agent can run. The [Planner](../../roles/planner.md#taking-this-role) can own planning across projects and revisit the result when facts change. An orchestrator may also plan a project itself before farming it out.

1. **Projects are for new, separately useful outcomes** with their own priority, owner and completion proof. Bugs, small fixes and maintenance normally go in issues; existing project tasks use their accepted plan. Read the [aspirations of its gaps](../../../docs/contribution-workflow.md#define-or-reassess-a-vision-gap). Write a [loop plan](../glossary.md) only when the end state is clear but the tasks can't be known until a live round measures them; [how it runs](../../roles/manager/live-loop.md). Write a [sweep plan](../glossary.md) when the work is many known fixes, each with its own failing check.
2. **Planning authorizes no execution or release** ([run contract](../run-contract.md#scope-source-identity-and-state)), and performs no product testing unless specifically requested; planning-document PRs still run relevant doc validators and focused unit tests ([checks](../run-contract.md#checks-and-failure-repair)).
3. **Agree the outcome once.** Record the owner's actual choice with a traceable source; a draft project or PR, or no objection, is not approval. Keep earlier accepted scope; avoid repeated sign-offs.

## Steps

1. **Start from [`strategy.md`](../../../strategy.md),** to understand the current direction ([hierarchy](../../../docs/contribution-workflow.md#review-the-strategy)), then **find prior art** in affected source, issues, [plans](../../../plans/index.md), [gaps](../../../vision/README.md) and, where relevant, outside approaches. Trace input → actual implementation → user-visible result, noting useful source revisions, reuse, negative findings and uncertainties. Delegate bounded research when helpful, but no broad audit without a decision it could change.
2. **Pick the smallest complete result.** Compare reusing or extending a pack, adding one, changing core and, when relevant, doing less or nothing. Prefer an existing plan or gap to a new entry. Justify placement and tradeoffs from evidence, not architectural preference. When the gap has a route to closure, place the plan in it with the [Gap](gap.md) skill, and add the plan's `Contributes to closure:` line.
3. **Challenge in proportion to consequence.** For material architecture, an expensive or hard-to-reverse decision, or a table case below, an independent critique is **required before you seek greenlight**: run a [sense check](sense-check.md) on the written plan and tasks, looking for real removals, consolidation and reuse, with your claims checked against the code rather than your summary. Record its findings and what you accepted, rejected or left to the owner. A simple bounded project needs only a concise alternatives review and a reason to skip the critique.
4. **Agree the outcome.** Present the real options (as many as the owner needs; ten is a useful technique, not a quota), their user-facing tradeoffs and a testable end state. When the change is complex, or the owner has to picture it to decide, [offer ten vivid statements](#ten-vivid-statements).
5. **Write a compact handoff,** one home per fact: [`inputs.md`](../../../templates/project/inputs.md) for source evidence, alternatives, challenge decision, approval and uncertainty; [`plan.md`](../../../templates/project/plan.md) for outcome, scope, sequence and completion; [`tasks.md`](../../../templates/project/tasks.md) for assignments and focused proof ([rules below](#write-the-task-list)). Create a new draft using `plan new <slug>` (see [workflow commands](../../../docs/workflow-transitions.md)), which chooses the next number, writes the three templates and refreshes the catalog; then fill the documents. **The three templates are the one definition of each file's sections and fields:** keep their headings exactly, and do not take the shape from another plan, this skill or any other document. A PR that adds a new pack is checked against them; an existing pack, renamed or not, is never checked. Link detailed work only for a distinct use.
6. **Seek greenlight.** A contributor may [open an idea issue](../../../docs/contribution-workflow.md#propose-and-greenlight-new-work) without permission. A maintainer-reviewed **scope PR** greenlights new scope by recording the owner's actual decision in `inputs.md` and adding the plan with `**Status:** queued`. Leave a new plan out of [`plans/priority.md`](../../../plans/priority.md). A line there only moves a plan above others; the owner or the orchestrator adds it, and you may recommend it in `inputs.md`.
7. **Open decisions inside an already queued plan are not a reason to hold its planning PR.** Resolve them before the affected work starts. A planning PR can merge by itself once checks pass. Use draft status, the `hold` label or the exact phrase `Owner decision needed` only if that PR itself would accept new scope, grant run authority, place a plan in a release or change priority. Run the unit tests as well as the check before pushing ([rules and checks](../../../docs/contribution-workflow.md#write-or-improve-documentation)).

## Ten vivid statements

A long plan hides its biggest decisions. When the work is meaningfully complex (a hard fix, a change to how people work, several decisions the owner must make), ask the owner whether they want about ten statements before they read the plan, and write them if they do. Skip the offer for a simple, bounded project.

- **What they are for:** the owner scans them in a minute, sees the anchor decisions and the edges of the change, and can say "no, not that" before any task is written.
- **Each statement is one sentence about what changes,** phrased boldly enough to disagree with. Contrast works well: "Now, the list defines the plans. After, the plans define the list."
- **Cover the edges, not only the benefits:** what stops being possible, who has to change a habit, what is deliberately left out, and the choice most likely to be controversial.
- **Every statement must be true of the plan as written.** If one overstates it, change the statement or change the plan. Do not write a slogan the tasks don't deliver.
- **Record the owner's reaction** to each contested statement as a decision in `inputs.md`, and revise the plan before seeking greenlight.

Ten is a guide: use fewer when there are fewer real anchors.

## Scale the method

Each step below earns its cost only under its condition; skip it otherwise. Each produces a file the next step reads.

| Step | Do it when |
|---|---|
| Map current behaviour with parallel N helpers, one read-only area each | the behaviour spans several repositories or areas, or no one planning knows it |
| Sort the problems with [Triage](triage.md) | the request starts from symptoms (bugs, confusing UI) rather than a new capability |
| Use the `speed` template, run by the [speed workstream](../../roles/manager/speed.md): name the action to time, its fixture and a budget | a slow action needs repeated measurement and discovery; use an issue and [Iterate](iterate.md) for a bounded performance bug |
| Use the `qualification` template, run by the [release qualification workstream](release-qualification.md): the Lead opens one with each release, naming the bar and the previous-release reference | a release needs its candidate qualified against its bar; the Lead opens it, so a planning session never does |
| Run a [sense check](sense-check.md) (required in these cases), briefed to build as little as possible and to verify claims in code | the plan touches a cross-repository contract, a user-visible flow, release, security or data, changes astrid-dev's own checks, bots or workflows, or exceeds about five days |
| Phase it: a first phase with most of the value, later phases committed, estimates per phase | the estimate exceeds about ten days or value is uneven across tasks |
| Ambiguity pass by N helpers per task group, resolving from code and listing only real owner decisions | other agents will execute the tasks, or any task is X, S or T |
| Record owner decisions in `inputs.md` and enforce them with a test | a later merge could silently undo the decision |

## Trace ownership across a handoff

When correctness depends on a resource outliving its caller or ownership crossing components, map each supported path in existing planning evidence before committing to a design. Cite pinned source and tests. Name who creates the resource, who can observe completion, what proof survives interruption or rollback, and who can safely retry or replace it. Trace loss of either party at each handoff through the next attempt.

Compare each test's setup and expected result with the supported path. If the only witness is gone, show an equivalent supported path with a surviving witness or isolate the exact guarantee for owner decision. Preserve success and refusal cases. Block only work that assumes the missing proof.

## Write the task list

In the [tasks template](../../../templates/project/tasks.md), every task has a **scope** (the paths, and any shared surface or contract, it may change; a path includes its own tests, wherever they live) and:

- **Scope detail:** name the functions or classes too (`path:symbol`) when the task changes only part of a file.
- **A route:** `N`, `X`, `S` or `T`, as the [run contract](../run-contract.md#routing-and-bindings) defines them. The route rates how hard the work is to do correctly, not how important or risky the card is.
  - **`N` by default.** Most cards are `N`: reading and inventories, a new command or module with clear inputs and outputs, wiring, tests, docs, refactors pinned by tests, a fix with a known cause. A wrong `N` is cheap, because a card that fails twice moves up a band.
  - **`X` only with a named reason in the row:** ordering or concurrency (races, retries, crash recovery); a bug whose cause is still unknown; invariants across modules that no test pins; or a non-obvious algorithm, such as admission under a shared limit or a live-data migration.
  - **`S` rarely:** an original design that later cards build on, where a wrong choice would pass the card's own proof. Most plans have none or one or two.
  - **Not reasons to go up:** the card is load-bearing, touches a contract, protocol, security or user data, or is large or unfamiliar. Those earn a review stop, tests and a scope that names consumers; a large card is split. When one hard part sits inside routine work, split it into its own card.
  - Split taste out of larger tasks, so the functional change is `N`, `X` or `S` and the wording or polish is its own small `T` task.
- **Shorten the critical path.** In `tasks.md`, name the chain that determines the finish, which cards can start together and where to test their combined result. Separate preparation that can start now from shared edits and landing. Name the first consumer that needs each result, the shared writer and the revision needed at the join. Consult the advisor if the model is unsettled.
- **Keep only real dependencies.** Within and across plans, order cards only where one consumes another’s result, both change a function, class or contract, or a review or decision gates work. Treat capacity and file contention as scheduling constraints. For [programmatic dispatch](../../../docs/task-dispatch.md), give parallel writers disjoint paths including tests, evidence and manifests. Narrow directory permits where possible. Serialize overlapping paths even for different functions.
- **Before implementation:** its actual base and dependency revisions, exact focused checks and authority.
- **One whole table:** every row has its own bare id; notes, phase headings, history and review findings beyond their `R<round>.<n>` rows go below the table, and no cell holds a `|`, as the [tasks template](../../../templates/project/tasks.md) says.
- **A deliberate base.** The default base is the release branch, `release/<NN>/main`. Question it before you accept it.
  - **Find overlapping plans.** Check every other active plan in the same release whose branch hasn't landed: run `git merge-tree --write-tree --name-only release/<NN>/main release/<NN>/plan-<PP>` and compare what it touches with this plan's files. A plan overlaps when it changes the same functions, classes or contracts, or the producer pins (VibeComfy and Runtime pins, locks and recipes).
  - **Choose a base for each overlapping plan,** record the choice in `inputs.md` with its reason, and add the plan to **Waiting on**:
    - **Wait** for it to land first.
    - **Stack:** cut this plan from its plan branch and land after it.
    - **Build on the release branch** only if the overlap is disjoint, or the other plan's change is one this plan should replace.

    Deferring an overlapping plan's items doesn't make the plans independent. Their contracts still meet when they merge.
- **Tests only at load-bearing moments,** per the [run contract's table](../run-contract.md#when-a-test-run-is-load-bearing).
- **A test inventory and focused proofs.** `tasks.md` names the existing tests the plan affects (its test inventory) and, for each task, the exact test files that prove it. The manager's local baseline runs only these.
- **Narrow proof on cards, breadth at the release.** A card's focused proof is its own tests on one venue. A claim that needs another operating system, real hardware, a full suite or a joined run across repositories is not a task's proof: name it in `claims left:` and give it a row in the release's qualification plan ([who proves what](../pipeline.md#who-proves-what)). A card that cannot be proved narrowly is too big: split it.
- **Proofs run on inputs any session can rebuild.** A card's proof uses a generated fixture or a structure-only export (no media), never the owner's own project or media. When a real project surfaces a bug, record its shape: add a minimal reproduction to the fixture builder and file an issue, so the fix is proved and guarded on the fixture; a workaround made in the real project is the owner's to undo, not a card.
- **A card its runner can decide alone.** Settle these points before dispatch.
  - Check every fact the card names (a command, flag, field, mode, file, anchor) against the source at its pinned revision. A finding from a review or sense check is evidence to check, not source to copy.
  - Name the default for each judgment the card leaves open.
  - Leave to the runner what the [who-decides table](../run-contract.md#who-answers-for-a-run) gives the runner's level.

  When a card still meets contradicting source, its runner corrects the card to keep its outcome and records the change, by the [flags workstream](flags.md#raising-a-flag).
- **A card's proof is evidence, not a review.** Tests, a measurement, a render or a read-back; never "an independent review". Reviews live only in the `R` row and any agreed `RS` stop, and a per-card high-judgment review follows the [run contract's per-card rule](../run-contract.md#review-and-promotion-boundaries).
- **A contract card lists what it makes untrue.** A card that changes a contract, a check's trigger or a message names every existing pinned test, fixture and oracle line the change invalidates, and says how each may change. A card whose proof is a `grep` or a list of pinned tests says "re-check against the code at dispatch", because an earlier card may have moved what it names.
- **Checks a cloud worker can run.** Setup and checks use astrid-dev's [shared worker environment](../../../env/README.md), called by literal path. They must work in a session with only the task's repository attached:
  - other repositories come from public git at pinned commits;
  - no GitHub archive downloads;
  - no private repositories;
  - small fixtures go inline in the task card.

  Add a missing script there, not in the plan folder.

**Suggest reviews only where they earn their cost.** State your recommendation in every plan, including when it is none; don't wait to be asked. Choose each review from what the plan needs (its load-bearing parts and its end), never from a card's route: the route labels `N`, `X` and `S` set only the model and effort that do the card, and a hard card is not a reason for a review.

- **A simple, bounded project needs no review rounds,** so leave the review row out. For meaningful complexity, recommend one round at the end, before any publishing task, which depends on it. Recommend more only as the [run contract](../run-contract.md#review-and-promotion-boundaries)'s guide says, say why, and record the recommendation and the agreed number on the `Review rounds` line in `inputs.md`. **Every review row (`RS<n>` and `R`) says "at most _n_ rounds" in the row itself, and the plan states the total review budget** (the sum of its rows' maxima). The plan's manager runs them by the [review workstream](../../roles/manager/review.md).
- **Add a review stop after a load-bearing part** of a significant project: a contract, data model, protocol, security boundary or shared interface that later tasks build on, where a mistake found only at the end would mean redoing those tasks or would reach users. Put it right after that part, as its own row (`RS<n>`, named for what it reviews), with the later tasks that build on it depending on it. It uses the same protocol as the final review: rounds at most _n_, findings as task cards, done before the stop clears. Use it sparingly, typically only on larger projects (above about five days, or cross-repository) and at most one or two per plan. Each stop needs a stated reason: which later tasks it protects and what a late finding would cost. Record each stop and its agreed rounds in `inputs.md`, alongside the final review. **No card gets a review unless the plan declares an `RS` row for it,** for the reasons the run contract lists; being hard, or on the `S` route, is not one.

## Readiness

- A draft can mark what is **Pending**, with the next action.
- A defined project needs real prior-art findings, an explained reuse decision, a traceable owner choice and meaningful completion evidence; a consequential design also needs critique or an explicit unresolved blocker.
- A plan is not Ready while `inputs.md` Review rounds is Pending: the owner, or the Lead under delegation, agrees the number first. A [check](../../../scripts/checks.py) enforces this and the maxima for active plans.
- Don't make the agent fabricate evidence, or add heavy ritual to a simple decision.
- **Cards are ready by default.** Before `plan ready`, every open card passes the [card check](sense-check.md#card-check), or its row records why it waits. Fix gaps the planner can settle.
- Once the owner (or delegated Lead) has accepted the scope and review budget and the required authority and test inventory are recorded, run `plan ready <plan>`. It checks the three documents, writes the dated Readiness checklist and source fingerprint in `inputs.md`, and leaves Status `queued`. Re-run after a source change invalidates that fingerprint before claim. A passing command records readiness; it does not approve scope or start execution.
