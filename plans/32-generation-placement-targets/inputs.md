# Inputs — One generation path

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 11 December 2026 the owner requested preparation of the Release 18 portable-generation lane in [Codex conversation 01a266c5-867b-7000-b3de-8089d51846ab](codex://threads/01a266c5-867b-7000-b3de-8089d51846ab). The [November scope](https://github.com/banodoco/astrid-dev/pull/79) does not settle the proposed changes below. Next: record the owner or delegated Lead's exact ruling and its source.

**Prior art:** In Agent at the inspection revision below, the point declares six operations. Registry entry validation checks signatures against one point protocol. The driver accepts cancellation and release hooks, while the actual host also needs binding and description. The fake in `tests/core/extensions/test_generation_machine_point.py:67–105` only exercises the driver. Inspect the full path below before reusing its evidence.

**Approach:** Extend the existing machine point, job and manifest. A per-provider route would duplicate consent, retry and settlement. A new top-level planner would compete with placement resolution. Keep the compatibility adapter local to the point and use an explicit capability for lease operations.

**Challenge:** Pending — The initial parallel proposal assigned the same host path to several writers. This draft sequences F3 ahead of engine dispatch and provider integration. Next: independently challenge the written cards, the v1 boundary and the failure/retry cases against the joined source before accepting scope.

**Proof and limits:** Generated CPU fixtures cover the public SDK through host and worker, including refusal, lifecycle, replay and receipt. No new test or live proof was run during planning. Installed packages, paid provider behavior, real cancellation, warm reuse, hardware and cross-plan results remain separate claims.

**Review rounds:** Pending — Recommend RS1 (at most 1) on machine protocol and trust, and R (at most 1) on the joined slice. Next: reconcile earlier review consumption and obtain an explicit allowance. Earlier rounds are preserved, with no reset implied.

**Run start:** Pending — [Release 18 portable-generation brief](../../releases/18/briefs/portable-generation.md) will record the go, authority and limits. No launch or spending authority.

## Owner decisions

- **D1 — Ordering.** The [old table](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/tasks.md#L60-L70) requires T8 before F3. Recommend allowing R18-0 and F3 on reconciled current source before full T8, and letting the landed F3 satisfy the corresponding ordering gate for Plan 12 E1 and Plan 133. Retain the Plan 34 record review and all unfinished obligations. Default from 11 December 2026 until decided: original order holds.
- **D2 — API transition.** Recommend a bounded shim for admitted generation.machine API 1 contributions under API 2, an explicit exception to the [pipeline compatibility rule](../../agent/shared/pipeline.md#who-proves-what). Alternative: require all contributors to migrate together. Default from 11 December 2026 until decided: no protocol change. A shim must never infer paid capability or waive missing host controls.

## Source identities

- Astrid-dev inspection base `origin/main` at `373d248fbb6457a37170905d624946ec2943c866`. [Earlier plan pack](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets) preserves the source and proofs for the original cards.
- Astrid-agent inspection base `release/17/main` at `fc7f52217183ef595262af63df6bab43e8863234`. Proposed Agent destination `release/18/plan-32` → `release/18/main`. Actual base, pins, retained changes, readiness and landing are pending. R18-0 records refs, full SHAs, conflicts and custody before implementation.
- Wait for a Lead-confirmed base containing the relevant Plan 132 behavior or an explicitly approved reconciliation. Its reviewed Agent head `f7b2a7df340bb84edeaa973c4fc0c027251d85c2` is reference evidence only. [CT-6 and review notes](../132-faster-cloud-takes/tasks.md#L34-L48) separate settlement from reset. Compare finalizer ownership, manifest-first collection, failure reporting and reuse exclusion on the actual base. Preserve each unfinished reset and release obligation. The timing study grants no budget here.

## References

Agent source at the inspection revision, with anchors to recheck at dispatch:

- `astrid/core/extensions/registry.py:427–473`, `astrid/core/extensions/model.py:549`, `astrid/packs/generation/extensions/points/machine_protocol.py` and `astrid/core/execution/machine_run.py:40–149`. Merely increasing the point version can reject a valid v1 object if new methods become universally required.
- `astrid/sdk/generation.py:514–536,1989–2018,2098–2100` and `astrid/core/generation/placement.py:247–299`. The current path assumes a RunPod lease for a remote request and stamps its policy and pending target. Dry runs must also preserve the chosen kind.
- `astrid/core/execution/target_provider.py:15–50` and `generic_host.py:7306–7387`. Adapter lookup derives a path from kind and one retained binding rejects a second kind. Preserve admitted-root and import provenance checks while resolving by contribution.
- `astrid/packs/runpod/machine.py:899–906` and `astrid/core/generation/local_job.py:29–62,120–166`. Task and attempt travel today, but execution hardcodes the RunPod placement class. [Observation #3819](https://github.com/banodoco/astrid-dev/issues/3819) motivates checking the approved build end to end. Plan 133 owns the Modal-specific proof.
