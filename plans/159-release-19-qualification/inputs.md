# Inputs — Release 19 qualification

[Plan](plan.md) · [Tasks](tasks.md) · [Checks](checks.md)

## Planning evidence

**Scope decision:** Pending — `$0` pre-freeze preparation authorized by owner on 31 Dec 2026 ([#5140/8246233937](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8246233937)); plan approval, dedicated Qualifier `Run start`, freeze, hardware grant and publication go remain owner-gated. Next: `@peteromallet` approves Plan 159 and Qualifier `Run start` before Release 19 freeze.

**Prior art:** [Release 18 decisions](../../releases/18/decisions.md), [Release 18 checks](../../releases/18/checks.md), [Release 18 retrospective](../../releases/18/retrospective.md), [Plan 124 checks](../124-release-17-qualification/checks.md), [Release 19 qualification gates](../../releases/19/qualification.md), [release qualification workstream](../../agent/shared/workstreams/release-qualification.md) and [qualification template](../../templates/project/qualification/template.toml).

**Approach:** One evidence home (`releases/19/evidence/qualification/` + [checks.md](checks.md)), reusing served Release 18 by-ID comparators (`env/baseline-diff.py`, `scripts/ci_compare.py`), `journey.yml` install/update/rollback, and existing Molten/Steerable-Motion witness run-sheets. Anticipate Release 18 retrospective delays (`releases/18/retrospective.md:11,23-40`) before freeze instead of discovering them after cut; never rebuild a full matrix against moving plan heads.

**Challenge:** Pending — pre-freeze preparation draft submitted for owner approval; independent review of any new qualification harness card follows `release-qualification.md`. Next: `@peteromallet` reviews this pre-freeze draft, and any new harness card runs independent review before dispatch.

**Proof and limits:** Pre-freeze preparation is strictly `$0` and read-only over product code. No new paid capacity, GPU spend, hardware access, freeze or publication authority is granted. Every PASS requires an exact candidate tuple, command, venue and receipt; unrun/skipped rows stay visibly unqualified.

**Review rounds:** Pending — follows the qualification workstream; independent review only for any new `tasks.md` harness unit scoped before dispatch.

**Run start:** Pending — dedicated Qualifier activates before freeze only after owner approves this plan and `Run start` and all four gates in [releases/19/qualification.md](../../releases/19/qualification.md#release-19-qualifier-launch-gates) pass: (1) named proof hosts and authorized submitters; (2) one-shard end-to-end canary with durable receipt read back within 10 minutes; (3) scheduled wake and board-event wake job IDs on the Qualifier's own host; (4) own-host `gh` read+post proved on the Qualifier's board.

## Owner decisions

- **Staged entry (`#5140/8246233937`, 31 Dec 2026):** Begin `$0` pre-freeze preparation now inside existing Lead check-ins. Prepare this qualification-template plan (`checks.md` coverage map, served R18 reference set, current release landing PR rows, missing per-test reports, comparator and venue risks). Preserve `R19-MW-WITNESS-PREP` (`#5141` stays parked, receiving-proof custody stays with `release-19-lead` until explicit freeze transfer). Reserve Phase 1 and verdict for the frozen candidate.

## Source identities

Served Release 18 (`0.1.2`, published 27 Dec 2026, live at `https://astrid.haus/build.json`, manifest `3dbf61ee8234498514d85459454fc8d9e7fea2564445529a9c872704fd87e899`):
- `banodoco/astrid-runtime`: `319f9492eb8ce8237cd335e706cad25509489fe3` (promoted `main` merge `bf2ee05eaf`)
- `banodoco/VibeComfy` (installed pin V1): `d9cdf4dd753df61619ce420feb77793715e5018b` (promoted `main` merge `da2a237218`)
- `banodoco/runpod-lifecycle`: `f96b87bf6f685acba8b2874c79c24f6f80afb066` (`0.3.1.dev0`)
- `banodoco/astrid-agent`: `3e5ee204d16b82057cf71b2476a3193448f96b43` (promoted `main` merge `2f46c6bb8d`)
- `banodoco/astrid-app`: `787d6f0ca109762384a478ea66fac0c8ac219dfb` (promoted `main` / served `build.json` `fcbaec4fff91e7783064570d19d80219508d1899`)
- `banodoco/astrid-pinokio`: `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`
- `banodoco/astrid-dev`: `97ffc606ea30a49579b4d2991fc80d88cc86fa5d` (`#6318`)

## References

[Release 19](../../releases/19.md) · [Release 19 qualification](../../releases/19/qualification.md) · [Release 18 decisions](../../releases/18/decisions.md) · [Release 18 retrospective](../../releases/18/retrospective.md).
