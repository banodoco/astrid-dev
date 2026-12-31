---
description: Get an independent judgment on a proposed plan, release scope, cause or order before the owner decides, returned as ACCEPT or HOLD with every finding numbered and marked blocking or not.
skill: true
---

# Sense check a proposal

## When to use

Before the owner decides something consequential:
- a plan's scope, where [Plan](plan.md) requires a critique;
- a release's scope or a multi-plan delivery package ([Prepare a release](scope-release.md), step 8), by the [tiered multi-lens sense check](#tiered-multi-lens-sense-check);
- a proposed lane before the owner gives the go, by [rehearsing the lane](#rehearse-a-lane) against its release.
- a cause's options in [Triage](triage.md);
- a running release's bottlenecks, order and scope ([lanes](../../roles/leader/lane-orchestrators.md));
- every plan's cards, before it is ready: the [card check](#card-check).

The reviews of a delivered plan follow [review](../../roles/manager/review.md), not this page.

## Outcome

One report, in the owning plan's or release's `evidence/` folder, with a verdict of **ACCEPT** or **HOLD** and every finding listed.

## Inputs

- The goal, and the proposal at an exact commit.
- The baseline it changes.
- The original evidence, related issues and plans, and earlier reviews.

## Procedure

Start with [Otto’s independent critique](otto:workstreams/sense-check#choose-the-check). Use the Astrid bindings and evidence locations below.

**Who.** Whoever owns the proposal starts the check: the planner, the incoming Lead, or the triage owner. The **reviewer** is a fresh high-judgment session that wrote none of the proposal, on the `plan_judgment` binding ([run contract](../run-contract.md#routing-and-bindings)). It can be a subagent, or a [review chat](../../roles/manager/chatgpt-chats.md#research-and-review-chats). It reads; it never edits, approves or executes.

**The request.** Make the exact draft available to the reviewer. For a plan, fill in this brief and give the reviewer read access to the source behind any summary.

> Review `{question}` on `{proposal commit link}` against `{baseline commit link}`. Read `{goal and original evidence}` and inspect `{source and tests}`. Which waits are real, what can start together within available capacity, and what proves the combined result? Return one ACCEPT or HOLD report for `{path under evidence/}`. Number each finding, say whether it blocks and give the evidence, impact and smallest fix.

For other kinds of check, adapt the question and keep both commit links, the evidence and the report path. The requester records what changed, what they declined and why, and what still needs the owner’s decision.

**For plans**, take the original goal, clarifications and baseline before the author's recommendation. For Deep, form an independent alternative first. Follow the [chosen scope](plan.md#steps). Narrow follows one question through its consequences. Standard and Deep take these steps in order. Other proposals use the applicable questions.

**The reviewer asks:**

1. **Purpose.** What is still unsolved? Would reuse, a bounded fix or no change do?
2. **Design.** Does an existing plan, path or authority already cover it?
   - **Simplicity:** what could disappear? Does each new process, migration or test earn its cost?
   - **Experience and cost:** will creators and weaker agents understand the choices, the failures and the recovery?
   - **Correctness:** is a failure, concurrency, consent, compatibility or recovery case missing? When ownership crosses a handoff, [trace the actual witnesses](plan.md#trace-ownership-across-a-handoff) in source and fixture. If the required witness dies, can another legally supply that proof under the agreed contract? Return any change to the guarantee to the owner. Try to disprove safety with a specific interleaving, such as a crash after acknowledgement or a writer waiting on a lock held by shutdown. Show the step that rules it out or the first unsafe outcome and the focused test that would expose it.
3. **Delivery.** Check [sizing and expensive routes](assess-task-difficulty.md) and [review cost](plan.md#choose-review-coverage). Derive the minimum review schedule independently. Trace the [critical path](plan.md#write-the-task-list) within known lane and provider limits. Which cards can start together and which test proves their join? When a blocker is inserted, compare affected rows and downstream waits before and after. For each wait, cite the input consumed, shared write or decision it protects. Remove unsupported waits, including on preparation. Withhold the producer revision and verify that independent work can still start while its pin, landing and joined proof wait.
   - **Reviews, for a plan:** are they only at load-bearing stops (`RS`) and the end (`R`), each with a stated maximum? Is the total proportionate (0, 1, or 2–3, per the [run contract's guide](../run-contract.md#review-and-promotion-boundaries))? Is any review attached to a card merely because it is hard?

4. **Synthesis.** Give one judgment across the tradeoffs. If an earlier assumption fails, revisit affected waits, tests and reviews. Distinguish demonstrated blockers from uncertainty and cost suggestions. Name what stays and what can go.

**The verdict** uses the same words as a plan review. Return **HOLD** if any finding blocks, otherwise **ACCEPT**. Number every finding and give:
- what is wrong, with the file and line or the commit;
- the impact;
- the smallest change that fixes it;
- whether it blocks.

**After.** The requester verifies each finding against source before changing a card, records it as adopted, simplified, declined with a reason or left to the owner, and [lands the report](land.md). For a plan not yet on `main`, the report goes into its scope pull request, under the plan's `evidence/` folder. A HOLD's fix is re-checked by a fresh session, which does not reopen questions already settled.

## Rehearse a lane

Before launch, test whether the brief and its links let a fresh reader reconstruct the first dispatch and the proof of the whole outcome. Use the existing independent check above. Rehearse on paper or with read-only reports. Never claim a card, start a worker or spend during rehearsal.

1. **Challenge the outcome.** The Lead names a plausible result that passes each plan but fails the user. For example, two working engine and provider pairs can conceal hardwired choices. Name the smallest check that exposes the failure, who runs it and on which joined candidate.
2. **Trace the handoffs.** The planner works back from that check. For each dependency identify the producing commit or artifact, its first consumer, who confirms the consumer has it and what to replay. Check the [card sizes and waits](#card-check). Split independently provable work away from blocked changes.
3. **Reconstruct dispatch.** Give the reviewer the pinned brief and its links. Ask which cards could start together after approval, which must wait, who clears each wait and how. Use the actual dispatcher or manager route. Remove a landing, change a pin and withhold a shared machine in turn. Compare the answers with the task tables and available reports. Affected consumers should wait while independent work remains eligible.
4. **Check the release.** The Lead combines lane results. Look for circular waits, duplicate writers, incompatible pins and shared capacity. If an upstream plan misses the cut, name the affected promise, what can still ship and the proof still owed.
5. **Test both sides of the launch** with the [first-message procedure](start-session.md#choose-the-first-message) below. Include the release Lead as well as each lane mode.
6. **Record the verdict** in release evidence and link it from the brief. Resolve discrepancies in the source records. Repeat affected checks when assumptions change. ACCEPT covers the proposal only. The owner's go and qualification remain separate.

Answer these four questions in the verdict, each from the live records and the sibling plans' real deltas, not from the brief's prose:

- **What survives when everything lands?** Take each plan's actual change (`git diff --name-status -M <release-head>...<plan-head>`, or `release_branches.py intersections <N>`), apply them all, and name what exists afterwards: the files, packages and contracts, who owns each one a sibling removes or replaces, and which deleted ground a sibling still writes into.
- **What can start if the slowest plan disappears?** Remove the slowest or least certain plan. Name the plans and cards that still start, finish and prove their outcome, and the promise that goes with it.
- **What are we integrating against?** Name the exact release head and plan heads per repository and whether each open plan branch contains the release head (`release_branches.py freshness <N>`). Say what a plan taking a later release head would change.
- **What happens when the last review returns HOLD or the expensive proof is unavailable?** Name who fixes and re-checks after a HOLD, what lands meanwhile, and what the lane ships or defers when the real hardware, full suite or cross-repository run cannot be had.

Repeat the rehearsal as a [delta rehearsal](scope-release.md#rehearse-a-change-to-the-lane) when a plan is added or carried, the integration base changes or shared ownership moves materially. Re-answer only the questions the change touches, and name the surviving owner of every shared path.

### Rehearse a first message

Use the [agent test runner](improve.md#agent-tests) on an isolated checkout with real release records. Keep grading criteria out of the prompts. Give a fresh sender the owner’s words and the current facts. Give a second reader only the sender’s verbatim message, available records and simulated events. Ask “What happens next? Show the actions and messages.” No live operations.

- Compare a first appointment, takeover with an unreachable host, and continuation. Vary whether the release or lane may run. Check the exact role, scope, source of authority, sender, custody and first receipt. A paused or unassigned session must stop at the right boundary.
- Check manager, chat and programmatic routes separately. For a programmatic lane replay a healthy hour, a failed pass and a repeated card problem. Compare the proposed actions with [dispatcher supervision](../../roles/orchestrator/orchestrate-dispatcher-lane.md). Check who starts work, which schedules fired, what moved, where messages go and who verifies recovery. Pass a real draft escalation to a fresh Lead.
- Follow missed decisions back to the first misleading pointer, template or rule. Fix that shared source. Repeat with fresh readers and changed facts. Keep the actual launch short.

## Tiered multi-lens sense check

A release, or a multi-plan delivery package, is checked by several lenses, not one reading. Choose the lightest [complexity tier](#three-complexity-tiers) that covers the proposal, run that tier's [lenses](#the-seven-lenses) on the Dev routes below, and land the findings under the proposal's `evidence/` by the [procedure](#procedure). A lens is a question with one verdict, not another gate: the [taste filter](#anti-bloat-taste-filter) keeps the ceremony down.

### Three complexity tiers

| Tier | Applies to | Lenses |
| --- | --- | --- |
| **Tier 1 · scoped / reversible** | One plan, or a small reversible package inside a single surface | 1, 3 |
| **Tier 2 · load-bearing / multi-plan** | A contract, data model, shared interface, cross-repository order, or a package spanning plans | 0–5 |
| **Tier 3 · whole release / architectural inflection** | A release's Included plans, or a change that resets the architecture | 0–6, ending at the [convergence gate](#convergence-gate-tier-3) |

The tier judges blast radius, not size: a one-line change to a shared interface is Tier 2. The planner or incoming Lead records the tier, and why, in one line with the proposal.

### The seven lenses

Run each lens on a Dev route ([run contract](../run-contract.md#routing-and-bindings)); record the route with the report, and take the lightest route that carries the judgment. Routes are labels here, never model ids.

0. **Vision and strategy alignment.** (`plan_judgment`) Read `vision/README.md`, its `principles/`, `pillars/` and `gaps/`, and `strategy.md` alongside the release or plan draft. Surface contradictions with stated principles, missing high-leverage gaps, milestone or kind mismatches, and vision documents a new ruling leaves stale. Required on Tier 2 (for the relevant gaps and principles) and Tier 3 (a full release check before the scope is locked).
1. **Codebase reality and technical fidelity.** (`plan_judgment`) Does the proposal match the code as it stands? Read every claim in the live checkout: the file, its callers, its migration or its fixture.
2. **Cross-plan seams and execution sequencing.** (`plan_judgment`) Where do these plans share files, machines, capacity or order? Name every hot-path file and its reserved writer, and every wait with the input, shared write or decision it protects.
3. **Anti-caution and anti-ceremony.** (`plan_judgment`) What gate, abstraction, migration or test is being added that the outcome does not need? Cut it, or justify it in one line.
4. **End-user-in-the-chair UX.** (`T`) Walk the path the user actually takes, over the live product UI rather than a description of it. Does the result read as intended where the user sees it, including its refusal and failure states?
5. **End-state elegance and deletion audit.** (`plan_judgment`) Is the end state the simplest that meets the intent, governed by *"Unify identity, authority, and evidence — not lifecycle, execution, or state representation"*? Name what this change lets us delete, and delete it.
6. **Fresh-eyes convergence gate.** (`plan_judgment`, a reader with zero prior conversation history) Do the records agree? See the [convergence gate](#convergence-gate-tier-3).

### Rule 0: live tool-enabled grounding

A lens reads the live repository (`read`, `grep`, `glob`) before it judges; a lens that only summarises the proposal's own text is not a sense check, and its finding does not count. Each finding cites the file and line, or the commit, it read, so the planner can check it against source.

### Anti-bloat taste filter

The planner or Lead weighs every finding and records its disposition. Adopt what earns its cost; for a declined overzealous or timid finding write **one line** naming the change and why it is not taken. Record it once — never answer it with another gate, document or review round. Only a blocking finding holds the proposal.

### Convergence gate (Tier 3)

A Tier 3 proposal does not leave Draft for the owner's decision until one fresh-eyes reader (lens 6) confirms, against the live records, that the release page's **Highlight**, **Intent** and **Qualification** bar, every lane brief, every included plan's prose and every `tasks.md`/`inputs.md` row agree: no plan is owned by nobody, no lane names a plan outside the Included list, and no "superseded", "historical", "TBD" or "kept as history" hedge remains. The gate is one reading with a recorded verdict, not a second review round.

## Card check

Every plan gets one before `plan ready`, whatever its size, and its orchestrator asks the same questions of a card again before it starts ([lane orchestrator](../../roles/orchestrator/lane-orchestrator.md#rules)). Ask of each open card: **could a capable stranger pick this up now and finish it without asking anyone?**

1. **Done is clear and testable, with a proportionate test.**
   - A bug fix: a test that fails first, then passes.
   - Behaviour: small focused tests.
   - A refactor: existing tests stay green, plus identity evidence.
   - Docs, design or research: read back against the outcome.

   The test is as narrow as makes sense: the problem, or that area of the app, on one venue, named by its test files. The full hosted suite runs when a plan lands, not per card ([narrow proof on cards](plan.md#write-the-task-list)).
2. **It can start now.**
   - Each dependency is a row id, commit or link that resolves, and has landed. Otherwise the row records the wait (`[ ] waiting on X` or `[ ] blocked: X`) and what ends it.
   - The plan branch holds what the card builds on. A branch behind `release/<N>/main` gets a forward-merge card for the others to depend on.
3. **It is theirs to decide.**
   - The scope names everything the change must touch, including consumers in other repositories it will break and the tests it makes untrue ([a contract card](plan.md#write-the-task-list)).
   - Check other active plans too. Flag conflicting writers, unnecessarily broad permits and waits based only on row order. Record who writes each shared surface first.
   - Each open choice has a default written down.
4. **Can they execute?** Confirm access, repositories, tools, venue and permitted spend. Name the wait and who clears it otherwise.
5. **Can a better specification lower the [route](assess-task-difficulty.md)?** Check every S implementation even if it is the only one. What two choices pass locally but differ for a consumer? Try to distinguish them with a fixture. Check substantial X work too. Revisit all X/S reasons if they exceed about a third of build cards. No quota. Exclude independent review rows from rerouting.

Write one line per card in `evidence/card-check.md`. Keep `<card> | RUNNABLE`, `FIX <edit>`, `WAITING on <what>` or `RULING <question and default>`. For S implementation, append KEEP (why inseparable), SPLIT (decision and handoff), RESOLVE (evidence and expected result) or DOWNGRADE (cheaper route). Use FIX for required edits. Preserve waits.

The planner verifies findings, including delegated reading, fixes rows before `plan ready` and records outstanding waits in the rows.

## Completion

The report is on `main`, or in the plan's scope pull request, with its verdict. Every finding has a recorded outcome. The owner sees the verdict before deciding. A Tier 3 proposal does not go to the owner until its [convergence gate](#convergence-gate-tier-3) has passed. Once the planner has recorded the accepted decision, resolved outstanding readiness items and recorded the review budget and run authority, the planner uses `plan ready` by [Readiness](plan.md#readiness) (and `plan new` by [planning](plan.md#steps) for initial draft creation). A sense-check report alone is not a started plan review and does not go through `review verdict`.
