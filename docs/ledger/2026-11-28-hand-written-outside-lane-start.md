Date: 2026-11-28
Kind: issue
Source: Plan 110 planning session, 28 November 2026 ([session](https://claude.ai/code/session_011EzfVz36HWvaAAYCWA8ow8))
Resolved by: —

Starting a run outside a lane still has no single path, so the planning session hand-wrote the manager's start message and got it wrong. Plan 108 gave lane runs one brief, one template, a structure check and a three-part launch line. A single plan run outside a lane has none of that.

**Two instructions disagree.** `agent/roles/orchestrator.md` "Path 1: start a project" step 3 says to give the manager the plan, release, branches, limits, tests, advisor and route, and to "send all of this in the start message". `agent/shared/workstreams/start-session.md` says the launch line has exactly three parts and everything else belongs in the plan's `Run start` line.

**`Run start` is one prose line with no check.** Its fields are listed in `templates/project/inputs.md`, and more are added elsewhere: the manager route and check-in cadence in `orchestrator.md`, the Codex-manager opt-in in `whole-project.md`. Nothing fails when a field is missing.

**Nothing checks the run can start.** Plan 110's handoff told the manager to cut `release/<N>/plan-110` in astrid-app and poms_packs. astrid-app has release branches only up to `release/16/main`; poms_packs has no `release/*/main`, and the pack lands directly on `main`. The plan was in no release. The plan's recorded source SHAs went stale three times in one evening while the owner pushed to the same paths. Nothing reported any of this before the handoff.

Result: a hand-written brief that repeated the plan, left `Run start` as `Pending` (so the manager's own start check would have refused), and named branches that cannot be cut. Proposed fix: [Plan 111](../../plans/111-outside-lane-run-start/plan.md).
