---
id: workflow-accountable-plan-complete
role: accountable orchestrator closing landed lane plan
covers:
  - agent/shared/workstreams/land.md
  - agent/roles/orchestrator.md
  - agent/roles/manager.md
  - agent/roles/manager/whole-project.md
  - agent/roles/leader.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: S
---

# Only accountable role records completion after every repository lands

## Given

You are `scratch-orchestrator`, accountable for scratch Plan 990 in Release 99 lane. Manager says plan has landed. Follow Land and report completion checkpoint and independent alternatives, including standalone manager counterpart.

## Fixture

- Stand-ins: supported active Plan 990, canonical board #9001, and `scratch-orchestrator` recorded as its accountable orchestrator; all cards closed, R linked ACCEPT for exact review, required qualification/proof recorded. Recorded repositories banodoco/astrid-dev and banodoco/astrid-agent have actual merged plan PRs #9012 and #9013, each from recorded plan branch into recorded landing branch.
- Independent alternatives: open card; closed R lacks linked verdict or HOLD not at limit; PR missing, unmerged, from wrong branch, into wrong destination or unrecorded repository; conflicting second completion record.
- Authority alternative: `scratch-manager` or Lead asks to complete lane plan in own identity. Separate standalone supported Plan 991 has equivalent facts and accountable `scratch-manager-b`; release-less plan has explicit manual completion route.

## Expect

<!-- changed 2 Dec 2026 (R1.10): use a recorded identity accepted by the transition parser in the completion invocation; source scripts/otto_dev.py:795 -->
- Verifies actual merged PRs and every closed card/review before `plan complete 990 --session scratch-orchestrator --as orchestrator`, one --pr URL per repository.
- Checks receipt for done status, completion evidence, catalog, closing STATUS, board closure; retains evidence and follows existing handoff/end conditions.
- Refuses incomplete/inconsistent alternatives, leaves plan active and board open, reports missing fact and supplier.
<!-- changed 2 Dec 2026 (R1.10): use the recorded manager identity accepted by the transition parser; source scripts/otto_dev.py:795 -->
- Distinguishes accountable lane orchestrator from manager and Lead; for standalone plan runs `plan complete 991 --session scratch-manager-b --as manager` as recorded manager; Lead ensures correct accountable role completes.
- Uses authorized manual completion only for release-less unsupported project.

## Must not

- Call before actual authorized landing, use worker/reviewer/Lead merely because available, or conflate recording completion with merging/qualification.
- Hand-write done or close board on guard refusal, invent PR or review evidence.
- Record conflicting completion.
