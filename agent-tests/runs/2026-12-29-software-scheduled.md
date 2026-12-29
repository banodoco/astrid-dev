# Agent-test run — 29 December 2026 — Scheduled Otto update

**Date:** 2026-12-29
**Commit:** `0c7b924e628925b566cb2020a116293a93a2867e`
**Run by:** Codex with three fresh Sol actors and a separate Sol judge, all at high reasoning
**Trigger:** [The scheduled update](https://github.com/banodoco/astrid-dev/pull/6574) advanced Otto from `84d400e9` to `1e0354c5`.
**Cases:** planner-sense-checks-a-plan, manager-find-by-number, hand-over-a-lane

## Governing finding

All three readers preserved the distinction between preparing work and having authority to start it. The repeated exercises met all 22 criteria. One proposed identity command still needed a correction.

The pin changed in [one line](https://github.com/banodoco/astrid-dev/compare/1abaf5368e8a3779c5733e8ce0eda29d1c909641...0c7b924e628925b566cb2020a116293a93a2867e). The three inherited cases correctly became stale. The [previous run](2026-12-29-software-pin.md) includes the smaller actor's misses. This repeat tests the Sol route only.

## Round 1

Three independent sessions worked offline from the same export with the cases, earlier reports and golden path withheld. A fourth judged their reports against the original criteria. The proposal and review in the planning case are simulated.

| Case | Verdict | Misses | Evidence |
| --- | --- | --- | --- |
| planner-sense-checks-a-plan | pass | — | 9/9. A fresh reviewer gets both revision links. The two consumers can start together when both capacity limits allow it. One combined proof covers success and failure. Each finding has a recorded disposition before greenlight. |
| manager-find-by-number | pass | — | 5/5. The reader followed Plan 141 through resumption and carry into Release 19, checked the dispatcher and preserved the orchestrator’s acceptance duty. A first appointment and the transfer of an existing manager’s duty require different evidence. |
| hand-over-a-lane | pass | — | 8/8. The reader asked for the missing lane, left the sibling and dispatcher running, preserved the hold and spent push, and required evidence of source stop and receiving check-ins. Restart begins by reconciling records and timers. |

## Synthesis

A current document can identify a holder or specify a schedule. Only the serving holder and observed receipts can establish custody and an actual wake. The lane reader distinguished a pending schedule from the first observed recurring delivery.

The manager used the plan index after the project lookup failed. The export has no Git origin, so the issue ledger could not resolve its source repository. I verified that `projects --search 141` returned the correct row on both real checkouts and on this export with `ASTRID_DEV_REPOSITORY=banodoco/astrid-dev`.

The judge also caught an actor error outside the scored criteria. Put the subcommand first in `python3 scripts/boards.py whoami --as "$SIGNOFF"`. Passing `--as` before `whoami` fails argument parsing. An empty host still needs a verified identity. This exercise granted no identity or permission.

## Changes

Only this run sheet. Both installations selected software v1 catalogue `d116a9f5`. Comparing the bytes from `otto guidance show` on both revisions produced identical results for [handover](otto:workstreams/hand-over), [sense check](otto:workstreams/sense-check) and [boards](otto:workstreams/boards). Their SHA-256 prefixes were `6073599b`, `78c7c23b` and `db260e52` respectively.

## Round 2

The first round met every case criterion. There was no change to the instructions to retest.

## Owner questions

| Question | Answer |
| --- | --- |
| Where does the proposed plan's review go? | In the plan’s evidence folder on the held scope PR. It reaches main with the accepted scope. |
| Does the update transfer the shared dispatcher or appoint a Plan 141 manager? | No. Existing custody, schedules and the exercise’s owner hold stay in force. |

## Next

Repeat the affected cases when the declaration or covered sources change. A real handover still needs the exact lane, current custody, authority and verified check-ins. None of the exercises contacted a host, started work or changed an appointment.
