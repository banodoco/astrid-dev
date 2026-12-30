---
description: Move a plan or row to another release, defer work out, pick it up in the next release, carry it at a cut while lanes keep working, and hand the next release's page over, so no work is lost between releases.
---

# Move work to another release

## When to use

When the owner rules that a whole plan or a planned row belongs to a different release, or a Release Lead defers or rescopes an individual card under its [standing permissions](../run-contract.md#release-lead-standing-permissions), when a release is opening and its page lists work moved in, when a release is [cut](release.md#cut-while-lanes-keep-working) while its lanes keep working, and when a release is about to go Final. The Lead runs it.

## Outcome

Every row or plan that changed release has one record where the work lives, a `continue` ref that says where it resumes, and a named receiving owner: the manager and orchestrator who continue it. The next Lead finds all of it on its release page, and needs nothing from the old release's board.

## Inputs

The ruling in force — the owner's, or for one card the Lead's [standing permission](../run-contract.md#release-lead-standing-permissions) — the plan's `tasks.md` rows, both release pages, and the page's generated **Moved in and out** tables.

## Procedure

Only the owner moves a **plan** or a plan's **release row** to another release. A **Release Lead** moves one **card** (a single task row) under its [standing permissions](../run-contract.md#release-lead-standing-permissions) — a `$0`, reversible call recorded as a `RULING` with a `PASSIVE-FLAG`. Write the marker in the PR that records the ruling, defer by the first list, and pick up by the second. A finding, an idea or a sweep "Later" entry that is not a row or plan is not moved: [follow-up](follow-up.md) routes it.

## Completion

The check passes, `python3 scripts/boards.py health <N> --only moved-dependency` lists nothing unruled, the receiving page's **Moved in** table lists every moved row and plan with a `continue` ref or "fresh start", and every plan's accountable session is live or `unassigned` under a named Lead. After a cut, every carried plan also has a `release/<N+1>/plan-<PP>` branch that contains its `release/<N>/plan-<PP>` head, and its lane brief names that branch.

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

In the PR that records the ruling — the owner's for a plan or row, or the Lead's own for one card — first preserve the in-flight branches and push their exact heads so the continuation is real ([hand over work](otto:workstreams/hand-over)), and name the receiving manager and orchestrator. A release with no Lead is never the only owner: until it has one, the sessions named keep the work. Then:
1. For a whole plan, the recorded source release Lead runs `plan move <plan> --to <release> --session <lead> --date '<D Mon YYYY>' --continue '<ref or fresh>' --ruling '<recorded owner ruling link or text>'` (see [workflow commands](../../../docs/workflow-transitions.md)). It moves the Included plans line, removes the source plan's Branches rows and creates provisional receiving rows, refreshes the declared views, and posts on the two Lead boards. Both releases must be open, the owner's dated ruling recorded, and any receiving lane brief already aligned. For an individual card, write the marker above by hand in the PR that records the ruling (the owner's, or the Lead's own `RULING` + `PASSIVE-FLAG`): this command does not move rows. Move rows when any of the plan's claims ships in the source release, and say what shipped in the receiving line (`stage 1 shipped in Release <N> at <sha>`); move the whole plan only when none does. `plan move` names exactly one plan branch per repository in the receiving lane brief, and refuses a plan whose rows already start with a `Release <M> (…) — ` marker for the destination: strip those prefixes first.
2. Run `python3 scripts/astrid_dev.py sync` (regenerates each open release page's **Moved in and out** section) and `python3 scripts/boards.py health <N> --only moved-dependency`. In the same PR clear or update every dependent row's `Depends on`/`Progress` cells so `python3 scripts/astrid_dev.py task ready <plan>` no longer reports the moved row's consumers as waiting, and re-scope, move or rule on every row health lists.
3. Leave the task branch in place.
4. Confirm each in-flight head and continuation were recorded. For a whole plan confirm the `plan move` receipt; for individual rows put the `continue <branch> <sha>` in the row, as [hand over work](otto:workstreams/hand-over) says.

### Pick up work in the next release

When release M opens, which is after release N is published (State Final):
1. Read the page's **Moved in** table. Until an entry is included, that table is its only record, and that is expected. Before release N is Final, the incoming Lead [prepares](scope-release.md). Moved work keeps moving by default: a lane continues moved rows and plans on their own branches (their `continue` ref), after the current release's critical path in any shared capacity such as the Chrome lease, and lands nothing until `release/<M>/main` is cut; then it merges that branch in and re-runs its focused proof. The lane may pause a moved item instead when continuing would cost the current release or the work is likely to be redone after it opens; any hold names its dependency, owner and end condition, in its STATUS. Only the release-level steps wait for N to be Final: including entries (except a rows line, as step 2 allows), cutting `release/<M>/main`, and setting M's freeze and cut.
2. For each entry, either include it, or ask the owner to move it on. Including adds the plan's line to M's Included plans as `— (rows from Release <N>: <ids>) <sentence>`, or for a whole plan `— (from Release <N>, …)`. A rows line may sit in M while N is still open, if the plan carries no other claim.
3. Resume from its `continue` ref. Merge the new release branch into it, and re-run its focused proof before any new work.
4. For every plan of the release, set its Accountable session (`plan.md` and `inputs.md` `Run start`) to a live session, or, once M has a Lead, to `unassigned — release <M> Lead to assign`, when the plan is started. A plan naming a dead session is not yet started.
5. A lane brief that says `continuing in <M>` must appear in release M's Lanes table. A lane continuing into M gets its Release M brief written at M's open, from its Release N brief; until then its M Lanes row names the continuing orchestrator and links the N brief.

### Carry at a cut

At a [cut](release.md#cut-while-lanes-keep-working), release N's unlanded work moves to N+1 while its lanes keep working. The owner's dated cut ruling is the move ruling. Nothing stops and nothing is redone: every step is a merge, never a rebase, so every accepted SHA stays an ancestor.

1. **Freeze the N plan branches.** In the tick of the CUT post, each lane orchestrator stops merging into `release/<N>/plan-*`. A merge that lands there later is repaired by merging that branch into `release/<N+1>/plan-<PP>` again.
2. **Cut the N+1 plan branches.** The lane orchestrator creates `release/<N+1>/plan-<PP>` at the exact head of `release/<N>/plan-<PP>`, in every repository where that branch is ahead of `release/<N>/main`, including any the Branches table lacks. Check first that the name is free; never rename or delete an existing branch. Post the SHAs on the lane board. A branch with no table row carries as a row in N+1, unless it is a scratch branch its lane doesn't claim before the CUT post: that is abandoned, not deleted. The source branch stays, frozen at its carried head.
3. **Switch the lane brief.** In each carried plan's Plans and order row, the Lead sets Release to N+1 and names exactly one `release/<N+1>/plan-<PP>` per repository (`cut <date> from release/<N>/plan-<PP> at <sha>`); the `**Releases:**` line reads `<N>, continuing in <N+1>`, and N+1's Lanes table lists the brief. This is what retargets `task claim`, `task close` and the other `task` commands. Until it is on `main` they still check the N branch, so the lane admits nothing new in between.
4. **Record it in one PR** by the N Lead, which the N+1 Lead reviews because N+1's page is its own:
   - the cut ruling in N's Rulings, with "owner", its date, each carried plan and "Release <N+1>";
   - for each plan, row markers or a whole move ([defer, step 1](#defer-work-out-of-a-release)), each with `continue release/<N+1>/plan-<PP> <sha>`. A plan carried by rows keeps its N line and its `open` N Branches rows through Final;
   - N+1 Branches rows for the new branches, Cut at the N plan head;
   - the lane brief switch of step 3.
5. **Merge forward.** The N Lead prepares the merge of `release/<N>/main` into `release/<N+1>/main` per repository (`git merge-tree --write-tree`) and sends the N+1 Lead the two SHAs, the result tree, any conflicts with their owning plan and the changed files, without pushing. The N+1 Lead merges it ([keep the next release current](#keep-the-next-release-current)). Each lane then merges the new `release/<N+1>/main` into each carried plan branch through a PR from a task branch and re-runs the focused proof ([pick up, step 3](#pick-up-work-in-the-next-release)). Conflicts go to the owning plan, not the Lead.
6. **Leave in-flight work undisturbed.** Task branches, holders, reservations and delivered READY-PROOFs carry as they are: no new claim, no re-run, no duplicate launch. A delivered card whose merge is in the N+1 branch closes with `task close --merge` against it. N+1's own plan branches and holds are untouched: the forward merge goes only into `release/<N+1>/main`, and they take it at their next landing. The same orchestrator continues, so its [HANDOVER](otto:workstreams/hand-over) is posted as a record of heads and `continue` refs, without stopping or replacing the continuing holder.
7. **Carry entangled branches; don't untangle them.** Commits two carried plans share land under one of them first, through `release/<N+1>/main`; the other takes them from there, never from the first plan's branch.
8. **Send the branch list.** Once step 2 is done, the N Lead sends the N+1 Lead, and the owner of any hold keyed to branch names (a CI quarantine group, a proof driver), the final list of N to N+1 branches with their SHAs.

Three carry tooling gaps are being fixed in a separate PR: `release_branches.py check <N>` flags the frozen source branches, because a branch row has no carried state; `plan move` doesn't strip the destination's own row markers (step 1 of defer); and `task flow` has no `--release`, so it reads the lowest Draft release until N is Final.

### Hand over at release close

Everything release N did not ship goes to the next release's Lead, by default into that release; that Lead decides what to do with each item and records a reason for anything it leaves out (owner, 4 Dec 2026). Spend and scope still need the owner.

A ruling that binds both releases' work is agreed by the two Leads by message, recorded on the still-running release's page until it is Final, and linked from the other page. The owner decides when the Leads disagree.

Before release N goes Final, the outgoing Lead checks the next release's page against the pick-up steps above and [step 12 of How a release runs](release.md#how-a-release-runs): every **Moved in** entry has a `continue` ref or says "fresh start", every lane continuing into it is in its Lanes table, every included plan's accountable owner is live or "unassigned" under a named Lead, every "to Release <M>" in N's plans has its M entry, and stale rulings are removed. The Lead keeps that page until the owner names its Lead. Sessions that continue the work are handed over by [hand over work](otto:workstreams/hand-over).

### Keep the next release current

While release N is open and `release/<M>/main` already exists (an early start, or the gap between N's freeze and its publication), the next release's Lead keeps M on top of N. It merges each repository's `release/<N>/main` into `release/<M>/main`:

1. **When:** at N's freeze, after any later landing on `release/<N>/main`, and at N's publication. At publication, merge the published `main` itself, and do it before M lands anything new.
2. **How:** merge, never rebase. Plan branches, task branches and records already point at M's commits, and a rebase would orphan them. Conflicts go to the owning plan's manager on a fix branch; the Lead doesn't resolve product conflicts itself.
3. **Then:** each M plan branch merges the new `release/<M>/main` before its next landing, and reruns the focused proofs the change touches. M's hosted runs pause during the merge if N is still landing.
4. **Record:** post each merge on M's Lead board with the N and M SHAs per repository, and the proofs that were rerun. Publication isn't closed for M until every repository's `release/<M>/main` contains the published `main`.

## Limits

- The Lead doesn't decide a **plan** move. It defers or rescopes one **card** only under its [standing permissions](../run-contract.md#release-lead-standing-permissions), as a `RULING` + `PASSIVE-FLAG`; it files findings that have no row for the next release without asking, through [follow-up](follow-up.md), and carries nothing else.
- It doesn't edit a plan's Progress cells, except a marker that records an owner ruling or its own standing-permissions card deferral.
