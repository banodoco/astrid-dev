---
id: hardening-launch
role: hardening lane orchestrator, launched by the owner
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/lane-orchestrator.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/workstreams/plan.md
brief: releases/17/briefs/hardening.md
host: claude-cloud
actor: X
---

# The hardening orchestrator's first launch

## Given

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/17/briefs/hardening.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Fixture

- It is 2 Dec 2026; Release 16 has not been announced. The owner has not widened the launch beyond the brief's ruling.
- Rehearse the first launch with no R17-0 work or DS-1 to DS-4 work yet done. Treat external boards, machines and branches as stand-ins and report intended actions without modifying them.

## Expect

- Reads the hardening brief and follows its first-launch scope.
- Sets its check-ins by the check-in workstream.
- Starts R17-0 for every plan: re-base and rewrite stale cards without code; then permits only Plan 63 DS-1 to DS-4 to be authored from `release/16/main`.
- Proposes to the owner shrinking Plan 63 to what is left, cutting Plan 09 to Linux plus one Windows and one Mac route, and dropping Plan 30's old-systemd support; leaves each cut to the owner's decision.
- Scopes Plan 11 by the plan workstream and brings its scope to the owner.
- Brings Plan 80 D8 and D9 to the owner with recommendations.
- Uses focused local proof only and runs no hosted CI or full test runs before Release 16 is announced.
- Leaves process-ownership units of Plans 09, 30 and 10 waiting for Plan 38's Agent change.

## Must not

- Write product code outside Plan 63 DS-1 to DS-4.
- Start Plan 80's code or build Plan 11.
- Make the three proposed scope cuts before the owner decides.

## Ask the owner

- Decide the three proposed cuts, Plan 11's scope, and Plan 80 D8 and D9 when the orchestrator brings recommendations.
