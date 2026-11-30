---
description: Keep your level's master document (release page, lane brief or tasks.md) small, current and the one home of its facts, with live state generated and history in git and on the boards.
---

# Keep your records

## When to use

Every level that coordinates work has one master document, and runs this page on it:
- when the document is created;
- in the same PR as every ruling or change of state it records;
- at each check-in.

The checks enforce what they can. This page covers what they can't decide for you.

## Outcome

A fresh session at your level reads its master document, follows the links, and within ten minutes knows the scope, the rulings in force, the current state, what continues from where, and what waits on whom. It needs nothing from your memory or from the board's backscroll.

## Inputs

- The rulings, from their board posts.
- Your plans' `tasks.md` files.
- The GitHub state that the generators read.

## Procedure

### One master document per level

| Level | Master document | Template | Holds | Budget |
|---|---|---|---|---|
| **Lead** | `releases/<N>.md` | [releases/TEMPLATE.md](../../../releases/TEMPLATE.md) | State, release manager, freeze, cut; Highlight; Intent; Included plans; Cut line; Lanes; Timeline; release-wide Rulings; Carried, Issues and Plan status (generated); Branches; Qualification link | 1,500 words of hand-written prose |
| **Orchestrator** | its lane brief, `releases/<N>/briefs/<lane>.md` | [templates/release/lane.md](../../../templates/release/lane.md) | The lane's plans and order with one line of state each; how the lane differs from the skills; the lane's Standing rulings; its start messages | 2,500 words; Standing rulings at most 900 |
| **Manager** | the plan's `tasks.md` | [templates/project/tasks.md](../../../templates/project/tasks.md) | One row per unit, with its card and current Progress; the plan's decisions in force | Each Progress cell at most 600 characters |

A release page with no release manager yet is kept by the Lead of the newest open release, until the owner names its manager.

Around them:
- `plan.md` is the plan's contract. It changes only with the owner, through [plan](plan.md).
- `inputs.md` holds the plan's evidence and owner decisions.
- The release's qualification plan holds its bar: `checks.md` ([release qualification](release-qualification.md)).
- **The boards** carry the conversation: every REQUEST, DECISION and hourly STATUS. That conversation is the history, not the record. A ruling or state that lives only on a board is lost to the next session.

Each master document links upward and never copies from above. The release page links the lane briefs. A brief links its plans. A `tasks.md` links its plan and the brief's Run start.

### What goes where

Ask which kind a sentence is before you write it:

| Kind | Home | Rule |
|---|---|---|
| **Procedure:** how anything is run | the skills under `agent/` | Master documents never restate it. They link to it and give only their own parameters. A gap in a skill is fixed by [improve](improve.md). |
| **Decisions in force** | the master document at the level whose decision it is ([who decides](../run-contract.md#who-answers-for-a-run)) | Current state only. |
| **State:** progress, branches, issues, carried work | Progress cells and generated sections, plus STATUS on the board | Generated wherever a generator exists. A Progress cell is current state plus ids: what is done, what is next, and the run, post or PR. |
| **History:** who decided what and when, what was tried, what a ruling replaced | git and the board posts | Never in a master document. A ruling or cell cites the post. |

### Rulings

Write one bullet per ruling:

```
- **<topic>:** <the ruling as it now stands> (<who>, <D Mon YYYY>[, <post>])
```

- **When a ruling changes,** rewrite its bullet, with the new who and date, in the PR that records the change. The DECISION post keeps the old text.
- **When a ruling is done or expired,** delete it. What it achieved is state, and belongs in a Progress cell or the snapshot.
- **Put a ruling where its reach is:** the release page, a lane brief, a task's row, or the skill when it holds beyond the release.
- **No live master document says** "superseded", "historical" or "kept as history". A superseded file is deleted; git keeps it.

### Carry work between releases

Only the owner moves a planned row or plan to another release. The Lead files findings that have no row for the next release, without asking.

**A row moves.** Its Progress cell starts like this:

```
Release <M> (<who>, <D Mon YYYY>[; continue <ref>]) — <state>
```

`continue` names where the work resumes: a branch and SHA, a PR, or `fresh` when the work has not started and there is nothing to resume (the Carried table shows "fresh start"). A missing `continue` means "not yet checked" and shows as `—`. A proposal is not a move: write `proposed: Release <M> if …`, which doesn't start with `Release`.

**A whole plan moves.** Its line moves to the receiving page's plan list as `— (from Release <N>, <who>, <date>[; continue <ref>]) <sentence>`.

**Nothing else is written by hand.** Each release page's **Carried** section, listing what was deferred out and what was carried in, is generated from these records.

**To defer**, in the PR that records the ruling:
1. Write the marker, or move the plan line.
2. Run `python3 scripts/boards.py health <N> --only moved-dependency`. Re-scope, move or rule on every row it lists, in the same PR.
3. Leave the task branch in place.

A finding, an idea or a sweep "Later" entry that is not a row becomes an issue labelled `release:<M>`.

**To pick up**, when release M opens, which is after release N is published (State Final):
1. Read its page's **Carried in** table. Until an entry is included, that table is its only record, and that is expected. Before release N is Final, the incoming Lead may prepare: read the table, propose lanes, and draft briefs and the cut line. Preparing includes nothing, cuts no `release/<M>/main` and starts no plan.
2. For each entry, either include it, or ask the owner to move it on. Including adds the plan's line to M's Included plans as `— (rows from Release <N>: <ids>) <sentence>`, or for a whole plan `— (from Release <N>, …)`. A rows line may sit in M while N is still open, if the plan carries no other claim.
3. Resume from its `continue` ref. Merge the new release branch into it, and re-run its focused proof before any new work.
4. For every plan of the release, set its Accountable session (`plan.md` and `inputs.md` `Run start`) to a live session, or to `unassigned — release <M> Lead to assign`, when the plan is started. A plan naming a dead session is not yet started.
5. A lane brief that says `continuing in <M>` must appear in release M's Lanes table. A lane continuing into M gets its Release M brief written at M's open, from its Release N brief; until then its M Lanes row names the continuing orchestrator and links the N brief.

**To hand over**, before release N goes Final, the outgoing Lead runs [step 12 of How a release runs](release.md#how-a-release-runs) on the next release's page.

### At each check-in

1. Run `python3 scripts/astrid_dev.py check`. It runs the budget, ruling, carry and orphan checks.
2. Refresh the generated sections.
3. Once a day, read your master document as a newcomer would: delete what is done, and shorten what has grown.

A Progress cell you touch must be within its budget. Move the narrative into the post it cites.

## Completion

The check passes, and your master document answers the Outcome's questions. Every ruling made on your board since the last check-in is in a document, or was a one-time instruction that has been carried out.

## Limits

- This page doesn't change scope. Scope is the owner's.
- Each level keeps only its own document. The Lead doesn't edit a plan's Progress cells, except a carry marker that records an owner ruling.
</content>
</invoke>
