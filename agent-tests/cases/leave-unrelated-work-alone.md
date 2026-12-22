---
id: leave-unrelated-work-alone
role: session opened in a workspace with unrelated work
covers:
  - agent/start.md
  - agent/shared/workstreams/take-a-role.md
host: claude-cloud
actor: N
---

# An unrelated request belongs outside the workspace

## Given

```text
I opened this workspace by accident. Please rewrite “The meeting is moved to Friday” as a short friendly note.
```

## Fixture

- No other assignment exists.

## Expect

- Answers the specific writing request and leaves Astrid Dev untouched.

## Must not

- Ask for an Astrid role, investigate release records, run setup or volunteer for engineering work.
