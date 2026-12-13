# Inputs — Local graphics in the Stage

## Planning evidence

**Scope decision:** Pending — the owner requested all three plans in one Release 18 lane on 13 December 2026 ([scope PR](https://github.com/banodoco/astrid-dev/pull/4428)). Next: Confirm the installed local producer subset and execution limits in D1. Placement carries no start or spending authority.

**Prior art:** [Python adapter](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py#L141-L201) · [Inspector](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/components/PropertiesPanel/AstridElementParams.tsx#L15-L62) · [Teimlein examples](https://github.com/banodoco/teimlein/pull/16) · [browser reuse proposal](https://github.com/banodoco/astrid-dev/pull/4265).

**Approach:** Start with installed clip, managed media and parameter systems. Extension adapters supply capabilities. Use the existing commit provider. No second editor or cache. Keep unsupported execution explicitly unavailable.

**Challenge:** [Original investigation review](../136-shot-windows-and-sound/evidence/sense-check.md) and [revised lane rehearsal and sizing](../../releases/18/evidence/timeline-fit.md). Product review is separate.

**Proof and limits:** The examples exercise adapters. They do not prove installed overlay composition or rendering unsaved edits. Verify a graphic over actual moving footage, completed versus stale preview, missing executable, missing input, denied render and recovery.

**Review rounds:** Proposed maximum one final R covering PG-4 and PG-5 together. If PG-1 exposes a new permission, cost or execution boundary, stop that path and propose a scoped review with its own limit before implementing it. Confirm before work.

**Run start:** Lane [timeline-fit](../../releases/18/briefs/timeline-fit.md): the brief records the owner's go, authority and limits. Pending. **Check-ins:** hourly after activation until pause or closure.

## Owner decisions

D1. Proposed for Release 18 on 13 December 2026. Demonstrate a managed file, an installed Python RGBA producer and a registered JavaScript composition via Remotion. Only invoke trusted installed examples on explicit local request. Offer inspection and last-copy playback when unavailable. No downloaded program runs on open. Hold a missing path and name its provider. Any new execution mechanism goes back to the owner.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-138` per repository. Verify 125 and 128 on the installed build, including the actual Python and Remotion entries. The browser reuse proposal is optional.

## References

[Render request admission on a Plan 125 candidate](https://github.com/banodoco/astrid-runtime/blob/120dcb5ac02261162d355e049ec6818ce33a0815/runtime_protocol/store.py#L2362-L2387) · [Independent format](../129-open-creative-documents/plan.md)
