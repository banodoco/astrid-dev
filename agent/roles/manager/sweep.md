---
description: Run a sweep plan, a board of known fixes each with its own failing check, in rolling slots on the plan branch until every item is landed or reclassified.
---

# Run a sweep plan

## When to use

When an accepted plan uses the sweep template: its items are known, each has a fixed-check, and its `tasks.md` has one standing wave task.

## Outcome

Every item on the board is `landed` or `reclassified`, and every check-in and merge is recorded.

## Inputs

The accepted sweep plan, its `items.md` board, its plan branch, the release's freeze, and the run's bindings in `run.yaml`.

## Procedure

Fill the open slots from the board, make each item's check fail on the base, fix it, review and merge it, then refill the slot. Stop dispatching at the freeze.

## Completion

No item is left before `landed` other than ones waiting on an owner decision or an authorized GPU or paid run. Every cause has a route.

Everything in [whole project](whole-project.md) still applies: progress, decisions, dispatch, review. This adds the slots. New items arrive only through [Triage](../../shared/workstreams/triage.md).

## The board

- **Fixed-check.** Each item has one rebuildable check: a test, a command and its expected output, a render, or a message that must no longer appear. A documentation fix is checked by an [agent-test](../../../agent-tests/README.md) case.
  - The check never needs the owner's projects, a real GPU or paid services. An item that does is marked `needs-gpu` or `needs-paid`, and waits for an authorized run.
- **Proof and Kept.** Every item records proof that it was broken and is fixed, and a `Kept` value (`yes` or `no`) with the proof kind. Triage or the manager sets `Kept` when writing the board, before work starts. Workers cannot change it, but may report a disagreement. Keep the proof in the row and issue comment either way. Keep a test only when it guards behaviour that could plausibly regress and is cheap and stable. Use the matching proof kind: product behaviour, new kept test; messages and hints, a light structural test mapping error code to next action, never exact wording; stale or flaky tests, existing test red to green or a bounded repeat run, no new test; mechanical refactor, existing tests unchanged; tooling, repository script tests or an agent-test case; already fixed, one-off demonstration on the release branch; live-only, recorded live run. `sweep-check --keep <yes|no>` applies the board decision; `no` removes the proof test after red and green.
- **Fixed-check for a target.** Some items have a target end state rather than a single bug, for example "a media-only film renders within 2× of plain FFmpeg, frame-exact". Their check is a measurement with a threshold. Record the measurement each time.
- **Route.** The item's route is where its first attempt starts. Begin one band below your estimate, never below `N`. The bands are those of the [run contract](../../shared/run-contract.md#routing-and-bindings).
- **States.** `triaged` → `red` → `fixing` → `verified` → `landed`. An item can also be `reclassified`, with a note saying where it went.

## Escalate, don't repeat

Each attempt runs on its own branch and worktree, cut from the plan branch's current head. A worker that meets a missing dependency may stop without a change.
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
- **A cause.** The changes do not converge: fixing one place moves the failure somewhere else, or the same fact turns out to be decided in several places. Stop escalating and route the cause using the attempt record as evidence.

**Route new sub-items and causes** by the [follow-up workstream](../../shared/workstreams/follow-up.md). Record the decision and its reason in the attempt record; work done now must fit before the freeze.

**Measure overhead before fixing it.** Take a stage-by-stage trace of the whole user action, from the command to the result, and count the repeated work in each stage: reads, hashes, copies, probes and round trips. Use the [measurement workstream](../../shared/workstreams/measurement.md) for clean timings. Fix the largest stage first, with a CPU or count proof as Plan 54 does.

**Higher tiers lead, `N` helpers read.**
- An attempt on `X`, `S` or the high-judgment role keeps its own budget for judgment. It hands reading, code mapping, reproductions and mechanical checks to `N` helpers (Codex Luna, or Claude Haiku), one bounded question each, read-only unless the question needs a scratch reproduction. This is the run contract's rule for `X` and `S` tasks; the attempt's brief states it.
- A helper's negative finding ("no X exists", "nothing covers this") is checked by the attempt that relies on it before anyone acts on it; a missed path is the cheapest mistake for a reading helper to make.
- Each helper's answer is recorded under its attempt, in a **Helper findings** list: the question, the answer with file:line evidence, and the helper's route. The attempt's **Ruled out** and **Next** cite those findings.
- The next attempt's brief carries them with the rest of the record, so no tier re-reads what a helper already mapped.

The manager writes or checks each section from the worker's report and the check output. The next attempt's brief includes the whole file verbatim, and tells the worker to start from **Next** and not to retry anything under **Ruled out**. The board's Attempts table indexes the record: one row per attempt, linking its section.

## Branches and worktrees

- Merge the latest `release/<NN>/main` into the plan branch at the start and again right before the plan PR. In between, merge it only when `main` lands something touching the same files. Never rebase.
- Name task branches `task/<P>/<id>`. Merge each into the plan branch with `git merge --no-ff -m "Merge P<P>-<id>: <title>"` and push. Never force-push.
- Work waiting on an owner decision sits on a pushed integration branch named `task/<P>/<name>-integration`, not on the plan branch.
- Before a worker starts, give its worktree the same untracked environment links as the others, such as `remotion/node_modules`.
- **One writer per worktree.** Never start a second worker on a worktree that has a live one. To stop a worker, stop its whole process group (for example, `kill -- -<pgid>`), not only the shell that launched it, and confirm no process is still running in that worktree before starting again.
- Remove a slot's worktree once its task branch is merged and pushed.
- If a repository has no plan branch, astrid-dev fixes land by pull request to `main`. Any other repository needs a plan-branch row in the release brief first.

## The slots

Keep four slots full while eligible work remains. When a worker finishes, review its verdict and diff, merge the fix if it holds up, and start the next board item at once. Nobody waits for a batch.

1. **Fill the slots** in this order:
   - items that unblock others first;
   - then items in the same cluster or file;
   - then those with the cheapest checks.

   Items whose scopes overlap share a slot or go in sequence.
2. **Red first.** Run each item's check on the plan branch's current base and record the failure. A check that cannot be made to fail sends its item back to triage: either the check is wrong, or the problem is not real. If a check confirms the item is already fixed on the release branch, close its issue at once with that evidence.
3. **Fix** each item as an ordinary [Iterate](../../shared/workstreams/iterate.md) task, starting at its route and [escalating](#escalate-dont-repeat) on failure. A fix that grows into a contract change, or adds another special case, stops, and its item goes back to triage as a possible cause.
4. **Validate and review.** The worker runs `python3 scripts/astrid_dev.py sweep-check` ([source](../../../scripts/sweep_check.py), settings in [`sweep_check.toml`](../../../scripts/sweep_check.toml)) and hands back only with its verdict. The worker runs the fixed-check, tests of changed modules, and repository boundary and contract tests (for astrid-agent, `tests/core/rendering/test_production_callers.py`, for example), not the whole suite. The manager reads the verdict and diff without re-running the worker's tests. A "not ready" verdict sends the item back or up a band.
5. **Land and record.** At each check-in, land each finished worker whose verdict and diff hold up: merge into the plan branch and push as described in [Branches and worktrees](#branches-and-worktrees), comment on the issue with the SHA and proof, mark the row `verified`, and remove the worktree. Say the issue closes when the plan PR lands. Send back work that does not hold up, or move it up a band after two stopped attempts. Refill slots up to four. When about four merges have landed since the last wide comparison, run one. Post a short status to the plan's board issue. A slot may refill as soon as its worker notifies completion.

**Wide comparison.** After about every four merges since the last comparison, and once before the plan PR, run a wider comparison on the plan branch. CI runs the full suite on the plan PR. Compare results with the same tests on `release/<NN>/main`, never with an earlier plan or task branch commit. A failure present on the plan branch but absent on the release branch is a regression from this plan, even when every task's own comparison called it pre-existing.

**Test in CI's environment.** Install what CI installs (for astrid-agent, the `dev` extra: `pip install -e '.[dev]'`) and set its variables (for example `ASTRID_RUNTIME_CHECKOUT`). A collection error, such as a missing module, is a gap in coverage to close before the comparison counts. Before the first dispatch, run the release branch once and record its failures: that is the only list a worker may call pre-existing.

## Check-ins

Schedule a check-in in the manager's session every 30 minutes while the plan runs, or hourly if the platform minimum is an hour. Check in whenever a worker finishes too. At each check-in:

- Review each finished worker's `sweep-check` verdict and diff. Land what holds up: merge into the plan branch and push, comment on the issue with the SHA and proof, mark the row `verified`, then remove the worktree. Send back what does not hold up, or move it up a band after two stopped attempts.
- Refill slots up to four. Workers notify on finishing, so a slot may refill early.
- Run the wide comparison once about four merges have landed since the last one.
- Update the board and post a short status to the plan's board issue.

The template's `Waves` heading records check-ins and merges.

The plan branch lands in `release/<NN>/main` by [release steps 5–6](../../shared/workstreams/release.md#how-a-release-runs). When the plan PR lands, close each `verified` issue with its SHA and proof.

## The later list

Record each later item or cause, its evidence and why it waited on the board as it happens. Before the plan PR, route each entry by the [follow-up workstream](../../shared/workstreams/follow-up.md) and record its disposition and link.

## Stop

- **Freeze.** Stop dispatching at the release's freeze. Route open items by the [follow-up workstream](../../shared/workstreams/follow-up.md). A sweep does not gate qualification.
- **Ask the owner** when:
  - two consecutive check-ins verify nothing;
  - three items in one cluster bounce back from verification, because that cluster is a cause;
  - the remaining items all wait on decisions.
