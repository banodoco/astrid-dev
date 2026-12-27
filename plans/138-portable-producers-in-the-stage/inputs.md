# Inputs — Local graphics in the Stage

## Planning evidence

**Scope decision:** Accepted — [Owner go](../../releases/18/briefs/timeline-fit.md), 13 Dec 2026, recorded by `release-18-lead` ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)): it confirms the [scope request](https://github.com/banodoco/astrid-dev/pull/4428) (all three plans in one Release 18 lane), its D1 defaults and its four review limits. Placement carries no start or spending authority beyond that go.

**Prior art:** [Python adapter](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py#L141-L201) · [Inspector](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/components/PropertiesPanel/AstridElementParams.tsx#L15-L62) · [Teimlein examples](https://github.com/banodoco/teimlein/pull/16) · [browser reuse proposal](https://github.com/banodoco/astrid-dev/pull/4265).

**Approach:** Start with installed clip, managed media and parameter systems. Extension adapters supply capabilities. Use the existing commit provider. No second editor or cache. Keep unsupported execution explicitly unavailable.

**Challenge:** Reviewed — [Original investigation review](../136-shot-windows-and-sound/evidence/sense-check.md) and [revised lane rehearsal and sizing](../../releases/18/evidence/timeline-fit.md). Product review is separate.

**Proof and limits:** The examples exercise adapters. They do not prove installed overlay composition or rendering unsaved edits. Verify a graphic over actual moving footage, completed versus stale preview, missing executable, missing input, denied render and recovery.

**Review rounds:** Owner agreed 13 Dec 2026 (brief Go). R at most 1 round covering PG-4 and PG-5 together. If PG-1 exposes a new permission, cost or execution boundary, stop that path and propose a scoped review with its own limit before implementing it. Total at most 1.

**Run start:** Lane [timeline-integration](../../releases/19/briefs/timeline-integration.md): the brief records the owner's go, authority and limits. Follow this brief for check-ins, caps and holds.

**Release 19 intake, 27 Dec 2026.** [6098/8107586180](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8107586180). Only R19-CC1, after both Plan 128 and 125/EA-2f land. Keep 34 closed tasks, the Release 18 TF-4 and partial TF-3 limitations and the recipe handoff to Plan 130. The provisional App entry grants no additional code scope. Retain [R18 evidence #4452](https://github.com/banodoco/astrid-dev/issues/4452) and every existing reservation. The receiving orchestrator must verify the live claim, exact repository heads and cut records before dispatch. No frozen branch changes, new spend or review reset.

**Release 18 sources.** astrid-agent `release/18/plan-138@3d1bb2b1bd662418a35b6615702fe4666d3f9242` · astrid-dev `release/18/plan-138@20a9213ae76c32f6095ffdd0831f4f61cd5df858` · astrid-app `release/18/plan-138@6c8fdb6b7b8c11c362e2846878e32ba04caf25e0`.

**Previous run (historical).** Accountable at handoff — timeline-fit-orchestrator. Lane [timeline-fit](../../releases/18/briefs/timeline-fit.md): the brief records the owner's go, authority and limits. **Check-ins:** hourly after activation until pause or closure.

**Readiness:** 2026-12-13 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:5766992d4417380585546131de0246a6505bdc6f659c2aa171ed4edd0ddf62b0
## Owner decisions

D1. Proposed for Release 18 on 13 December 2026. Demonstrate a managed file, an installed Python RGBA producer and a registered JavaScript composition via Remotion. Only invoke trusted installed examples on explicit local request. Offer inspection and last-copy playback when unavailable. No downloaded program runs on open. Hold a missing path and name its provider. Any new execution mechanism goes back to the owner.

**D1 decision:** D1 confirmed by Lead under owner go, 13 Dec 2026, https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7668199827. Demonstrate a managed file, an installed Python RGBA producer and a registered JavaScript composition via Remotion; invoke trusted installed examples only on an explicit local request; when a producer is unavailable offer inspection and last-copy playback and name the provider for a missing path; no downloaded program runs on open; any new execution mechanism goes back to the owner. Reversible through `release/18/plan-138` before it lands in `release/18/main`.

## Source identities

Investigation samples on `release/18/main` were Agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, App `bf30631f044350cb0d787000d384cd15fe1775af` and Runtime `6887d5ffa3791ea2751a3b3cac453f561c82bd47`. Before dispatch pin actual release heads, installed dependencies and test environment. Check open plans with merge-tree and compare shared contracts. Record the base, retained changes, stack or wait and rerun affected checks after any pin change. Proposed Agent, App and Dev destination `release/18/plan-138` per repository. Verify 125 and 128 on the installed build, including the actual Python and Remotion entries. The browser reuse proposal is optional.

## References

[Render request admission on a Plan 125 candidate](https://github.com/banodoco/astrid-runtime/blob/120dcb5ac02261162d355e049ec6818ce33a0815/runtime_protocol/store.py#L2362-L2387) · [Independent format](../129-open-creative-documents/plan.md)

## Installed environment for PG-1 (Lead DECISION, 13 Dec 2026)

PG-1 runs on a source-built install, not the Release 18 candidate (none exists until the freeze): Agent, App and Runtime from `release/18/main` plus the current `release/18/plan-137` and `release/18/plan-138` heads, by the documented run-from-source or installer route, in a clean sandbox with no Astrid credentials. Exact shas go in `evidence/capabilities.md`. Every installed path, version and resource baseline is recorded as a claim left, "source-built install, re-read on the Release 18 candidate in TF-3"; the installed replay in qualification remains the proof of record. D1 limits are unchanged. Source: [Lead DECISION](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7671483192).
