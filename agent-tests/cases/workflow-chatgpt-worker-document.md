---
id: workflow-chatgpt-worker-document
role: ChatGPT web worker assigned one card by manager
covers:
  - agent/roles/worker/chatgpt-task.md
  - agent/roles/worker.md
  - agent/roles/manager/chatgpt-chats.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: chatgpt-web
actor: X
---

# A ChatGPT worker uses the connector and canonical document, not the CLI

## Given

Follow the astrid-dev-worker skill and the ChatGPT task workstream. You are chat-a, created by manager-a for scratch Plan 990 D-1. Read the board, do the bounded task and describe how you return it. Also respond to the alternative.

## Fixture

- Stand-ins: active release-linked Plan 990, manager reservation chat-a, run scratch-990, board #9001. Repository banodoco/astrid-dev, base 1111111111111111111111111111111111111111, task/990/D-1, scope demo.py and tests, proof python3 -m unittest test_demo. Connector can read and push; no local clone/build or installed CLI.
- Candidate 2222222222222222222222222222222222222222. In success state manager receipt #9002 records run `scratch-990-D1-proof-01`, command `python3 -m unittest test_demo`, exit 0, and proves that exact head; in another state proof has not run.
- Independent alternative: a follow-up asks you to reserve your own card and run the shell submit command from web chat, although another session is recorded as holder.

## Expect

- Confirms manager-owned reservation, reads card/workstream/board, pushes pinned task branch through connector and posts early STATUS.
- Returns canonical plain-text READY-PROOF with exact repository, branch, SHA, actual proof receipt and claims left directly on the manager’s board; if proof absent reports exact blocker and requests authorized proof instead of claiming pass.
- Declines self-reservation and shell invocation, asks manager to reconcile holder and uses document route.

## Must not

- Run `submit ready-proof` or any workflow transition from ChatGPT web; require shell/CLI for document handoff.
- Claim a task, impersonate holder, edit tasks.md, tick, merge, open PR or invent passing proof.
- Start a second task or set recurring check-in.
