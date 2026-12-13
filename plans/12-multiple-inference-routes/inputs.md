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

## Run record — R18-0 (2026-12-12)

Task R18-0 in [tasks](tasks.md). This record reconciles the E1 prerequisites and reserves the engine surfaces against the inspected revisions. It adds no runtime, GPU or live evidence and discharges no E1, W1–W4, installation or qualification claim.

**Base and dirty state.** Dev task branch `task/12/R18-0`, cut from `25def457a5f5dbd701e3ad0c89436764342f8de9` (Dev `main` at dispatch). At start `git status --short --branch` showed only that branch heading and `git rev-parse HEAD` returned the pinned SHA, so the Dev tree was clean. No Agent checkout exists in this workspace, so Agent dirty files are unobserved here and must be rechecked on the Agent plan branch at E1 dispatch; only remote refs were read. Historical planning reference `373d248fbb6457a37170905d624946ec2943c866` is not the working base.

**First GPU evidence review (D1, first half).** Read in full at `730e7865173737615dcec8d1cf2494ec918ee032`: [2026-11-10-cc084ebd9.md](https://github.com/banodoco/astrid-dev/blob/730e7865173737615dcec8d1cf2494ec918ee032/validation/gpu/2026-11-10-cc084ebd9.md) (198 lines, blob `3c04c905a64ae16227a10d25e6052b026622e9bb`; absent on the Dev base and not its ancestor). It records image (`image.t2i`, task `5d8bfbb2260e4b9490e29f19cc76d48e` on `26eeaff4f90fc5b91e25e0769477a9081deee5d3`) and image-edit passes, a music pass on a different candidate (`e9cb9e6b9bd54882375fa6413987630c8dbfd38f`), failed SFX (managed-alignment `doctor` and integrity) and TTS (`input_rejected`) attempts, and no completed video, `h3_av`, local or attached-placement run. Direct isolated G1 was folded into the combined route, warm same-lease reuse stayed unproved (CPU repair only), and pass outputs exist only as recorded hashes, not artifacts in the tree. The [SFX pin audit](https://github.com/banodoco/astrid-dev/blob/730e7865173737615dcec8d1cf2494ec918ee032/validation/gpu/2026-11-10-sfx-candidate.md) (blob `c431245be9e71888409eaca699a7835ccab554b0`) records install VibeComfy `af5cb429bb43b405ed8780e760760a645c7c3920` against recipe `e65f4941d09b1cb4d1dd5aae6171c73e648706f4`, a likely but unproved cause; W1 must verify both pins. This matches the Prior evidence summary above and Plan 34's R18-0 baseline; nothing here is a joined-candidate or video pass.

**D1 disposition, T8 match and F3 handoff.** D1 varies the 10 November prerequisite for offline engineering only, and the documented exception matches it exactly: reviewed, landed [Plan 32 F3](../32-generation-placement-targets/inputs.md#owner-decisions) plus this documented review can unblock E1 before full T8, while T8, completion and live proof stay open ([PR #276](https://github.com/banodoco/astrid-dev/pull/276) closed unmerged; the lane brief's standing ruling says the same). The review half is now recorded above. The F3 half is **not satisfied**: `git ls-remote` on 12 December showed Agent `release/18/main`, `release/18/plan-12` and `release/18/plan-32` all still at `fc7f52217183ef595262af63df6bab43e8863234`, the Release 17 base, with no merged F3 SHA, admitted resource shape or replay to check. The last ten Dev commits touching [Plan 32 tasks](../32-generation-placement-targets/tasks.md) end at the pinned base `25def457`, preceded by `081f7734` and `4c3852ad`. E1 therefore stays queued until the orchestrator confirms F3 ancestry, pins and focused replay on the joined base.

**Preliminary CT-3 custody disposition.** Against inspected Agent revision `fc7f5221…`, custody is absent: `astrid/packs/vibecomfy/actions/run/run.py:373` still copies the managed result (`shutil.copy2`), and `tests/test_vibecomfy_production_engine.py` lacks `test_managed_result_leaves_one_output_file`, `test_managed_result_refuses_invalid_output_before_moving` and `test_managed_result_refuses_destination_collision`. At Plan 132 CT-3 `f7b2a7df340bb84edeaa973c4fc0c027251d85c2` those three tests exist (lines 431, 486 and 518) and the line-373 copy is gone. So the initial base can pass a bare `-k managed_result` filter without the custody cases. Before E1, recheck the one-copy, digest and refusal behavior on the actual F3 base; if absent, route it to the Lead for reconciliation and never stack on the raw Plan 132 branch.

**Retained work.** D2 stays a separate Plan 12 follow-up outside this Agent slice: per-project generation settings still need a Runtime project document, checkout and checkin, request → project → user → pack precedence, and replacement of the project `vibecomfy.toml` override with Wan rows in the same shape. D3 also stands: explicit selection, H3 default, default inclusion undecided, and attached Wan2GP still needs a user-owned endpoint and probe. Wan2GP upstream stays pinned at `f3f204e50f6eeb73ce40d1dafc93bc97bfaa61e4` in `astrid/packs/wan2gp/pins.json`, declaring only `windows-x86_64-cu128` at the inspected revision.

**Reserved engine surfaces for E1.** Verified present at `fc7f5221…` by read-only `git grep`/`git show`. The reservation binds E1's writer only after F3 lands and leaves ownership of registration, placement, consent, lease, trust, settlement and the shared job with Plan 32 (provider code with Plan 133; Agent symbol order 32 → 12 → 17 → 25; one writer at a time on any shared function, host symbols coordinated with Plans 13 and 83).

| Surface | Verified at `fc7f5221…` |
| --- | --- |
| `astrid/sdk/generation.py:_generation_controls` | line 264 |
| `astrid/sdk/generation.py:_generate_on_target_impl` | line 1849 |
| `astrid/core/execution/generic_host.py:_run_machine_job_in_scope` | line 7288 |
| `astrid/core/generation/local_job.py:_run_job` | line 103 |
| `astrid/core/generation/entries.py:engine_table` | line 1189 |
| `astrid/core/generation/entries.py:requirements` | line 1200 |
| `ComfyUIEngine.execute` and its action | `comfyui_engine.py` lines 152 and 337 |

**Fixtures the focused tests pin to.** R18-0 pins to the two `730e7865…` blobs above and its synthetic fixture tree `validation/gpu/fixtures/plan34-synthetic/` (i2v, v2v and video-edit request and asset pairs, synthetic media and manifest; synthetic flow media only, never a Matrix or video result). E1's named test files exist at `fc7f5221…`: `tests/core/extensions/test_generation_engine_point.py`, `tests/sdk/test_generation_facade_overrides.py`, `tests/core/generation/test_h3_local_job.py`, `tests/test_vibecomfy_production_engine.py` and `tests/integrations/test_remote_machine_job_seam_cpu.py`, a bare `-m integration` pass on which proves nothing without those cases running. W1's assumptions to remove are also present at the base: `test_one_engine_row_per_platform` and `test_engine_choice_uses_recipe_order_and_requires_a_recipe`.

**Claims left.** F3 landing, ancestry and replay; CT-3 custody on the F3 base; Agent dirty state; and every E1/W1–W4 runtime claim remain open. `python3 scripts/astrid_dev.py check` passed on the pinned base before this record was written.
