---
description: Template for recording reversible and pending decisions during a run.
---

# Decisions ledger: <run or contributor>, <date>

Use when product work proceeds while the owner cannot be asked (for example, a contributor helping while the owner is offline). Keep one ledger per run, next to the run's evidence. The owner reconciles it later, row by row: accept, change or revert.

Types:
- **override**: deviated from the written plan.
- **guess**: the plan was silent or ambiguous, and we picked.
- **STOP-proposal**: the plan says stop and ask; we recorded both sides and proposed a resolution. Only independent authorized work continues while the required decision is pending; a ledger entry grants no authority. See Otto's [STOP-proposal rule](https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/run-contract.md#decisions-ledger-when-the-owner-is-unavailable).
- **improvement**: a suggested change to a plan or process; not built unless approved.

| # | Type | Plan / task | What we did | Why (evidence: file:line, log, SHA) | Candidate SHA | How to revert | Owner verdict |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |

## Inferred trajectory

What the recent plan and owner decisions suggest the owner is steering toward, and how that shaped the guesses above. Keep it short; it is the tie-breaker you used, stated so the owner can correct it.

## Not built (ideas for approval)

What, why, rough cost.
