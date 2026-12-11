# Card check before launch

11 Dec 2026 · [Prepared queue](../tasks.md). All rows also need the lane go and the pre-dispatch path, environment, test and source checks in the queue header. These are dependency findings for planning. Refresh against the actual candidate and [card standard](../../../agent/shared/workstreams/sense-check.md#card-check) before readiness. No row is marked runnable.

```text
OCD-1 | WAITING on design go and source access
OCD-2 | WAITING on OCD-1
OCD-3 | WAITING on OCD-1
OCD-4 | WAITING on OCD-1
OCD-2a | WAITING on OCD-2, OCD-3, OCD-4 and disposable comparison authority
OCD-5 | WAITING on OCD-2a
RS1 | WAITING on OCD-5
OCD-6 | WAITING on RS1 and v0 ruling
OCD-7 | WAITING on OCD-6 and independent implementation authority and repository
OCD-7a | WAITING on OCD-7
OCD-8a | WAITING on OCD-7
OCD-8b | WAITING on OCD-7
OCD-8 | WAITING on OCD-7a, OCD-8a
OCD-9a | WAITING on OCD-8a, OCD-8b
OCD-9b | WAITING on OCD-8, OCD-8b, OCD-9a
OCD-10a | WAITING on OCD-7a, OCD-8a, OCD-8b
OCD-9c | WAITING on OCD-9b, OCD-10a
OCD-8c | WAITING on OCD-9c and demo disposition
OCD-8d | WAITING on OCD-9c and demo disposition
OCD-10b | WAITING on OCD-9c and demo disposition
OCD-10c | WAITING on OCD-10b
OCD-10d | WAITING on OCD-10c, OCD-8c, OCD-8d
OCD-11a | WAITING on OCD-8c, OCD-8d
OCD-9 | WAITING on OCD-8c, OCD-8d
OCD-10e | WAITING on OCD-8d, OCD-10b
OCD-10 | WAITING on OCD-10d, OCD-10e, OCD-9, OCD-11a
OCD-11 | WAITING on OCD-10
OCD-11b | WAITING on OCD-11
OCD-11c | WAITING on OCD-11b
R | WAITING on OCD-11c
OCD-12 | WAITING on R and accepted distribution terms
```
