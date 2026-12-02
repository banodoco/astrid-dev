# Contribution design principles

> **Make good contributions easy, poor decisions difficult, and results independently verifiable—with the least machinery necessary.**

The principles themselves live in Otto: [Otto's design principles](https://github.com/banodoco/otto/blob/main/guidance/principles.md). Every Otto workspace receives them through its pin. This page is astrid-dev's overlay. For each principle it records the failure here that taught it, an astrid-dev example and the astrid-dev check, plus the few rules that apply only to astrid-dev. Cite principles by name; numbers 1–11 are unchanged.

## The principles

1. **One way in.** *Failure:* a manager missed guidance that only links led to ([archive row 1](process-ledger.md)). *Example:* the [agent start document](../agent/start.md)'s "One path" section. *Check:* judgment.
2. **One home per fact.** *Failure:* rules copied into up to five files; five skill conflicts ([findings](../plans/51-astrid-dev-clean-up/inputs.md#prior-art-what-was-verified)). *Example:* `plans/index.md`. *Check:* `generated-views`, `link-anchors`. *astrid-dev rule:* scripts read the workspace's structure from [`scripts/workspace.py`](../scripts/workspace.py), never from literal paths.
3. **Rigor in proportion.** *Failure:* an `N`-route manager could not do taste tasks or review stops ([ledger](ledger/2026-11-11-manager-route.md)). *Example:* [`agent/shared/run-contract.md`](../agent/shared/run-contract.md#routing-and-bindings). *Check:* judgment.
4. **Read before building.** *Failure:* a new runner dropped the old kit's keep-alive, so a restart killed a Codex manager ([ledger](ledger/2026-11-09-codex-keepalive.md)). *Example:* the Prior art line of [`templates/project/inputs.md`](../templates/project/inputs.md). *Check:* `project-planning-evidence`.
5. **One owner, one accountable agent.** *Failure:* nobody answered for Plan 48's run finishing ([ledger](ledger/2026-11-11-nobody-answered-for-the-run.md)). *Example:* [`plans/51-astrid-dev-clean-up/plan.md`](../plans/51-astrid-dev-clean-up/plan.md). *Check:* `catalog-paths` (an active project needs a named owner); the merge convention is judgment.
6. **Evidence for the exact claim.** *Failure:* Release 10 shipped green while `--update` installed nothing on handed-off machines ([archive row 51](process-ledger.md)). *Example:* [`templates/product-pr/review.md`](../templates/product-pr/review.md). *Check:* `completion-assessment`.
7. **Checks see structure; people decide.** *Failure:* a brief from a peer session was taken as authority ([ledger](ledger/2026-11-11-nobody-answered-for-the-run.md)). *Example:* `scripts/checks.py`. *Check:* judgment. *astrid-dev rule:* a manager's own progress PRs are the standing exception to needing the owner's message ([run contract](../agent/shared/run-contract.md#who-answers-for-a-run)).
8. **Subtract before adding.** *Failure:* fifteen skill changes in two days each added a paragraph ([alternatives](../plans/51-astrid-dev-clean-up/inputs.md#alternatives-including-doing-less)). *Example:* `docs/ledger/`. *Check:* judgment. A recorded failure is a [ledger](ledger/README.md) entry or an issue.
9. **One word per thing.** *Failure:* three documents named a plan's parts three ways ([ledger](ledger/2026-11-11-planning-process-friction.md)). *Example:* `scripts/lifecycle.py`, the status words. *Check:* judgment.
10. **State outlives the session.** *Failure:* a run stalled about nine hours when a session-only timer was lost ([archive row 23](process-ledger.md)). *Example:* the Progress column of [`templates/project/tasks.md`](../templates/project/tasks.md). *Check:* judgment. *astrid-dev exception:* model IDs, kept in git-ignored `run.yaml`.
11. **Test instructions like code.** *Failure:* the H3 lane's first launch would have stalled on an unowned baseline and an unwritten manager launch; five levels of dry runs found about 25 such gaps ([ledger](ledger/2026-11-28-agent-path-dry-runs.md)). *Example:* [`agent-tests/cases/`](../agent-tests/cases). *Check:* `agent-tests` (structure); whether a run passes is the judge's and the owner's call.

## Where to apply them

Routing: the [agent start document](../agent/start.md). Runs: the [run contract](../agent/shared/run-contract.md) and product repositories' instructions. GitHub steps, records and bots: the [contribution workflow](../agent/start.md), [project format](project-format.md) and [maintainer setup](../agent/shared/workstreams/improve/contribution-automation.md).
