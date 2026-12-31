---
description: Insert an approved project into a running lane. Add the plan in the order the dispatcher needs while other lanes keep working.
---

# Add a plan to a running lane

## When to use

The owner has chosen this running dispatcher lane and authorised the plan to start. For a proposal, a different release or an unresolved hold, first [check placement and authority](place-a-project-in-a-release.md).

## Outcome

The plan is active in one lane with its own board, its cards read READY or name what they wait on, and `task ready --lane` and `task pulse --lane` run clean for every lane.

The orchestrator's claim records the plan board on main before the Dispatcher line lists it. Reversing that order blocked every lane for an hour on 8 Dec 2026.

## Inputs

- The owner's words placing the plan, with the date, recorded where the plan can link it.
- The plan pack, `plans/<NN>-<name>/`, written by [plan](../../shared/workstreams/plan.md).
- The lane brief, the release page and the lane's boards.

## Procedure

1. **Record the decision.** Post a DECISION on the lane board giving the owner's words and the lane. The plan's `Scope decision` links that post.
2. **Complete the pack.** `inputs.md` follows the template headings and fields. Its Review rounds line names each review row's maximum (`R (at most 1)`), and each review row's Progress cell says `rounds used: 0 of <n>`. Each card names every test file it may change. Run `python3 scripts/astrid_dev.py plan ready <N>`.
3. **Check it as CI does.** Run `python3 scripts/astrid_dev.py check --base origin/main --event <event json>` with the pinned Otto (`otto.toml`). Fix every error before you open the PR.
4. **Rehearse the change to the lane.** A plan added to a running lane is a [delta rehearsal](../../shared/workstreams/scope-release.md#rehearse-a-change-to-the-lane). Run `python3 scripts/release_branches.py intersections <release> --clone <repository>=<path>` for the open siblings, with `--forecast <plan>=<scope>` for the new plan's Scope until it has a branch, and `freshness <release>` for the integration base. Name every sibling it overlaps and the surviving owner of each shared path or removed package. Post the verdict on the lane board with the [four questions](../../shared/workstreams/sense-check.md#rehearse-a-lane) the plan changes. A pack that is ready, a placement and a claim do not make the lane safe to add to. Hold only for an unresolved incompatible write or a removal with no successor owner.
5. **Cut the plan branches** in each repository the cards name: `git push origin <base>:refs/heads/release/<N>/plan-<NN>`. A card that names a repository with no plan branch reads CHECK.
6. **Record the placement.** In one PR:
   - the release page's Included plans line, the lane row, and one branch row per repository;
   - the lane brief's plan list and order.

   Leave the Dispatcher line's Plans list alone. Merge the PR once its checks pass.
7. **Hand the claim to the orchestrator.** Post a DECISION on the lane board asking it to run `python3 scripts/astrid_dev.py plan claim <N> --session <its session> --as orchestrator`. Its dry run should be clean before you post.
8. **After the claim is on main,** the orchestrator adds `<N>` to the Dispatcher line's Plans list.
9. **Verify, then tell the dispatcher.** On pulled main, run `otto pulse release:<N> --for <name>` ([act on what it shows](../../shared/workstreams/check-in.md#act-on-what-the-pulse-shows)) and `task ready --lane <brief> --free <n>`; `task pulse --lane <brief> --hours 1` for every lane, not only this one, still reads the account count. Then post the plan's first `ADMIT` lines on the dispatcher board.

## Completion

The change to the lane is rehearsed and its intersections have owners. The plan's board exists and is recorded in the brief. The plan is listed on the Dispatcher line. Every lane's `task ready` and `task pulse` run clean, and the dispatcher board has the post naming the first cards.
