# Release 19 friction sweep

**Project:** Release 19 friction sweep

**Goal:** Land bounded, non-gating `$0` CPU-only friction carries routed to Release 19, each proved by a focused check that fails on the release base before the fix and passes on the candidate, stopping cleanly at Release 19's freeze.

**Status:** done

**Owner:** i-08f6c995931bfd254

**Estimate:** About 2–4 engineering days for the initial R18 Minkhole audio residuals (`#5332`/`#1392`, `#5333`) plus bounded future R19 carries; stops cleanly at Release 19 freeze.

**Waiting on:** `fixes-orchestrator` `plan claim 147` (`banodoco/astrid-agent#866` merged `f0e3fa1d`; placed in `fixes` under `R19-FIXES-PLAN-147-PLACEMENT`, `release/19/plan-147` cut at `61b4071438`).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Inputs](inputs.md) · [Tasks](tasks.md) · [Board](items.md).

**Vision role:** Foundational enabler — reliable everyday product journeys.

**Template:** sweep

## Outcome and scope

Run the [manager sweep workstream](../../agent/roles/manager/sweep.md) on the board in [items.md](items.md) for bounded, non-gating `$0` CPU-only friction carries accepted into [Release 19](../../releases/19.md) (owner Option A approval, 22 Dec 2026, [#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)). Initial seeded rows are the two R18 Minkhole audio residuals carried from `#5476`:

- **`I1` (`#5332`, linked `#1392`):** `audio/wav`/`audio/flac` output profile in `rendering.ffmpeg` (`renderer.yaml`) + standalone `--audio-only` timeline excerpt/render verb in `astrid/packs/rendering/pack.yaml` (read-only over timeline, zero R20 writer-seam collision).
- **`I2` (`#5333`):** CLI audio listening/QA verb in `astrid/core/cli/domain_media.py` with default blind non-leading QA prompts paired with objective DSP telemetry.

Excluded: issues already owned by an included Release 19 plan (e.g. `#5289` in Plan 55), Release 20 timeline writer-seam changes (e.g. `#5290`), owner decisions, paid GPU runs, and recorded causes.

Boundaries:
- **Forward-merge prerequisite:** `I1` and `I2` build on R18 `astrid-agent#873` (`37b36680`) and wait until `banodoco/astrid-agent#866` (`release/18/main -> release/19/main`) lands on `release/19/main`.
- **Non-gating & freeze stop:** This sweep does not gate Release 19 qualification; its checks serve only as regression checks. Dispatch stops cleanly at Release 19's freeze and any unfinished rows route out through [follow-up](../../agent/shared/workstreams/follow-up.md).

## Existing work and decision

Reuses the [sweep template](../../templates/project/sweep/template.toml) and the Release 18 sweep ([Plan 135](../135-release-18-friction-sweep/plan.md)) pattern. Authorized by the owner on 22 Dec 2026 ([#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)) alongside creation of the `release:19` label on `banodoco/astrid-dev`.

## Sequence and readiness

Placement: Release 19 (`releases/19.md`). Remains `queued` until `banodoco/astrid-agent#866` lands `#873` on `release/19/main` and the Release 19 Lead assigns a lane/holder. Then `SW-0a` records the post-`#866` baseline, `SW-0c` pins dispatchable red/green checks on `items.md`, `SW-1` executes bounded `$0` CPU-only fixes on `release/19/plan-147`, `SW-2` routes leftovers at freeze, and `R` runs one integrated review round.

## Interfaces and handoff

Consumes `banodoco/astrid-agent` `release/19/main` after `#866` forward-merges `#873` (`37b36680`). Produces tested fixes on `release/19/plan-147` for Lead integration, plus issue comments with SHA and focused proof. Any row that grows into a contract change is reclassified as a cause.

## Completion

Every row is `landed` or `reclassified` with red-to-green evidence on `$0` CPU CI, `Later` is routed cleanly at Release 19's freeze, and the release-branch comparison is recorded. Checks use disposable fixtures on GitHub Actions; no GPU or paid coverage is claimed.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/1078; https://github.com/banodoco/astrid-dev/compare/a25e473d84037ce98c98d5f134fff1a0fcb08192...521cbed74856054fb286c780c126f2ba4d065979
