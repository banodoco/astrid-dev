# Inputs — Workflow transitions

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 1 December 2026 the owner asked for "light-level automation, just to make sure that everything's in the right place, structured the right way": a small CLI for shell-capable agents at the major checkpoints, doing the bookkeeping and repetitive bureaucratic steps so records and boards cannot drift, and not new process. The commands are listed in the [plan](plan.md#outcome-and-scope). The request was relayed in the [Release 16 Lead's session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG).

**Prior art:** Read on 1 December 2026 against astrid-dev `main` at `19d24d8d` and Otto `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`, installed from `banodoco/otto` by `env/otto-setup.sh`; in this session at `/usr/local/lib/python3.13/site-packages/otto/`, with `checks.py`, `views.py`, `config.py`, `records.py`, `templates.py`; the repository's own source layout was not inspected from here, so WF-1 confirms the paths at dispatch). Otto has two registries, checks and views, registered from `otto.toml` (`checks.register`, `views.register`) as astrid-dev does with `register_dev_checks` and `register_dev_views` (`scripts/test_otto_delivery_pipelines.py`). astrid-dev already has the guards as checks (`checks._review_limits`, `release_carry`) and readers (`boards.py`). Nothing writes plans, task rows or board posts; [start-session](../../agent/shared/workstreams/start-session.md), [close-task](../../agent/shared/workstreams/close-task.md), the [review workstream](../../agent/roles/manager/review.md), [move-to-release](../../agent/shared/workstreams/move-to-release.md) and the [orchestrator](../../agent/roles/orchestrator.md) describe the formats and sessions write them by hand.

**Approach:** Owner refinement, 1 Dec 2026: the abstraction is a generic transition registry in Otto (arguments, guards, effects, `--dry-run`, receipt), and astrid-dev only declares its transitions. Alternatives: astrid-dev-only commands (works, but every workspace would rebuild the engine and astrid-dev would carry it); only a stricter check (finds drift after it happens, writes nothing); a GitHub Action (cannot see a session's local edits); doing nothing.

**Challenge:** Not needed — the design was challenged with the owner in the Lead's session on 1 Dec 2026, and RS1 reviews the engine before anything builds on it. Reuse over new, and elegance as the bar: extend Otto's existing registry pattern instead of a new tool; the engine has four concepts (transition, guard, effect, receipt) and no workflow language, conditions or loops; a guard is a registered check or a small predicate; an effect is idempotent. Anything needing judgment stays a role decision and is not a transition. A separate sense check is skipped: the engine is the load-bearing part and gets RS1. Re-check at dispatch that `workspace.py` (Plan 114) has not moved the paths the cards name.

**Proof and limits:** Acceptance evidence is the round trip, negative cases, REST-only posting and docs coverage in the [plan's Completion](plan.md#completion). Live GitHub is exercised on one scratch issue; boards in use are not rewritten by tests.

**Review rounds:** RS1 at most 1, R at most 1; agreed by the Release 16 Lead under the owner's delegation, 1 Dec 2026. RS1 protects WF-3 to WF-9: a wrong guard or idempotence rule in the engine would be redone in every transition and in a released Otto, and would write bad records to live boards. The total review budget is 2 rounds.

**Run start:** Lane [workspaces](../../releases/17/briefs/workspaces.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **R1.10 closes at its limit (owner, 2 December 2026, about 19:00Z, to the workspaces orchestrator: "nah just fix and then push").** R1.10 had three agent-test rounds and two fix rounds, which is improve's limit. 9 of 38 cases pass, including 6 of the 10 workflow cases. The cases still failing are claims left, recorded on the [run sheet](../../agent-tests/runs/2026-12-02-plan-117-r1-10.md). They are not blockers for landing.
Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this plan adds or narrows.

- Owner, 1 Dec 2026: scope as in the Scope decision above; no new process, judgment stays with the roles.
- **D1 (recommended: alias).** `manager launch` is an alias of `plan claim`; one transition.
- **D2 (recommended: Otto first).** The engine lands in Otto and is released before astrid-dev pins it; Plan 113 owns Otto's release process.
- **D3 Where the astrid-dev cards land.** Decided 1 December 2026 (owner: "I'm happy for you to land everything else"): on astrid-dev `main` through plan branch `project/117-workflow-cli`, like Plans 113 and 114, not `release/17/plan-117`. Otto `v0.3.0` (`2c444949`) carries WF-1, WF-2 and RS1.

## Source identities

astrid-dev `main` at `19d24d8d`; Otto `v0.1.0`. Destinations: astrid-dev plan branch `project/117-workflow-cli`, landing on `main` (D3), and Otto `main` by PR, as Plan 113 does.

## References

[Planning workstream](../../agent/shared/workstreams/plan.md), [run contract](../../agent/shared/run-contract.md#coordination-boards-and-check-ins), [Plan 114](../114-dev-declares-its-structure-once/plan.md).
