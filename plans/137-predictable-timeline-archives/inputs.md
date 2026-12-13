# Inputs — Predictable timeline transfers

## Planning evidence

**Scope decision:** Pending — the owner requested all three plans in one Release 18 lane on 13 December 2026 ([scope PR](https://github.com/banodoco/astrid-dev/pull/4428)). Next: Confirm the sharing default and backup exception in D1. Placement carries no start or spending authority.

**Prior art:** [Path cleanup](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_export.py#L51-L73), [element inventory](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_export.py#L192-L207) and [transcript collection](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_export.py#L345-L363) walk different parts of the saved data. [App transfer](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/lib/timeline-transfer.ts#L174-L184) requests a plan after flushing. Verify the selected publication across that gap. [Import](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_import.py#L212-L233) already validates sidecars.

**Approach:** The [App ZIP path](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/lib/timeline-transfer.ts#L175-L238) streams the [action artifact](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/packs/rendering/actions/timeline_export_plan/run.py#L37-L47). The SDK replans independently. Reuse export planning for the disclosure screen and write from that reviewed selection. A second client-side inventory can drift. Avoid a field-name blacklist or turning off path cleanup. Validate the current archive reader. Stop and re-scope if existing public interfaces cannot carry the selection safely.

**Challenge:** [Original investigation review](../136-shot-windows-and-sound/evidence/sense-check.md) and [revised lane rehearsal and sizing](../../releases/18/evidence/timeline-fit.md). Product review is separate.

**Proof and limits:** An isolated ZIP produced with synthetic media and simulated transport contained draft and production transcript bodies despite zero associations. An unrelated media control stayed out. Opaque JSON pointers under source and media vanished while a sibling destination survived. Separate transition and clipType keys created phantom dependencies. These are legacy observations. Installed UI, the current reader and actual transport still need testing.

**Review rounds:** Proposed maximum one final R after ARC-6. ARC-1 and ARC-2 pin the existing interfaces and D1 examples. A new storage or consent contract requires a separate decision before dependent work. Confirm before work.

**Run start:** Lane [timeline-fit](../../releases/18/briefs/timeline-fit.md): the brief records the owner's go, authority and limits. Pending. **Check-ins:** hourly after activation until pause or closure.

## Owner decisions

D1. Recommend referenced transcripts by default for sharing, with affirmative selection for additional matching documents. Preserve a documented complete backup route. Alternative: retain the existing default with mandatory disclosure. Default from 13 December 2026 while undecided: no change to shipping behavior.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-137` per repository. Coordinate transfer files with 79 and 80 and publication history with 121. Never publish a real archive for proof.

## References

[Authoring transfer requirements](../130-adopt-open-timeline-format/authoring.md#create-and-transfer-through-the-product) · [Plan 121](../121-timeline-commit-contract/plan.md)
