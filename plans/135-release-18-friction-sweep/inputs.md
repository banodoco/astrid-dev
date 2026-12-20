# Inputs — Release 18 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Board](items.md)

## Planning evidence

**Scope decision:** Accepted — a formal friction sweep for Release 18 in its own fixes lane (lane option A), from the Sweep dispositions of the [Release 18 issue triage](../../releases/18/evidence/scoping/2026-12-12-issue-triage.md); the rows are evidence to recheck at R18-0, not a verdict (owner, 12 Dec 2026, [session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).

**Prior art:** [Plan 122](../122-release-17-friction-sweep/plan.md) ran the same [sweep template](../../templates/project/sweep/template.toml) under the [manager sweep procedure](../../agent/roles/manager/sweep.md) and [triage procedure](../../agent/shared/workstreams/triage.md). The [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md) and this release's [triage](../../releases/18/evidence/scoping/2026-12-12-issue-triage.md) record the inventory; the latter read product `release/17/main` (Agent `f7efe996f`, Runtime `6887d5ff`, App `bf30631f0`, VibeComfy `e096789c`). About half the rows already have a contributor's red test on an unmerged `release/17/*` branch; reuse those tests and fixtures unchanged.

**Approach:** The fixes lane's orchestrator runs the sweep board itself with rolling slots (four by the sweep default, or fewer if the lane brief says so), one worker per item on the brief's route, each fix an [Iterate](../../agent/shared/workstreams/iterate.md) task on its own `task/135/<id>` branch, red first on the release base, escalating N → X → S → high judgment by the [run contract](../../agent/shared/run-contract.md#routing-and-bindings). Bring-ins make the branch's own test red on `release/18/main`, merge the branch's commits unchanged, and prove green. No new product lane, contract change or second implementation of an owned fix.

**Challenge:** Not needed — every row is an independent bounded fix with its own failing check; anything that grows into a contract change, or bounces three times in one cluster, stops and is routed as a cause by the sweep workstream. The triage already separated owned, cause, decide and follow-up issues from the fixable ones, and the Lead's sense check (12 Dec 2026) narrowed the Release 17 harm fixes.

**Proof and limits:** GitHub Actions is the proof venue (owner, 12 Dec 2026). Each row's fixed-check and Kept value are fixed at SW-0c before dispatch, run red on the current plan base, then green on the exact candidate with `python3 scripts/astrid_dev.py sweep-check`; wider comparison against `release/18/main` after about four merges and before the plan PR. The runner covers Agent, App and Dev, not Runtime standalone or VibeComfy: SW-0c records those rows' native red/green route or holds them. No owner projects, real GPU or paid services; such a row is marked `needs-gpu` or `needs-paid` and waits. Unreproduced reports are neither fixed nor closed without proof.

**Review rounds:** At most 1 round on the integrated result, as Plan 122, because the items are independent and a contract change reclassifies as a cause, so no intermediate review stop protects later work. Agreed by the Release 18 Lead under delegation, 13 Dec 2026 ([#4423 comment](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-7674028095)).

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits.

## Owner decisions

Owner, 12 Dec 2026, in session https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV: Release 18 runs a friction sweep in its own 'fixes' lane (lane option A), alongside Plan 30's cut-down; GitHub Actions is the proof venue.

- **Harm fixes on Release 17 branches:** Release 17 retains any shipping-path proof or harm fix, so harm-class rows whose fixes sit on `release/17/*` branches (#3756 items 1, 2 and 8; #3760/#2675) are offered to the Release 17 Lead first and enter this sweep only if Release 17 declines, after its freeze (Lead, 12 Dec 2026, independent sense check).
- **Release 17 leftovers:** enter only through Release 17's follow-up route at its freeze, and only bounded ones; issues whose fix sits on an unmerged `release/17/*` branch are bring-ins that wait for that freeze (triage recommendation, adopted with the scope, 12 Dec 2026).
- **Causes and qualification:** recorded causes stay causes in the [Causes table](items.md#causes), never rows; the sweep does not gate qualification (its rows are regression checks only) and stops dispatching at Release 18's freeze (owner and Lead, 12 Dec 2026).

Open owner questions (not decided):

- **D1 — where the #3574 recast umbrella goes.** [#3574](https://github.com/banodoco/astrid-dev/issues/3574) carries 46 unpicked commits on `release/17/recast-session-fixes` in Agent and Runtime. Options: (a) Release 17 brings it in at its freeze; (b) Release 18 takes it, split so its paid-lifecycle parts (#3572, #3469) go to the paid-lifecycle cause and Plan 94-P and its bounded fixes (#3435, #3471, #3573) to this board; (c) leave it unplaced. Recommendation: (a) for its harm parts (#3467, #3468, #3572), in line with the Lead's harm ruling, and (b) for the bounded rows if Release 17 declines them. Default if unanswered: rows I18–I20 stay waiting and nothing from #3574 enters the board; applies from 12 Dec 2026 until the owner places it.
- **D2 — #3756 item 6, the `.astrid/2` format.** Branch `release/17/astrid-export-plan-media` adds `astrid.timeline/2`, which embeds plan-referenced media and documents. Options: adopt it in Release 18 through the standalone timeline-format lane; defer it to that lane's format work; or drop it. Recommendation: send it to the timeline-format lane, since it changes a file-format contract and is not a sweep fix. Default if unanswered: no sweep row; it stays in [Later](items.md#later); applies from 12 Dec 2026.

Triage Decide items, carried for the owner (no sweep row until decided; default for each: the Lead keeps it on the owner list and the sweep takes no action, from 12 Dec 2026):

- **D3 — #2584 `down` authority** (also #3883, #3299): support `down` with an explicit authority contract, or give an already supported recovery. Recommend the supported recovery, as Plan 122's D1. Row I21 changes only the no-Runtime message meanwhile.
- **D4 — #2811:** feed the Vision roadmap or remove it; the Vision owner's call.
- **D5 — #4280:** Plan 84's scope.
- **D6 — #1396:** a public understanding contract, or none.
- **D7 — #3588:** short media ids, a three-repository contract (branch `media-short-ids` exists); recommend routing it to [Plan 131](../131-media-short-ids-follow-up/plan.md).
- **D8 — #3612:** add a CPU transcription path, or not.
- **D9 — #3833:** executor concurrency against paid idle time; overlaps the paid-lifecycle cause.
- **D10 — #1141:** authorize the 1.001 s expectation, or keep the stricter one.
- **D11 — #590:** Plan 50's scope (Plan 50 is out of Release 18).

Cause groups from the triage synthesis, each with its disposition (detail in the [Causes table](items.md#causes)): (1) unlanded contributor work is a process gap for the Lead's bring-in route, not a product cause; (2) render provenance, (3) Runtime recovery after kill or restart, (4) paid machine lifecycle and (5) element design size each get a cause note in SW-0b and an owner disposition, plus store contention from the triage's Cause table; (6) CLI and SDK message and hint polish is not a cause: it is the board's CLI rows.

## Source identities

At R18-0 and again before SW-1, record each repository's release base SHA, the exact contributor branch and commits for each bring-in, and the exact test inputs. Known now: Agent `release/18/main` `fc7f52217` (cut from `release/17/main`); Runtime and App `release/18/main` not yet cut; triage base as in Prior art. `release/17/minkhole-frictions` (#3760) is not on origin: locate it first. Destination: `release/18/plan-135` in astrid-agent, astrid-runtime and astrid-app, not yet cut; VibeComfy by the [landing rule for repositories without release branches](../../agent/shared/pipeline.md#branches-and-pull-requests); astrid-dev agent-test cases land with the plan PR.

## References

[Release 18 issue triage](../../releases/18/evidence/scoping/2026-12-12-issue-triage.md), [Release 18 page](../../releases/18.md) and [Plan 122](../122-release-17-friction-sweep/plan.md).

## Referral — Minkhole R18 battle-test (20 Dec 2026)

Conditional intake from the [battle-test evidence](../../releases/18/evidence/minkhole-battle-test-2026-12-20.md): [astrid-dev#5285](https://github.com/banodoco/astrid-dev/issues/5285) (`F4`), [#5286](https://github.com/banodoco/astrid-dev/issues/5286) (`F7`) and [#5287](https://github.com/banodoco/astrid-dev/issues/5287) (`F13/B10`) are bounded, self-contained defects with no contract change, no plan ownership and no paid proof. Each enters **only** after triage/manager acceptance and an independent **red-first → green** regression recorded on GitHub-hosted runners. Check Plan 32/133 generation ownership first and route owned work to its manager; a contract change is routed as a `Cause`.

Separately, the three mergeable product fixes [astrid-dev#5282](https://github.com/banodoco/astrid-dev/issues/5282) (`F2`), [#5283](https://github.com/banodoco/astrid-dev/issues/5283) (`F11/B8`) and [#5284](https://github.com/banodoco/astrid-dev/issues/5284) (`F15a`) — together with the bootstrap [#5288](https://github.com/banodoco/astrid-dev/issues/5288) (`F1/F3/F5`) — were submitted through the [release-contribution workflow](../../agent/shared/workstreams/release-contribution.md) as **one** REQUEST on the Release 18 Lead board [#4341](https://github.com/banodoco/astrid-dev/issues/4341) for placement. `astrid-dev#768` is already landed here (`A768`) and is not reopened.
