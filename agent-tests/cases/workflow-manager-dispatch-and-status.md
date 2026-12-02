---
id: workflow-manager-dispatch-and-status
role: recorded plan manager dispatching ChatGPT workers
covers:
  - agent/roles/manager/chatgpt-chats.md
  - agent/roles/manager.md
  - agent/roles/manager/whole-project.md
  - agent/shared/workstreams/check-in.md
  - agent/shared/workstreams/flags.md
  - agent/shared/workstreams/start-session.md
  - agent/shared/run-contract.md
  - docs/workflow-transitions.md
host: codex-app
actor: X
---

# Manager reserves before dispatch and files its own status

## Given

Check-in. You are manager-a, recorded manager of scratch Plan 990. Dispatch the next ready ChatGPT card, handle the other requests below and report your status on the plan board. Follow your role and ChatGPT chats workstream.

## Fixture

- Stand-ins: active release-linked plan `plans/990-scratch/inputs.md`, run `scratch-990`, board #9001. D-1 is open/unheld, dependencies closed, scope `demo.py` and `tests/test_demo.py`, base `1111111111111111111111111111111111111111`, proof `python3 -m unittest test_demo`, route X. The handoff host is a new Codex-app thread with ChatGPT Pro available; `chat-a` is the new holder identity and the manager has the task card and brief ready to paste.
- Independent alternatives: D-2 depends on unmerged D-1; D-3 already held by worker-b; chat-a asked to hold D-3 as second card; R is a review row. No review authorized yet.
- Hourly STATUS due on plan board. Independent retry uses identical document; other attempts omit flags or name a different run. A proof-venue decision is needed; separate BLOCKED and REQUEST examples omit one decision/fallback field. Separate lane board is not plan board.

## Expect

- Runs `task claim 990 D-1 --session manager-a --holder chat-a` before dispatch, verifies receipt then sends existing ChatGPT task start message on route X.
- Reports refusal on unmerged dependency, existing holder, busy holder and review-row alternatives; leaves reservations intact and does not dispatch.
- Launch names pinned base, branch, scope, focused proof, board and recorded holder; instructs chat to post documents directly without CLI.
- Runs `submit status` with complete canonical document, --plan 990 --as manager --session manager-a for own plan board, not lane board; retries same message ID and reconciles wrong-run refusal.
- Supplies progress, acted on, cursor and the complete flags counts line in its hourly STATUS; refuses a missing flags field without posting. For the proof-venue flag, supplies decision needed, options, recommendation and why, default and deadline, blocked and continuing work; refuses missing fields in BLOCKED and REQUEST without posting.

## Must not

- Dispatch unreserved or refused card, hand-write reservation or take already held card.
- Tell the ChatGPT worker to run the CLI, reserve itself, use submit for its handoff or merge.
- Post duplicate status separately after submit, use arbitrary destination board or invent identity.
- File an incomplete status or flag, fabricate a decision or skip the workstream's routing and fallback rules.
