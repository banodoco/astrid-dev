---
description: Run a sweep plan, a board of known fixes each with its own failing check, in waves of a few items at a time on the plan branch until every item is landed or reclassified.
---

# Run a sweep plan

## When to use

When an accepted plan uses the sweep template: its items are known, each has a fixed-check, and its `tasks.md` has one standing wave task.

## Outcome

Every item on the board is `landed` or `reclassified`, and every wave is recorded.

## Inputs

The accepted sweep plan, its `items.md` board, its plan branch, the release's freeze, and the run's bindings in `run.yaml`.

## Procedure

Fill the open slots from the board, make each item's check fail on the base, fix it, verify the wave on the plan branch, then refill. Stop dispatching at the freeze.

## Completion

No item is left before `landed` other than ones waiting on an owner decision or an authorized GPU or paid run. Every cause has a route.

Everything in [whole project](whole-project.md) still applies: progress, decisions, dispatch, review. This adds the wave. New items arrive only through [Triage](../../shared/workstreams/triage.md).

## The board

- **Fixed-check.** Each item has one rebuildable check: a test, a command and its expected output, a render, or a message that must no longer appear. A documentation fix is checked by an [agent-test](../../../agent-tests/README.md) case.
  - The check never needs the owner's projects, a real GPU or paid services. An item that does is marked `needs-gpu` or `needs-paid`, and waits for an authorized run.
- **Fixed-check for a target.** Some items have a target end state rather than a single bug, for example "a media-only film renders within 2× of plain FFmpeg, frame-exact". Their check is a measurement with a threshold. Record the measurement each time.
- **Route.** The item's route is where its first attempt starts. Begin one band below your estimate, never below `N`. The bands are those of the [run contract](../../shared/run-contract.md#routing-and-bindings).
- **States.** `triaged` → `red` → `fixing` → `verified` → `landed`. An item can also be `reclassified`, with a note saying where it went.

## Escalate, don't repeat

Each attempt runs on its own branch and worktree, cut from the plan branch's current head. Before the worker starts, give the new worktree the same untracked environment links as the others, such as `remotion/node_modules`. A worker that meets a missing dependency may stop without a change.
- **If the attempt turns the check green,** it goes to verification.
- **If it fails,** log it and discard its changes, unless it measurably moved the check. Partial progress toward a target counts as a move; keep it, and base the next attempt on it.
- **The next attempt goes one band up:** `N` → `X` → `S`, then the run's high-judgment role ([run contract](../../shared/run-contract.md#routing-and-bindings)).

  Every attempt gets the item's evidence so far: the check, each earlier attempt's result and what it learned. It does not get the earlier attempt's diff unless that diff was kept.
- **If the high-judgment attempt also fails,** stop. The item becomes a cause note, with options, or is deferred, as triage would route it.

Each attempt leaves a record the next one starts from. An item that takes more than one attempt gets `attempts/<item id>.md` in the plan folder. Each attempt appends one section to it:
- **Hypothesis:** what this attempt believed the cause was.
- **Change:** what it changed, and its branch and SHA.
- **Result:** the check's result, with the measurement for a target.
- **Why it fell short:** the evidence, not an opinion.
- **Ruled out:** causes this attempt disproved.
- **Next:** the question the next attempt should answer first.
- **Helper findings:** for an `X`, `S` or high-judgment attempt, each `N` helper's question and answer, with its evidence.

**Read the attempts before escalating.** Compare the records. When successive attempts change different places, or each attempt's **Next** points at a different layer, the item is not one fix. Decide which kind it is:
- **Layered.** Each change moved the check further, and the layers stack in one order. Split the item into ordered sub-items (`I17a`, `I17b`, …). Each has its own check and lands in order, and the parent's check stays as the target.
- **A cause.** The changes do not converge: fixing one place moves the failure somewhere else, or the same fact turns out to be decided in several places. Stop escalating, and send the item to triage as a cause note with the attempt record as its evidence.

**Now, later, or a plan of its own.** A new sub-item or cause needs a decision about when it happens. Record the decision and its reason in the attempt record:
- **Now:** it blocks the item's check, the evidence to fix it is fresh, and it fits in the sweep's time before the freeze.
- **Later:** it does not block the check, or it waits on another plan. File it, with its evidence, as an issue labelled `release:<next>`.
- **Its own plan:** it needs its own outcome, budget and stages. A sign is that profiling shows the time is spread across many repeated small costs, not one fault; [Plan 54](../../../plans/54-warm-latency/plan.md) is the model. Use [Plan](../../shared/workstreams/plan.md) for it, with the attempt record as its evidence.

**Measure overhead before fixing it.** Take a stage-by-stage trace of the whole user action, from the command to the result, and count the repeated work in each stage: reads, hashes, copies, probes and round trips. Use the [measurement workstream](../../shared/workstreams/measurement.md) for clean timings. Fix the largest stage first, with a CPU or count proof as Plan 54 does.

**Higher tiers lead, `N` helpers read.**
- An attempt on `X`, `S` or the high-judgment role keeps its own budget for judgment. It hands reading, code mapping, reproductions and mechanical checks to `N` helpers (Codex Luna, or Claude Haiku), one bounded question each, read-only unless the question needs a scratch reproduction. This is the run contract's rule for `X` and `S` tasks; the attempt's brief states it.
- A helper's negative finding ("no X exists", "nothing covers this") is checked by the attempt that relies on it before anyone acts on it; a missed path is the cheapest mistake for a reading helper to make.
- Each helper's answer is recorded under its attempt, in a **Helper findings** list: the question, the answer with file:line evidence, and the helper's route. The attempt's **Ruled out** and **Next** cite those findings.
- The next attempt's brief carries them with the rest of the record, so no tier re-reads what a helper already mapped.

**One writer per worktree.** Never start a second worker on a worktree that has a live one. To stop a worker, stop its whole process group (for example, `kill -- -<pgid>`), not only the shell that launched it, and confirm no process is still running in that worktree before starting again.

The manager writes or checks each section from the worker's report and the check output. The next attempt's brief includes the whole file verbatim, and tells the worker to start from **Next** and not to retry anything under **Ruled out**. The board's Attempts table indexes the record: one row per attempt, linking its section.

## The wave

1. **Fill the slots,** normally four at a time, in this order:
   - items that unblock others first;
   - then items in the same cluster or file;
   - then those with the cheapest checks.

   Items whose scopes overlap share a slot or go in sequence.
2. **Red first.** Run each item's check on the plan branch's current base and record the failure. A check that cannot be made to fail sends its item back to triage: either the check is wrong, or the problem is not real.
3. **Fix** each item as an ordinary [Iterate](../../shared/workstreams/iterate.md) task, starting at its route and [escalating](#escalate-dont-repeat) on failure. A fix that grows into a contract change, or adds another special case, stops, and its item goes back to triage as a possible cause.
4. **Verify together.** Merge the wave's fixes into the plan branch, in a batch, as [release step 4](../../shared/workstreams/release.md#how-a-release-runs) lands tasks. Then run the wave's checks there, plus earlier checks whose scope the wave touched. A failure sends its item back to `fixing`.

   **Narrow per item, one wide comparison per wave.** A worker runs its fixed-check, the tests of the modules it changed, and the repository's boundary and contract tests (for astrid-agent, `tests/core/rendering/test_production_callers.py`, for example); it does not run the whole suite. The manager runs one wider comparison per wave, on the integrated plan branch, and CI runs the full suite on the plan PR.

   **Regressions are judged against the release branch.** Compare that comparison's results with the same tests on `release/<NN>/main`, never with an earlier commit of the plan branch or a task branch. A failure present on the plan branch but absent on the release branch is a regression from this plan, even when every task's own comparison called it pre-existing.

   **Test in CI's environment.** Install what CI installs (for astrid-agent, the `dev` extra: `pip install -e '.[dev]'`) and set its variables (for example `ASTRID_RUNTIME_CHECKOUT`). A collection error, such as a missing module, is a gap in coverage to close before the comparison counts. Before the first wave, run the release branch once and record its failures: that is the only list a worker may call pre-existing.

5. **Record the wave** in `items.md`: its items, base, red and green results, and reclassifications. Then refill.

The plan branch lands in `release/<NN>/main` by [release steps 5–6](../../shared/workstreams/release.md#how-a-release-runs), unless the owner chose per-item fix branches. Close each issue with its check's red and green results once the fix is on the release branch.

## The later list

Everything decided "later" goes on the board's **Later** list as it happens: the item or cause, its evidence, and why it waited. The list is closed out when the plan finishes, before the plan PR. Each entry goes one of three ways:
- **An issue.** A bounded fix with a known check is filed in the next release, with its check and evidence.
- **A follow-up plan.** Something that needs its own outcome, budget and stages is planned through [Plan](../../shared/workstreams/plan.md).
- **Discussion with the owner.** A choice only the owner can make goes in the plan's completion report, and is raised at the release's go.

Route each entry by the [follow-up workstream](../../shared/workstreams/follow-up.md), which looks for an existing project first. An entry is never dropped silently. Record each one's disposition and link on the list.

## Stop

- **Freeze.** Stop dispatching at the release's freeze. Open items become issues labelled `release:<next>`, for the next release's sweep. A sweep does not gate qualification.
- **Ask the owner** when:
  - two waves in a row verify nothing;
  - three items in one cluster bounce back from verification, because that cluster is a cause;
  - the remaining items all wait on decisions.
