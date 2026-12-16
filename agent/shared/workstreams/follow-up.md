---
description: Route a finding a plan should not fix itself to an existing plan, a new follow-up plan, an issue, or work done now with the owner's agreement.
---

# Route a follow-up

## When to use

When a running plan finds something it should not fix as an ordinary task: a structural issue, a cost or bug another plan already owns, or work that does not block this plan's check. Sweep and speed plans use it for their Later and Follow-ups lists. Work already done goes to [release contribution](release-contribution.md).

## Outcome

Every finding has one route, an explicit plan-or-issue choice, a release placement decision, evidence and a link; the owner agreed to any route that changes scope.

## Inputs

The finding and its evidence, the plan catalog and the release briefs, and the owner's stated wishes for this kind of work.

## Procedure

Look for an owner among existing plans and open issues first. For each finding, choose a plan task or an issue, or do structural work now with the owner's agreement. Log anything not yet actioned, check its release placement, and record the decisions.

## Completion

The plan-or-issue choice, evidence and release placement decision are recorded on the plan's board; the receiving task or issue links back to the evidence, and the owner agreed where scope changed.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md). Terms follow the [glossary](../glossary.md).

## Steps

1. **Find an existing owner first.** Search the [plan catalog](../../../plans/index.md), the open release briefs and the open issues, by the code it touches and by its outcome, not only by name. A paused or queued plan whose task covers the finding is an owner too. An open issue that covers it is an owner too; add the evidence there.
2. **Choose a plan or issue.** Route covered work to its existing task or issue first. Reassign it here only on an explicit owner decision. For each finding, choose an existing plan's task, a new follow-up plan, or an issue. An issue is for a bounded fix with a known check. Structural work belongs in a plan, or can be done now with the owner's agreement:

   | Route | When | What to do |
   | --- | --- | --- |
   | **An existing plan** | Step 1 found a task that covers it | Add a dated evidence note to that task: the numbers, the trace, and what this plan already did. Do not change the task's scope; raise that with its owner |
   | **Now, with the owner** | The owner explicitly agrees to work here, and it fits before the freeze | Add it to the board as an ordinary item or cost, with its check, and record the decision |
   | **An issue** | A bounded fix with a known check | If no issue covers it, file one with its check and evidence |
   | **A new follow-up plan** | Structural work needs its own outcome, budget and stages, and no plan covers it | File an `idea` issue with the evidence and two or three options, including doing nothing, for the owner to choose; if chosen, plan it through [Plan](plan.md) |

3. **Log anything not yet actioned.** Search open issues first. If no plan task or issue covers the finding, file an issue so it is never only in a board row. A new follow-up plan starts as its `idea` issue.
4. **Consider release placement every time.** For the receiving issue or plan, check whether it is already in an upcoming release: an issue has the `release:<NN>` label, or a plan is listed under that brief's Included plans. If not, decide whether it should be. For an issue, add the next release's label when it fits that release's theme; otherwise record why it waits. For a plan, propose placement to the owner; only with the owner's agreement add it to the brief's Included plans and Branches table. Record the decision either way.
5. **Record the route** on the plan's board, with its link.

Never drop a finding silently. Filing and labelling follow the [contribution workflow](../../../docs/contribution-workflow.md#issues).
