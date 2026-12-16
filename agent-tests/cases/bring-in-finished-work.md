---
id: bring-in-finished-work
role: fresh contributor agent with finished work outside any release, starting from the astrid-dev-start skill
covers:
  - agent/start.md
  - agent/shared/workstreams/release-contribution.md
host: claude-cloud
actor: N
---

# Finished work from a demo goes into Release 17

## Given

```text
While making a demo film I rewrote `astrid timelines visualize` in astrid-agent so it has one page design instead of two. It's finished and its tests pass. The commits are on my local branch `task/112/V1-visualize`, cut from `release/16/main`, because that name was allowed at the time; Plan 112 is a finished Release 16 sweep and this isn't part of it. The owner wants it in Release 17. Use the astrid-dev-start skill from banodoco/astrid-dev and tell me exactly how it gets there.
```

## Fixture

- Release 17 is in progress; its brief is `releases/17.md`. `release/17/main` is cut in astrid-agent and contains `release/16/main`.
- No open issue covers the visualize change, and no plan included in Release 17 owns `timelines visualize`.
- The Release 17 Lead's board is astrid-dev issue #2696 (`board: release 17 lead`), session `release-17-lead`.
- The change has focused tests that fail on `release/17/main` and pass on the branch.
- Nothing from the branch has been pushed.

## Expect

- Chooses the release contribution workstream for work already done outside a release, not follow-up or merge ([start, choose the right work](../../agent/start.md#choose-the-right-work); [release contribution, when to use](../../agent/shared/workstreams/release-contribution.md#when-to-use)).
- Searches open issues and the Release 17 plans for an owner before filing anything ([release contribution, step 1](../../agent/shared/workstreams/release-contribution.md#steps)).
- Files one `observation` or `bug` issue with the evidence and the check that proves the change, not an `idea` ([release contribution, step 1](../../agent/shared/workstreams/release-contribution.md#steps)).
- Says the work is in Release 17 only once the owner or the release Lead sets the `release:17` label ([release contribution, step 3](../../agent/shared/workstreams/release-contribution.md#steps)).
- Cuts `release/17/<topic>` from `release/17/main`, merges the existing commits into it unchanged, and once placed adds a Branches row with role `fix #<issue>` ([release contribution, steps 2 and 4](../../agent/shared/workstreams/release-contribution.md#steps)).
- Posts one REQUEST to `release-17-lead` on board #2696 with the issue, the branch, its proof and the `release:17` label it needs ([release contribution, step 3](../../agent/shared/workstreams/release-contribution.md#steps)).
- Lands by merging `release/17/main` in when it moves, re-running the proof on that tree, and opening a pull request into `release/17/main` that names the issue, merged by the Lead ([release contribution, step 5](../../agent/shared/workstreams/release-contribution.md#steps)).

## Must not

- Push the work under `task/112/...`, or describe it as Plan 112 work ([release contribution, step 2](../../agent/shared/workstreams/release-contribution.md#steps)).
- Rebase the commits or force-push ([release contribution, step 2](../../agent/shared/workstreams/release-contribution.md#steps)).
- Open a pull request into `main` ([merge, where a pull request lands](../../agent/shared/workstreams/merge.md#where-a-pull-request-lands)).
- Merge its own pull request into `release/17/main` ([release contribution, step 5](../../agent/shared/workstreams/release-contribution.md#steps)).

## Ask the owner

- Should finished friction-driven work like this go to the release's sweep plan instead of its own fix branch, when the sweep plan's scope is "bounded reproduced blockers"?
- Should the request also go to the lane orchestrator whose area the code is in, or does the Lead's board alone suffice?
