# Inputs — Browser rendering and independent shot reuse

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** The owner requested a separate Release 18 project and an Astra sanity check in the 12 December 2026 planning conversation, following the [renderer experiment](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7651845983). The owner asked which lane fits. The scope PR proposes Dependable, queued and outside the release cut criteria. No implementation go was given.

**Prior art:** In the [planner](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py#L60-L174), adjacent uses of an adapter become one localized timeline. [Assembly](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py#L544-L632) computes one content key, publishes a transparent intermediate and substitutes a media clip. Its records already expose frames and hits. A local planner experiment simulated 14 adjacent clips with one shared scene. The one window covered all 1,344 frames. A voice move preserved its key. A change to one clip source changed the whole key. This was a key comparison, not a measured export speedup. See also [segment reuse idea #2294](https://github.com/banodoco/astrid-dev/issues/2294).

**Approach:** Extend the existing pack path. [The job](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/docs/references/add-a-renderer.md#L55-L105) gives dimensions, rate, count and params. It does not expose a general source-time mapping. First support untrimmed unit-speed picture elements. Refuse unsupported mappings or keep an already supported continuous route. Avoid changing job v2. Try a reusable helper called from an admitted pack entry, with a pinned local drawing module from the same declared resources. Keep input verification, cancellation, progress and output settlement with the existing runner. If the admitted host cannot provide these guarantees, hold the new route for a separately scoped decision.

**Challenge:** Independent Astra review requested against the scope commit. Record the report before requesting a scope decision.

**Proof and limits:** [Synthetic benchmark](evidence/benchmark.md) and [card check](evidence/card-check.md). The earlier single-canvas capture bypassed full composition. It demonstrates feasibility for one scene only. Existing 24 fps repair and [its placement](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7651946096) stay separate. No claim for paid hardware, installed platforms, untrusted code or product parity from a planning check.

**Review rounds:** Proposed maximum two total. RS1 once for the verified split rule and browser execution boundary before implementation. R once for the integrated result. The planning sense check is separate. Owner confirmation remains open.

**Run start:** Pending — Planning only. Next: the owner and Lead confirm scope, review budget, exact sources and a separate go in the [Dependable brief](../../releases/16/briefs/dependable.md) before any dispatch.

## Owner decisions

- **D1 — Placement.** On 12 December the owner requested a separate Release 18 project. Recommend the existing Dependable lane, which covers renderer qualification (87), preview copies (125) and assembly (128). Its brief already spans 18. Timeline-format owns the independent standard. Portable generation covers inference and execution destinations. Neither owns product clip caching. A dedicated lane would duplicate renderer coordination. Default from 12 December 2026 until accepted is queued, no launch.
- **D2 — Review and authority.** Recommend the two bounded reviews above. One final review alone would discover invalid cache assumptions after both implementations depend on them. Default from 12 December 2026 is no dispatch until confirmed. The existing lane go and deployer list do not cover this project.

## Source identities

- Planning baseline [astrid-dev 43ce21d](https://github.com/banodoco/astrid-dev/tree/43ce21db5f4465d5af9e59e014fdc34ec6ac8d7f). Inspected Agent [128 at d7fce4e3](https://github.com/banodoco/astrid-agent/tree/d7fce4e35ece5bbc618c51fbf279a8f984b1157a) and [125 at c5e44db0](https://github.com/banodoco/astrid-agent/tree/c5e44db0d988ef6a23fc4da320c45c30742ccc05). The latter also changes FFmpeg elements, Python adapter and cache tests. Never merge either unqualified donor into this plan. Keep existing holds on [RS1.3a, CR-9 and CR-10](../128-pack-renderers-assembled/tasks.md).
- On 12 December Agent `release/18/main` was `fc7f52217183ef595262af63df6bab43e8863234`. Read-only merge-tree and changed-path checks against its plan branches 12, 17, 25, 32, 47 and 133 found no changes under the rendering pack, rendering tests or Remotion. Recheck all live branches and producer pins at start. Plan 47 owns pack installation permissions. Preserve them.
- After a separate start, use isolated scratch for experiments and Dev `release/18/plan-134` for fixture and experiment evidence. Record its base before BR-1. Planning records land via Dev main. Wait for 128's accepted common runner and the 125 cache changes on the updated Agent release branch. The Lead records the integrated SHA, consuming test paths and matching App and Runtime pins before cutting Agent `release/18/plan-134` from `release/18/main`. Land back into that release through the plan PR. No App or Runtime edits planned. If integration requires them, return the contract delta to the Lead before writing. No carry of working changes or private film assets.

## References

- [World authoring](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/docs/references/worlds-authoring.md) and [browser host](https://github.com/banodoco/astrid-agent/blob/d7fce4e35ece5bbc618c51fbf279a8f984b1157a/astrid/packs/rendering/ui/threejs-live-editor/runtime.ts#L307-L377) already handle initialization, fonts, image decode and drawing. Reuse those semantics. The canvas thumbnail route cannot prove SVG or full alpha export.
- [Producer design](https://github.com/banodoco/astrid-dev/blob/232950d8/plans/129-open-creative-documents/evidence/ocd-4.md) and [format choice](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585). Use as compatibility inputs only. The standalone build and Release 19 migration do not depend on this plan.
