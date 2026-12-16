# Inputs — Steerable Motion reference controls

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — [Owner direction recorded on #4790](https://github.com/banodoco/astrid-dev/issues/4790#issuecomment-7708438722). On 14 December 2026 the owner requested a project for [#4790](https://github.com/banodoco/astrid-dev/issues/4790), selected default delivery, then selected evolution of the existing Steerable Motion repository with the earlier code preserved and linked. The owner explicitly limited the repository transition to planning in this scope PR. This supersedes the issue's optional-only starting point and provisional pack name.

**Prior art:** Plan 66 provides the single typed compiler. [Schema](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/schemas/request.v2.json#L65-L76) and [normalization](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/request_v2.py#L666-L687) do not give references a strength field with durable internal identity. [Socket preparation precedes final reference binding](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1741-L1769). Plan 126's [recipe](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/docs/recipes/references.json#L28-L86) maps motion to a guide. Its [projection](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/core/generation/templates.py#L90-L123) only copies declared fields. Add a true video reference choice and preserve guide behavior.

**Approach:** A single global parameter cannot address two uses of one asset. Forking the compiler or building an arbitrary node graph language duplicates existing work. Reuse [provider admission](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L188-L238) and [Plan 116's selected binding precedent](https://github.com/banodoco/astrid-agent/blob/d4d4ab1d6940d660c571fd76f112003699241330/astrid/packs/h3_av/shared/contributions.py#L743-L763). Keep one control schema per target, one host resolver, one adapter call per active pass. Author the RAMP adapter separately in poms_packs. Default distribution follows the existing atomic group.

**Pack boundary.** Steerable Motion owns all H3-specific behavior. Astrid includes the external `steerable_motion` host and four independently removable companions under [the amended scope](../../releases/18/evidence/scoping/steerable-motion-subpacks.md). The original source path `astrid/packs/h3_av` below identifies the donor only. Transfer ownership once. Avoid an Agent fork, a permanent duplicate host or a second registration. Keep the upstream RAMP implementation separately pinned. Preserve the existing `vibecomfy` dependency, NKD default and new `steerable_motion.provider` namespace. The pack must be usable from its reviewed repository root and via default distribution.

**Challenge:** Reviewed — [Independent scope check](./evidence/sense-check.md) against 335d1ec321e323e5567594bd05a774ca69a134ef accepted the scope. Four nonblocking changes adopted. This initial review predates the expanded host boundary. See the follow-up in the same report. See the [Release 18 split and rehearsal](../../releases/18/evidence/scoping/steerable-motion.md) for the current boundaries.

**Proof and limits:** The 14 December source check used [RAMP bdb2ecc7](https://github.com/WASasquatch/ramp-comfyui/tree/bdb2ecc7779f5d8cd84736ec48c122331fd02189). Thirty upstream attention tests and thirteen tiny-model tests passed. With [ComfyUI 6bfaacc6](https://github.com/Comfy-Org/ComfyUI/tree/6bfaacc67c2103481e5f0c84d75257cd0581d86a), kitchen 0.2.35, aimdo 0.5.5 and Torch 2.15.0, a random two-block CPU H3 matched stock at neutral. Resetting each of four synthetic anchors changed both predictions. A missing Picture 9 returned stock with a warning. This is separate from the [Astrid test-kit environment](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/testkit/engine.json). No installed pack, full GPU, quality or performance claim follows.

[Upstream issue #1](https://github.com/WASasquatch/ramp-comfyui/issues/1) gives the exact unmodified dispatch repro. Two equal keys, strength 0.30, CPU → MPS → identical CPU in one process produced 0.15 → 0.2307692 → 0.2307692 on macOS arm64. CPU forward-mode autodiff also triggered persistence after an unsupported kernel. A fresh CPU process restored 0.15. Widened fallback is a [documented multiplier-only limitation](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/README.md#L129-L137). The potential defect is [session-wide failure caching](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/anchors.py#L288-L355). **Unverified on CUDA.** Qualify or refuse each actual call regardless of upstream resolution.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). RS1 at most 1 round on selection, binding and worker evidence before implementing the clients and adapter. A late change would invalidate all three. R at most 1 round on installed evidence and qualified defaults.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits.
**Check-ins:** Hourly, 60 min, additions none, from activation until completion or pause.

**Readiness:** 2026-12-16 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:f02c10a75cc16ac867b345a844d0547403a58ff9239c02054f2b044956b0dff5
## Owner decisions

- D1 · 14 December 2026 · Owner, project request for [#4790](https://github.com/banodoco/astrid-dev/issues/4790) · Include RAMP as a removable default companion to H3. Verify using a clean install and a retained opt-out.
- D2 · 14 December 2026 · Owner, follow-up in the same scope discussion · Use the existing Steerable Motion repository as the next version, retain and link its original code. Plan the transition only. No branch changes, release or implementation now.
- D3 · 14 December 2026 · Owner, scope clarification · Breaking ComfyUI Manager compatibility is acceptable. Keep the legacy source accessible without maintaining the old node entry points on main.

- D4 · 14 December 2026 · Owner, H3 repository clarification · Make Steerable Motion the independently maintained H3 audiovisual pack included by Astrid. This supersedes the earlier provider-only placement. The [subsequent identity decision](../141-steerable-motion-extraction/plan.md#identity-cutover) supersedes the original layout.

- D5 · 14 December 2026 · [Owner, Release 18](../../releases/18.md#rulings) · Place all four outcomes together. SM-0, SM-1, SM-13, SM-14, the stock install and legacy handoff move to 141. Keep reference controls, RAMP and qualification here.

## Source identities

Research baseline [Agent R17 cc6087ef](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L27-L31) includes H3 and declares NKD. [Agent R18 104514d2](https://github.com/banodoco/astrid-agent/commit/104514d22d08c4533f7c78c0736168b990ec87d8) predated that landing at inspection. [67](https://github.com/banodoco/astrid-agent/commit/03cf5ea11f8a77275690855c58bc807bce404bd4), 116 and 126 are donors, including [input validation](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L159-L183) and [App inspector](https://github.com/banodoco/astrid-app/blob/a19f08f03d817af4ff6483c7160af98653c2401b/src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx#L202-L214). Refresh integrated release branches, pin every donor and record any retained changes before dispatch. Agent and App target `release/18/plan-140` from their reconciled `release/18/main` heads. Dev records go by PR to main. Use the [lane landing rules](../../releases/18/briefs/steerable-motion.md#plans-and-order) for Steerable-Motion and staged defaults. No branches are cut for this plan.

[Plan 141](../141-steerable-motion-extraction/inputs.md#source-identities) owns the external package transition and rollback. Consume its tested stock candidate and record the exact revision with the joined proof.

**Distribution.** [Current release validation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/release_manifest.py#L211-L223) requires one repository and commit across the default group. Generate byte-verifiable flat snapshots for `steerable_motion/`, `nkd/`, `ramp/`, `dials/` and `context_smashing/` in [poms_packs](https://github.com/banodoco/poms_packs) from the reviewed Steerable-Motion tree. Preserve Astrid Motion. Keep separate origin subpaths and projected digests. Record origin, source and distributed tree digests, node pin and license. Never maintain a second editable copy. Publish the dedicated H3 worker node revision first. Then pin that immutable revision in the RAMP companion in a later commit so the manifest never needs to predict its own commit hash. If the integrated installer supports equivalent atomic independent pins, use that instead. Release preparation and consent freeze the full bundle. On interrupted staging keep the prior bundle, retry by digest and respect removal. The separate node install uses ordinary workflow setup only on selection.

## References

**Shared client fixture.** PK-1 publishes the entry, query and selection example in Agent's public author fixtures. PK-5 exercises it through the public host call. SM-2 specializes it for the strength contract. Compare the same revision in RS1, RT-3, SM-7, SM-9 and the installed replay. The following is proposed data, with symbolic revisions and digests for readability. Replace them with actual recorded identities during implementation.

**One operation, two implementations.** The key is the owning pack, public entry, machine-readable operation and operation version. Point API compatibility is checked separately. Neither a translated intent label nor a provider name establishes equivalence. Both providers advertise the same operation contract with distinct qualified kinds. [Admission](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L337-L343) still rejects duplicate kinds. The host checks target support, value semantics and compatibility before offering either choice. A fixture showing another provider proves choice and routing only.

```json
{
  "query": {"host":"steerable_motion","entry":"h3","operation":"reference.strength","version":1,"shot_occurrence":"shot-7","input_id":"street","component":"image","expected_revision":"r12"},
  "result": {"status":"choose","choices":["ramp.strength","alternate.strength"],"selection_revision":"s8","schema":{"type":"number","minimum":0,"maximum":1,"default":1}},
  "edit": {"shot_occurrence":"shot-7","input_id":"street","component":"image","operation":"reference.strength","version":1,"provider":"ramp.strength","selection_revision":"s8","value":0.4,"expected_revision":"r12","request_id":"edit-9"},
  "saved": {"revision":"r13","binding":{"operation":"reference.strength","version":1,"provider":"ramp.strength","digest":"p7"},"values":[{"input_id":"street","component":"image","value":0.4}]},
  "preview": {"revision":"r13","provider":"ramp.strength","digest":"p7","input_id":"street","component":"image","slot":"Picture 2","value":0.4,"request_digest":"q9"},
  "receipt": {"request_digest":"q9","provider":"ramp.strength","digest":"p7","slot":"Picture 2","value":0.4,"applied":true}
}
```

The response shows the changed row only. This example starts at r12 with no selected implementation and requires an explicit choice. For the pre-existing r12 variant below with a saved provider, offer the pinned implementation first and require an explicit action to change it. The shot owns one provider selection per operation, with independent values keyed by placement and component. Re-selecting a provider previews all affected rows. A partial replacement that cannot honor all active values is refused. The client can select an offered ID but cannot supply trusted pins, slot numbers or application evidence. The host obtains the resolved source, implementation and node digests from the admitted inventory, binds them to the shot revision and recomputes the target mapping at compilation. Recheck that exact selection at edit and submission. A stale revision yields a conflict before job creation. The worker must attest actual execution against the same job, request digest, provider pin and targets. A copied preview or boolean alone fails SM-8.

**Worked starting shot.** CLI, App and Retake share one authored shot. Extend the [Plan 126 validator](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L48-L55) with a versioned migration in SM-7. The proposed stored v2 excerpt uses illustrative media IDs and short server-issued pins. Old readers must refuse unsupported writes. Preserve the existing use vocabulary and note, step, clip and take semantics.

```yaml
version: 2
inputs:
  - {input_id: actor, media: m1, note: Actor portrait}
  - {input_id: street, media: m2, note: Street reference}
  - {input_id: motion, media: m3, note: Blockout with sound}
  - {input_id: voice, media: m4, note: Voice reference}
controls:
  - binding: {operation: reference.strength, version: 1, provider: ramp.strength, digest: p7}
    values:
      - {input_id: street, component: image, value: 0.65}
      - {input_id: motion, component: video, value: 0.30}
      - {input_id: motion, component: soundtrack, value: 0.45}
      - {input_id: voice, component: audio, value: 0.50}
```

**Resolved H3 projection.** The following is derived for the saved-provider variant at r12. Resolve media in the project and apply the chosen recipe. Never persist this second form or accept ports from clients. Reuse the compiler's [tag bindings](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/stages.py#L242-L261). Join input ID to compiled occurrence and component, then to the verified port. A label, array index or media ID cannot identify a placement. A source pointing at an approved take must be rechecked if the approved clip changes.

```yaml
media:
  - {id: actor, asset: actor.png, role: reference, modality: image}
  - {id: street, asset: street.png, role: reference, modality: image}
  - {id: motion, asset: blockout.mp4, role: reference, modality: video, audio: true}
  - {id: voice, asset: voice.wav, role: reference, modality: audio}
controls:
  - binding: {operation: reference.strength, version: 1, provider: ramp.strength, digest: p7}
    values:
      - {input_id: street, component: image, value: 0.65}
      - {input_id: motion, component: video, value: 0.30}
      - {input_id: motion, component: soundtrack, value: 0.45}
      - {input_id: voice, component: audio, value: 0.50}
```

[Effective order](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L124-L170) is actor → Picture 1 (neutral), street → Picture 2, motion → Video 1, motion.soundtrack → Audio 1, voice → Audio 2. Propose independent soundtrack strength, neutral unless set. With audio off refuse an active soundtrack value. Once reset, voice becomes Audio 1. Recompute the table per arrangement and evaluated branch. Refuse mismatched layouts until supported. Reject duplicate IDs, out-of-range values and ambiguous providers. Preserve explicit provider and implementation pins on replay. Select the qualified used kind for conflict checks. Disabled or missing providers keep saved intent visible with reset or restore.

[Host checks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1578-L1601) match node pins to [engine sources](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/generation/engine_facts.py#L269-L275) and declared classes to emitted classes. Declare only the adapter class, package or lock private RAMP dependencies with their MIT notice. Prefer the verified recipe path. If needed, admit only selected, independently approved pins without weakening reconciliation. Emit one `MODEL → MODEL` node at `before_sample` with a canonical STRING binding. Build [one anchor list and apply once](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/nodes.py#L290-L340) with share, full_at 1, both branches, matched early/late, binding 1, body both, full clip, outside 1.

[The kit rejects changes to optimized_attention_override](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/pack_testkit.py#L319-L328). Measure the keyed diffusion wrapper, override and temporary replacements per actual double block. Only weights currently have [wildcard overlap](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L91-L96). Test stock [ModelAttentionBackend](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L1976-L1979) as predecessor. Require a strict pack-owned hook or verified upstream equivalent. Validate nonempty groups and expected vision spans, required calls per block and actual kernel. Bind observed results to the worker attempt and table digest. A controller may recover only matching completed evidence. Missing, stale or degraded execution cannot authorize an output.
