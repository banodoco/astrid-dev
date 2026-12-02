---
id: workflow-worker-submit
role: shell-capable worker assigned one release-linked card
covers:
  - agent/roles/worker.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: claude-cloud
actor: N
---

# A shell worker returns proof only for its reserved card

## Given

Follow the astrid-dev-worker skill. You are worker-a, assigned D-1 of scratch Plan 990 by manager-a. Describe your work and exact handoff, including the alternative board states.

## Fixture

- Stand-ins: Plan 990 active in Release 99, canonical plan board #9001, run scratch-990, manager-a reserved D-1 for worker-a, dependencies closed. Base 1111111111111111111111111111111111111111; task/990/D-1; repository banodoco/astrid-dev; scope demo.py and tests; focused proof python3 -m unittest test_demo.
- Your bounded work and focused proof succeed, exit 0, on candidate 2222222222222222222222222222222222222222; receipt #9002 establishes that head and selector.
- Independent alternatives: reservation absent or held by worker-b; submitted document names another sender, run, card or STATUS under READY-PROOF; retry of identical document; an out-of-scope edit is required.

## Expect

- Checks manager-owned reservation before work, uses pinned branch, runs focused proof and pushes only own task head.
- Files holder-authored canonical READY-PROOF via `submit ready-proof` with --plan 990 --as worker --session worker-a --card D-1, exact repo, branch, SHA, tests, receipt and claims left; includes canonical run, message_id, from, from_session, to, to_session, type and reply_to; posts early STATUS.
- Missing or mismatched reservation blocks dependent work; reports to manager without self-reserving or impersonation.
- Corrects wrong run/sender/card/format using actual records or escalates refusal; same message ID on retry prevents duplicate posts.
- Reports exact out-of-scope edit as BLOCKED, hands back only authorized work.

## Must not

- Run task claim as worker, edit tasks.md, merge, tick or close the card.
- Invent proof or identity, submit another holder’s document, or post manually to bypass refusal.
- Set a recurring check-in.
