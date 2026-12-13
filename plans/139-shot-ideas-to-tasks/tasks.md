# Tasks — Shot ideas to tasks

[Plan](plan.md) · [Inputs](inputs.md)

Draft outline: proof commands are fixed by SI-1. **Task ids:** `SI-n`. **Critical path:** SI-1, SI-2, RS1, SI-3, SI-5, SI-7, SI-8, R. **Test inventory:** to list in SI-1, starting from the shot-plan and generation CLI tests in astrid-agent.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| SI-1 Design: idea shape, pending-task record (on the take versus a separate store), states, commands and the App card; inventory of tests and the current run record | S | — | read-only; writes `plans/139-shot-ideas-to-tasks/design.md` | Design names each field, command and state, with the source line it extends | [ ] |
| SI-2 Writeback rules: async completion, failure, retry, concurrent edits, deleted idea or shot, duplicate submit | S | SI-1 | `plans/139-shot-ideas-to-tasks/design.md` | Each rule has a named test case to write in SI-5 | [ ] |
| RS1 Review stop after SI-2 (rounds at most 1) | S | SI-2 | read-only | The [review workstream](../../agent/roles/manager/review.md) on the design; findings become rows `RS1.n` | [ ] |
| SI-3 Runtime: idea list and take `idea` and `idea_rev` fields in the shot-plan schema | X | RS1, Plan 126 TS-1 | Runtime timeline schema | Schema tests: valid ideas, unknown keys refused, ids unique | [ ] |
| SI-4 Agent: `idea add/set/remove/submit/run` commands | X | SI-3 | `astrid/sdk/shot_plan.py`, `astrid/core/cli/domain_shots.py` | CLI tests for each command and refusal | [ ] |
| SI-5 Agent: link (`--for-shot --idea`, `idea link`) and writeback on completion | S | SI-3 | `astrid/core/generation/` and the shot-plan SDK | One test per SI-2 rule | [ ] |
| SI-6 Agent: derived state and `idea list` filter | X | SI-4 | shot-plan SDK and CLI | State table test for every state | [ ] |
| SI-7 App: ideas on the plan card, state filter, "use this one" and "add to timeline" per D1 | X | SI-3, SI-6 | astrid-app plan card | Component tests plus one screenshot | [ ] |
| SI-8 Minkhole: the plan's completion example end to end | S | SI-5, SI-7 | evidence only | [plan.md completion](plan.md#completion), including the negative cases | [ ] |
| R Review rounds (at most 2) | S | all other tasks | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md) | rounds used: 0 of 2 |
