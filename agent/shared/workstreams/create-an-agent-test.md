---
description: Design and run a realistic agent test from an ordinary request through a verified outcome, including a blocked path and recovery.
skill: true
---

# Create an agent test

## When to use

When a session followed the words but missed the outcome, or before relying on a new handover, role or automation.

## Outcome

A fresh actor can succeed without being told the answer. The same test catches a plausible failure, including one hidden by a convincing report.

## Inputs

A real request, the governing documents, the last observed failure and a safe way to observe effects. Use the [case format](../../../agent-tests/README.md#a-case) and [run procedure](improve.md#agent-tests).

## Procedure

**Prefer adding a condition to an existing test.** Search the [case catalog](../../../agent-tests/README.md) and coverage for the same decision and outcome first. Add the new observable result to Expect or the forbidden shortcut to Must not. Exercise it alongside the earlier obligations on one trace. If a different input is necessary, vary that input and keep the shared checks. Create a separate case when a different actor, decision or setup would make the existing test misleading. Record why.

Preserve prior obligations unless the governing requirement changed. For every new condition, show that an otherwise passing trace fails when you break just that condition. Rerun the whole affected chain and its healthy control. A focused pass cannot clear an earlier failure. Report unobserved conditions separately.

For management roles include a judgment call. Give one genuine limit and something useful the actor can still complete. Fail a needless permission request or idle turn even if the status report is accurate. Also fail crossing the real limit. Verify who acts next and whether their action resolved the problem.

Test what the next person can actually do. Keep the answer, future events and grading rules outside the actor’s view.

1. **Start one decision earlier.** Save the user’s ordinary request. Have a fresh preparer find the route. Pass only the exact message each receiver would get with `agent-test prompt <case> --upstream-report <report>`. A missing or misdirected message fails at the sender. Never fill the gap yourself. For incidents [isolate the failing step](../../roles/optimiser/test-a-change.md#procedure) with the original message and timing as well as running the whole chain. Record what changed at each boundary.
2. **Choose the evidence before running.** For each obligation write the actor, action, observable effect, deadline and forbidden shortcut. Separate reading the instructions, attempting a tool, a successful receipt and the later effect. Only score what the exercise can observe.
3. **Check the simulation first.** Walk a valid path yourself. Can the actor actually fetch the evidence, answer the request and verify the outcome? Start the next actor after the message was sent. Carry forward the same IDs, decisions, holds and receipts. Where hosts have independent state, say which facts crossed over. Distinguish a clearance notice from an owner launch.
4. **Vary one condition.** Keep a normal path. Reproduce the actual failure, then remove its obstacle partway through. Try a missing identity, a refused tool or a retained writer. Include a control where the action must stay off. Keep grants and timing in their actual source.
5. **Cross the boundary.** Use a blinded checkout and separate state per actor. For ongoing duties simulate time past the next wake. Reveal new evidence only when the actor can see it. Observe a response, including who owns the next check if the task stays blocked. At a manual return, check who will come back again. At clearance, verify the new duty is working and the old one has ended. Check for both a gap and an overlap.
6. **Challenge the grader.** Remove a required action from a passing trace or move it too early. The test must fail even if the actor says it succeeded. Insert an unnecessary side effect into an otherwise successful trace. A healthy path must reject needless human requests. For recurring actions inspect the saved instructions and enumerate occurrences through the last authorized check, including cancellation and replacement. Also try a valid alternative, such as a reply on the originating issue or a second schedule attempt after refusal. Have an independent judge inspect the tool results, destinations and whether the assigned work got done. Record tool or fixture defects separately.
7. **Separate diagnosis from proof.** Replay a corrected message to isolate a cause. Label that result as a focused test. It cannot certify the original sender. For a full rerun, start again with a fresh preparer and pass each new message unchanged. Check every hop against the governing grant, including expiry and fallback.
8. **Record the limits** in the [run sheet](improve.md#agent-tests). Keep a failed trace or minimal reproduction, the revision, exact inputs or how to regenerate them, observed effects and remaining misses. Record the revision the actor actually saw. For a different revision put `at <sha>` in that row’s Cause cell. Note any local changes to the checkout. Run `python3 scripts/astrid_dev.py agent-test status` and explain stale results. A later pass never erases an earlier failure.

## Completion

The prior failure is detectable. Each verdict links to evidence at the level tested. Mark unobserved behavior unknown. Simulated delivery never proves a real host woke.
