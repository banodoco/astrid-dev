---
description: Run a plan's reviews: at each review row the plan declares, start an independent high-judgment reviewer with one brief, and turn its findings into tasks to farm out.
---

# run a plan's reviews

## When to use

At each review row in a plan's `tasks.md`: a review stop (`RS<n>`) once the load-bearing part it names is merged, the final review (`R`) once every other row is done. Which cards the plan reviews is set by the plan, never by a card's route ([which cards](../../shared/run-contract.md#review-and-promotion-boundaries)).

## Outcome

A verdict on the exact head: ACCEPT, or findings that are now task rows the manager has farmed out or declined with a reason.

## Inputs

The plan's `plan.md` (its outcome and Completion), `tasks.md` (what was executed, with its evidence), the `**Review rounds:**` line in `inputs.md`, the head SHA under review and its base, and the focused proofs already posted.

## Procedure

The plan's manager starts each round with the reviewer brief below, disposes each finding as a task or a recorded decline, and runs the next round on the new head until ACCEPT or the plan's round limit.

## Completion

The review row is ticked with its verdict's link, and every finding is a row: merged, dispatched, or `declined: <reason>`.

This is the one home for how a plan's reviews run. The [plan workstream](../../shared/workstreams/plan.md#write-the-task-list) declares how many rounds; the [run contract](../../shared/run-contract.md#review-and-promotion-boundaries) says which cards need one and binds the high-judgment role. Every other page links here rather than restating it.

## Who

- **The plan's manager runs its reviews,** in every delivery mode: a whole-project manager, a lane's plan manager, or a plan's ChatGPT manager. Where a plan has no manager, its accountable agent does. The Lead and the orchestrator do not review a plan; the orchestrator acts only on a blocking finding left after the last round.
- **The reviewer** is a fresh session that wrote none of the plan's code, on the high-judgment route: ChatGPT Pro, Codex Astra or Claude Opus ([routes](../../shared/run-contract.md#routing-and-bindings), [ChatGPT modes](../../shared/run-contract.md#chatgpt-session-modes)). One session per round. It reads; it never edits, merges or widens scope.

## Steps

**A review exists only as a row.** Never start a review of a card with no `RS` or `R` row, whoever asks (the orchestrator, the Lead, a route label); only the owner can raise a limit or add a row, recorded in `inputs.md`. Checking a finding's fix against its focused proof (a bounded-fix check) is not a review and is how fixes are normally proved; a re-check by a fresh reviewer is a round.

1. **Start a round** when the review row's dependencies are merged. Fill in the brief below (its round limit is the plan's `inputs.md` Review rounds line) and send it as the reviewer's first message.
2. **The reviewer compares the end state with what was promised.** It reads the plan's outcome and Completion, then each executed task's claim and evidence, then the diff from base to head. It looks for what the tasks missed:
   - a Completion item or task claim the code does not meet;
   - a test weakened, deleted or skipped, or an assertion changed without its card saying so;
   - a change outside the cards' Scope;
   - anything that could lose work, break an install or update, or report ready when it is not;
   - a claim of something not checked here, such as a real machine or another operating system.
3. **The reviewer returns** `ACCEPT`, or `HOLD` with numbered findings, **all of them.** It keeps looking after the first blocking finding and lists every one it can find on that head, so one fix round can close them all. A review that stops at the first finding turns each round into the discovery of the next. Each finding is written as a task card: outcome, route, scope, depends on, focused proof, and whether it blocks. The reviewer posts the verdict itself, signed `<plan>-reviewer`; a reviewer that cannot post (a Codex sub-agent) has the manager post it verbatim, naming the reviewer's session. A finding in prose without the card's fields goes back to the reviewer once.
4. **The manager disposes of each finding.** It keeps it as a row `R<round>.<n>` (or `RS<n>.<n>`) directly below the review row, and dispatches it like any other task, or records it as `declined: <reason>`. A finding outside the plan's scope becomes an issue labelled with the plan or the release, linked from the row. Whoever writes the plan's `tasks.md` records the rows: the manager outside a lane, the orchestrator's progress PR in one.
5. **Next round** on the new head once the round's kept rows are merged. If a second round finds a new finding of the same kind as the last, in the same area, stop: the card is too big or its contract is unsettled. Split the card or bring the contract to the orchestrator, and run no further round on it. Rounds run up to the plan's limit (its `inputs.md` line, repeated on the review row). **Count as you go:** when a round starts, set the review row's Progress cell to `rounds used: <k> of <n>` with the verdict link when it returns; the [checks](../../../scripts/checks.py) refuse a count past the maximum (a row closed past its limit before this rule says `over limit, closed …`, so history stays true), counted per row; never start a round past it. Stop at ACCEPT. A re-check of a HOLD's fix is the next round: a fresh session, never the reviewer that held, even when the orchestrator or a ruling asks for a quick re-check. Where `inputs.md` and the review row disagree on the limit, the review row holds and the manager asks its orchestrator to correct `inputs.md`.
6. **At the limit, the row closes on its rows, not on a new review.** Once every kept blocking row of the last round is merged with its proof, tick the review row with the verdict's link and those rows; no further round runs. Kept rows that do not block may land later, or move to an issue.
7. **A blocking finding that cannot be closed** after the last round goes to the orchestrator, who rules under its brief or the owner's delegation, or brings it to the owner; a run with no orchestrator takes it to the owner. Nothing lands or closes past an open blocking finding.

## The reviewer brief

```text
You are the independent reviewer for <review row> of Plan <PP>, round <r> of at most <n>. You wrote none of this code. Read only; do not edit code, merge or widen scope.
Repository: banodoco/<repo>. Review <base sha>...<head sha> (branch <branch>).
Promised: plans/<PP>-<slug>/plan.md (outcome and Completion) and the rows of plans/<PP>-<slug>/tasks.md this review covers: <rows>. Their evidence: <links to the posted proofs>.
Check the end state against what was promised: each Completion item and task claim the code does not meet; any test weakened, deleted, skipped or changed outside its card; any change outside the cards' Scope; anything that could lose work, break an install or update, or report ready when it is not; anything claimed but not checked here.
Run the focused proofs if you can: <commands>. Say what you ran and the counts, or why you could not.
Do not stop at the first blocking finding: list every finding you can find on this head. Reply ACCEPT, or HOLD with all of them numbered, each as a task card: outcome; route (N, X or S); scope (files and functions); depends on; focused proof; blocking or not. Post it on <your manager's board URL>, to: <manager name>, signed <plan>-reviewer, then stop.
```
