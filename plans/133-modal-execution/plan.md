# Run a generation job on Modal

**Project:** Run a generation job on Modal

**Goal:** A creator can send an existing H3 take to Modal, follow or cancel it and receive verified media in the same project, then use the same provider with a compatible native Wan2GP entry.

**Status:** done

**Owner:** portable-generation-orchestrator

**Estimate:** 5–9 engineering days for the provider and offline proof, provisional

**Waiting on:** Supervised 34/R18-0 acceptance and lane admission for the Dev main audit. Agent tasks require verified Release 18 refs. M3 waits for landed Plan 32 F3. Live work belongs to Plan 34.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Inputs](inputs.md) · [Tasks](tasks.md).

**Vision gaps:** [Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary).

**Contributes to closure:** F-008 steps C–D. A per-call provider accepts the same admitted job as a retained machine. One provider version serves both engines.

## Outcome and scope

Select Modal explicitly. Preview the worker requirements, inputs leaving the project, model cache, time and spend limits and the destination for results. A job must keep its identity across a host restart. The project remains local. Keep RunPod and local defaults unchanged.

Ship a conventional pack with a declared contribution. Include preflight, deployment instructions, transfer, status, cancellation, recovery and settlement. Exclude managed inference APIs, automatic routing by price, a persistent paid pool and a new secrets store. No fallback to a paid provider.

## Existing work and decision

[Issue #3819](https://github.com/banodoco/astrid-dev/issues/3819) separates a per-call job from a rented pod. Reuse F3 and the Agent worker. A provider that fakes claim and release would leak RunPod assumptions into every future integration. The selected engine owns environment setup. The pack supplies a platform and runs an approved payload. See [the decision record](inputs.md).

## Sequence and readiness

The [Release 18 lane](../../releases/18/briefs/portable-generation.md) authorizes the offline build. After admission and the R18-0 base audit, prepare a fake transport and deterministic payload independently. The reviewed F3 contract and prior evidence can unblock engineering before full T8. M3 still requires the F3 landing, ancestry and focused replay. All final checks remain due. Use H3 first. Plan 12 proceeds independently. The provider has no dependency on Wan2GP internals. Hand the unchanged combination to Plan 34 after both producers land.

## Interfaces and handoff

Consume the exact F3 submission, status, retrieval, cancellation, retry and cost approval contract. Accept a resolved worker recipe and approved bundle by digest. Never compile an alternate H3 graph in this pack. If the worker cannot reproduce or consume the approved build, refuse and route the mismatch to its engine owner. Use an isolated attempt directory, a model cache separate from job data, and the normal verified project import.

Hand over the provider package digest, worker build instructions and platform, SDK pin, model-volume identity, expiry policy, command transcript and offline failure receipts. Rebuild images generically from engine manifests. No Wan-specific image script.

## Completion

One offline job reaches verified import through the ordinary SDK, host and worker, including restart after submission. A declined, expired, over-limit, uncertain or corrupt attempt never starts a duplicate paid call or publishes unverified media. The live H3 and unchanged Wan combination remain explicit claims for Plan 34. Do not mark the provider supported until those receipts exist.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/889; https://github.com/banodoco/astrid-dev/pull/5530
