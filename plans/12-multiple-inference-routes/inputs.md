# Inputs — Wan2GP as a second engine on the one generation path

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — owner, 12 December 2026, Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([lane ruling](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805)). The expanded go covers this offline Agent slice on the Release 18 plan branch. Keep all final checks. No live transfer, GPU, paid use or publication.

**Prior art:** Plan 32’s 9 November review at `7209ffcc7` identified E1. [Agent R17](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) already has an engine point, two contributions, a managed native Wan session and a separate VibeComfy execution path. The source map below supersedes the earlier wiring assumptions.

**Approach:** Bind one admitted implementation to its qualified engine and platform. Complete the Wan contribution and reuse the F3 job. A provider-by-engine dispatch table would duplicate both selection and cleanup.

**Challenge:** Reviewed — the [independent planning check](./evidence/sense-check.md) required two coexisting Linux recipes, the existing Windows lock, a pinned external owner, CLI coverage and proof that dispatch preserves managed output custody.

**Proof and limits:** CPU checks cover routing, receipts and failure isolation. Plan 47 proves independent installation and Plan 34 proves real inference. This planning record adds no runtime or GPU evidence.

**Review rounds:** Owner approved R (at most 1 round) on 12 December 2026. One independent review after W4 covers the integrated engine boundary, resource custody and native lifecycle. No rounds used.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:b118acec5cc9072fc851e881bc8d8262ff2fffd4230636eab09ee906a0a92a94
## Owner decisions

- **D1 — E1 ordering.** The 12 December decision varies the 10 November prerequisite for offline engineering only. Use reviewed, landed [Plan 32 F3](../32-generation-placement-targets/inputs.md#owner-decisions) and documented review of the first Plan 34 GPU evidence before E1. R18-0 records that review. The orchestrator confirms F3 ancestry, pins and replay. [PR #276](https://github.com/banodoco/astrid-dev/pull/276) closed unmerged. Full T8, completion and live proof stay open.
- **D2 — Retained work.** Keep the 9 November per-project generation settings commitment as a separate Plan 12 follow-up. It still requires a Runtime project document, checkout and checkin, request → project → user → pack precedence, replacement of the project `vibecomfy.toml` override and Wan rows using the same shape. This Agent slice leaves Runtime and client work open.
- **D3 — Support and inclusion.** Keep explicit selection, H3 as default and existing distribution policy. Default inclusion remains undecided. Preserve [full-install and existing-instance proof](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/12-multiple-inference-routes/inputs.md#constraints) for both engines. Attached Wan2GP still needs a user-owned endpoint and probe. Warm reuse of an owned process cannot satisfy that claim. Plan 34 records the actual hardware, approved model and budget before any separately authorised live work.

## Source identities

| Repository | Reference inspected | Role and intended destination |
| --- | --- | --- |
| banodoco/astrid-dev | `origin/main` at `373d248fbb6457a37170905d624946ec2943c866` | Historical planning reference. Dev `release/18/main` exists. Use a records PR to Dev `main` for R18-0. |
| banodoco/astrid-agent | `release/18/main` and `release/18/plan-12` at `fc7f52217183ef595262af63df6bab43e8863234` | Both fetched 12 December at the Release 17 base. Bring the reviewed F3 release landing into the plan branch before E1. Verify the [branch register](../../releases/18.md#branches), exact base, retained changes, dirty state and F3 evidence at dispatch. |
| deepbeepmeep/Wan2GP | `f3f204e50f6eeb73ce40d1dafc93bc97bfaa61e4` in Agent `astrid/packs/wan2gp/pins.json` | Declared upstream input. Linux support, dependency availability, model rights and hashes need W2 evidence. No upstream change proposed. |

[Plan 132 CT-3](../132-faster-cloud-takes/tasks.md#L31) merged on its plan branch at `f7b2a7df340bb84edeaa973c4fc0c027251d85c2`. The initial Release 18 base still [copies the managed result](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/vibecomfy/actions/run/run.py#L371-L373). Check the one-copy behavior, digest and refusal tests on the actual F3 base before E1. Route absent behavior to the Lead for reconciliation. Never stack on the raw Plan 132 branch. Plan 32 separately verifies CT-6 settlement.

Paths below are relative to Agent’s `astrid/` at the inspection SHA.

- `packs/wan2gp/extensions/generation.engine/wan2gp.yaml:1–9` declares only Windows cu128. Adjacent `wan2gp_engine.py:8–18` raises in all three methods. `models.lock.json` in the pack is empty. `pack.yaml:255–276` explicitly marks the action, model and templates unqualified.
- `packs/generation/extensions/points/engine_protocol.py:17–26` requires `requirements`, `align`, `execute` and makes `probe` optional. Cancellation belongs to the owner of the run. `packs/vibecomfy/extensions/generation.engine/comfyui_engine.py:315–349` already defines both `run` and `execute`.
- `core/generation/entries.py:1182–1223`, `engine_recipe.py:156–175,393–457` and `engine_release.py:_handoff_recipe` have separate lookup assumptions. `sdk/generation.py:264–272,2092–2100`, `core/execution/generic_host.py:7306–7321` and `core/generation/local_job.py:103–166` constrain dispatch to existing implementations.
- `core/execution/generic_host.py:_ManagedWanChildAdapter` and `_run_wan_session`, `packs/wan2gp/src/compiler.py:compile_from_inputs` and `src/persistent.py:PersistentWan2GPSession` supply existing native behavior. Preserve fenced attempt identity and output containment when moving engine-specific work into the pack.

## References

[Shared run contract](../../agent/shared/run-contract.md) · [Generation behavior](../02-consistent-generation/plan.md) · [Pack conventions](../06-packs/plan.md) · [Plan 32 F3](../32-generation-placement-targets/tasks.md) · [Plan 34 handoff](../34-real-gpu-proof/handoff.md).

**Prior evidence read on 12 December.** [PR #260](https://github.com/banodoco/astrid-dev/pull/260) closed unmerged. Its [first GPU report](https://github.com/banodoco/astrid-dev/blob/730e7865173737615dcec8d1cf2494ec918ee032/validation/gpu/2026-11-10-cc084ebd9.md) records image, image-edit and music passes on earlier candidates, failed SFX and TTS attempts and no completed video run. The SFX audit found different install and bootstrap pins. Verify both at W1. Historical zero-pod observations and balance readings cover their own windows only. Plan 34 retains the full matrix, spend reconciliation and cleanup proof on the joined candidate.

[Independent planning review](evidence/sense-check.md)
