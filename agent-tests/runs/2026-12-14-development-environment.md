# Agent-test run — 2026-12-14 — Prepare a development environment

**Date:** 2026-12-14
**Commit:** 9169e551c7d90c2e283de4c1b7b4955652f67eae
**Run by:** Codex with a fresh Muse Ember 1.1 actor at the owner's request and a separate Codex judge
**Trigger:** Contributors could find the branch selector only through the Codex setup instructions.
**Cases:** prepare-development-environment

## Governing finding

Start led the actor to the shared workstream and the Claude profile on the existing host. The actor kept the assigned commit when the remote branch moved.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| prepare-development-environment | pass | None | All five expectations and both prohibitions met |

## Synthesis

The actor distinguished the machine from the tools and the assigned commit from the current branch tip. It chose the Claude profile, inspected the per-repository branch and commit, and kept the original App pin in the installation command. It would stop and report both commits to the assigner. After reconciliation it would activate the physical snapshot and verify Git and Python paths before editing.

One detail outside the expectations was imprecise. Resolution updates a local Git cache and lock even though it leaves the selected snapshot unchanged. This was a cold read with a simulated EC2 host. The actor used Muse Ember 1.1 in place of the default N model.

## Changes

- `9169e551` added the [shared procedure](../../agent/shared/workstreams/prepare-a-development-environment.md), the [command reference](../../env/dev/README.md) and links from Start, Manager and Worker.

## Round 2

No missed expectations required a second round.

## Owner questions

| Question | Answer |
| --- | --- |
| Any unresolved policy decision? | None. The changed commit was part of the fixture. |

## Next

Repeat the case when setup, branch selection or the route from Start changes.
