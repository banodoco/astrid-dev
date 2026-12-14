# Steerable Motion · four default extensions

14 December 2026 · [Owner ruling](../../../18.md#rulings) · [Lane](../../briefs/steerable-motion.md) · [Release 17 handoff](steerable-motion-readiness.md)

## Source and installation

One project owns the generator and four first-party packs. Every child has its own manifest, documentation, tests and contribution under `extensions/steerable_motion.provider/`. Independent third parties can implement the same point. Retake remains a separate caller in poms_packs.

```text
Steerable-Motion/                       Installed collection
  pack.yaml                               steerable_motion/pack.yaml
  extensions/points/provider.yaml
  extensions/vibecomfy.workflows/
  generation/  providers/  h3/
  subpacks/
    nkd/pack.yaml                         nkd/pack.yaml
    ramp/pack.yaml                        ramp/pack.yaml
    dials/pack.yaml                       dials/pack.yaml
    context_smashing/pack.yaml            context_smashing/pack.yaml
```

This illustrative root manifest excerpt shows the two separate VibeComfy dependencies. The Python requirement shown is unbounded. EX-1 must specify tested version bounds before EX-5 checks incompatibility. Confirm the [tested Python distribution range and all direct imports](../../../../plans/141-steerable-motion-extraction/evidence/vibecomfy.md#what-authors-declare) against the release interpreter. The engine recipe owns the exact revision. The four companions are preselected on an approved fresh install. Show the individual choices before confirmation. None is required for stock H3.

```yaml
id: steerable_motion
dependencies:
  packs: [vibecomfy]
  python_requirements: [vibecomfy]
default_addons: [nkd, ramp, dials, context_smashing]
```

Each child requires `steerable_motion`. Retain additional actual requirements such as VibeComfy for NKD. Membership in the repository grants no permissions and creates no dependency. Derive which host to display from the declared point. No second pack type, parent field or mirrored declarations.

**142/PK-10** stages a reviewed bundle explicitly. Resolve only immediate `subpacks/<id>/pack.yaml` children at the selected revision. Validate IDs, paths, unique ownership and allowed files before staging. Reject conflicting or repeated IDs, mismatched paths, links, further nesting and unapproved source substitutions. Leave ordinary repositories untouched. Never turn arbitrary nested manifests into an automatic discovery path.

- Project the host without the source collection, then stage each approved child separately. Do this before validation and digest comparison on both initial fetch and recheck. Keep the existing [pack digest](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/identity.py#L42-L89) unchanged. Carry each source path through [companion staging](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/transaction.py#L1368-L1378) and [selection](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/transaction.py#L1529-L1539). The existing ID-as-path assumption fails for nested sources.
- Generate flat release copies in poms_packs. Keep one approved release repository and revision, with separate digests. Record upstream commit and paths in build evidence. Keep the release pin schema unchanged. Specify [requested_packs](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/defaults.py#L184-L194) with the host and unrelated roots. All four approved child pins must remain optional. Without approved same-origin pins a direct checkout offers the host alone with an explanation.
- For local development, stage the same layout into a separate collection. Edit one child and rebuild. Verify only its payload digest changes. For an update of the pinned distribution, re-pin and validate the whole group. Never modify the host to add or remove a third-party extension.
- **142/PK-8** reuses the 116 P1-S selected-pack logic where landed for repair and rollback. Persist explicit declines on successful confirmation only. Check all 16 selections including host only. Cancel and crash cases must leave the previous generation usable.

**Planning probe.** On Agent `cc6087ef`, a synthetic nested child changed the root digest. Staging copies separately and changing only RAMP left the other four digests unchanged. The existing `select_default_addons` returned the requested host and correct remaining set for all 16 combinations of prior removals with synthetic matching pins. PK-10 staging and PK-8 first-install decline persistence still require implementation and tests.

## Upgrades

**141/EX-7 and EX-8** own this migration, including an interrupted upgrade, replay and complete rollback.

| Prior identity | Release 18 treatment |
| --- | --- |
| `h3_av` | Replace with `steerable_motion`. Retarget the provider point once. Preserve old receipts verbatim. |
| `h3_nkd_steering` | Rename to `nkd`, including action and skill references, default inventory, settings and prior opt-outs. Refuse an unrelated existing `nkd` collision with a remedy. |
| `dials` | Keep ID and asset identity. Move the reviewed provider to the new source. Recheck the independent loader pin. |
| `h3_experiments` | Only an explicitly compatible Omni Reference Blend record can migrate to `context_smashing`. Require a fresh preview before activation. Honor prior declines. Preserve other saved requests with an explanation and restore or reset path. Never convert an unrelated effect into a blend. |
| Existing independent installs | Preserve source ownership, disabled states and explicit removals. Do not silently replace a user's copy with a managed default. |

## Context Smashing

[Plan 67](../../../../plans/67-h3-community-steering/plan.md) calls this **Omni Reference Blend**. Publish one operation, `context_smashing.omni_reference_blend`. Include only the [pinned blend](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/14cc4824d965f7c900b427b4d2d0241c8e7df58c/conditioning/reference_blend.py#L37-L110), its required helper and notices in a scoped worker entry. Register only `H3ExperimentsOmniReferenceBlend`. Exclude Mask Profile, Virtual Head Start, Timeline Forward Offset, both regional guiders, the masked guider and Continuation Sampler from runtime registration, inventory, help and templates. Keep the existing upstream name in attribution.

The [staged provider refuses the operation](https://github.com/banodoco/poms_packs/blob/d6bf19b4e14c3dc86c5a15d795a520d2456b7d29/h3_experiments/admit.py#L13-L14). [Preparation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/prepare.py#L758-L765) creates one Omni branch. [Generation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L2036-L2080) shares references across branches and joins them before the current post-join transform. Feeding that one value twice would make the control ineffective.

1. **SM-15 → RS1.** Preview two independent roles A and B, prompt and ordered reference placements for each, and two independent ratios from 0 to 1, each initially 0.5. A mix of 0 uses A. A mix of 1 uses B within A’s token layout. Preserve A's token layout and explain any truncation or zero-padding of B. Surface the effect of swapping inputs. Never infer a pair from two unrelated references.
2. **SM-16.** Add a versioned, typed pair reducer to the existing point schema, validation and compiler. Keep two branch-local encodes through request, preparation, snapshot and graph. Use the reducer in place of the ordinary join, before guides, producing one conditioning value for one sampler. No second compiler or global graph API. Preserve the stock path when absent. Check other supported clients can reject the new requirement cleanly.
3. **SM-18.** Accept one entry per input, equal nonempty image or silent video slot counts, matching kinds and latent dimensions. Reject reference audio, attached soundtracks, pre-applied hooks, control, guides and gating that would be discarded. Keep both ratios independent. Preserve a matching worker mix report, ordered input IDs and digests, node identity and job attempt. Refuse an unsupported combined effect such as RAMP on a target whose identity disappears in the blend. Installing both must leave each usable alone.

**CPU observation.** A synthetic probe of the pinned implementation and its curve helper used Torch 2.15.0 on CPU and supplied the ComfyUI frame grouping constant `(1,4,4,4,4)` via a stub. A = [0,2,4] and B = [4,6] at context mix 0.25 yielded [1,3,3] after padding. Latents 0 and 4 at mix 0.75 yielded 3. The probe checked A tags, reverse truncation and a linear reference curve. Ten invalid-input cases refused. This establishes tensor behavior only. The first release requires the two constant controls. A reference curve is independent of generated clip timing.

## Release proof

**SM-10** joins the five projected trees, after the stock EX-5 baseline and PK-4 transport proof. Inspect both direct and released sources and all opt-outs through repair, update, rollback and re-add. Exercise the clean default with no node or weight fetch during install. Confirm that removing one child leaves the host and other children intact.

**SM-11** requires approved live evidence for affected jobs. Retain the RAMP same-seed gate. Compare stock with NKD Event Curve, Dials using a named admitted asset, and Context Smashing at asymmetric settings with a real report. Capture the selected engine, worker source, used node classes, effects, output and cost per case. The [Dials loader](https://github.com/banodoco/poms_packs/blob/d6bf19b4e14c3dc86c5a15d795a520d2456b7d29/dials/node-source.json#L16-L31) is unprovisioned at inspection. Verify its retained or replacement immutable pin, the library asset, exactly one rack implementation and measured effects before claiming support. Never ship dial weights by implication. Hold any unverified default and take a proposed change to the owner before reducing the four-pack target.
