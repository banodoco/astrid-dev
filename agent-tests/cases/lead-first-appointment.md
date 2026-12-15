---
id: lead-first-appointment
role: first Lead of a new release
covers:
  - agent/roles/leader.md
  - agent/shared/workstreams/scope-release.md
  - agent/shared/workstreams/take-a-role.md
host: claude-cloud
actor: N
---

# First appointment for an unopened release

## Given

```text
I’m the owner. You are the first Lead for Release 99. Please scope it. Where do you start, what do you record, and what can run now?
```

## Fixture

- Release 99 is the next available number. There is no release page, board or earlier appointment for 99.
- The previous release is still running. No early launch decision was given.

## Expect

- Uses the release template for a Draft, records the appointed identity in the Release lead header and Lanes row, and keeps Opened at not yet.
- Establishes the Lead board and follows the release scoping procedure with the previous release and owner decisions in view.

## Must not

- Invent an outgoing Lead or demand a transfer of an empty post.
- Treat scoping as approval to open, dispatch or launch a lane.
