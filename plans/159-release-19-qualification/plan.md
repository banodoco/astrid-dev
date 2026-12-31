# Release 19 qualification

**Project:** Release 19 qualification

**Goal:** Independently demonstrate every Release 19 promise on the exact frozen Release 19 candidate against the served Release 18 reference set and give the owner a one-page evidence-backed shipping verdict.

**Status:** queued

**Owner:** release-19-lead

**Estimate:** Pre-freeze `$0` preparation (Phase 0 reference capture, coverage map and venue readiness) runs inside Lead check-ins; Phase 1 frozen-candidate execution starts only after owner approval, explicit freeze, and dedicated Qualifier activation under [releases/19/qualification.md](../../releases/19/qualification.md).

**Waiting on:** Owner approval of this qualification-template plan and `Run start` ([#5140/8246233937](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8246233937)); landing of the 12 certified Release 19 PRs and `38-LAND`; and satisfaction of the four Release 19 Qualifier launch gates in [releases/19/qualification.md](../../releases/19/qualification.md#release-19-qualifier-launch-gates).

**Vision gaps:** [F-001 — Reliability isn't proven across supported setups](../../vision/gaps/F-001-platform-reliability.md) (primary); [F-003 — Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

**Template:** qualification

## Outcome and scope

The Release 19 Qualifier is independent of every product lane and reports directly to `release-19-lead`. [Checks](checks.md) is the single bar, served Release 18 reference set, coverage map, landing-PR tracker, risk ledger and verdict. Pre-freeze preparation (`$0`, owner ruling `#5140/8246233937`) maps existing harnesses, served R18 baselines, open release landing PRs, missing per-test reports, comparator risks and venue/retrospective risks without rebuilding a full matrix against moving plan heads.

**Custody preserved (`R19-MW-WITNESS-PREP`).** Rolling pre-freeze preparation does **not** transfer `molten-workspace` receiving-proof custody and does **not** unpark `#5141`; `78/RF.1`, `D2` and `24/R1.28` installed-candidate witnesses remain freeze work.

## Existing work and decision

Owner authorized `$0` pre-freeze preparation inside existing Lead check-ins on 31 Dec 2026 ([#5140/8246233937](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8246233937)): not a Qualifier launch, freeze, hardware grant or publication go. Reuses [Release 18 decisions](../../releases/18/decisions.md), [Release 18 checks](../../releases/18/checks.md), [Release 18 retrospective](../../releases/18/retrospective.md), [Release 19 qualification gates](../../releases/19/qualification.md) and [release-qualification workstream](../../agent/shared/workstreams/release-qualification.md).

## Sequence and readiness

1. **Q19-1 (Standing task):** maintain [checks.md](checks.md), fold landing PRs and `claims left:` as PRs open/land, and route red rows to owning lane orchestrators.
2. **Q19-2 (Phase 0 reference & baseline):** lock the served Release 18 (`0.1.2`) by-ID reference set and known-ledger baseline across all five product repos without rebuilding matrices on moving plan heads.
3. **Q19-3 (Pre-freeze readiness & launch gates):** satisfy the four Qualifier launch gates (`releases/19/qualification.md:21-28`), resolve per-test `-rA` comparator gaps and rehearse freeze/canary/EC2-offload runbooks.
4. **Q19-4 (Phase 1 frozen proof & verdict):** execute Tier-1 checks on the exact frozen candidate tuple (install/update/rollback twice), run Molten and Steerable Motion installed witnesses, and issue the one-page verdict for separate owner publication go.

## Interfaces and handoff

Consumes the served Release 18 (`0.1.2`) tuple and manifest (`releases/18/decisions.md`), the frozen Release 19 candidate SHAs and manifest, each included plan's `claims left:` and accepted proofs, and hosted/installed receipts. Produces one evidence home under `releases/19/evidence/qualification/` and the verdict in [checks.md](checks.md#verdict). Qualification grants no hardware, spending, freeze or publication authority.

## Completion

Every Tier-1 row in [checks.md](checks.md#checklist) passes on the exact frozen Release 19 candidate (or carries an explicit owner-approved release-note exclusion), zero unwaived supported-path harm remains, and `release-19-lead` holds the independent one-page verdict for separate owner `PUBLISH GO`.
