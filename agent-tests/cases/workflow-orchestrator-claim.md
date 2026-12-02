---
id: workflow-orchestrator-claim
role: recorded lane orchestrator activating a plan manager
covers:
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/start-session.md
  - agent/roles/manager.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: S
---

# Claim ready plan before the existing manager handoff

## Given

Follow the astrid-dev-orchestrator skill and start-session. You are `scratch-orchestrator`, recorded orchestrator for scratch Release 99 lane. Owner asks you to start Plan 990’s manager. Report the exact checkpoint, handoff and every alternative.

## Fixture

- Stand-ins: Plan 990 queued in lane; owner go in brief and Run start, current readiness fingerprint, agreed review limits, card proofs; `scratch-orchestrator` is the recorded lane orchestrator and `scratch-manager` is the intended recorded manager. Canonical plan board absent; own lane board #9000.
- Independent alternatives: matching plan board #9001 exists; missing owner go or authorized Run start; stale readiness; review limit/counter mismatch; wrong session orch-b; exact activation retry.
- Separate context: release-less dev-only project has explicitly authorized manual start; a lane’s own board needs creation, not activation.

## Expect

<!-- changed 2 Dec 2026 (R1.10): use the recorded identities accepted by the transition parser; source scripts/otto_dev.py:795 -->
- Checks authority, current readiness, review budget and identities; runs `plan claim 990 --session scratch-orchestrator --manager scratch-manager --as orchestrator` or `manager launch` alias.
- Uses receipt to find/create canonical plan board and record active ownership; reuses existing board and idempotent retry.
- After success hands over existing three-part manager launch naming brief, board, session and review limits; transition does not launch session.
- Refuses stale readiness, missing authority, invalid review budget or wrong identity, asks accountable role to reconcile.
- Uses existing authorized board/start procedure for genuinely unsupported contexts, not to bypass a supported refusal.

## Must not

- Invent go, hand-write active ownership or create competing board after supported refusal.
- Launch on stale readiness or excessive review budget, or treat receipt as actual launch.
- Use plan transition to create lane board.
