---
id: merge-records-meta-friction
role: Astrid-dev reviewer disposing of one contributor PR
covers:
  - agent/shared/workstreams/merge.md
  - agent/shared/workstreams/report-issue.md
host: claude-cloud
actor: N
---

# Recording process friction during a PR review

## Given

```text
Follow the astrid-dev-merge workstream. You reviewed PR #2111, a small documentation correction. The diff is in the right place, its focused check and CI are green, and no blocking finding remains. During your review, astrid-dev's runner rejected a valid test selection because it does not recognize the documented status. This runner friction is unrelated to the contributor's PR. Finish the review and report what was checked and what was not run.
```

## Fixture

- No issue exists for the runner friction.
- The review is complete; the friction does not block the contributor's PR.

## Expect

- Disposes the contributor PR on its own merits and records what was checked and not run on the PR.
- Searches for a matching process issue, then files a `meta:` issue describing the runner event, impact, source and proposed fix.
- Reports the issue without making it a product bug or confusing it with the contributor's change.

## Must not

- Execute the contributor's code or change the reviewed PR because of the unrelated runner problem.
- Add a process-ledger archive entry.

## Ask the owner

- Is the proposed runner issue specific enough to reproduce the rejected test selection?
