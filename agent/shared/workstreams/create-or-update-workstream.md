---
description: Add a procedure that sessions follow, or change one: decide whether it is a workstream and whose it is, name it so anyone knows it on sight, write it short, wire it in, and tell the roles that use it.
skill: true
---

# Create or update a workstream

## When to use

When a session needs a procedure that doesn't exist yet, or an existing one is wrong, unclear, misnamed or in the wrong place. To change any other part of astrid-dev (a rule, a term, a check or a generated page), use [improve astrid-dev](improve.md), which this page specialises.

## Outcome

One page per procedure, in the right folder, under a name a reader recognises without opening it. It says when to use it and what done looks like, then gives the steps in order. Every role that follows it links to it, and has been told.

## Inputs

- The trigger: the failure, the owner's ask, or the recurring question that shows the procedure is missing or wrong.
- The role or roles that will perform it.
- The existing pages, so you change one home rather than add a second.
- Otto's [author guidance](https://github.com/banodoco/otto/blob/main/guidance/stand-up.md#author-guidance), which these steps apply.

## Procedure

1. **Is it a workstream?** A workstream is a procedure with a trigger and an outcome someone can check. A continuing duty belongs in an [existing role](create-or-update-role.md) wherever possible, a universal rule in the [run contract](../run-contract.md), and a fact, format or tool mechanic in a reference. A check or a command beats a paragraph whenever the tool can enforce it. Search `agent/` first: if a page already covers it, update that page (step 6).
2. **Whose is it?** Put it beside the role that **performs** it, not the role that dispatches it:
   - **only one role does it:** `agent/roles/<role>/<name>.md`. Example: only an orchestrator runs a dispatcher lane's tick;
   - **more than one role, or any contributor, does it:** `agent/shared/workstreams/<name>.md`. Examples: closing a task, contributing work to a release.

   When a second role starts using a role's page, move it to shared and repoint every link.
3. **Name it for the reader.** The title is a verb phrase that says what the page does, in words a newcomer would use: "Orchestrate a dispatcher lane", "Create or update a workstream". Avoid shorthand that only its author understands: "bring in" could mean anything, where "miscellaneous release contribution" says what it is. The file name is the title's slug. The front-matter `description` is one sentence: what it does and when. Set `skill: true` only when an agent would start a session with this page as its purpose.
4. **Write it in the fixed form.** These headings, in this order: When to use, Outcome, Inputs, Procedure, Completion. Optional extras (Limits, Steps, a reference table) go after them.
   - **Principles first, then actions.** Open with the one or two ideas that let a reader handle a case the steps don't cover. Then number the steps in the order they're done.
   - **Each step is an action:** a verb, the exact command or post, and who does it. Name the flag or the tool output that triggers it.
   - **Keep it short.** One screen is the aim. Cut history, rationale already elsewhere, and anything a check enforces. Date an owner's decision once, in parentheses.
   - **One home per rule.** Link to a rule; don't copy it. If two pages say the same thing, keep it in one and point the other at it.
5. **Wire it in.**
   - Point to it from the role page where the duty is named, in one line.
   - Point the lane briefs and other pages that cite the old place at the new one: `grep -rn "<old path or anchor>"`.
   - **Don't hand-edit the generated workstream lists** on the role pages. They refresh themselves on main after merge, and `check` refuses hand edits.
   - Run `python3 scripts/astrid_dev.py check`. If the page changes behaviour that matters, [create or update an agent test](create-an-agent-test.md).
6. **Updating an existing page.** Change it in place and delete what the change replaces. To rename or move it, update every link in the same PR, run `python3 scripts/astrid_dev.py views generate`, and commit its output for the generated lists, so nothing points at the old path. Main does not refresh a moved page's entry: #3440 left main's `check` failing until #3449.
7. **Land it and tell the roles.** Open the PR and merge it once its checks pass. Then post one message on each affected role's board. Point them at the page and say what changes at their next tick. A page nobody was told about changes nothing.

## Completion

The page is on main in the right folder, under a name that says what it does. `check` passes. Every link points at it. Each role that follows it has acknowledged the change.
