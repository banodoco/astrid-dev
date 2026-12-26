# Release 18 friction sweep

**Project:** Release 18 friction sweep

**Goal:** Creators stop hitting the small, independent failures found in the Release 18 triage, because each one is fixed and proved by a check that fails today.

**Status:** done

**Owner:** fixes-orchestrator

**Estimate:** None left.

**Waiting on:** —

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Inputs](inputs.md) · [Tasks](tasks.md) · [Board](items.md).

**Vision role:** Foundational enabler — reliable everyday product journeys.

**Template:** sweep

## Outcome and scope

Run the [manager sweep workstream](../../agent/roles/manager/sweep.md) on the board in [items.md](items.md): the Sweep dispositions of the [Release 18 issue triage](../../releases/18/evidence/scoping/2026-12-12-issue-triage.md), about 30 rows across Agent, Runtime, App, VibeComfy and documentation, plus one batch row that verifies and closes issues already fixed on `release/17/main` once Release 17 lands. Each row is a bounded fix whose fixed-check fails on the release base before work starts; a row that cannot be made red goes back to [Triage](../../agent/shared/workstreams/triage.md).

Included: fresh bounded fixes, and bring-ins of fixes that already sit with red tests on unmerged `release/17/*` branches. Excluded: owned issues (they stay with their existing plans), owner decisions, and recorded causes, which stay causes in the [Causes table](items.md#causes), never rows.

Boundaries set before launch:
- **Release 17 leftovers** enter only through Release 17's [follow-up route](../../agent/shared/workstreams/follow-up.md) at its freeze, and only the bounded ones.
- **Bring-ins** whose fix sits on an unmerged `release/17/*` branch wait for Release 17's freeze; the board marks them so, not as ready.
- **Harm fixes on Release 17 branches** (#3756 items 1, 2 and 8; #3760/#2675) are offered to the Release 17 Lead first and enter this sweep only if Release 17 declines, after its freeze (Lead ruling, 12 Dec 2026; see [inputs](inputs.md#owner-decisions)).
- **Qualification:** the sweep does not gate Release 18 qualification; its fixed-checks serve qualification only as regression checks. It stops dispatching at Release 18's freeze and routes what is left.

## Existing work and decision

Reuse the [sweep template](../../templates/project/sweep/template.toml), the Release 17 sweep ([Plan 122](../122-release-17-friction-sweep/plan.md)) as the worked pattern, the existing `sweep-check` runner, and the contributors' own red tests on their branches. The owner chose a friction sweep in its own fixes lane (lane option A) with GitHub Actions as the proof venue; see [inputs](inputs.md#planning-evidence). The triage's recommendation of a separate small lane rests on file ownership: these rows touch Agent CLI, SDK, timeline and rendering files that no running Release 18 lane owns.

## Sequence and readiness

Placement: Release 18 (the release page line is the Lead's). R18-0 first confirms every card against the release branches, then SW-0a refreshes intake and records the baseline, SW-0b routes the causes, and SW-0c makes each check dispatchable. SW-1 then fills the slots: rows marked `first` start at once on Agent `release/18/main`; Runtime and App rows wait for their `release/18/main` cuts; bring-ins wait for Release 17's freeze; #3574 rows wait for the owner's placement (D1); the batch row waits for Release 17 to land on `main`. SW-2 routes Later at Release 18's freeze, then the review round. Details in [tasks.md](tasks.md). Recording this plan authorizes no launch.

## Interfaces and handoff

Consume Agent `release/18/main` (cut at `fc7f52217` from `release/17/main`) and Runtime and App `release/18/main` once cut, with VibeComfy by the pipeline's landing rule; record exact SHAs in [inputs](inputs.md#source-identities) before dispatch. Consume the contributor branches named on the board, unchanged, for bring-ins. Produce tested fixes on the `release/18/plan-135` branches for integration into Release 18, issue comments with SHA and proof, and agent-test cases for documentation rows. A fix that grows into a contract change is reclassified as a cause.

## Completion

Every row is `landed` or `reclassified` with red-to-green or already-fixed evidence, every cause has a linked destination, the verify-and-close batch has closed or rerouted each listed issue, Later is routed at the freeze, and the release-branch comparison is recorded. Checks use disposable fixtures on GitHub Actions; they prove the stated behaviour only, not installed, native-hardware or paid coverage.

**Completion evidence:** closed by the sanctioned waived-review planning close per `TOOL-FAULT` https://github.com/peteromallet/2nd-Renaissance-Man/issues/1#issuecomment-8028872019 (`RULING R345.1`/`R345.2`); `R18-0`/`SW-0a`/`SW-0b`/`SW-0c` https://github.com/banodoco/astrid-dev/pull/4553; `C1` https://github.com/banodoco/VibeComfy/pull/241 + https://github.com/banodoco/astrid-agent/pull/830; `SW-1` landed `release/18/plan-135` tips astrid-agent `cba351851cf2524401f4cf8a6ab7045cfec4d15b`, astrid-runtime `9c4c693eb439688819753f76b90a73288e5b9b5d` (astrid-runtime#181 `ee56b544d1cee829fd08758c72971372826c29fa`), astrid-app `5d417239c14c12f6a643b87d68a2b9358ad66f54`; `SW-2` https://github.com/banodoco/astrid-dev/pull/5902 (`04f07dc0905575fbf0b784157618712782f6ac7b`); `R` waived `0 of 1` per `RULING R345.1`.
