---
description: Keep a release's records small, current and in one place. The release page is the master document, each fact has one home, live state is generated, and work carried between releases is recorded once where it lives.
---

# Keep the release's records

## When to use

The release manager (the [Release Lead](../../roles/leader.md)) runs this:
- when a release opens;
- in the same PR as every owner or Lead ruling;
- at each check-in;
- when work moves to another release, or is picked up from one.

The checks enforce most of it. This page covers what they can't decide for you.

## Outcome

Someone who has never seen the release can read `releases/<N>.md`, follow its links, and know within ten minutes:
- what is in and what is out;
- which rulings are in force;
- who runs each lane;
- what has been carried in or deferred, and where that work continues;
- what needs the owner.

## Inputs

- The owner's and the Lead's rulings, from their board posts.
- The plans' `tasks.md` files.
- GitHub state, which the generators read.

## Procedure

### The model: four kinds of information, each with one home

| Kind | Home | Rule |
|---|---|---|
| **Procedure:** how anything is run | The skills under `agent/` | Release documents never restate it. They link to it and give only this release's parameters. |
| **Decisions in force:** scope and rulings | The release page for release-wide ones; a lane brief for its lane's | Current state only. An overturned ruling is replaced in place, never kept beside its successor. |
| **State:** progress, branches, issues, carried work | Generated from its source into the release page; hourly STATUS on the boards | Never written by hand where a generator exists. |
| **History:** who decided what, when, and what it replaced | Git and the boards' DECISION posts | Never kept in a live document. Each ruling cites its post. |

When you are about to write a sentence, first ask which kind it is. If it is procedure, it goes in the skill, which you fix by [improve](improve.md). If it is history, it goes in the post, not the page.

### The documents

| Document | Holds | Budget |
|---|---|---|
| `releases/<N>.md`, the **master page**, from the [template](../../../releases/TEMPLATE.md) | State, release manager, freeze, cut; Highlight; Intent; Included plans; Cut line; Lanes; Timeline; Rulings; Carried (generated); Branches; Issues (generated); Plan status snapshot (generated); a Qualification link; Publication | 1,500 words of hand-written prose |
| `releases/<N>/briefs/<lane>.md`, one per lane, from the [lane template](../../../templates/release/lane.md) | The lane's plans and order, how it differs from the skills, its rulings, its start messages | 2,500 words; Rulings at most 900 |
| `releases/<N>/qualification.md` | The bar, the reference runs, the claims and the support matrix ([release qualification](release-qualification.md)) | 1,800 words |
| `releases/<N>/tests.md`, `ledger.md` | The per-test gate; the known ledger, only when the owner accepts one | none |
| `releases/<N>/evidence/` | Files that claims cite | Each one is linked from a document |

There is no `run.md` or `decisions.md`: the master page and the boards replace them. A superseded file is deleted, never marked "kept as history"; git keeps it. Every file under `releases/<N>/` is linked from the master page or a brief.

### Rulings

Write one bullet per ruling:

```
- **<topic>:** <the ruling as it now stands> (<who>, <D Mon YYYY>[, <post>])
```

- **A ruling changes:** rewrite the same bullet with the new who and date, in the PR that records the change. The DECISION post keeps the old text.
- **A ruling is done or expired**, such as a one-time instruction already carried out: delete it. What it achieved is state, and belongs in `tasks.md` or the snapshot.
- **A ruling only one lane needs** goes in that lane's brief, not on the master page.
- **Forbidden words:** a live document never says "superseded", "historical" or "kept as history".

### Carry work between releases

Only the owner moves a planned row or plan to another release ([who decides](../run-contract.md#who-answers-for-a-run)). The Lead files findings that have no row for the next release without asking.

**A row moves.** Its Progress cell starts with:

```
Release <M> (<who>, <D Mon YYYY>[; continue <ref>]) — <state>
```

`continue` names where the work resumes, such as `task/68/68-U1 c5091cbf` or `astrid-agent#688`. A proposal is not a move: write `proposed: Release <M> if …`, which doesn't start with `Release`.

**A whole plan moves.** Its line moves to the receiving page's plan list, as `— (from Release <N>, <who>, <date>) <sentence>`.

**Nothing else is written by hand.** Each page's **Carried** section, which lists work deferred out and work carried in, is generated from these markers.

**To defer,** in the PR that records the ruling:
1. Write the marker, or move the plan line.
2. Run `python3 scripts/boards.py health <N> --only moved-dependency`. Re-scope, move or rule on every row it lists, in the same PR.
3. Leave the task branch in place.

A deferral that is neither a row nor a plan, such as a finding, an idea or a sweep "Later" entry, becomes an issue labelled `release:<M>`.

**To pick up,** when release M opens:
1. Read the page's **Carried in** table.
2. For each entry, either include it in a plan of this release, or ask the owner to move it on.
3. Resume from its `continue` ref. Merge the new release branch into it and re-run its focused proof before any new work.

### When to update

- **Opening a release:** copy the template, fill in Included plans and the Cut line, and run the pick-up steps above. [Release](release.md) step 1 covers the rest.
- **With every ruling:** update the Rulings bullet, the Included plans, the Cut line or the markers in the same PR as the ruling. A ruling that exists only on a board is not in force for the next session.
- **At each check-in:**
  - Run `python3 scripts/astrid_dev.py check`, which runs the budgets, rulings, carry and orphan checks.
  - Refresh the generated sections.
  - Once a day, re-read the master page as a newcomer would: delete what is done, and shorten what has grown.

## Completion

`python3 scripts/astrid_dev.py check` passes. The master page answers the Outcome's questions. Every ruling on a board this release is either reflected in a document, or was a one-time instruction that has been carried out.

## Limits

- This workstream does not change scope. Scope is the owner's.
- It doesn't replace the boards, which carry conversation and history.
- Plan records (`plan.md`, `tasks.md`) belong to their managers. The Lead keeps only the markers and the Progress-cell budget enforced.
</content>
</invoke>
