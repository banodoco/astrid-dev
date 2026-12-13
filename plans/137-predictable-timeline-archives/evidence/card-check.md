# Planning check for Plan 137

13 December 2026 · [Task table](../tasks.md) · [Card standard](../../../agent/shared/workstreams/sense-check.md#card-check)

These are planning dependencies. Before readiness, reconcile each row with its actual landed inputs, file owners, review limits, test commands and environment. No claim or dispatch is authorized.

```text
ARC-1 | WAITING on scope, confirmed bases and start authority
ARC-2 | WAITING on scope, confirmed bases and start authority
RS1 | WAITING on ARC-1, ARC-2 and the proposed decision with its alternatives
ARC-3 | WAITING on RS1
ARC-3a | WAITING on ARC-3
ARC-4 | WAITING on ARC-3
ARC-4b | WAITING on RS1
ARC-5 | WAITING on RS1 with the approved selection contract
ARC-6 | WAITING on ARC-3a, ARC-4, ARC-4b, ARC-5 and the installed browser test command
R | WAITING on ARC-6
```
