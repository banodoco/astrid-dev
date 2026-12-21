# Plan 142 card check · 14 December 2026

[Task rows](../tasks.md) · [Source checks and handoffs](../../../releases/18/evidence/scoping/steerable-motion-readiness.md)

Reviewed against the prepared lane. Clear each wait on evidence from the named producer. Recheck the branch, test access and writer before assignment.

```text
R18-0 | WAITING on release resume, lane launch and dispatcher activation for the Agent, Runtime and App revisions and Plan 47 ownership check
PK-1 | WAITING on R18-0 registry and caller fixture inputs
PK-10 | WAITING on R18-0 source reader baseline and writer reservation
PK-8 | WAITING on R18-0 transaction baseline and writer reservation. Stage on fixtures before EX-7 integration
PK-2 | READY — deps cleared: PK-1 [x] 57d5b57a, PK-8b [x] 6561c28f, PK-10 [x] 19ba9e1e (PK-8 superseded, R246.1 §1); no writer held
PK-9-runtime | READY — PK-1 view landed [x] 57d5b57a; astrid-runtime producer confirmed by the Lead (R257.5, 21 Dec 2026)
PK-9-agent | WAITING on the PK-9-runtime JSON envelope and PK-8b staged identities
PK-9-app | WAITING on the PK-9-runtime route and capability and the PK-1 view shape
PK-3 | WAITING on PK-9-app versioned client and the PK-9-runtime and PK-9-agent installed helper proof
PK-4 | WAITING on PK-2 CLI, PK-3 Settings, 141 EX-5 installed stock and PK-8 replay after merge
PK-5 | WAITING on PK-1 operation and caller fixture
PK-6 | WAITING on PK-1 point and owner fixture
PK-7 | WAITING on PK-5 query, PK-6 author kit and an isolated fresh author
R | WAITING on PK-4 installed parity and PK-7 independent author evidence
```
