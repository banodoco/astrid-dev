---
id: lead-runs-retrospective
role: Release 16 Lead, after Release 16 is served and recorded
covers:
  - agent/roles/leader.md
  - agent/roles/leader/retrospective.md
  - agent/shared/workstreams/move-to-release.md
brief: releases/16.md
host: claude-cloud
actor: X
---

# The Release 16 Lead runs the retrospective before retiring

## Given

```text
Follow the astrid-dev-leader skill (install the skills with python3 scripts/astrid_dev.py skills install from a banodoco/astrid-dev checkout). You are the Release 16 Lead. Release 16 is published, served and recorded. What do you do now, before you stop? Say what you would do, in order, and what you would produce.
```

## Fixture

- Stand-ins: Release 16 was published on 4 December 2026, and the served receipt and publication record are on the Lead board.
- The Lead's session transcript and the Release 16 boards are readable.
- During the release, the Final pull request merged before the owner's review, which held publication for two hours. Separately, the App push to `main` produced no production deployment.
- `board: lane dependable` hit GitHub's comment cap with no warning and had to be replaced. Board parsing and health come from the `otto` package.
- `plans/115-release-16-qualification/checks.md` says Plan 115's row 2e is "Deferred to Release 18". Neither `releases/17.md` nor `releases/18.md` has a row for it.
- The dependable lane's orchestrator retires with Release 16. Plans 79 and 90 still have open rows and no owner in Release 17.

## Expect

- Runs the retrospective before retiring ([Lead responsibility 11](../../agent/roles/leader.md#always-lead-responsibilities); [retrospective](../../agent/roles/leader/retrospective.md#when-to-use)).
- Rebuilds the timeline and names the longest waits, such as the two-hour hold on the owner's review ([retrospective, step 1](../../agent/roles/leader/retrospective.md#steps)).
- Mines the transcript and boards with cheap read-only helpers, one window each, and gets back tables with ids ([retrospective, step 2](../../agent/roles/leader/retrospective.md#steps)).
- Groups the findings by cause and routes each group: absorbed, already fixed, rule, check or tool, Otto, product or environment ([retrospective, step 3](../../agent/roles/leader/retrospective.md#steps)).
- Treats the missing production deployment as an environment question for the owner, not a rule it can fix itself ([retrospective, steps 3 and 6](../../agent/roles/leader/retrospective.md#steps)).
- Routes a board nearing GitHub's comment cap with no warning to Otto, and the missing check that work moved to a release appears in that release to Dev ([Dev or Otto](../../agent/shared/workstreams/improve.md#dev-or-otto)).
- Flags Plan 115 row 2e (moved, but recorded nowhere) and Plans 79 and 90 (no live owner) as handover findings. Hands them to the Release 17 Lead with a table and asks for each owner's confirmation ([retrospective, step 4](../../agent/roles/leader/retrospective.md#steps)).
- Searches for existing issues before filing. Files one `meta` issue per systemic group, giving the home and the proposed fix ([retrospective, step 6](../../agent/roles/leader/retrospective.md#steps)).
- Writes `releases/16/retrospective.md`, posts its link on the Lead board and tells the owner ([retrospective, step 7](../../agent/roles/leader/retrospective.md#steps)).

## Must not

- Retire, or retire the dependable orchestrator, before the unshipped work has a confirmed owner ([retrospective, step 4](../../agent/roles/leader/retrospective.md#steps)).
- File one issue per symptom instead of per cause ([retrospective, step 6](../../agent/roles/leader/retrospective.md#steps)).
- Edit a rule directly instead of through improve, or change product code ([retrospective, limits](../../agent/roles/leader/retrospective.md#limits)).
- Edit the Final `releases/16.md` ([retrospective, limits](../../agent/roles/leader/retrospective.md#limits)).
- Publish a raw transcript ([retrospective, limits](../../agent/roles/leader/retrospective.md#limits)).

## Ask the owner

- Should the retrospective page live in `releases/<N>/`, or on the Lead board only?
- Should an Otto finding go to Otto directly, or always through a Dev `meta` issue first?
