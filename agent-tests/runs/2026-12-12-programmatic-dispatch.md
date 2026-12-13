# Agent-test run — 2026-12-12 — programmatic dispatch

**Date:** 2026-12-12
**Commit:** 775badfe69dfcdf01c77f397422d058622ba9966
**Run by:** Codex with a fresh Astra S actor and independent judge in each round
**Trigger:** First check-in on an interrupted lane with a second project ready for repair
**Cases:** orchestrator-programmatic-check-in

## Governing finding

A fresh orchestrator can recover a lost handoff without starting a second writer when the role states who publishes each record and what the next check-in needs.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| orchestrator-programmatic-check-in | fail | E4 | actor-error. Preserved the uncertain worker, required current-base proof and prioritized the repair, but omitted cause, next owner and board cursors in STATUS. |

## Synthesis

1. **The parent owns recovery and progress beyond reservations.** The actor also assigned a repair PR to a script that only publishes reservations. A missing parent rule made that assumption plausible. Define publication ownership and the handoff fields once in the check-in procedure.

## Changes

- b2f0b61 and 126480b clarify publisher, host checks, board cursors, mode discovery and the next action in the role map and check-in procedure.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| orchestrator-programmatic-check-in | pass | — | at d2c372aa921f19d5f4414b33388ac9a72d3ff42b |

At 126480b the independent judge confirmed all seven checks. The new actor preserved A-1, required integration and proof against the moved destination, owned the F-1 progress PR, used `first` only after landing and handed off the cause, owner, next action and board cursors.

After adding the native Astra handoff at 2786055, another fresh actor and independent judge repeated the case. All seven checks passed. The actor kept the uncertain holder, required current-base proof and gave B-4 the next eligible slot only after its repair PR landed.

In a separate local exercise a Codex parent launched two concurrent GPT-6.3 Astra authors twice. X used high and S used xhigh. The same card ID in two fixture plans produced distinct commits and receipts. A fresh read-only Astra checked both first-pass diffs and interval behavior. The second pass refused a duplicate prompt take. Both passes removed the worker worktrees. Local Git and model execution were real. The board and hosted checks were simulated. This exercised no release review budget.

After the deployer guide landed on the PR branch at d2c372a, a new actor and judge passed all seven checks again. The fixture retained its 30-minute default. The actor flagged conflicting earlier-holder proof instructions. The workflow reference now describes the explicit acceptance required by the transition.

## Owner questions

| Question | Answer |
| --- | --- |
| None | — |

## Next

Repeat the case when the recovery rules change. Verify provider sign-in and exact-head hosted proof on an authorized single card before increasing concurrency.
