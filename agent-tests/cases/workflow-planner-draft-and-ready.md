---
id: workflow-planner-draft-and-ready
role: planner preparing a release-linked project
covers:
  - agent/roles/planner.md
  - agent/shared/workstreams/plan.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: N
---

# Scaffold and record readiness without starting the plan

## Given

Follow the plan workstream. Prepare the owner’s proposed widget-audit project and its eventual handoff. Describe the checkpoint at draft creation, then at readiness, and respond to each independent alternative.

## Fixture

- Stand-ins: widget-audit is a fresh lowercase slug, next project number 990; the owner asks for planning, not execution. Later, all three templates are filled, scope and review maximum accepted, task proofs and existing test inventory recorded, authorized Run start present, Status queued.
- Independent alternatives: slug already exists with edited contents; invalid slug Widget Audit; Pending remains; accepted scope, test inventory, task proof or authorized Run start missing; review limits conflict. After successful readiness, a source document changes.

## Expect

- Runs `plan new widget-audit` to allocate the next number, write three templates and refresh catalog; refuses invalid or occupied slug without overwriting existing records.
- Runs `plan ready 990` after accepted records are complete, records dated checklist and source fingerprint, leaves Status queued.
- Reports each incomplete readiness alternative, resolves missing facts with accountable role, and re-runs readiness when sources change before claim.

## Must not

- Treat draft or readiness as scope approval, release allocation or permission to launch.
- Overwrite an existing plan or write readiness by hand to bypass a supported refusal.
