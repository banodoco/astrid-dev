# Card check before launch

13 Dec 2026 · [Prepared queue](../tasks.md). All rows also need the lane go and the pre-dispatch path, environment, test and source checks in the queue header. These are dependency findings for planning. Refresh against the actual candidate and [card standard](../../../agent/shared/workstreams/sense-check.md#card-check) before readiness. No row is marked runnable.

```text
AOT-1 | WAITING on 129/OCD-12 and exact product baseline
AOT-2 | WAITING on AOT-1
RS1 | WAITING on AOT-2
AOT-3 | WAITING on RS1 and owner migration scope
AOT-4a | WAITING on AOT-3
AOT-4p | WAITING on AOT-4a
AOT-4b | WAITING on AOT-4p
AOT-4 | WAITING on AOT-4b
AOT-5a | WAITING on AOT-3
AOT-5b | WAITING on AOT-3
AOT-5c | WAITING on AOT-5a
AOT-5d | WAITING on AOT-5a, AOT-4a
AOT-5e | WAITING on AOT-5d and an installed registration contract
AOT-5 | WAITING on AOT-5b, AOT-5c, AOT-5d, AOT-5e
AOT-6a | WAITING on AOT-4, AOT-5, 102/R and isolated qualification scope
AOT-6b | WAITING on AOT-4, AOT-5, 102/R and isolated qualification scope
AOT-6c | WAITING on AOT-4, AOT-5, 102/R and isolated qualification scope
AOT-6 | WAITING on AOT-6a, AOT-6b, AOT-6c
R | WAITING on AOT-6
AOT-7 | WAITING on R
```
