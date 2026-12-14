# Inputs — Steerable Motion for Astrid

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — [Owner direction recorded on #4790](https://github.com/banodoco/astrid-dev/issues/4790#issuecomment-7708438722). On 14 December 2026 the owner requested a project for [#4790](https://github.com/banodoco/astrid-dev/issues/4790), selected default delivery, then selected evolution of the existing Steerable Motion repository with the earlier code preserved and linked. The owner explicitly limited the repository transition to planning in this scope PR. This supersedes the issue's optional-only starting point and provisional pack name.

**Prior art:** Plan 66 provides the single typed compiler. [Schema](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/schemas/request.v2.json#L65-L76) and [normalization](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/request_v2.py#L666-L687) do not give references a strength field with durable internal identity. [Socket preparation precedes final reference binding](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1741-L1769). Plan 126's [recipe](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/docs/recipes/references.json#L28-L86) maps motion to a guide. Its [projection](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/core/generation/templates.py#L90-L123) only copies declared fields. Add a true video reference choice and preserve guide behavior.

**Approach:** A single global parameter cannot address two uses of one asset. Forking the compiler or building an arbitrary node graph language duplicates existing work. Reuse [provider admission](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L188-L238) and [Plan 116's selected binding precedent](https://github.com/banodoco/astrid-agent/blob/d4d4ab1d6940d660c571fd76f112003699241330/astrid/packs/h3_av/shared/contributions.py#L743-L763). Keep one control schema per target, one host resolver, one adapter call per active pass. The pack remains separately authored in Steerable Motion. Default distribution follows the existing atomic group.

**Challenge:** Reviewed — [Independent scope check](./evidence/sense-check.md) against 335d1ec321e323e5567594bd05a774ca69a134ef accepted the scope. Four nonblocking changes adopted. Maintainer review is still required.

**Proof and limits:** The 14 December source check used [RAMP bdb2ecc7](https://github.com/WASasquatch/ramp-comfyui/tree/bdb2ecc7779f5d8cd84736ec48c122331fd02189). Thirty upstream attention tests and thirteen tiny-model tests passed. With [ComfyUI 6bfaacc6](https://github.com/Comfy-Org/ComfyUI/tree/6bfaacc67c2103481e5f0c84d75257cd0581d86a), kitchen 0.2.35, aimdo 0.5.5 and Torch 2.15.0, a random two-block CPU H3 matched stock at neutral. Resetting each of four synthetic anchors changed both predictions. A missing Picture 9 returned stock with a warning. This is separate from the [Astrid test-kit environment](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/testkit/engine.json). No installed pack, full GPU, quality or performance claim follows.

[Upstream issue #1](https://github.com/WASasquatch/ramp-comfyui/issues/1) gives the exact unmodified dispatch repro. Two equal keys, strength 0.30, CPU → MPS → identical CPU in one process produced 0.15 → 0.2307692 → 0.2307692 on macOS arm64. CPU forward-mode autodiff also triggered persistence after an unsupported kernel. A fresh CPU process restored 0.15. Widened fallback is a [documented multiplier-only limitation](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/README.md#L129-L137). The potential defect is [session-wide failure caching](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/anchors.py#L288-L355). **Unverified on CUDA.** Qualify or refuse each actual call regardless of upstream resolution.

**Review rounds:** Pending — recommend RS1 at most one round on binding, delivery and runtime evidence before multiple consumers depend on them, then R at most one on the integrated result. Total two. Next: owner or delegated Lead confirms before readiness.

**Run start:** Pending — no implementation or release authorization. Next: record source tuple, landing, permissions, accountable manager and agreed GPU budget before execution.

## Owner decisions

- D1 · 14 December 2026 · Owner, project request for [#4790](https://github.com/banodoco/astrid-dev/issues/4790) · Include RAMP as a removable default companion to H3. Verify using a clean install and a retained opt-out.
- D2 · 14 December 2026 · Owner, follow-up in the same scope discussion · Use the existing Steerable Motion repository as the next version, retain and link its original code. Plan the transition only. No branch changes, release or implementation now.
- D3 · 14 December 2026 · Owner, scope clarification · Breaking ComfyUI Manager compatibility is acceptable. Keep the legacy source accessible without maintaining the old node entry points on main.

## Source identities

Research baseline [Agent R17 cc6087ef](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L27-L31) includes H3 and declares NKD. [Agent R18 104514d2](https://github.com/banodoco/astrid-agent/commit/104514d22d08c4533f7c78c0736168b990ec87d8) predated that landing at inspection. [67](https://github.com/banodoco/astrid-agent/commit/03cf5ea11f8a77275690855c58bc807bce404bd4), 116 and 126 are donors, including [input validation](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L159-L183) and [App inspector](https://github.com/banodoco/astrid-app/blob/a19f08f03d817af4ff6483c7160af98653c2401b/src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx#L202-L214). Refresh integrated release branches, pin every donor and record any retained changes before dispatch. No product landing branch is allocated.

**Repository cutover.** [Steerable Motion 1b18a647](https://github.com/banodoco/Steerable-Motion/tree/1b18a647f70528076156d6b9867d4684bab0e148) is the original ComfyUI package. [Manager clones the repo](https://github.com/Comfy-Org/ComfyUI-Manager/blob/eb5fefa46c76f68cfdc97071edcbf667a7d19efe/custom-node-list.json#L4271-L4281). Before any future cutover, freeze the then-current working revision on `legacy/comfyui` and an immutable release tag, retain notices, and link both in the README. Manager's git-clone entry follows the repository URL, with no legacy ref. Retire the obsolete listing via a separate request to the catalog maintainers at cutover. This cannot protect existing clones or stale catalogs. Announce the breaking change before the switch. Show existing users how to back up local changes, disable updates and use a separate checkout at the frozen SHA with the legacy dependencies. Test that recovery from a simulated update restores [the original registrations](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/SteerableMotion.py#L1055-L1073) on the legacy setup. Make Astrid the main README and install path. No dual runtime, migration of old workflows or promise of ongoing Manager support. Keep the reviewed H3 adapter separate from the archived node bundle.

**README handoff for cutover.** Put “Steerable Motion is now an Astrid pack” first. Follow it immediately with “Already using the ComfyUI nodes? Updating to this version removes those nodes. Use the archived ComfyUI version for existing workflows.” Link the old README, demos, license, branch, frozen commit and new install instructions. Publish the transition notice on the old version before changing the default branch contents. Do not repoint the old Manager identifier to an unrelated installer. Record the status of the separate retirement request. A delayed catalog update need not block the new pack.

For recovery, first back up the existing clone outside the custom nodes directory with local edits intact. Prepare a clean checkout outside that directory. Substitute the actual legacy SHA at cutover. The reviewed example below uses the investigation baseline.

```sh
git clone https://github.com/banodoco/Steerable-Motion.git Steerable-Motion-legacy
git -C Steerable-Motion-legacy switch --detach 1b18a647f70528076156d6b9867d4684bab0e148
git -C Steerable-Motion-legacy rev-parse HEAD
```

With ComfyUI stopped, install just that verified checkout under the original custom node folder name on the legacy setup, keeping it outside bulk updates. Restart and check the archived demo. Existing workflows remain on their old dependency set. Do not auto-rewrite them.

**Distribution.** [Current release validation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/release_manifest.py#L211-L223) requires one repository and commit across the default group. Generate a byte-verifiable release snapshot of the installable `steerable_motion/` subtree in [poms_packs](https://github.com/banodoco/poms_packs), beside NKD and Astrid Motion, from a reviewed upstream commit. Record origin, source and distributed tree digests, node pin and license. Never maintain a second editable copy. Publish the dedicated H3 worker node revision first. Then pin that immutable revision in the pack in a later commit so the manifest never needs to predict its own commit hash. If the integrated installer supports equivalent atomic independent pins, use that instead. Release preparation and consent freeze the full bundle. On interrupted staging keep the prior bundle, retry by digest and respect removal. The separate node install uses ordinary workflow setup only on selection.

## References

**Client fixtures.** Capture discovery and edits as versioned data in SM-2. Example discovery row for a configured strength provider and corresponding edit request follow. The edit returns the new revision or a conflict without changing other inputs. Derive fields from the admitted contribution. Never let a client set applicability or the provider pin.

```json
{"input_id":"street","component":"image","intent":"reference.strength","provider":"steerable_motion.ramp","availability":"available","schema":{"type":"number","minimum":0,"maximum":1,"default":1},"value":0.65}
{"shot_occurrence":"shot-7","input_id":"street","component":"image","control":"reference.strength","value":0.4,"expected_revision":"r12","request_id":"edit-9"}
```

**Proposed contract, illustrative only.** An admitted `h3_av.provider` contribution advertises the intent `reference.strength`, qualified kind `steerable_motion.ramp`, supported modalities, neutral default, bounds, help and presentation via the existing parameter schema machinery. Specialists use qualified control names. One binding carries only a provider's values plus the complete expected slot layout. No file paths or workflow handles come from authored JSON.

```yaml
reference_providers: {reference.strength: steerable_motion.ramp}
media:
  - {id: actor, asset: actor.png, role: reference, modality: image}
  - {id: street, asset: street.png, role: reference, modality: image, strength: 0.65}
  - {id: motion, asset: blockout.mp4, role: reference, modality: video, audio: true, strength: 0.30, soundtrack_controls: {reference.strength: 0.45}}
  - {id: voice, asset: voice.wav, role: reference, modality: audio, strength: 0.50}
```

[Effective order](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L124-L170) is actor → Picture 1 (neutral), street → Picture 2, motion → Video 1, motion.soundtrack → Audio 1, voice → Audio 2. Propose independent soundtrack strength, neutral unless set. With audio off refuse an active soundtrack value. Once reset, voice becomes Audio 1. Recompute the table per arrangement and evaluated branch. Refuse mismatched layouts until supported. Reject duplicate IDs, out-of-range values and ambiguous providers. Preserve explicit provider and implementation pins on replay. Select the qualified used kind for conflict checks. Disabled or missing providers keep saved intent visible with reset or restore.

[Host checks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1578-L1601) match node pins to [engine sources](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/generation/engine_facts.py#L269-L275) and declared classes to emitted classes. Declare only the adapter class, package or lock private RAMP dependencies with their MIT notice. Prefer the verified recipe path. If needed, admit only selected, independently approved pins without weakening reconciliation. Emit one `MODEL → MODEL` node at `before_sample` with a canonical STRING binding. Build [one anchor list and apply once](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/nodes.py#L290-L340) with share, full_at 1, both branches, matched early/late, binding 1, body both, full clip, outside 1.

[The kit rejects changes to optimized_attention_override](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/pack_testkit.py#L319-L328). Measure the keyed diffusion wrapper, override and temporary replacements per actual double block. Only weights currently have [wildcard overlap](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L91-L96). Test stock [ModelAttentionBackend](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L1976-L1979) as predecessor. Require a strict pack-owned hook or verified upstream equivalent. Validate nonempty groups and expected vision spans, required calls per block and actual kernel. Bind observed results to the worker attempt and table digest. A controller may recover only matching completed evidence. Missing, stale or degraded execution cannot authorize an output.
