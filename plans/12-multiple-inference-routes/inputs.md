# Inputs — Wan2GP as a second engine on the one generation path

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested preparation of the Release 18 portable generation lane in Codex, 11 December 2026. Scope is queued. No launch, paid use, product change or waiver of earlier prerequisites follows from preparation. Next: owner records the selected slice and any exceptions before dispatch.

**Prior art:** Plan 32's 9 November review at `7209ffcc7` identified E1. R17 already has an engine point, two contributions, a managed native Wan session and a separate VibeComfy execution path. The source map below supersedes the earlier wiring assumptions.

**Approach:** Bind one admitted implementation to its qualified engine and platform. Complete the Wan contribution and reuse the F3 job. A provider-by-engine dispatch table would duplicate both selection and cleanup.

**Challenge:** Both engines need Linux on the same platform. The current index rejects that combination and the remote chooser picks the first row. Even a registry-visible external engine cannot load its resources outside the package root. Require both coexisting recipes and a pinned external owner in the focused proof.

**Proof and limits:** CPU checks cover routing, receipts and failure isolation. Plan 47 proves independent installation and Plan 34 proves real inference. No new runtime or GPU evidence accompanies this proposal.

**Review rounds:** Pending — proposed R, at most one round after W4 on the integrated engine boundary, resource custody and native lifecycle. Owner confirmation outstanding. No rounds used.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **D1 — E1 ordering.** On 10 November the owner required Plan 32's completion PR merged and Plan 34's first GPU record read before E1. [T8](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/tasks.md#L60-L70) and [the interim record](../34-real-gpu-proof/handoff.md) require reconciliation. Recommend explicit approval to use landed F3 plus a documented review of the interim findings for engineering and reserve live closure for Plan 34. Otherwise keep the original order. Default on 11 December 2026 and until resolved is hold E1. Record the decision and evidence in R18-0.
- **D2 — Retained work.** The 9 November owner direction adds per-project generation settings, with a Runtime project document, checkout and checkin, request → project → user → pack precedence, replacement of the project `vibecomfy.toml` override and Wan rows using the same shape. Recommend keeping this as a separately scoped follow-up in Plan 12. Alternatively schedule Runtime and client work explicitly. As of 11 December 2026 the commitment remains open. This Agent slice neither implements nor cancels it.
- **D3 — Support and inclusion.** Keep explicit selection and existing distribution policy until the owner decides default inclusion. Preserve the original real full-install and existing-instance proof obligations. Attached Wan2GP remains deferred until a user-owned endpoint and probe exist. Warm reuse of an owned process cannot satisfy that claim. Default on 11 December 2026 is no expansion of support. Plan 34 records the actual hardware, approved model and budget before live work.

## Source identities

| Repository | Reference inspected | Role and intended destination |
| --- | --- | --- |
| banodoco/astrid-dev | `origin/main` at `373d248fbb6457a37170905d624946ec2943c866` | Planning record on `scope/r18-portable-generation`. Coordination records land through the Dev process. |
| banodoco/astrid-agent | R17 snapshot `fc7f52217183ef595262af63df6bab43e8863234` | Inspection only. Proposed `release/18/plan-12` into `release/18/main` after F3. Verify the [branch register](../../releases/18.md#branches), exact base, retained changes, dirty state and F3 evidence at dispatch. No donor assumed. |
| deepbeepmeep/Wan2GP | `f3f204e50f6eeb73ce40d1dafc93bc97bfaa61e4` in Agent `astrid/packs/wan2gp/pins.json` | Declared upstream input. Linux support, dependency availability, model rights and hashes need W2 evidence. No upstream change proposed. |

Paths below are relative to Agent's `astrid/` at the inspection SHA.

- `packs/wan2gp/extensions/generation.engine/wan2gp.yaml:1–9` declares only Windows cu128. Adjacent `wan2gp_engine.py:8–18` raises in all three methods. `models.lock.json` in the pack is empty. `pack.yaml:255–276` explicitly marks the action, model and templates unqualified.
- `packs/generation/extensions/points/engine_protocol.py:17–26` requires `requirements`, `align`, `execute` and makes `probe` optional. Cancellation belongs to the owner of the run. `packs/vibecomfy/extensions/generation.engine/comfyui_engine.py:315–349` already defines both `run` and `execute`.
- `core/generation/entries.py:1182–1223`, `engine_recipe.py:156–175,393–457` and `engine_release.py:_handoff_recipe` have separate lookup assumptions. `sdk/generation.py:264–272,2092–2100`, `core/execution/generic_host.py:7306–7321` and `core/generation/local_job.py:103–166` constrain dispatch to existing implementations.
- `core/execution/generic_host.py:_ManagedWanChildAdapter` and `_run_wan_session`, `packs/wan2gp/src/compiler.py:compile_from_inputs` and `src/persistent.py:PersistentWan2GPSession` supply existing native behavior. Preserve fenced attempt identity and output containment when moving engine-specific work into the pack.

## References

[Shared run contract](../../agent/shared/run-contract.md) · [Generation behavior](../02-consistent-generation/plan.md) · [Pack conventions](../06-packs/plan.md) · [Plan 32 F3](../32-generation-placement-targets/tasks.md) · [Closed Plan 34 PR 260](https://github.com/banodoco/astrid-dev/pull/260). The interim report at `730e7865173737615dcec8d1cf2494ec918ee032` records no video runs and lacks final spend and census reconciliation. Do not infer completion from its existence.

[Independent planning review](evidence/sense-check.md)
