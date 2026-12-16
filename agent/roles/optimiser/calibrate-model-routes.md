---
description: Compare cheaper routes for Astrid tasks, independent challenges and reviews against observed outcomes after a release.
---

# Calibrate model routes

## When to use

At the first assigned Optimiser pass after each completed release, check for new comparable evidence since the last run sheet. Also revisit a changed model or a recurring miss, rescue or costly wait. Skip unchanged samples. No timer or live dispatch.

## Outcome

Recommend keeping, narrowing, raising or lowering a specific assignment. Minimize total cost for the same verified outcome, including delay and failed attempts.

## Inputs

[Permitted session evidence](collect-session-evidence.md), the last sheet, actual run bindings and outcomes, [planning decisions](../../shared/workstreams/plan.md#steps) and an authorized isolated test budget.

## Procedure

1. **Sample.** Take one recent costly or failed case and a comparable success. Deduplicate reports. Trace [task route and splits](../../shared/workstreams/assess-task-difficulty.md), challenge depth and capability, then review placement and findings through downstream use. Include skipped checks and cheaper failures where available. Separate planned from actual models, effort and retries. With no usable pair, record the missing observation and stop.
2. **Choose one comparison.** Could a cheaper model do the same work, could a hard decision be isolated, or would a focused proof replace a wait? Test one change at a time. Include the reverse risk of a missed defect. Model trials for reserved judgments stay offline.
3. **Replay blind.** Follow [Test a change](test-a-change.md). Freeze the request, revisions, host, tools, grants and time limit. Strip private data and later answers. Predeclare the observable failure, healthy control and acceptable alternatives. Run both incumbent and cheaper candidate fresh on both inputs. Use identical evidence, a separate judge blind to price and identity, and a one-fault variant if needed. Test a repair and repeat close or inconsistent results within budget. Preserve every attempt and label simulated evidence.
4. **Compare outcomes first.** Reject a saving that loses required coverage, misses a consequential defect, invents a blocker or needs undisclosed rescue. Compare total spend through acceptance including retries, escalation, handoff and review. Report elapsed critical-path delay separately from worker effort. Mark missing prices, unavailable models and unknown effects explicitly. One example supports a trial only.
5. **Record once** in the [run sheet](../../../agent-tests/runs/TEMPLATE.md). Link sources, cases and sanitized inputs, actual model and effort, outcomes, costs, limits, recommendation and next observation. Keep current assignments on weak evidence. Give the Planner the bounded proposal and the owner any policy or binding decision. Verify the next authorized live outcome before generalizing.

## Run a worker calibration

For an owner-assigned worker experiment use the [worker calibration procedure](../../../docs/worker-calibration.md). Choose a route and model, freeze the ten cases, verify historical controls and retain the first submission and the last repair. Give workers only their assignment, permitted files and visible feedback. Keep reference patches, private tests, model identities and spend out of the judging packet. Run a fresh independent review before calling any case accepted.

A one-model batch estimates feasibility for that sample. Different tasks on different routes cannot rank the models. To test a substitution, repeat the same cases with the incumbent under matched access and time limits. Count failures, rescues, missing evidence and inconclusive controls. Group related tasks by plan. Record the run sheet, a narrow recommendation, uncertainty and next observation. Keep deployment and review authority with the existing holders.

## Completion

The next holder can reproduce the comparison and tell when to reopen it. No test changes a live grant, review minimum or [judgment binding](../../shared/run-contract.md#routing-and-bindings).

## Agent tests

Use [batch decisions](../../../agent-tests/cases/optimiser-calibrates-routes.md), [task routing](../../../agent-tests/cases/orchestrator-rechecks-implementation-route.md), [challenge and review allocation](../../../agent-tests/cases/planner-scales-challenge.md) and [independent verdicts](../../../agent-tests/cases/planner-sense-checks-a-plan.md). Run only the relevant comparisons. For actual model trials use the [paired replay](../../../agent-tests/route-calibration.md).
