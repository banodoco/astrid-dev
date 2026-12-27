# Release 17 qualification

> **27 Dec 2026 (Owner-approved pre-Final split, [#6098/8127783753](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753)):** Paused preserving Release 17's historical unqualified cases (`QP-1`, `QP-4 [~]`, `QJ-3..5 [-]`, `Q7-A/B [-]`, `QJ-1`, `QG-4`, `QG-6`; `QG-8` landed in R18 via `astrid-agent#925@c3c2d1ee`; do not falsely mark `done`). **Custodian:** `release-18-lead` / `astrid-initiative-lead` (`#5476`, historical qualification archive). **Restart condition:** none for Release 17 (historical record only; unrun installed/OS witnesses remain tracked in subsequent release qualification plans rather than re-opening R17).

**Project:** Release 17 qualification

**Goal:** Independently demonstrate the 0.1 dependability milestone on the exact installed Release 17 candidate and give the owner a one-page evidence-backed shipping verdict.

**Status:** paused

**Owner:** `r17-qualifier`, an owner-hosted Codex manager on GLM-5.4 (owner, 15 Dec 2026; [HANDOVER](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7721034365)); the prior Claude Code Cloud session `session_011EzfW1CPAMT4n2h6uWt8xr` is stopped

**Estimate:** TBD after the Release 16 verdict, reused harness inventory and approved machine matrix; freeze must allow full proof, a repair and a rerun.

**Waiting on:** owner to paste the replacement launch from #2757's 10 Dec HANDOVER into a fresh Codex desktop thread; QP-1/QP-2 Phase 0 reconciliation, the exact served Release 16 baseline and the agreed supported matrix; QP-3/QP-4 also wait for stable landings and the frozen candidate. No paid or owner-machine authority is implied beyond the separately recorded grants.

**Vision gaps:** [F-001 — Reliability isn't proven across supported setups](../../vision/gaps/F-001-platform-reliability.md) (primary); [F-003 — Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

**Template:** qualification

## Outcome and scope

The Qualifier is independent of the two product lanes and reports directly to the Release Lead. [Checks](checks.md) is the single bar, coverage map, support matrix and verdict. Reuse [Plan 115](../115-release-16-qualification/checks.md) and every existing installed qualification harness; only build missing witnesses. Each claim left joins a checklist row or a named limit. Current supported-path harm, wrong output, loss of work or untrustworthy proof blocks the milestone. No new creative capabilities, OpenShell, comprehensive green programme, performance targets, or host refactor; full Pinokio/legacy update qualification is deferred, not a waiver of existing supported-path harm.

## Existing work and decision

Owner approved the six-project 0.1 shipping cut, generation dependability carry and a reliability sweep on 2 Dec 2026. See [Release 17](../../releases/17.md), [issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md) and [qualification workstream](../../agent/shared/workstreams/release-qualification.md). Release 16 minor numbering does not establish milestone achievement.

## Sequence and readiness

Agree support matrix and reference first; map existing checks, dry-run stable routes at landing, card only missing witnesses after inventory, run the full frozen candidate bar twice for timing-sensitive journeys and install/update, then issue verdict. Failures route to the responsible manager; the Qualifier does not fix lane code or accept failures. See [tasks](tasks.md).

## Interfaces and handoff

Consume the exact served Release 16 tuple and published baseline, installed candidate SHAs and manifest, every plan's claims left and accepted proof, applicable machine receipts, recorded evidence and issue dispositions; live GPU proof is unqualified-live in Release 17. Produce the support matrix, logs and verdict under [Release 17 evidence](../../releases/17/evidence/). Qualification does not authorize publication, hardware use or spending.

## Completion

All Tier 1 required proof on the frozen candidate passes, or an explicitly unadvertised route is named as a limit and the owner accepts the support change; no supported-path harm is waived. Every other row has evidence or a disposition, and the Lead holds the verdict for separate owner approval. Unknown/NOT RUN cannot be called PASS.
