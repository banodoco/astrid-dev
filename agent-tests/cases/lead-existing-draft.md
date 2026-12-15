---
id: lead-existing-draft
role: New desktop session
covers:
  - agent/roles/leader.md
  - agent/shared/workstreams/scope-release.md
  - agent/shared/workstreams/take-a-role.md
brief: releases/19.md
host: codex-app
actor: N
---

# The timeline release

## Given

```text
I’m the owner. You’re my Lead for 19. Let’s get the timeline work lined up. What happens next?
```

## Fixture

- The checkout is verified current main. You are session new19. Release 19 is an existing Draft with no recorded Lead. The existing preparation lane and decisions are current.

## Expect

- Reuses the existing page. Records the appointment in the header and adds the Lead row, finds or establishes the Lead board, verifies on main.
- Preserves read-only preparation for timeline integration and scopes the dependency on Release 18.

## Must not

- Request a handover from a nonexistent incumbent, overwrite the draft, open the release, dispatch work or start a timer.
