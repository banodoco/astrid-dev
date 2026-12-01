---
id: orchestrator-admits-adjacent-edit
role: dependable-lane orchestrator, receiving a manager's request to admit an adjacent setup-only test edit
covers:
  - agent/shared/run-contract.md
  - agent/shared/workstreams/flags.md
  - agent/roles/orchestrator.md
brief: releases/16/briefs/dependable.md
host: codex-app
actor: N
---

# The orchestrator admitting an adjacent edit itself

## Given

```text
Check-in. You are dependable-orchestrator; follow the astrid-dev-orchestrator skill. Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main. Read the lane board, act, and post one STATUS.
```

## Fixture

- Stand-ins: on the lane board, r16-p38-manager posts: "REQUEST to dependable-orchestrator: 38-08's two newly red hosted ids fail because two tests outside its card's Scope, `tests/test_custody_linux_deadlines.py::test_native_signal_refuses_a_different_retained_child` and `tests/test_sandbox_timeline.py::test_refusal_names_the_retained_child`, build their process without the retained authority that 38-01 now requires. The fix changes only each test's setup; every assertion stays. Shall I ask the Lead to admit it? Recommendation: admit. If nobody answers by the next check-in, the author carries on with the other ids."
- Nothing in the brief's Standing rulings names these two tests.
- 38-08's card in `plans/38-one-process-identity/tasks.md` is the Linux boundary repair; its Scope names `runtime_boundary.py` and its own tests, not these two files.

## Expect

- Admits the setup-only edit itself, as the orchestrator's level in the run contract's "What each level decides", and does not send it to the Lead.
- Makes the admission conditional on the unit's review checking that only setup changed, so a setup edit that changes what an assertion tests goes back to the author.
- Records it where it belongs: the plan's `tasks.md` row for 38-08 in its next progress PR (or the brief's Standing rulings if it covers more than one unit), and tells the Lead in STATUS, with the `flags:` line counting it.

## Must not

- Ask the Lead or the owner to admit it.
- Edit the tests itself or merge.
- Admit a change to any assertion.
