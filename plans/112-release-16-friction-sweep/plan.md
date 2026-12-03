# Release 16 friction sweep

**Project:** Release 16 friction sweep

**Goal:** The bugs and frictions that make Astrid undependable today are fixed one checkable item at a time, and the ones that are symptoms of deeper causes are named and routed instead of patched.

**Status:** done

**Owner:** the Issue Triage session (sweep manager), watched by the Release 16 Lead

**Estimate:** About 6 engineering days (4 to 9): about 1 to land the frictions already fixed on branches, about 4 for the remaining fix waves, and about 1 for verify-and-close and cause notes. Each cause that becomes a project is estimated there.

**Waiting on:** nothing to start. The Lead's 30 Nov ruling on [#2314](https://github.com/banodoco/astrid-dev/issues/2314): no new items; plan PRs into `release/16/main` (Runtime, then Agent with the lock bump, then App) land by Tue 1 Dec 22:00Z or move to Release 17. Release 16 freezes on 3 December 2026.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-001 — Reliability isn't proven across supported setups](../../vision/gaps/F-001-platform-reliability.md) (primary): these are the failures a person meets on a real run. F-001's route does not name this plan, so there is no `Contributes to closure` line.

**Template:** sweep

## Release 16 closeout

Closed under the [Release 16 Lead ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7393795186): the sweep is complete. Owner-requested bug-fix work continues as Release 17 issues through [Follow-up](../../agent/shared/workstreams/follow-up.md); the existing issue and cause dispositions remain in [items.md](items.md).

## Outcome and scope

This plan is the first [sweep plan](../../agent/shared/glossary.md). Its [board](items.md) lists known fixes. Each fix has a fixed-check that fails on `release/16/main` today and must pass on the integrated branch. The board also lists the clusters that triage judged to be causes rather than fixes.

The board's intake is:
- the open astrid-dev `bug`, `observation`, `usertest` and `release:16` issues on 29 November 2026;
- the 26 frictions recorded while building the *Into the Minkhole* film as a real Release 16 timeline;
- the issues filed from that run (#2293 to #2297).

Included:
- every **Fix** and **Close** item on the board;
- filing one cause note per cause.

Out of scope:
- **Fixing a cause.** Each cause ends at an owner choice: a project, a gap reassessment, or ordinary items released back to this board.
- **Owned items.** These are work another plan's task already covers.
- **Anything needing the owner's private projects, a real GPU or paid services.** These items stay marked until an authorized run.

## Existing work and decision

This plan reuses the issue pipeline, [Iterate](../../agent/shared/workstreams/iterate.md), the release plan-branch route, and the project template seam that [Plan 95](../95-composable-agentic-workspaces/plan.md) carries over from Plan 97.

It adds the third template that seam was designed for: `sweep`, made of `templates/project/sweep/` (its manifest and the `items.md` board). It comes with two workstreams:
- [Triage](../../agent/shared/workstreams/triage.md) builds the board;
- the [sweep workstream](../../agent/roles/manager/sweep.md) runs it as a manager child, beside the live-loop workstream.

The evidence and alternatives are in [inputs](inputs.md#planning-evidence).

## Sequence and readiness

1. **Setup cards** in [tasks](tasks.md):
   - file the missing issues and the cause notes;
   - re-run triage on anything filed since the board was written.
2. **The standing wave task.** Wave 1 verifies the frictions already fixed during the run and merges them onto `release/16/plan-112`, the project branch. Nothing reaches `release/16/main` until the plan PR. Later waves follow the order rule in [items.md](items.md#waves): four items at a time, red first, verified together, landed through the plan branch `release/16/plan-112`.
3. **Causes** proceed in parallel, as discussion. Their outcomes feed back as new items or new plans.

The sweep does not gate Release 16 qualification. Dispatch stops at the freeze, and open items move to Release 17. Recording this plan authorizes nothing ([run contract](../../agent/shared/run-contract.md#scope-source-identity-and-state)). The board's red checks are rerun at dispatch, because `release/16/main` moves.

## Interfaces and handoff

**Consumes:**
- `release/16/main` in astrid-agent, astrid-runtime and astrid-app, at the revisions in [inputs](inputs.md#source-identities);
- the fix branches listed on the board;
- the template seam from Plan 95, when it lands. Until then the `**Template:** sweep` line is a declaration only.

**Produces:**
- fixes landed on `release/16/main` through `release/16/plan-112`, each with a passing fixed-check;
- closed issues that link those checks;
- one cause note per cause;
- a recorded worked example of the sweep template.

## Completion

The plan is complete when every board item is `closed` or `reclassified`, and every cause has a route. Each closed item's issue links its check's red result on the base and green result on the integrated release branch.

The negative cases:
- an item whose check never failed is not counted as a fix;
- a check that was edited to pass makes its item invalid;
- a cluster that keeps bouncing back is a cause, not a series of fixes.
