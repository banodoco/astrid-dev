---
parent: workspace:astrid-dev:roles/orchestrator/lane-orchestrator
description: Supervise plan managers. Check a silent manager’s last post and branch, route independent work and recover stalled sessions without duplicating writers.
---

# Supervise and check in on an orchestrated run

## When to use

At the authorized orchestrator check-in cadence, on resume, or when the run reaches its end condition.

## Outcome

The run has moved where possible, progress and liveness are grounded in evidence, and unresolved decisions have a named owner.

## Inputs

The lane brief or Run start, current boards, task progress, release records, previous check-in and authorized cadence.

## Procedure

**Start with the pulse.** Run `otto pulse lane:<id> --for <name>` — then [act on what the pulse shows](../../shared/workstreams/check-in.md#act-on-what-the-pulse-shows). **Manager evidence.** Use the [board and card tools](../../shared/workstreams/check-in.md#choose-the-evidence). Read the manager’s last STATUS, plan-board starts and acceptances by cursor, then check branches and CI. A missing lane in dispatcher pulse says nothing about a manager’s progress.

**Silent manager.** Check [the parent’s liveness rule](../../shared/run-contract.md#coordination-boards-and-check-ins), including branch movement. For a manager only the owner can wake, apply the three-hour fallback to the next independent units at a boundary. Preserve the existing writer until stopped. The manager’s worker-chat recovery procedure applies to a different role.

A finished item with an idle manager and a prepared next item is a stall: send the next action. Check parallelism, merges and ticks against the plans' `tasks.md`.

The Lead retains release-wide review and issue intake.

Ask the owner to speed the cadence up (30 minutes is the usual step) while cards wait on your merge or a manager's relay. Without a verified scheduler or resume path, poll in the foreground while active and tell the owner when a manual nudge is needed ([what works](codex-cloud-sessions.md#what-works-and-what-does-not)). Re-arm a hosted Codex manager's separate [keep-alive](../../shared/workstreams/codex-in-claude-cloud.md#use-codex-from-claude-cloud); follow any shorter hosting cadence in the brief.

Each check-in compares the run with the previous check-in. To gather the facts (logs, CI runs, the manager's recent events), send N helpers; keep the judgment yourself.
- **Liveness (every check-in):** if the manager is idle while work is in flight, wake it with one next action.
- **Strategy:** compare authored decisions in [`strategy.md`](../../../strategy.md) with catalog priority ([`plans/priority.md`](../../../plans/priority.md)); report a substantive mismatch to the owner. Do not edit decisions yourself ([hierarchy](../../../docs/contribution-workflow.md#review-the-strategy)).
- **Issues:** triage the issues opened or updated since the last check-in under the [issue rules](../../../docs/contribution-workflow.md#issues). Pull each active release’s issue list with `python3 scripts/release_issues.py <N>`.
- **Progress record (every check-in):** `tasks.md` must match reality (merged PRs ticked, open and blocked tasks showing their state; [the manager's rule](../manager.md#the-answer)). Also reconcile the canonical plan status and owner with authorized work and the Lead's [release reconciliation](../../shared/workstreams/release.md#reconcile-plan-status) findings. If a record lags, the nudge is to bring it up to date and verify its merge on main. Report progress from it, not from memory.
- **Moving:** tasks finished or candidates landed since last time. **Stuck:** the same failure twice, the same open question, or idle agents. **Blocked:** waiting on a person, an event or a dependency, and for how long.
- **Drifting:** work outside its scope, or undoing a recorded decision. **Wasteful:** reruns with nothing changed, or a costlier route than the task needs.
- **Parallelism:** ready independent work left idle, or a dependency that could be unblocked. Give the manager the goal; it chooses and supervises its workers.

For each manager or cross-track blocker, take the next useful action:
- **On track:** note one line; send the manager nothing.
- **Needs a nudge:** send the manager one next action to unblock or improve the run.
- **Needs the owner:** bring one decision with your recommendation.

**Improve astrid-dev as you go.** Record friction in astrid-dev as a [`meta` issue](../../../docs/contribution-workflow.md#issues); fix small ones in the same check-in by the [improve skill](../../shared/workstreams/improve.md).

After three check-ins in a row with nothing to report, you may recommend a slower cadence; keep the agreed one until the owner changes it or its end condition is met. A check-in may nudge a manager to continue already authorized work through a verified resume mechanism.

### Close the run

**Cancel your check-in when the project is done,** by the run contract's [waking rule](../../shared/run-contract.md#coordination-boards-and-check-ins). A project is done when its completion PR merges.

## Completion

Each manager has the next useful action or explicit blocker; status and decisions are recorded, and the scheduler stops when the authorized end condition is met.
