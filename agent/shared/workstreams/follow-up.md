---
description: Route a finding that a plan should not fix itself — a structural issue, a cost another plan owns, or work for later — to an existing project, a new follow-up project, an issue, or work done now with the owner's agreement.
---

# Route a follow-up

## When to use

When a running plan finds something it should not fix as an ordinary task: a structural issue, a cost or bug another plan already owns, or work that does not block this plan's check. Sweep and speed plans use it for their Later and Follow-ups lists.

## Outcome

Every finding has one route, recorded with its evidence and a link, and the owner agreed to any route that changes scope.

## Inputs

The finding and its evidence, the plan catalog and the release briefs, and the owner's stated wishes for this kind of work.

## Procedure

Look for an owner among existing projects first, then choose between doing it now, an issue, and a new follow-up project, as the owner wishes, and record the route.

## Completion

The finding's route is recorded on the plan's board, the receiving task, issue or project links back to the evidence, and the owner agreed where scope changed.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md). Terms follow the [glossary](../glossary.md).

## Steps

1. **Find an existing owner first.** Search the [plan catalog](../../../plans/index.md), the open release briefs and the open issues, by the code it touches and by its outcome, not only by name. A paused or queued plan whose task covers the finding is an owner too.
2. **Choose one route.** Route covered work to its existing task first. Reassign it here only on an explicit owner decision. For unowned structural work, choose a new follow-up project or work now with the owner's agreement:

   | Route | When | What to do |
   | --- | --- | --- |
   | **An existing project** | Step 1 found a task that covers it | Add a dated evidence note to that task: the numbers, the trace, and what this plan already did. Do not change the task's scope; raise that with its owner |
   | **Now, with the owner** | The owner explicitly agrees to work here, and it fits before the freeze | Add it to the board as an ordinary item or cost, with its check, and record the decision |
   | **An issue** | A bounded nonstructural fix with a known check, but not now | File it labelled `release:<next>`, with its check and evidence |
   | **A new follow-up project** | It needs its own outcome, budget and stages, and no plan covers it | File an `idea` issue with the evidence and two or three options, including doing nothing, for the owner to choose; if chosen, plan it through [Plan](plan.md) and place it in a release |

3. **Place it in a release** when the owner asks: add the receiving plan to that release's brief, in Included plans and the Branches table.
4. **Record the route** on the plan's board, with its link.

Never drop a finding silently. Filing and labelling follow the [contribution workflow](../../../docs/contribution-workflow.md#issues).
