---
description: Compare fresh agent behaviour before and after a proposed fix and check the result against real use when authorized.
---

# Test a change through to its outcome

## When to use

A [session finding](collect-session-evidence.md) needs reproduction or a change claims to fix it.

## Outcome

The decision maker can see what improved, what regressed and what remains unverified.

## Inputs

The failed trace, ordinary request, comparable success, baseline and candidate revisions, and permitted test environments.

## Procedure

1. **Design the comparison.** [Create or strengthen an agent test](../../shared/workstreams/create-an-agent-test.md) for the observed failure and a healthy control. Start with the closest existing test and preserve its earlier expectations. Name the new effect that must also hold and where it is observable. Keep the full scenario with the Optimiser.
2. **Prove the failure.** Run the original request against the baseline revision. Delegate each role to a separate fresh subagent without inherited context. Start with the preparer. Pass each sender's message unchanged to the next receiver. Give actors only their own inputs and blinded checkout. Delegate judgment to an independent subagent. If an independent run is unavailable, record the missing proof. If it fails to reproduce, retain the attempt and compare inputs, timing, host and grants. Vary one plausible difference at a time. Leave the cause open if the miss remains elusive.
   - **Locate the break.** Replay the exact failing handoff at the original decision point. Separately start upstream with the client's words and let every role produce its own handoff. Compare the two paths. When possible, swap only one input at a time (message, board state, instructions or tool response). Deliver late evidence at the same point in the work. Label reconstructions and unknowns. Keep unredacted inputs private.
3. **Challenge the verdict.** Check that the grader rejects the recorded failure even with a persuasive success report and accepts a valid alternative. Correct a faulty test before drawing conclusions. Keep the original evidence.
4. **Reflect before changing anything.** Compare explanations for the first wrong decision. What would each predict on the control? Use [Improve](../../shared/workstreams/improve.md#agent-tests) to group causes and choose the smallest authorized fix. State the expected change in behaviour and the regression to watch.
5. **Test the solution.** Repeat the whole chain and controls on the candidate from the original request with fresh blinded actors and a new independent judge. Repeat the original failing handoff unchanged on the new guidance too. A clearer sender can hide a receiver that still stalls. Check the next role actually uses the result. Keep repaired prompts separate. Record each attempt and any change in conditions that weakens the comparison.
6. **Check real use.** When separately authorized, inspect the next comparable live session through the downstream effect. Compare the same outcome and need for intervention. Reopen the case if reality contradicts the test. Leave any unobserved live effect unknown and identify the observation needed from the operational holder.

## Completion

The [handoff](../optimiser.md#handoff) distinguishes a cold read, simulated actions and observed live results. The run sheet preserves failed attempts and the evidence behind each conclusion.
