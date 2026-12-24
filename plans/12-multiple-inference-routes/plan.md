# Wan2GP as a second engine on the one generation path

**Project:** Wan2GP as a second engine on the one generation path

**Goal:** Let creators explicitly choose Wan2GP for a supported video job on the same local or rented machine path as ComfyUI, with H3 still the video default.

**Status:** done

**Owner:** timeline-format-orchestrator

**Target milestone:** 0.3

**Estimate:** 6–9 engineering days for the Release 18 Agent slice, excluding live qualification.

**Waiting on:** nothing: Plan 34 R18-0 is landed and accepted (`bb646d21`), Plan 32 F3 is landed (`de20672d`) and E1 is accepted at its delivery head `82d4e8a5` under independent review. W1–W4 are the open cards on the [timeline-format lane](../../releases/18/briefs/timeline-format.md).

**Start:** [Astrid agent start](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Timeline format brief](../../releases/18/briefs/timeline-format.md).

**Vision gaps:** [Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary) · [Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

**Contributes to closure:** F-008 step C, a second engine on the shared generation path. The live results belong to [Plan 34](../34-real-gpu-proof/plan.md).

## Outcome and scope

The Release 18 slice lets an explicit video request choose `wan2gp.generate_video`. Describe, preview and execution must agree on the entry, engine contribution, machine platform and verified recipe. A mismatched request fails before provisioning. Unpinned default video stays on H3 through VibeComfy. A user can still select an attached ComfyUI server without transferring ownership.

Implement the existing Wan2GP engine methods, Linux environment and model locks, a native persistent session, and engine resolution for both bundled and admitted installed resources. Bound the first case to one documented text-to-video model and Linux platform with reproducible inputs. Publish the exact support limits. Do not equate an installed recipe with working inference.

## Existing work and decision

The [source map](inputs.md#source-identities) identifies the registered Wan2GP stub, Windows recipe, existing native session and qualification refusals. Use the existing `generation.engine` contract and [Plan 32](../32-generation-placement-targets/plan.md) job. Keep the provider unaware of the engine's graph, settings and model loader. Remove duplicate engine choice in the SDK, host and shipped worker. Retain the host's attempt authority and the machine's cancellation and settlement responsibilities.

## Sequence and readiness

[Tasks](tasks.md) start with a Dev records PR documenting the first GPU report and current Agent baseline. This can precede F3. E1 consumes F3 after it lands. Then bind recipe identity, lock the Linux assets, wire the native session and expose the explicit entry. [Plan 133](../133-modal-execution/plan.md) can build the Modal provider independently on F3. The [lane](../../releases/18/briefs/timeline-format.md) requires claim, permit and preflight before dispatch. The go covers offline engineering only.

## Interfaces and handoff

Consume the exact integrated F3 Agent SHA and its admitted job, placement, trust and result contract. After review and Lead landing, W4 hands [Plan 17](../17-vibecomfy-extensibility/plan.md) a callable entry and qualified engine reference for its independent workflow, [Plan 47](../47-pack-stress-tests/plan.md) a digest-checked installed engine resource path, [Plan 25](../25-cloud-assist-v1/plan.md) the reconciled E1 host and Plan 34 a reproducible Linux case. Record the exact tested tree, recipe and dependency digests, selectors, refusals and outstanding claims. Link the integrated Agent PR and completion record when they exist. Each consumer verifies ancestry and replays its focused proof before using the handoff.

## Completion

The engineering handoff requires a second stub and the actual Wan2GP pack through identical public, host and worker boundaries on CPU doubles. Show the selected engine alone executes, a warm repeat reuses the same verified environment, changes invalidate reuse, cancellation and contention preserve custody, and corrupt resources or unsupported choices fail closed. Preserve H3 results, external process ownership and unrelated models. No engine-specific provider changes.

Real local, RunPod and Modal successes, cold installation versus warm reuse, live cancellation, cleanup, costs and output evidence remain Plan 34 claims on the joined candidate. A missing row stays visible. Plan 47 owns the independent installation proof. Neither CPU results nor W4 alone close portable generation. See [retained commitments](inputs.md#owner-decisions) for project settings, external Wan2GP and installation policy.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/901; https://github.com/banodoco/astrid-dev/compare/bb646d21b68b3d6cea64190712cfdda783b4ba26...207fe7c21fae59d59fe3ed58400eff7b9bcedb29
