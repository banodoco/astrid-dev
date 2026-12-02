# Release 17 friction sweep

**Project:** Release 17 friction sweep
**Goal:** Creators encounter fewer avoidable failures in rendering, installation and everyday commands.
**Status:** queued
**Owner:** Unassigned
**Estimate:** TBD
**Waiting on:** Release 16 completion and green lane launch.

**Vision role:** Foundational enabler — reliable everyday product journeys.

## Outcome and scope

Fix the eight bounded issues on [the board](items.md), with each check made red first. Stop dispatch at Release 17 freeze; route unfinished work and close out Later before the plan PR. This sweep does not gate qualification.

## Existing work and decision

Reuse existing product paths and tests, and the earlier partial fixes recorded in [triage](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md). The owner accepted the sweep and routing; see [inputs](inputs.md).

## Sequence and readiness

The lane launch follows Release 16 completion. The manager identifies exact release bases and test commands, makes each check fail first, and runs the standing task in [tasks](tasks.md). The `down` authority question goes to the owner before any such change.

## Interfaces and handoff

Consume the release's pinned Agent, Runtime and App sources; record exact revisions before dispatch. Produce tested fixes and evidence on the corresponding plan branches for integration into Release 17. Reclassify a contract change as a cause.

## Completion

Each item is landed or routed with red-to-green evidence, Later is closed out, and the release-branch comparison is recorded. Tests use disposable fixtures; they do not establish live-install or platform coverage beyond their stated contexts.
