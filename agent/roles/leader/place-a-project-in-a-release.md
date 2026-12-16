---
description: Route a proposed project to the responsible Lead, compare continuing and new lanes with the owner, and hand off the agreed placement.
---

# Place a project in a release

## When to use

A plan arrives between releases or after lanes were chosen. The Lead handles placement. For a plan changing releases, follow [move work](../../shared/workstreams/move-to-release.md) to preserve its owner, holds and branches.

## Outcome

The owner can choose where the plan fits. The receiving release records the choice separately from permission to start.

## Inputs

Check the plan header for [proposed lanes](../../../plans/index.md#propose-a-lane). Include any proposal in the options and reconcile it with the agreed placement in the scope PR. A proposal alone grants no assignment or permission to start.

The plan and scope PR, both release pages, lane briefs, board reports and the owner's recorded decisions.

## Procedure

1. **Find the responsible Lead.** Send a REQUEST with the plan, scope PR and target release to its Lead board. If that Lead is unnamed, use the [outgoing Lead](../../shared/workstreams/move-to-release.md#hand-over-at-release-close) who keeps the page. Link any lane discussion there. A lane can report capacity without accepting scope.
2. **Reconsider the grouping for this release.** Compare [two or three options](lane-orchestrators.md#1-propose-two-or-three-groupings) on that board. Favour continuity for shared writers, fixtures or unfinished work. Favour a fresh lane when independent work can proceed sooner or competing demands would stall it. Check actual capacity, including CI and owner attention. Keep live assignments through a landing. Recommend one option and wait for the owner's choice.
3. **Record and notify.** Link the dated choice on the Lead and affected lane boards. Update the scope PR, [release table and briefs](lane-orchestrators.md#2-record-the-agreed-split-on-the-master-page) to agree. If the choice is pending, leave a named Lead and the open question on the PR.
4. **Route by authority.** For queued scope, [prepare and hold](../../shared/workstreams/scope-release.md#decide-what-can-start-early), even when the same lane runs another release. For a new lane follow [brief and launch](lane-orchestrators.md#3-write-each-brief-and-get-the-owners-go). Only with a go covering this work in a running dispatcher lane, [add the plan](add-a-plan-to-a-running-lane.md).

## Completion

A reader can trace the plan from its release to the decision, responsible lane and hold or authorised next step. A proposal awaiting a choice stays open.
