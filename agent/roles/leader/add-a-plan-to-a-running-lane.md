---
description: Add a plan to a lane that is already running, in the order the lane tools need, so the plan's first cards start at the next deployer tick and no other lane stops.
---

# Add a plan to a running lane

## When to use

The owner asks for a plan to join a release whose lanes are running, or lifts a hold on a plan already in one. The Lead runs it, and hands the claim to the lane's orchestrator. A release that has not started its lanes uses [prepare a release](../../shared/workstreams/scope-release.md) instead.

## Outcome

The plan is active in one lane with its own board, its cards read READY or name what they wait on, and `task ready --lane` and `task pulse --lane` run clean for every lane.

Two ideas cover the cases the steps don't:
- **A lane only lists a plan once the plan has a board.** The orchestrator's `plan claim` opens the board and records it. The Deployer line lists the plan only after that claim is on main. On 8 Dec 2026, Plan 132 was listed first, and every lane's tools refused for an hour.
- **Check the pack the way CI does.** A plain `check` skips the new-pack checks, so run it against the base. Plan 132's PR failed CI twice on sections the plain check had passed.

## Inputs

- The owner's words placing the plan, with the date, recorded where the plan can link it.
- The plan pack, `plans/<NN>-<name>/`, written by [plan](../../shared/workstreams/plan.md).
- The lane brief, the release page and the lane's boards.

## Procedure

1. **Record the decision.** Post a DECISION on the lane board giving the owner's words and the lane. The plan's `Scope decision` links that post.
2. **Complete the pack.** `inputs.md` follows the template headings and fields. Its Review rounds line names each review row's maximum (`R (at most 1)`), and each review row's Progress cell says `rounds used: 0 of <n>`. Each card names every test file it may change. Run `python3 scripts/astrid_dev.py plan ready <N>`.
3. **Check it as CI does.** Run `python3 scripts/astrid_dev.py check --base origin/main --event <event json>` with the pinned Otto (`otto.toml`). Fix every error before you open the PR.
4. **Cut the plan branches** in each repository the cards name: `git push origin <base>:refs/heads/release/<N>/plan-<NN>`. A card that names a repository with no plan branch reads CHECK.
5. **Record the placement.** In one PR:
   - the release page's Included plans line, the lane row, and one branch row per repository;
   - the lane brief's plan list and order.

   Leave the Deployer line's Plans list alone. Merge the PR once its checks pass.
6. **Hand the claim to the orchestrator.** Post a DECISION on the lane board asking it to run `python3 scripts/astrid_dev.py plan claim <N> --session <its session> --as orchestrator`. Its dry run should be clean before you post.
7. **After the claim is on main,** the orchestrator adds `<N>` to the Deployer line's Plans list.
8. **Verify, then tell the deployer.** On pulled main, run `task ready --lane <brief> --free <n>` and `task pulse --lane <brief> --hours 1` for every lane, not only this one: the account count reads them all. Then post the plan's first `ADMIT` lines on the deployer board.

## Completion

The plan's board exists and is recorded in the brief. The plan is listed on the Deployer line. Every lane's `task ready` and `task pulse` run clean, and the deployer board has the post naming the first cards.
