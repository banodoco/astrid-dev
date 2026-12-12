# Inputs — Cloud-assisted Astrid V1

[Plan](plan.md) · [Tasks](tasks.md) · [Lane](../../releases/18/briefs/portable-generation.md)

## Planning evidence

**Scope decision:** Accepted — on 12 Dec 2026 the owner opened all seven offline [lane](../../releases/18/briefs/portable-generation.md) builds and Release 18 product branches in Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([board #4080](https://github.com/banodoco/astrid-dev/issues/4080)). Exercise per-step placement, managed services and local return through MIX. No GPU, paid use, deployment, external transfer or publication. The remaining V1 scope stays open.
**Prior art:** Agent already has provider adapters, a model catalogue, renderer and child task. The [original proposal](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/25-cloud-assist-v1) records the donor and broader scope.
**Approach:** Bind one explicit destination per compatible step and use the same local publication authority. A service request needs its own declared payload and recovery semantics. Recasting it as a machine would advertise unsupported engines and lease controls.
**Challenge:** Reviewed — [Independent Astra planning review](evidence/sense-check.md) accepted the corrected plan at [`91b9f00d`](https://github.com/banodoco/astrid-dev/blob/91b9f00d/plans/25-cloud-assist-v1/tasks.md). Recheck on the joined base.
**Proof and limits:** Offline HTTP doubles and isolated child execution cannot establish a live service, acceleration, real cost or cleanup. Those answers need installed receipts under separate approval.
**Review rounds:** Owner accepted the proposed limit on 12 Dec 2026. R (at most 1 round) by a fresh independent Astra Extra High reviewer after MIX covers the integrated journey and custody. Planning critiques consume none.
**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:1ada00f3c73604fea6b839e6fa36352b77fcbdd07a434f760d2def047f9e4972
## Owner decisions

The orchestrator adopted these engineering choices under the owner’s offline authorization. Fixtures model approvals and costs. Live providers, data and spending limits require separate approval.

- D1 — Require explicit per-step selection for remote work, preserving the local path and old unqualified defaults. No automatic transfer or paid substitution. Choose one ordinary timeline with managed media for the first rented proof. Serverless render and hardware encoding are separate extensions.
- D2 — Use fal.ai `flux-dev` text to image and WaveSpeed `minimax-music-3.0` music as distinct catalogue examples. Verify availability, operations, data terms, deletion, cancellation and enforceable charges on the pinned version before live use. No spend without a conservative bound and independent approval. If any capability is absent, mark it unsupported. Never silently swap providers.
- D3 — Model RunPod as the first rented render worker under an approved image and retention policy. Stage only explicitly approved, digest-pinned media for that frozen timeline within the approved byte and cost ceilings. Refuse missing limits. Require one attempt at a time with an explicit expiry, cleanup owner and independent billing record. No new Runtime authority, deploy or paid trial under this plan.

## Source identities

Inspected 11 December 2026. Pin available revisions at R18-0 on Dev main. Recheck every path on the approved Agent base and matched Runtime before C25-03. Agent `release/18/main` and `release/18/plan-25` were cut and verified on 12 Dec at `fc7f52217183ef595262af63df6bab43e8863234`. Recheck both before admission. Land Agent `release/18/plan-25` into `release/18/main`.

- [Agent fc7f5221](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234). `astrid/sdk/generation.py:_resolve_execution,_media_request_impl`, `core/generation/backends/registry.py`, `core/model_catalog/models.yaml` and `packs/generation/pack.yaml` expose separate catalogue and adapter decisions. Verify the catalogue alongside v3 descriptors. The shipped keys are `cloud` and `wavespeed`. The latter music row proves no image or video parity. `core/util/http.py:495,550` couples submit and poll. Observe acceptance before polling.
- Same Agent. `sdk/invocation.py:1356–1542` resolves a managed snapshot. `core/execution/generic_host.py:11496` distinguishes direct settlement from `render_export`. The latter is a child in `packs/rendering/actions/render/task_adapter.py:323–657` requiring host materialization. The worker must be render-capable. A ComfyUI session is insufficient. Verify against the actual landed 128 and 132 changes.
- [Runtime 6887d5ff](https://github.com/banodoco/astrid-runtime/tree/6887d5ffa3791ea2751a3b3cac453f561c82bd47) has canonical `rendering.render` admission and publication tests. No assumption of a separately admitted `render_export` family. Prove the existing parent can safely launch this child or hold the slice.

## Donor record
- [Reigh Worker Orchestrator](https://github.com/banodoco/reigh-worker-orchestrator) — README documents RunPod GPU workers and fal/Wavespeed API task management. [Current main at time of planning](https://github.com/banodoco/reigh-worker-orchestrator/tree/9d9df8cae6f6fd16168f416c8edaa848fa1f4ea0).
- [Satellite disposition](https://github.com/banodoco/astrid-agent/blob/main/tools/astrid-rename/satellites.md) — labels orchestrator **deprecated**, with unclear live Railway deployment; **do not assume it can be deployed unchanged**.
- [Astrid Agent execution map](https://github.com/banodoco/astrid-agent/blob/main/docs/reference/where-things-run.md) — distinguishes selected local, provider and RunPod inference; sources should be rechecked against current Agent/Runtime state.
- [Plan 12 multiple inference routes](../12-multiple-inference-routes/plan.md) and [Plan 20 zero-to-first-image](../20-zero-to-first-image/plan.md), [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md), existing App/Runtime media/artifact and video-rendering code.
