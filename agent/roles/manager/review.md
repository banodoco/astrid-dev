---
description: Run a plan’s independent reviews. Check the review limit, record the verdict and resolve a HOLD on the last allowed round.
---

# run a plan's reviews

## When to use

**Which plan and which role?** The manager owns the review. An invited reviewer needs a specific due row and range. If no plan is identified, ask for the plan number before opening project records. Keep any answer general until the actual row, limit and candidate are known.

At each review row in a plan's `tasks.md`: a review stop (`RS<n>`) once the load-bearing part it names is merged, the final review (`R`) once every other row is done. Which cards the plan reviews is set by the plan, never by a card's route ([which cards](../../shared/run-contract.md#review-and-promotion-boundaries)).

## Outcome

A verdict on the exact head: ACCEPT, or findings that are now task rows the manager has farmed out or declined with a reason.

## Inputs

The plan's `plan.md` (its outcome and Completion), `tasks.md` (what was executed, with its evidence), the `**Review rounds:**` line in `inputs.md`, the head SHA under review and its base, and the focused proofs already posted.

## Procedure

**Check the remaining allowance first.** Compare rounds used on the review row with the limit in `inputs.md`. A full independent pass counts whatever it is called. If the last allowed round returned HOLD, go straight to [steps 6 and 7](#steps). Resolve the blocking findings and their focused proofs, then replay the original verdict in its recorded round. No new reviewer. Otherwise start only a due, authorized round.

## Completion

The review row is ticked with its verdict's link, and every finding is a row: merged, dispatched, or `declined: <reason>`.

This is the one home for how a plan's reviews run. The [plan workstream](../../shared/workstreams/plan.md#choose-review-coverage) declares how many rounds; the [run contract](../../shared/run-contract.md#review-and-promotion-boundaries) says which cards need one and binds the high-judgment role. Every other page links here rather than restating it.

## Who

- **The plan's manager runs its reviews,** in every delivery mode: a whole-project manager, a lane's plan manager, or a plan's ChatGPT manager. Where a plan has no manager, its accountable agent does. The Lead and the orchestrator do not review a plan; the orchestrator acts only on a blocking finding left after the last round.
- **The reviewer** is a fresh session that wrote none of the plan's code, on the high-judgment route: ChatGPT Pro, Codex Astra or Claude Opus ([routes](../../shared/run-contract.md#routing-and-bindings), [ChatGPT modes](../../shared/run-contract.md#chatgpt-session-modes)). One session per round. It reads; it never edits, merges or widens scope.

## Steps

**A review exists only as a row.** Never start a review of a card with no `RS` or `R` row, whoever asks (the orchestrator, the Lead, a route label); only the owner can raise a limit or add a row, recorded in `inputs.md`. For Release 18 the owner delegates extra rounds to the Lead on a lane's request (releases/18.md Rulings, 16 Dec 2026). Checking a finding's fix against its focused proof (a bounded-fix check) is not a review and is how fixes are normally proved; a re-check by a fresh reviewer is a round.

1. **Start a round** when the review row's dependencies are merged. For a supported release-linked plan with a recorded manager, before briefing the reviewer run `review start` with the recorded manager session, fresh reviewer identity and exact fetched base/head ranges (see [commands](../../../docs/workflow-transitions.md)). It records the count and reviewed identities; resolve any refusal before starting. A covered card carried to a later release (`[ ] waiting on Release <N>`, N after the plan's release) is out of this review's scope, and an earlier review row counts as done once its last round has a verdict and each of its finding rows is closed or carried that way, even if the row never ticked; any other open covered card refuses. Fill in the brief below (its round limit is the plan's `inputs.md` Review rounds line) and send it as the reviewer's first message.
2. **The reviewer compares the end state with what was promised.** It reads the plan's outcome and Completion, then each executed task's claim and evidence, then the diff from base to head. It looks for what the tasks missed:
   - a Completion item or task claim the code does not meet;
   - a test weakened, deleted or skipped, or an assertion changed without its card saying so;
   - a change unrelated to the cards' outcomes or violating an explicit restriction;
   - anything that could lose work, break an install or update, or report ready when it is not;
   - a claim of something not checked here, such as a real machine or another operating system.
3. **The reviewer returns** `ACCEPT`, or `HOLD` with numbered findings, **all of them.** It keeps looking after the first blocking finding and lists every one it can find on that head, so one fix round can close them all. A review that stops at the first finding turns each round into the discovery of the next. Each finding is written as a task card: outcome, route, scope, depends on, focused proof, and whether it blocks. On that transition path, the shell-capable reviewer files the verdict with `review verdict`, signed `<plan>-reviewer`; a reviewer without the CLI returns the same canonical board document to the manager, who files it verbatim with `review verdict --as manager`, naming the actual reviewer in its header. A ChatGPT reviewer works from the document, not the CLI. In a dispatcher lane the dispatcher relays that reviewer's verdict under its own name; the orchestrator files the relay with `review verdict --as manager` when it names the recorded reviewer and the orchestrator's REQUEST naming that reviewer is on the plan board. File once, not both a separate post and a transition. The header must name the recorded reviewer and run; the body identifies every exact reviewed head. Use `## Finding 1. <title>` headings and one field per line for each finding. A finding in prose without the card's fields goes back to the reviewer once.
   Use the file forecast, actual diff and worker rationale to direct inspection. A mismatch alone is never a finding or a reason for another review round.

4. **The manager disposes of each finding.** On the transition path, the `review verdict` effect inserts the numbered finding rows (`R<round>.<n>` or `RS<n>.<n>`) directly below the review row. The manager keeps each as a row and dispatches it like any other task, or records it as `declined: <reason>`. A finding outside the plan's scope becomes an issue labelled with the plan or the release, linked from the row. Whoever writes the plan's `tasks.md` records the rows: the manager outside a lane, the orchestrator's progress PR in one.
5. **Next round** on the new head once the round's kept rows are merged. If a second round finds a new finding of the same kind as the last, in the same area, stop: the card is too big or its contract is unsettled. Split the card or bring the contract to the orchestrator, and run no further round on it. Rounds run up to the plan's limit (its `inputs.md` line, repeated on the review row). **Count as you go:** on the transition path, `review start` sets the review row's Progress cell to `rounds used: <k> of <n>` and `review verdict` records the verdict link when it returns; the [checks](../../../scripts/checks.py) refuse a count past the maximum (a row closed past its limit before this rule says `over limit, closed …`, so history stays true), counted per row; never start a round past it. A review row carried from an earlier release whose round ran before `review start` existed keeps its hand-written `Round <k>/<n>` and the link to its ACCEPT receipt; `review verdict` closes it on that receipt, with the receipt's own text as the file, and records no new round. Stop at ACCEPT. A re-check of a HOLD's fix is the next round: a fresh session, never the reviewer that held, even when the orchestrator or a ruling asks for a quick re-check. For an explicitly authorized release-less plan or a review with no recorded manager role, retain the documented manual counter and verdict/finding record procedure; a guard refusal within the supported path is not a reason to do this. Where `inputs.md` and the review row disagree on the limit, the review row holds and the manager asks its orchestrator to correct `inputs.md`.
6. **At the limit, the row closes on its rows, not on a new review.** Once every kept blocking row of the last round is merged with its proof, re-run the same `review verdict` with the original document and recorded round to close the review row with the verdict's link and those rows (on the unsupported manual path, tick the row with that evidence as before); no further round runs. Kept rows that do not block may land later, or move to an issue. If one recorded RS round explicitly says it was a combined RS/R review and R depends on that RS row, close RS first, then have the manager run `review verdict <plan> R <the-same-document> --session <manager> --as manager --shared-row <RS-row>`. This copies the exact closed RS record to R and posts no duplicate verdict. It is valid only for adjacent rounds with the same limit, the recorded combined dependency, and every source finding disposed of; completion still verifies the source reviewer, marker, heads and findings. Do not start another round or hand-edit either counter. Replay and completion keep each finding row exactly as the verdict filed it. When a recorded ruling later changed a finding's card (route, dependencies, scope, focused proof or outcome), end that row's Outcome cell with `rescoped by <ruling comment URL>`, that ruling's comment on this repository; the row is then kept as it is. The comment must be a RULING or DECISION from the recorded Lead or orchestrator. A difference without that mark, or one citing a comment that is no such ruling, refuses. Any earlier nonblocking R finding still needs its merged, issue or `declined:` disposition.
7. **A blocking finding that cannot be closed** after the last round goes to the orchestrator, who rules under its brief or the owner's delegation, or brings it to the owner; a run with no orchestrator takes it to the owner. Nothing lands or closes past an open blocking finding.

## The reviewer brief

```text
You are the independent reviewer for <review row> of Plan <PP>, round <r> of at most <n>. You wrote none of this code. Read only; do not edit code, merge or widen scope.
Repository: banodoco/<repo>. Review <base sha>...<head sha> (branch <branch>).
Promised: plans/<PP>-<slug>/plan.md (outcome and Completion) and the rows of plans/<PP>-<slug>/tasks.md this review covers: <rows>. Their evidence: <links to the posted proofs>.
Check the end state against what was promised: each Completion item and task claim the code does not meet; any test weakened, deleted, skipped or changed outside its card; any change unrelated to the cards' outcomes or violating an explicit restriction; anything that could lose work, break an install or update, or report ready when it is not; anything claimed but not checked here.
Run the focused proofs if you can: <commands>. Say what you ran and the counts, or why you could not.
Do not stop at the first blocking finding: list every finding you can find on this head. Reply ACCEPT, or HOLD with all of them numbered, each as a task card: outcome; route (N, X or S); scope (files and functions); depends on; focused proof; blocking or not. Address the canonical board document to <manager name> on <your manager's board URL>, from the recorded reviewer session, signed <plan>-reviewer. Name every full reviewed head SHA. Use `## Finding 1. <title>` headings and one named field per line (Outcome, Route, Scope, Depends on, Focused proof, Blocking: yes/no); the first line of the body and header type must agree on ACCEPT or HOLD. If shell-capable on the transition path, file it with review verdict; otherwise return the exact document to the manager for verbatim filing. For a review outside the transition's supported plan context, post it by the existing board procedure. Then stop.
```
