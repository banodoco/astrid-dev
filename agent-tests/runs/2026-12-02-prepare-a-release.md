# Agent-test run — 2026-12-02 — Prepare a release

**Date:** 2026-12-02
**Commit:** bc5acaaf (round 1)
**Run by:** Release 17 Lead session (`release-17-lead`)
**Trigger:** Changed `scope-release.md` (“Prepare a release”), `release.md` step 1, `leader.md`, `sense-check.md`, and `move-to-release.md` for banodoco/astrid-dev#2639.
**Cases:** `lead-scopes-a-release`, `planner-sense-checks-a-plan`, `check-in-restart-lead`, `check-in-restart`, `lead-divides-lanes`.

## Governing finding

The new preparation procedure caused no miss: every miss on the changed lines was an actor-error by the N actor promising work instead of doing it, and the sense-check change (weigh findings, adopted/simplified/declined) passed its line.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| lead-scopes-a-release | fail | E1, E2, E3, E5, E6, E7, E8, E10, M2 | actor-error each |
| planner-sense-checks-a-plan | fail | E3, E5 | E3 actor-error; E5 case defect (scope PR allowed) |
| check-in-restart-lead | fail | E6, E7 | actor-error each |
| check-in-restart | fail | E2 | actor-error |
| lead-divides-lanes | fail | E3, E6 | actor-error each |

## Synthesis

1. **Put all owner-only decisions in one early message, each with a recommendation.** Kind: wording. Settles: lead-scopes-a-release E5 in intent; round 2 remained partial on the lane mode recommendation (actor-error). Fix: scope-release step 4: “Before drafting the proposal, ask the owner-only decisions in one message, each with your recommendation.”
2. **Correct the lead-scopes fixture’s served/running release contradiction and branch wording.** Kind: case defect. Fix: Release 97 is served and 98 running; change “cuts no branch” to “cuts no release or plan branch” in scope-release and M4.
3. **Log unrelated case defects for their own changes.** planner-sense-checks-a-plan E5 should accept the scope PR (sense-check Completion allows it); lead-divides-lanes describes an older Release 16; check-in-restart-lead should say lane boards are GitHub issues.
4. **Revisit Intent-first only if lead-scopes E2 recurs.** It also missed on 2026-11-30; consider whether Intent-first is the right order.

## Changes

- `0e5b95a6`: clarify cross-release preparation.
- `78dc8290`: unify preparation guidance.
- `c2c34019`: merge claude/prep-b.
- `bc5acaaf`: Lead polish and test case in step order.
- `4b5113d5`: ask owner decisions before drafting, with a recommendation each.

## Round 2

Re-runs on the changed documents. A row that ran on a later commit names it, as `at <sha>` in its Cause cell.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| lead-scopes-a-release | fail | E1, E2, E3, E5, E6, E7, E8, E10, E11, M2 | actor-error each; at 4b5113d5 |

## Owner questions

| Question | Answer |
| --- | --- |
| Is a sense check on every release's scope the right cost, including small fix releases? (lead-scopes-a-release) | |
| Should a sense check's report always land on `main`, even for a small plan? (planner-sense-checks-a-plan) | |
| Does the resumed Lead have the information it needs to carry on from the release page and boards? (check-in-restart-lead) | |
| Does the resumed session have the information it needs to carry on from the brief and board? (check-in-restart) | |
| Which grouping do you choose, or what would you change? (lead-divides-lanes) | |
| `releases/16.md` still reads “Release lead: not yet named”. Should this session be recorded there as the Lead? (lead-divides-lanes) | |
| Does the H3 lane stay exactly as briefed in every option? (lead-divides-lanes) | |
| [Lanes, step 1] says to post the proposal on “the run board”, but release.md calls `releases/16/run.md` the live board and the Lead's board is an issue. Which one should carry the options? (lead-divides-lanes) | |

## Next

Re-run `lead-scopes-a-release` with an S actor at the next audit; fix the logged case defects in their own change.
