# F-008 — Generation isn't yet one portable, extensible path across machines and inference engines

**Aspiration:** [One generation path, any engine, any machine](../principles/eliminate-needless-technical-wrangling.md#one-generation-path-any-engine-any-machine) (primary) · [Everything local or cloud, by choice](../principles/local-first-cloud-capable.md#everything-local-or-cloud-by-choice) (supporting) · [Built to be found and reused](../principles/open-by-design.md#built-to-be-found-and-reused) (supporting) · [A small, dependable foundation](../pillars/liquid-software.md#a-small-dependable-foundation) (supporting) · **Assessment:** Open. Source reassessment 2026-12-11, live evidence partial.

## Desired state

The [generation aspiration](../principles/eliminate-needless-technical-wrangling.md#one-generation-path-any-engine-any-machine) is proven for every supported slot, including composed workflows such as h3_av, across local GPUs, a user's server and rented machines. Requests declare custom-node and model requirements and support align, check and trust modes; results return to the creator.

ComfyUI through VibeComfy is the first engine, with Wan2GP providing the second-engine proof. Rented machines can be reused while warm and retain models on attached storage, so a second job does not download them again. A new workflow, engine or provider meets its declared contract without a new route through Astrid's core.

## Current state

- **Observed in source, 11 December 2026.** [Agent release/17/main](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) already declares machine and engine points. The [machine audit](../../plans/32-generation-placement-targets/inputs.md#references) finds a host binding tied to one kind and a RunPod-specific worker. The [engine audit](../../plans/12-multiple-inference-routes/inputs.md#references) finds ambiguous platform selection and installed resource lookup restricted to the package root. The second-engine journey remains unproven.
- **Reported, historical.** The November path review and [partial GPU handoff](../../plans/34-real-gpu-proof/handoff.md) describe earlier limitations and incomplete attempts. [Faster cloud takes](../../plans/132-faster-cloud-takes/plan.md) changes the retained-machine baseline. Verify its landed behavior before using any timings or assertions.
- **Missing evidence.** No new execution here. The full default matrix, installed author journey, compatible native second engine and independently composed per-call provider need candidate-specific positive and negative receipts.

## Gap

There is no single, engine-neutral generation path whose placement is decided once, and its levels (workflows, engines, machines) can't yet be extended independently. Creators can't freely choose and change where a generation runs, or which inference engine runs it, and get the same behaviour, setup and result every time. Distinct from [F-003](F-003-creative-execution.md), which is about one creative job being dependable end to end on a stated setup, and from [F-005](F-005-local-files-cloud-assist.md), which is about the local-data and cloud-execution product boundary.

## Closure evidence

**Same request, different machines.** The same generation request, for every default slot plus h3_av, produces its result through the same code path on:
- a local GPU;
- a user's own ComfyUI;
- a rented RunPod machine.

**Placement is one decision.** A default placement is set and overridden for a single generation.

**Rented machines are efficient.**
- A second job reuses a warm machine.
- Models already on attached storage are not downloaded again.
- Align, check and trust behave the same everywhere.

**Each level extends independently.**
- A second inference engine (Wan2GP) runs a generation through the same placement, lease and machine route, adding only its own setup and run step.
- A workflow added as a VibeComfy plugin (h3_av) runs with no plugin-specific code in Astrid's core.
- A further kind of machine or provider can be added behind the same placement and lease contract, shown at least with a test provider, without changing the path.

**One path in the code.** Source inspection shows one placement decision site, one submit and one retrieve, and no per-modality branch on the path.

**Negative cases:** a missing model fails before submit, naming the machine; an expired lease releases the machine; no orphaned machine remains.

## Closure approach

**The idea.** Generation is one short path with replaceable pieces. VibeComfy already knows what each workflow needs and how to set up and run ComfyUI. A rented RunPod pod is just another machine. So the strategy is to stop the controller from reaching into remote machines, and instead run the same local path wherever the work runs: declare needs, choose the machine once, align it if asked, run, and bring the files back. Each level then becomes a slot that can be extended without touching the others:
- workflows (`vibecomfy.workflows`);
- engines (`generation.engine`);
- machines and providers (`generation.machine`).

Each is a point in Astrid's existing pack extension protocol, which packs fill and can combine.

**Why this order.** First preserve the existing controls and settle the shared contract. Exercise each independent change against an existing counterpart, then combine the same artifacts. A working pair alone could hide vendor-specific wiring. For retained machines the lease checks above still apply. A per-call provider has a durable attempt and cancellation contract, with lease operations refused.

**Deliberately out.** Rented compute may run Astrid's worker. Managed model APIs and remote rendering belong to [Plan 25](../../plans/25-cloud-assist-v1/plan.md) under F-005. Attached Wan2GP, new multi-pass behavior and general composition beyond generation remain separate.

## Route to closure

| Step | Plan | Contributes (closure evidence it delivers) | Milestone |
|---|---|---|---|
| A | [Plan 33](../../plans/33-unblock-live-generation/plan.md) and [Plan 34](../../plans/34-real-gpu-proof/plan.md) | Reconcile the original all-slot, alignment, warm reuse, storage and cleanup evidence. Preserve missing cases | Baseline |
| B | [Plan 32](../../plans/32-generation-placement-targets/plan.md) | One placement, admitted job, verified result and recovery with a nonmatching provider name. Keep the earlier full-path and lease obligations | Shared path |
| C | [Plan 12](../../plans/12-multiple-inference-routes/plan.md) and [Plan 133](../../plans/133-modal-execution/plan.md) | Native Wan on established machines and existing ComfyUI work on Modal, independently | Two controls |
| D | [Plan 34](../../plans/34-real-gpu-proof/plan.md) | Same Wan on the same Modal contribution on one installed candidate, with adverse cases and no pairing edit | Composition |
| E | [Plan 17](../../plans/17-vibecomfy-extensibility/plan.md) and [Plan 47](../../plans/47-pack-stress-tests/plan.md) | Public tool authoring, installed pins and refusal with rollback. Broader plugin proof remains open | Contributor journey |
| — | unplanned | Per-lease consent changes and full ownership of the ComfyUI environment by VibeComfy | — |

The [prepared lane](../../releases/18/briefs/portable-generation.md) owns the proposed sequence. Steps are evidence groups. Authoring and installation precede final qualification. The existing completion gates stand pending an explicit ruling.

## Sources and reassessment

- **Path review:** `merge-run/path-review/` in `banodoco/astrid-overnight-2026-11-05`, branch `merge-run/2026-11-07`: VISION, HOLISTIC, PLAN-SENSE-CHECK, H3-AS-VIBECOMFY-EXTENSION, EXISTING-MACHINERY and INFERENCE-ROUTES-SEQUENCING.
- **Related:** [Plan 25](../../plans/25-cloud-assist-v1/plan.md) reuses the result.

Reassess from tested revisions and live runs, updating the assessment and the route as each plan lands. A plan alone does not close this gap.
