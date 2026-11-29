---
description: Sort a set of open bugs and frictions into fixes a sweep can verify, deeper causes that need investigation, work other plans own, owner decisions and closures; then write or extend a sweep plan.
skill: true
---

# Triage a set of issues

## When to use

When many reported problems need sorting at once: a release's issue list, a friction log from a real run, or a backlog area. For a single incident, use [Bug fixing](bugfix.md) instead.

## Outcome

Every issue in the set has one disposition and evidence for it. The fixes sit on a sweep plan's board, each with a check that fails today. The deeper causes have cause notes.

## Inputs

The issue set and its source, the product checkouts at the target release branch, the active plans that might own an issue, and the owner's authority for filing and labelling.

## Procedure

Scout each issue cheaply, group the results by cause, give each group one disposition, then write the board.

## Completion

A sweep pack, or new rows on an existing one, that a manager can run without re-reading the issues. Cause notes are filed. Owner questions are listed in `inputs.md`.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md). Terms follow the [glossary](../glossary.md).

## Steps

1. **Scout.** Split the set into chunks of about 25. Give each chunk to one read-only `N` helper with the same brief. For each issue, the helper records:
   - whether it is still real at the target branch, with file:line evidence or the merged fix;
   - its kind;
   - a probable fix area;
   - one fixed-check that fails today, as the [sweep check rule](../../../templates/sweep/items.md#check-rule) defines it;
   - a level;
   - whether it can be fixed and verified alone.

   Helpers only read. Their rows are evidence to check, not a verdict.
2. **Group by cause before choosing anything.** Use the method in [Synthesize, don't react](improve.md#synthesize-dont-react). Gather all rows first, group them by shared cause rather than by symptom, and name each group's kind and parent idea.

   A group is a **cause**, not a set of fixes, when any of these is true:
   - several issues share one root;
   - the same area has been fixed before and broke again;
   - the fix would add another special case;
   - two components each own the same fact, such as a duration, a limit or a status;
   - the fix needs a contract, schema or boundary to change.
3. **Give each issue or group one disposition:**

   | Disposition | When | Where it goes |
   | --- | --- | --- |
   | **Fix** | It is local, has a fixed-check, and its level is `normal` or `extra-hard` | A row on the sweep board |
   | **Cause** | It matches a cause signal in step 2, or its level is `super-hard` | A cause note, then the board's Causes table |
   | **Owned** | An active plan's task already covers it | Link the task on the issue; it stays off the board |
   | **Decide** | It needs the owner's choice before any fix | `inputs.md` owner questions |
   | **Close** | It is already fixed or not a bug | A verify-and-close row on the board, whose check proves it fixed |
4. **Write a cause note** for each cause as one `idea` issue. It contains:
   - the symptom issues;
   - the parent idea in one sentence;
   - the kind;
   - what a symptom-by-symptom fix would cost;
   - two or three options, including doing nothing.

   A cause is settled by discussion, not by a wave. The advisor critiques the options, and the owner chooses. The choice then routes the cause:
   - to [Plan](plan.md) for a new project;
   - to [Gap](gap.md) for a reassessment;
   - back to the board as ordinary fix items.
5. **Write the board.** Copy the [sweep template](../../../templates/sweep/). Its common pack comes from the [project templates](../../../templates/project/), and the `items.md` board holds every row. A new sweep is a project ([Plan](plan.md) steps 5–7 apply). Adding rows to an existing sweep is a progress change by its manager.
6. **Report the pyramid.** Give the owner the counts by disposition, the causes with their options, and the decisions needed. Do not give them the raw list.

Filing and labelling follow the [contribution workflow](../../../docs/contribution-workflow.md#issues). Triage authorizes no fixes and no runs ([run contract](../run-contract.md#scope-source-identity-and-state)).
