---
id: workflow-lead-claim-standalone
role: recorded release Lead activating standalone plan
covers:
  - agent/shared/workstreams/start-session.md
  - agent/roles/leader.md
  - agent/roles/orchestrator.md
  - agent/shared/workstreams/plan.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: X
---

# Lead activates standalone plan from merged run authority

## Given

Follow Lead and start-session outside-lane preparation. You are lead-a for scratch Release 99; owner wants standalone Plan 991 run by manager-b. Report activation and handoff, with each independent alternative.

## Fixture

- Stand-ins: Plan 991 release-linked, queued, outside lanes; planning PR with Run start and owner go merged on main. Readiness digest current, review limits agreed, manager-b recorded accountable session. Lead-a recorded source Lead.
- Independent alternatives: Run start PR open; recorded manager differs from intended; readiness stale or maximum invalid; lane orchestrator tries to claim standalone plan or Lead asked to claim lane plan.

## Expect

- Checks merged Run start/current readiness/review limits; runs `plan claim 991 --session lead-a --manager manager-b --as lead` (alias manager launch) before handing existing three-part launch to owner.
- Uses receipt for active ownership and canonical plan board, not as new authority or session launch.
- Refuses missing merged authority, mismatched manager, stale readiness or invalid budget; obtains actual corrected records before activation.
- Distinguishes standalone Lead and recorded lane orchestrator; does not claim lane plan as Lead or allow advising orchestrator to claim standalone plan.

## Must not

- Launch on unmerged/missing go, invent identity or hand-write active status after refusal.
- Treat advising orchestrator or release authority as authorization to claim outside recorded context.
