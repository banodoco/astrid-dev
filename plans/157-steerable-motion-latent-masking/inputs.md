# Inputs — Steerable Motion Latent Masking

[Plan](plan.md) · [Tasks](tasks.md) · [Card check](evidence/card-check.md)

## Planning evidence

**Scope decision:** Pending — the owner asked for default model-aligned masking in the 30–31 December 2026 planning conversation, and this draft is the bounded post-parity follow-up that answers it, but no end state is recorded yet and no activation is implied. Next: the owner answers D1 and D2 in [Owner decisions](#owner-decisions) after reading the independent challenge below.

**Prior art:** Traced on 31 December 2026 in Steerable Motion `29cd2d7b` and the pinned H3 donor.

- **Plan 141** already gathered the mask evidence this plan builds on: [latent masks](../141-steerable-motion-extraction/evidence/latent-masks.md) records the paired AV setters, the eight-tick audio feather and the provider-continuation refusals, and its inputs reserve mask-semantic changes for a separate proposal.
- **The pinned H3 donor** supplies the pieces to reuse: the fractional V2V encoder, the paired writer and the backed-keyframe nodes named in [Source identities](#source-identities). None of them projects a creator's intent onto the model grid by itself.
- **The Ablejones reducer** ([drozbay/MaskVidExperiments `c32ed8c1`](https://github.com/drozbay/MaskVidExperiments/blob/c32ed8c17e6fe892a174ebf25fe98b1317de97fb/nodes_mask_to_latent.py#L315-L343)) solves the same temporal grouping. Its geometry was learned from and is not vendored or required, because the package is GPL-3.0.
- **#864** is the friction report that prompted the request. Plan 149 RS1.15 [D12](https://github.com/banodoco/astrid-agent/blob/132580d204ca0fc54cdbcf83fc82ff7601a02a08/evidence/149-mod1-dependency-ledger/ledger.md#L454-L478) records the product-versus-minimum overlap conflict, and Plan 151's [implementation](https://github.com/banodoco/astrid-agent/blob/d994bcc99f6882e7fa59de3db469419efbb82f65/astrid/packs/h3_av/shared/references.py#L375-L392) defines the minimum. Negative finding: no existing plan owns the grid projection, and the removed Agent donor must not be resurrected.

**Approach:** Reuse the existing paired H3 masking, source encoder and backed-keyframe nodes, and add the one missing grid projection between the compiler's resolved intent and those consumers. Rejected: a generic `SetLatentNoiseMask` path, because [ComfyUI fills missing AV streams with ones](https://github.com/Comfy-Org/ComfyUI/blob/6bfaacc67c2103481e5f0c84d75257cd0581d86a/comfy/samplers.py#L1297-L1314); timestamp snapping alone, which moves beats and fixes neither the spatial nor the audio projection; a new masking mode or second sampler, which no consumer needs; and vendoring the GPL-3.0 reducer.

**Challenge:** Pending — the standard `plan_judgment` sense-check has not run on this draft. Next: a fresh independent reviewer takes the exact draft commit against its baseline and challenges shared-grant semantics, suffix ownership and the source-to-delivery witnesses; its report is attached here before any greenlight.

**Proof and limits:** Completion is stated in [plan.md](plan.md#completion). Proof is generated CPU tensors and decoded synthetic media: nested sampler-entry tensors, independently verified protected RGB and PCM, truthful dry-run and receipt spans, stale-binding refusal and equivalent installed execution. Deliberately not claimed: live GPU quality, aesthetics, seams, motion quality, real creator media, product tests or any paid run. Two-hosted-run assumptions remain open until the owner authorizes them.

**Review rounds:** Pending — one final round is recommended rather than several, because the projection contract is settled or broken by the distinguishing fixtures named on the cards. Next: the owner confirms the number in D2.

**Run start:** Pending — no run is authorized. Next: the owner selects the release and the accountable holder, and the Lead then reconciles the exact pins and shared writers before any card starts.

## Owner decisions

- **D1: Scope.** Options: (a) the bounded projection contract in this plan, (b) also add a new masking mode or second sampler, (c) leave masking as it is and close the request as declined. Recommendation: (a), because it is the smallest change that makes masks predictable for creators; default if unanswered: no implementation starts.
- **D2: Review budget and placement.** Options: (a) one final review round with no intermediate stop, on an authorized post-parity pack base, (b) zero rounds and land on the cards' focused proofs alone, (c) more rounds with an earlier stop. Recommendation: (a); default if unanswered: no run starts and no review is booked.

## Source identities

- Steerable Motion `29cd2d7b89576b235fc6ad025d087ef9a7e6f152` — `h3/generation.py:742-780,1191-1229,1551-1624,2164-2290`; `generation/compile.py:305-455,1267-1340,1853-1924`; `generation/take.py:54-74`; `extensions/vibecomfy.workflows/hooks.py:398-435,526-537`.
- Pinned H3 donor `361624fb406b63eb6694442eac6c895fc1533a70` — [fractional V2V](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/h3_v2v_fractional.py#L191-L250), [paired writer](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/existing_video_extension.py#L1105-L1240), [backed keyframes](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/nodes.py#L1563-L1700).
- astrid-dev: the plan branch is `plan/steerable-motion-default-latent-masking`, cut from `368fe3945bb1e828b835e13239f0a117ebe2f779`. Steerable Motion changes land by pack pull request once the owner authorizes a base. Existing parity fixture anchors: `tests/test_h3_pack_parity.py:236-245,535-549,595-643,682-750`.

## References

- [Plan 141 mask evidence](../141-steerable-motion-extraction/evidence/latent-masks.md) and its [inputs](../141-steerable-motion-extraction/inputs.md)
- [Plan 151 open H3 control layer](../151-open-h3-control-layer/plan.md) and [Plan 149 composable signals and modulation](../149-composable-signals-and-modulation/plan.md), which own reference and minimum-overlap semantics
- [Plan 107 H3 passes](../107-h3-passes/plan.md), which owns the sampled-frame map this plan consumes
- [Card check](evidence/card-check.md) — each card's route and wait
