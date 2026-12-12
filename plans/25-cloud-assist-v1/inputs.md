# Inputs — Cloud-assisted Astrid V1

[Plan](plan.md) · [Tasks](tasks.md) · [Lane](../../releases/18/briefs/portable-generation.md)

## Planning evidence

**Scope decision:** Pending — the owner clarified local and rented execution with a managed service option such as fal.ai or WaveSpeed on 11 December 2026 in Codex. Next: confirm the bounded witnesses and scope below.
**Prior art:** Agent already has provider adapters, a model catalogue, renderer and child task. The [original proposal](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/25-cloud-assist-v1) records the donor and broader scope.
**Approach:** Bind one explicit destination per compatible step and use the same local publication authority. A service request needs its own declared payload and recovery semantics. Recasting it as a machine would advertise unsupported engines and lease controls.
**Challenge:** [Independent Astra review](evidence/sense-check.md) covers whether the public entry, provider lifecycle and existing task authority can meet the proof.
**Proof and limits:** Offline HTTP doubles and isolated child execution cannot establish a live service, acceleration, real cost or cleanup. Those answers need installed receipts under separate approval.
**Review rounds:** Pending — propose one final R for the integrated journey after the early custody audit. Next: owner confirms the limit before dispatch.
**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

## Owner decisions

- D1 — Recommend explicit per-step selection, preserving the local path and old unqualified defaults. No automatic transfer or paid substitution. Choose one ordinary timeline with managed media for the first rented proof. Serverless render and hardware encoding are separate extensions.
- D2 — Recommend fal.ai `flux-dev` text to image and WaveSpeed `minimax-music-3.0` music as distinct catalogue examples. Verify availability, operations, data terms, deletion, cancellation and enforceable charges on the pinned version before live use. No spend without a conservative bound and independent approval. If any capability is absent, mark it unsupported. Never silently swap providers.
- D3 — Recommend RunPod as the first rented render worker under an approved image and retention policy. One attempt at a time with an explicit expiry, cleanup owner and independent billing record. Hold each missing decision. No new Runtime authority, deploy or paid trial under this plan.

## Source identities

Inspected 11 December 2026. Re-pin landed bases and every file below at R18-0. Destination is Agent `release/18/plan-25` into `release/18/main`. Both are uncut.

- [Agent fc7f5221](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234). `astrid/sdk/generation.py:_resolve_execution,_media_request_impl`, `core/generation/backends/registry.py`, `core/model_catalog/models.yaml` and `packs/generation/pack.yaml` expose separate catalogue and adapter decisions. Verify the catalogue alongside v3 descriptors. The shipped keys are `cloud` and `wavespeed`. The latter music row proves no image or video parity. `core/util/http.py:495,550` couples submit and poll. Observe acceptance before polling.
- Same Agent. `sdk/invocation.py:1356–1542` resolves a managed snapshot. `core/execution/generic_host.py:11496` distinguishes direct settlement from `render_export`. The latter is a child in `packs/rendering/actions/render/task_adapter.py:323–657` requiring host materialization. The worker must be render-capable. A ComfyUI session is insufficient. Verify against the actual landed 128 and 132 changes.
- [Runtime 6887d5ff](https://github.com/banodoco/astrid-runtime/tree/6887d5ffa3791ea2751a3b3cac453f561c82bd47) has canonical `rendering.render` admission and publication tests. No assumption of a separately admitted `render_export` family. Prove the existing parent can safely launch this child or hold the slice.

## Donor record
- [Reigh Worker Orchestrator](https://github.com/banodoco/reigh-worker-orchestrator) — README documents RunPod GPU workers and fal/Wavespeed API task management. [Current main at time of planning](https://github.com/banodoco/reigh-worker-orchestrator/tree/9d9df8cae6f6fd16168f416c8edaa848fa1f4ea0).
- [Satellite disposition](https://github.com/banodoco/astrid-agent/blob/main/tools/astrid-rename/satellites.md) — labels orchestrator **deprecated**, with unclear live Railway deployment; **do not assume it can be deployed unchanged**.
- [Astrid Agent execution map](https://github.com/banodoco/astrid-agent/blob/main/docs/reference/where-things-run.md) — distinguishes selected local, provider and RunPod inference; sources should be rechecked against current Agent/Runtime state.
- [Plan 12 multiple inference routes](../12-multiple-inference-routes/plan.md) and [Plan 20 zero-to-first-image](../20-zero-to-first-image/plan.md), [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md), existing App/Runtime media/artifact and video-rendering code.
