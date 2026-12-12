# Inputs — One generation path

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — owner, 12 December 2026, Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([lane ruling](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805)). The expanded go covers this offline Release 18 machine contract and its Agent plan branch. Keep all final checks. No live transfer, GPU, paid use or publication.

**Prior art:** In [Agent at the inspection revision](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234), the point declares six operations. Registry entry validation checks signatures against one point protocol. The driver accepts cancellation and release hooks, while the actual host also needs binding and description. The fake in `tests/core/extensions/test_generation_machine_point.py:67–105` only exercises the driver. Inspect the full path below before reusing its evidence.

**Approach:** Extend the existing machine point, job and manifest. A per-provider route would duplicate consent, retry and settlement. A new top-level planner would compete with placement resolution. Keep the compatibility adapter local to the point and use an explicit capability for lease operations.

**Challenge:** Reviewed — the [independent planning check](./evidence/sense-check.md) required durable recovery, registry isolation, real host ownership and deferred reset proof. RS1 protects the SDK, host and worker changes that depend on the protocol.

**Proof and limits:** Generated CPU fixtures cover the public SDK through host and worker, including refusal, lifecycle, replay and receipt. No new test or live proof was run during planning. Installed packages, paid provider behavior, real cancellation, warm reuse, hardware and cross-plan results remain separate claims.

**Review rounds:** Owner approved RS1 (at most 1 round) for protocol and trust and R (at most 1 round) for the joined Release 18 slice on 12 December 2026. Total at most 2 new rounds. The [earlier final review](handoff.md#authority-and-run-contract) consumed 3 of 3 and stays closed.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:a3a5e3f9d6e8a6113c2ae38dfe7c3f89943037f368d1f5c47003d66b3b1dc02c
## Owner decisions

- **D1 — Ordering.** The owner allows this offline SDK and host slice to precede [full T8](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/tasks.md#L60-L70). After review and Lead landing, the F3 contract and documented prior evidence can unblock the named engineering consumers. Each checks ancestry, pins and focused replay. Plan 12 E1 also requires the [first GPU report review](../12-multiple-inference-routes/inputs.md#owner-decisions). Preserve T8, original F3 and all final gates.
- **D2 — API transition.** The owner allows one [compatibility exception](../../agent/shared/pipeline.md#who-proves-what) at the `generation.machine` point. Adapt only the six admitted API 1 operations under API 2. Require the declared host controls for each operation, refuse unsupported capabilities before side effects and never infer paid capability or lease support. Other extension points and admission checks stay unchanged.

## Source identities

- Astrid-dev inspection base `origin/main` at `373d248fbb6457a37170905d624946ec2943c866`. [Earlier plan pack](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets) preserves the source and proofs for the original cards.
- Dev `release/18/main` exists. Use a records PR to Dev `main` for R18-0. On 12 December the fetched Agent refs `release/18/main` and `release/18/plan-32` both pointed to `fc7f52217183ef595262af63df6bab43e8863234`, the Release 17 base. R18-0 records the current refs, full SHAs, conflicts, pins and custody. Recheck both refs after reconciliation before opening R18-1.
- That Agent base lacks `tests/packs/runpod/test_deferred_reset.py` and the `finalize_machine` hook in `generic_host.py`. [Plan 132 CT-6](../132-faster-cloud-takes/tasks.md#L34-L48) merged as `887d1be5c20a7c4c0b43505165879a87aa2d1fe9` on its plan branch. The [reviewed head](https://github.com/banodoco/astrid-agent/compare/fc7f52217183ef595262af63df6bab43e8863234...f7b2a7df340bb84edeaa973c4fc0c027251d85c2) is 25 commits ahead and 70 behind that R17 base. Use the reviewed branch for comparison only. R18-1 requires this behavior and proof on the Agent plan base through a release landing or a narrow Lead-approved reconciliation. Preserve manifest-first collection, settlement before one reset, failure reporting and reuse exclusion. Plan 132 retains its own timing study and budget.
- [Completion PR #276](https://github.com/banodoco/astrid-dev/pull/276) closed unmerged at `0fbc0ed8fb37991ec6cf687ff2ce1db86599d3d5`. Carry the [earlier ledger](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/tasks.md) forward. R12-F1/F2, G19, T8, F1/F2 and full F3 have open rows. F4 merged on its plan branch at `ed3f5a5c` with release integration and live WS-16 still owed there. Reconcile later evidence before assigning any remainder.

## References

Agent source at the inspection revision, with anchors to recheck at dispatch:

- `astrid/core/extensions/registry.py:427–473`, `astrid/core/extensions/model.py:549`, `astrid/packs/generation/extensions/points/machine_protocol.py` and `astrid/core/execution/machine_run.py:40–149`. Merely increasing the point version can reject a valid v1 object if new methods become universally required.
- `astrid/sdk/generation.py:514–536,1989–2018,2098–2100` and `astrid/core/generation/placement.py:247–299`. The current path assumes a RunPod lease for a remote request and stamps its policy and pending target. Dry runs must also preserve the chosen kind.
- `astrid/core/execution/target_provider.py:15–50` and `generic_host.py:7306–7387`. Adapter lookup derives a path from kind and one retained binding rejects a second kind. Preserve admitted-root and import provenance checks while resolving by contribution.
- `astrid/packs/runpod/machine.py:899–906` and `astrid/core/generation/local_job.py:29–62,120–166`. Task and attempt travel today, but execution hardcodes the RunPod placement class. [Observation #3819](https://github.com/banodoco/astrid-dev/issues/3819) motivates checking the approved build end to end. Plan 133 owns the Modal-specific proof.

[Independent planning review](evidence/sense-check.md)
