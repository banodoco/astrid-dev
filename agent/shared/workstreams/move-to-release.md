---
description: Move a planned row or plan to another release, defer it out, pick it up in the next release, and hand the next release's page over, so no work is lost between releases.
---

# Move work to another release

## When to use

When the owner rules that a planned row or a whole plan belongs to a different release, when a release is opening and its page lists work moved in, and when a release is about to go Final. The Lead runs it.

## Outcome

Every row or plan that changed release has one record where the work lives, a `continue` ref that says where it resumes, and a named receiving owner: the manager and orchestrator who continue it. The next Lead finds all of it on its release page, and needs nothing from the old release's board.

## Inputs

The owner's ruling, the plan's `tasks.md` rows, both release pages, and the page's generated **Moved in and out** tables.

## Procedure

Only the owner moves a planned row or plan to another release. Write the marker in the PR that records the ruling, defer by the first list, and pick up by the second. A finding, an idea or a sweep "Later" entry that is not a row or plan is not moved: [follow-up](follow-up.md) routes it.

## Completion

The check passes, `python3 scripts/boards.py health <N> --only moved-dependency` lists nothing unruled, the receiving page's **Moved in** table lists every moved row and plan with a `continue` ref or "fresh start", and every plan's accountable session is live or `unassigned` under a named Lead.

## The marker

**A row moves.** Its Progress cell starts like this:

```
Release <M> (<who>, <D Mon YYYY>[; continue <ref>]) — <state>
```

- `continue <ref>` names where the work resumes: a branch and SHA, or a PR.
- `continue fresh` means the work has not started and there is nothing to resume. The table shows "fresh start".
- A missing `continue` means "not yet checked" and shows as `—`.
- A proposal is not a move. Write `proposed: Release <M> if …`, which doesn't start with `Release`.
- Any other text saying work goes "to Release <M>" records nothing: write the marker, and confirm the entry is in M's **Moved in** table.

**A whole plan moves.** Its line moves to the receiving page's plan list as `— (from Release <N>, <who>, <date>[; continue <ref>]) <sentence>`.

**Some rows are picked up.** The receiving line reads `— (rows from Release <N>: <ids>) <sentence>`.

Nothing else is written by hand. Each open release page's **Moved in and out** section, with its **Moved out** and **Moved in** tables, is generated from these records.

## Steps

### Defer work out of a release

In the PR that records the owner's ruling, first preserve the in-flight branches and push their exact heads so the continuation is real ([hand over work](hand-over.md)), and name the receiving manager and orchestrator. A release with no Lead is never the only owner: until it has one, the sessions named keep the work. Then:
1. For a whole plan, the recorded source release Lead runs `plan move <plan> --to <release> --session <lead> --date '<D Mon YYYY>' --continue '<ref or fresh>' --ruling '<recorded owner ruling link or text>'` (see [workflow commands](../../../docs/workflow-transitions.md)). It moves the Included plans line, removes the source plan's Branches rows and creates provisional receiving rows, refreshes the declared views, and posts on the two Lead boards. Both releases must be open, the owner's dated ruling recorded, and any receiving lane brief already aligned. For an individual row, write the marker above by hand: this command does not move rows.
2. Run `python3 scripts/boards.py health <N> --only moved-dependency`. Re-scope, move or rule on every row it lists, in the same PR.
3. Leave the task branch in place.
4. Confirm each in-flight head and continuation were recorded. For a whole plan confirm the `plan move` receipt; for individual rows put the `continue <branch> <sha>` in the row, as [hand over work](hand-over.md) says.

### Pick up work in the next release

When release M opens, which is after release N is published (State Final):
1. Read the page's **Moved in** table. Until an entry is included, that table is its only record, and that is expected. Before release N is Final, the incoming Lead [prepares](scope-release.md). Moved work keeps moving by default: a lane continues moved rows and plans on their own branches (their `continue` ref), after the current release's critical path in any shared capacity such as the Chrome lease, and lands nothing until `release/<M>/main` is cut; then it merges that branch in and re-runs its focused proof. The lane may pause a moved item instead when continuing would cost the current release or the work is likely to be redone after it opens; any hold names its dependency, owner and end condition, in its STATUS. Only the release-level steps wait for N to be Final: including entries (except a rows line, as step 2 allows), cutting `release/<M>/main`, and setting M's freeze and cut.
2. For each entry, either include it, or ask the owner to move it on. Including adds the plan's line to M's Included plans as `— (rows from Release <N>: <ids>) <sentence>`, or for a whole plan `— (from Release <N>, …)`. A rows line may sit in M while N is still open, if the plan carries no other claim.
3. Resume from its `continue` ref. Merge the new release branch into it, and re-run its focused proof before any new work.
4. For every plan of the release, set its Accountable session (`plan.md` and `inputs.md` `Run start`) to a live session, or, once M has a Lead, to `unassigned — release <M> Lead to assign`, when the plan is started. A plan naming a dead session is not yet started.
5. A lane brief that says `continuing in <M>` must appear in release M's Lanes table. A lane continuing into M gets its Release M brief written at M's open, from its Release N brief; until then its M Lanes row names the continuing orchestrator and links the N brief.

### Hand over at release close

Everything release N did not ship goes to the next release's Lead, by default into that release; that Lead decides what to do with each item and records a reason for anything it leaves out (owner, 4 Dec 2026). Spend and scope still need the owner.

A ruling that binds both releases' work is agreed by the two Leads by message, recorded on the still-running release's page until it is Final, and linked from the other page. The owner decides when the Leads disagree.

Before release N goes Final, the outgoing Lead checks the next release's page against the pick-up steps above and [step 12 of How a release runs](release.md#how-a-release-runs): every **Moved in** entry has a `continue` ref or says "fresh start", every lane continuing into it is in its Lanes table, every included plan's accountable owner is live or "unassigned" under a named Lead, every "to Release <M>" in N's plans has its M entry, and stale rulings are removed. The Lead keeps that page until the owner names its Lead. Sessions that continue the work are handed over by [hand over work](hand-over.md).

### Keep the next release current

While release N is open and `release/<M>/main` already exists (an early start, or the gap between N's freeze and its publication), the next release's Lead keeps M on top of N. It merges each repository's `release/<N>/main` into `release/<M>/main`:

1. **When:** at N's freeze, after any later landing on `release/<N>/main`, and at N's publication. At publication, merge the published `main` itself, and do it before M lands anything new.
2. **How:** merge, never rebase. Plan branches, task branches and records already point at M's commits, and a rebase would orphan them. Conflicts go to the owning plan's manager on a fix branch; the Lead doesn't resolve product conflicts itself.
3. **Then:** each M plan branch merges the new `release/<M>/main` before its next landing, and reruns the focused proofs the change touches. M's hosted runs pause during the merge if N is still landing.
4. **Record:** post each merge on M's Lead board with the N and M SHAs per repository, and the proofs that were rerun. Publication isn't closed for M until every repository's `release/<M>/main` contains the published `main`.

## Limits

- The Lead doesn't decide a move. It files findings that have no row for the next release without asking, through [follow-up](follow-up.md), and carries nothing else.
- It doesn't edit a plan's Progress cells, except a marker that records an owner ruling.
