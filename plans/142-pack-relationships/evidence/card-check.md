# Plan 142 card check · 14 December 2026

[Task rows](../tasks.md) · [Source checks and handoffs](../../../releases/18/evidence/scoping/steerable-motion-readiness.md)

Reviewed against the prepared lane. Clear each wait on evidence from the named producer. Recheck the branch, test access and writer before assignment.

```text
R18-0 | WAITING on release resume, lane launch and dispatcher activation for the Agent, Runtime and App revisions and Plan 47 ownership check
PK-1 | WAITING on R18-0 registry and caller fixture inputs
PK-10 | WAITING on R18-0 source reader baseline and writer reservation
PK-8 | WAITING on R18-0 transaction baseline and writer reservation. Stage on fixtures before EX-7 integration
PK-2 | WAITING on PK-1 projection, PK-8 confirmation and PK-10 staged source map
PK-9 | WAITING on PK-1 view, PK-8 transaction and Lead confirmation of the Runtime producer
PK-3 | WAITING on PK-9 versioned client and installed helper proof
PK-4 | WAITING on PK-2 CLI, PK-3 Settings, 141 EX-5 installed stock and PK-8 replay after merge
PK-5 | WAITING on PK-1 operation and caller fixture
PK-6 | WAITING on PK-1 point and owner fixture
PK-7 | WAITING on PK-5 query, PK-6 author kit and an isolated fresh author
R | WAITING on PK-4 installed parity and PK-7 independent author evidence
```
