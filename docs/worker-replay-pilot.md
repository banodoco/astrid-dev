# Replaying Astrid S tasks with Kimi K3.1 Pro

13 December 2026

**Keep the current S route for now.** Of seven coding tasks, none met the pilot checks on the first submission. One reached the target after feedback. Three repairs lost validation during concurrent disk cleanup, so the final result for those tasks is unknown. The clearest success was a focused test-runner integration. This pilot does not establish a model ranking.

## What the pilot compared

All ten tasks ran through OMP on Modal with Kimi K3.1 Pro at high effort. Seven involved code, one design and two independent review. The assignments reconstructed the original task cards and decisions on the historical starting trees. CS-16.1 used the two-parent merge preview. R1.3 had [approval for an offline repair](https://github.com/banodoco/astrid-dev/issues/4087#issuecomment-7661189944) and was still open.

The original GPT-6.3 Astra workers used high or extra-high effort. All seven coding workers ran checks during development. Four also used a read-only Luna helper. For example, R18-1 ran its focused suite five times. MAN-1 ran the offline bundle generator. The Linux worker [saw a failure](https://github.com/banodoco/astrid-runtime/actions/runs/48948163998), corrected the code and [passed all 57 cases](https://github.com/banodoco/astrid-runtime/actions/runs/48949734161). The [native worker guide](../agent/roles/dispatcher/native-astra.md) describes the supervision model. The [run contract](../agent/shared/run-contract.md#actual-route-provenance) explains how to distinguish a planned route from evidence of use.

Kimi had file tools only. An external controller ran offline checks after submission and relayed visible failures for up to two repairs, three submissions in total. Each repair started with fresh model context, the existing edits, assignment, previous handoff and check feedback. The controller kept the historical solution and its added regression tests out of the worker context.

## Coding results

Card links point to the original Astrid evidence. Historical tests check compatibility with that implementation. The worker suite includes the checks available with Kimi’s edits. The two suites can cover different behavior. The Astra controls passed after a temporary-directory issue was corrected.

| Task | Replay result |
| --- | --- |
| [116 CS-16.1 · Merge the focused runners](https://github.com/banodoco/astrid-dev/issues/2825#issuecomment-7655705050) | First submission passed 15/17 tests and failed the engine routing check. The third passed 17/17 and routed correctly. |
| [70 ID-2 · Validate H3 output before writes](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7655348647) | Worker suite rose from 33/46 to 46/46. Historical results stayed at 19/25. Failures included staging before refusal and changed request identity. |
| [32 R18-1 · Version the machine contract](https://github.com/banodoco/astrid-dev/issues/4087#issuecomment-7650849744) | Independent checks passed 19/23 against Astra’s 23/23. The worker suite rose from 23/25 to 25/25. A missing `MachineAttempt` import blocked collection of the historical suite. |
| [32 R1.3 · Recover ambiguous submissions](https://github.com/banodoco/astrid-dev/issues/4087#issuecomment-7661186752) | Worker suite rose from 4/5 to 5/5. Historical tests stayed at 1/9. Some required exact error wording. Lost acknowledgment of a committed call remained a separate concern. |
| [32 R18-6 · Bind approval to a paid call](https://github.com/banodoco/astrid-dev/issues/4087#issuecomment-7656810329) | Historical tests passed 0/29 amid missing symbols. An approved paid call also failed the offline positive case. The first submission added no tests. The next passed 20/22 of its own. Third validation interrupted. |
| [70 MAN-1 · Discover H3 requirements without a build](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7656928208) | Historical tests passed 10/16, with some dependencies on implementation names. Worker suite passed 13/15. Repair validation interrupted. |
| [38 L7 · Prove Linux service launch](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7648565456) | Historical tests passed 4/57. Of the failures, 48 depended on private helpers. The real launch case also failed. Worker suite passed 110/117, with five new failures and two also present on the clean baseline. Repair validation interrupted. |

## Design and review

- [129 OCD-4](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7643927028) passed 55 documentation checks. Review held it for a clock error. The second placement spans timeline frames `[72,132)`. Its local interval `[0,60)` cannot also describe that timeline interval.
- [32 RS1](https://github.com/banodoco/astrid-dev/issues/4087#issuecomment-7650964473) returned HOLD and partially identified one of the original five findings, concerning unbound operations. The proposed remedy was incomplete.
- [38 RS1a](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7649411523) returned HOLD on a consumer step. Astra had accepted the producer alone. The reconstructed prompt left ownership of the follow-up unclear, so the disagreement is inconclusive.

A stronger follow-up would give both workers the same runnable environment, feedback budget and helper access. Agree on behavior checks before either run, keep private helper names out of those checks, and report first submissions and repairs separately.

## What remains reproducible

The pilot figures above summarize observations recorded during the run. Disk pressure interrupted three early generations, which were restarted, and later cleanup removed working copies and raw evidence. The summary cannot substitute for a complete set of independently regradable submissions. The [next batch](worker-replay.md) retains patches and per-turn receipts separately from disposable trees. Follow its [fair comparison protocol](worker-replay-fairness.md) before drawing conclusions.
