# Inputs — Composable video processing and Tessera

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 15 Dec 2026 the [owner decision](#owner-decisions) requested the update in the Astrid H3 / Steerable Motion and Tessera planning conversation after reviewing the five-default option, targeted Passes changes and a separate nine-task companion project. This accepts the planning scope only.

**Prior art:** [Plan 141 workflow path](../141-steerable-motion-extraction/evidence/workflow-authoring.md), [pack relationships](../142-pack-relationships/plan.md), [Retake approval](../143-retake-workflow/plan.md) and [H3 passes](../107-h3-passes/plan.md). The [Tessera example](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/example_workflows/tessera_upscaler.json) consumes a clip and owns tiled sampling. Verify the reachable graph and all weights independently.

**Approach:** A small ordered list of ordinary media workflows supports imports, take selection and independent retry. A standalone-only integration would miss chaining. A pass provider would couple finishing to live sampler state without a demonstrated need. Reconsider only after measuring a failing handoff.

**Challenge:** Reviewed — The [independent review and CPU experiments](../107-h3-passes/evidence/tessera-sense-check.md) found the source-backed compositor can resize the output back to the original. Adopt a new derivative with independent verification. Keep generation guarantees intact. The estimate adds independent author proof and reusable sequencing to the feasibility study.

**Proof and limits:** Require installed CPU fixtures and separately authorized live evidence before promotion. Local synthetic tests checked dimensions and audio. No live inference, licence clearance, hardware rating or quality claim is implied.

**Review rounds:** Pending — recommend one closing review of the installed two-extension result and failure recovery. Next: confirm the maximum with the owner or delegated lead before readiness.

**Run start:** Pending — no implementation or GPU spend authorized. Next: name the accountable holder, base revisions, integration destination, spend cap and check-ins before dispatch.

## Owner decisions

- 15 Dec 2026 · In the Codex planning conversation on H3 and Steerable Motion, the owner asked for the combination of simplicity and power, then accepted the five-extension proposal with “Cool, please update on this basis”. Default installation after qualification, explicit use and optional removal. Preserve the existing four-provider release proof. No priority or release change.

## Source identities

Planning baseline [astrid-dev 926312ed](https://github.com/banodoco/astrid-dev/commit/926312ed956cd0b7daf5290c13b01f45f72a649f). Upstream candidate [Tessera 1e35ce77](https://github.com/hashu786/ComfyUI-Tessera/tree/1e35ce7726e79298384f494d32e4ae3902bc0fab). Record actual Agent, Steerable-Motion, VibeComfy, engine and distribution revisions at reconciliation. Verify compatibility before pinning.

## References

[Workflow isolation](../141-steerable-motion-extraction/evidence/vibecomfy.md) · [Shared media capabilities](../141-steerable-motion-extraction/evidence/shared-capabilities.md)
