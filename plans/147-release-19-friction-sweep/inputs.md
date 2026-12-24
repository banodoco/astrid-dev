# Inputs — Release 19 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Board](items.md)

## Planning evidence

**Scope decision:** Accepted — Owner approved Option A on 22 Dec 2026 ([#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)): authorize a bounded `$0` CPU-only, non-gating Release 19 standing friction-sweep plan stopping cleanly at freeze, queued after `banodoco/astrid-agent#866` forward-merges `#873`, holding `#5332` (+ `#1392`), `#5333`, and future R19 non-gating friction carries, alongside creating the `release:19` label on `banodoco/astrid-dev`.

**Prior art:** [Plan 135](../135-release-18-friction-sweep/plan.md) and [Plan 122](../122-release-17-friction-sweep/plan.md) ran the same [sweep template](../../templates/project/sweep/template.toml) under the [manager sweep procedure](../../agent/roles/manager/sweep.md). The initial two rows (`#5332` + `#1392`, `#5333`) were routed from R18 Minkhole carry intake (`#5140#issuecomment-7929757275`, `#5140#issuecomment-7930140095`, `#5140#issuecomment-7930156284`) after partial R18 landing in `astrid-agent#873` (`37b36680`).

**Approach:** Rolling bounded `$0` CPU-only fixes on `release/19/plan-147`, each an [Iterate](../../agent/shared/workstreams/iterate.md) task on its own `task/147/<id>` branch, red first on the post-`#866` release base, then green on hosted CI. No timeline writer-seam changes (preserving R19's read-only boundary) and no paid GPU runs.

**Challenge:** Not needed — every row is an independent bounded fix with its own failing check; anything that grows into a contract change stops and is reclassified as a cause.

**Proof and limits:** GitHub Actions `$0` CPU proof venue. Each row fixes its red/green command and `Kept` rule in `SW-0c` before dispatch. No owner projects, live GPU, or paid services.

**Review rounds:** R (at most 1) on the integrated result, matching Plans 122 and 135.

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits. Owner Option A go recorded 22 Dec 2026 ([#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)); placed in `fixes` by Lead `R19-FIXES-PLAN-147-PLACEMENT` ([#4423#issuecomment-8042910621](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8042910621), `$0` CPU-only, non-gating, stops cleanly at Release 19 freeze).

**Readiness:** 2026-12-24 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:b645f41b04d6fb960a200c06139af8c2aa691803d0ad517beecd664c66091c39
## Owner decisions

- **Option A & `release:19` label (owner, 22 Dec 2026, [#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)):** `release:19` label created on `banodoco/astrid-dev`; bounded R19 standing friction-sweep plan authorized (`$0` CPU-only, non-gating, stops cleanly at freeze, queued after `#866` forward-merges `#873`) holding `#5332` (+ `#1392`), `#5333`, and future R19 non-gating friction carries.

## Source identities

- **Base prerequisite:** `banodoco/astrid-agent` `release/19/main` after `#866` forward-merges `astrid-agent#873` (`37b36680`).
- **Destination branch:** `banodoco/astrid-agent` `release/19/plan-147` (cut 24 Dec 2026 from `release/19/main` at `61b4071438b9d681b1c373f06404048be40a3edc`).

## References

- [Release 19 page](../../releases/19.md)
- [Plan 135 — Release 18 friction sweep](../135-release-18-friction-sweep/plan.md)
- Front-door intake & owner ruling: [#5140#issuecomment-7929757275](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7929757275), [#5140#issuecomment-7930140095](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7930140095), [#5140#issuecomment-7936956965](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7936956965)
