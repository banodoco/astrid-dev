---
description: Sort a set of open bugs and frictions into fixes a sweep can verify, deeper causes that need discussion, work other plans own, owner decisions and closures; then write or extend a sweep plan.
skill: true
---

# Triage a set of issues

## When to use

When many reported problems need sorting at once: a release's issue list, a friction log from a real run, or a backlog area. For a single incident, use [Bug fixing](bugfix.md) instead.

## Outcome

Every issue in the set has one disposition and evidence for it. The fixes sit on a sweep plan's board, each with a check that fails today. The deeper causes have cause notes.

## Inputs

The issue set and its source, the product checkouts at the target release branch, the active plans that might own an issue, and the owner's authority for filing, labelling and closing.

## Procedure

Scout each issue cheaply, group the results by cause, give each one disposition, then write the board.

## Completion

A sweep pack, or new rows on an existing one, that a manager can run without re-reading the issues. Cause notes are filed. Owner questions are listed in `inputs.md`.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md). Terms follow the [glossary](../glossary.md).

## Steps

1. **Scout.** Give chunks of about 25 issues to read-only `N` helpers, all with one brief. For each issue, a helper records:
   - whether it is still real at the target branch, with file:line evidence or the merged fix;
   - a probable fix area;
   - one fixed-check, as the [sweep board](../../roles/manager/sweep.md#the-board) defines it;
   - a route;
   - whether it can be fixed and verified alone.

   Their rows are evidence to check, not a verdict.
2. **Group by cause before choosing,** with [Synthesize, don't react](improve.md#synthesize-dont-react). A group is a **cause** when:
   - its issues share a root that no single local fix removes;
   - its area was fixed before and broke again;
   - a fix would add another special case;
   - it would need a contract, schema or boundary to change.
3. **Give each issue one disposition.** Take the first that applies:

   | Disposition | When | Where it goes |
   | --- | --- | --- |
   | **Close** | It is already fixed, or not a bug | Verify it on the target branch, then close it with that evidence. It stays off the board |
   | **Owned** | An active plan's task covers it | Link the task on the issue |
   | **Decide** | It needs the owner's choice first | `inputs.md` owner questions |
   | **Cause** | It matches step 2, or would need `S` | A cause note, then the board's Causes table |
   | **Fix** | Otherwise | A row on the board |
4. **Write a cause note** as one `idea` issue. It records:
   - the symptom issues;
   - the parent idea, in one sentence;
   - its kind;
   - what fixing symptom by symptom would cost;
   - two or three options, including doing nothing.

   A cause is settled by discussion, not by a wave. The advisor critiques the options and the owner chooses. The choice routes it on to [Plan](plan.md), to [Gap](gap.md), or back to the board as ordinary items.
5. **Write the board.** A new sweep is a project. Follow [Plan](plan.md), copying the common pack from the [project templates](../../../templates/project/) and the board from the [sweep template](../../../templates/sweep/). Rows added to a running sweep are a progress change by its manager.
6. **Report the pyramid** to the owner: counts by disposition, the causes with their options, and the decisions needed. Do not hand over the raw list.

Filing, labelling and closing follow the [contribution workflow](../../../docs/contribution-workflow.md#issues). Triage authorizes no fixes and no runs ([run contract](../run-contract.md#scope-source-identity-and-state)).
