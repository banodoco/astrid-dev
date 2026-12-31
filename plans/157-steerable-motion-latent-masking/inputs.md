# Inputs — Steerable Motion Latent Masking

[Plan](plan.md) · [Tasks](tasks.md) · [Card check](evidence/card-check.md)

## Planning evidence

**Scope decision:** Accepted — owner approved D1=(a) bounded projection contract and D2=(a) one final independent review round on 31 December 2026 ([`#5140/8239283628`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8239283628)), preferring Release 19 before the joined default-bundle qualification (or independent prep + R20 landing if it would jeopardize freeze), `$0` CPU only, no additional GPU spend or publication authority.

**Prior art:** Traced on 31 December 2026 in Steerable Motion `29cd2d7b89576b235fc6ad025d087ef9a7e6f152` (historical pre-`LM-1` anchor) and [the pinned H3 donor](#source-identities).

- **Plan 141** already gathered the mask evidence this plan builds on: [latent masks](../141-steerable-motion-extraction/evidence/latent-masks.md) records the paired AV setters, the eight-tick audio feather and the provider-continuation refusals, and its inputs reserve mask-semantic changes for a separate proposal.
- **The pinned H3 donor** supplies the pieces to reuse: the fractional V2V encoder, the paired writer and the backed-keyframe nodes named in [Source identities](#source-identities). None of them projects a creator's intent onto the model grid by itself.
- **The Ablejones reducer** ([drozbay/MaskVidExperiments `c32ed8c1`](https://github.com/drozbay/MaskVidExperiments/blob/c32ed8c17e6fe892a174ebf25fe98b1317de97fb/nodes_mask_to_latent.py#L315-L343)) solves the same temporal grouping. Its geometry was learned from and is not vendored or required, because the package is GPL-3.0.
- **#864** is the friction report that prompted the request. Plan 149 RS1.15 [D12](https://github.com/banodoco/astrid-agent/blob/132580d204ca0fc54cdbcf83fc82ff7601a02a08/evidence/149-mod1-dependency-ledger/ledger.md#L454-L478) records the product-versus-minimum overlap conflict, and Plan 151's [implementation](https://github.com/banodoco/astrid-agent/blob/d994bcc99f6882e7fa59de3db469419efbb82f65/astrid/packs/h3_av/shared/references.py#L375-L392) defines the minimum. Negative finding: no existing plan owns the grid projection, and the removed Agent donor must not be resurrected.

**Approach:** Reuse the existing paired H3 masking, source encoder and backed-keyframe nodes, and add the one missing grid projection between the compiler's resolved intent and those consumers. Rejected: a generic `SetLatentNoiseMask` path, because [ComfyUI fills missing AV streams with ones](https://github.com/Comfy-Org/ComfyUI/blob/6bfaacc67c2103481e5f0c84d75257cd0581d86a/comfy/samplers.py#L1297-L1314); timestamp snapping alone, which moves beats and fixes neither the spatial nor the audio projection; a new masking mode or second sampler, which no consumer needs; and vendoring the GPL-3.0 reducer.

**Challenge:** Reviewed — [sense-check-r1.md](evidence/sense-check-r1.md): independent read-only `plan_judgment` sense-check (`aws/us.anthropic.claude-opus-5-5`) on `678effc2` against `banodoco/Steerable-Motion@29cd2d7b89576b235fc6ad025d087ef9a7e6f152` ([sense-check-r1.md](evidence/sense-check-r1.md)) returned **HOLD** on one blocking finding (`F1`) plus seven non-blocking findings (`F2`–`F8`). All eight were adopted below, and a fresh independent read-only `aws/us.anthropic.claude-opus-5-5` bounded re-check on the edited `plan.md:26-27` and `tasks.md:9` returned **ACCEPT** (F1 resolved on both points):
- **F1 (blocking — adopted):** Added explicit per-class temporal pooling (`max` for grants, `min` for holds/restrictions) and group-constant broadcast back to `[R, Hv, Wv]` in `plan.md` and `LM-1`, plus the two partial-group proof cases (hold on frames 18–19 only; grant on frames 18–19 only).
- **F2 (non-blocking — adopted):** Clarified in `plan.md` and `LM-4` that `MiniMaxH3CustomKeyframesMasked` is donor-pinned at `361624fb` and must be added to `continuation` node requirements (`h3/generation.py:49`) with declared native ports, naming the affected continuation goldens.
- **F3 (non-blocking — adopted):** Added explicit `141/R1.4-sm` writer wait (`hooks.py`, `tests/test_h3_pack_parity.py`) on `LM-2`/`LM-4`/`LM-5`, named `hooks.py:401-402,529-537` in `LM-4`, and added `generation/stages.py` to serialized writers.
- **F4 (non-blocking — adopted):** Named the exact superseded mask/audio/continuation golden cases in `tasks.md` while keeping every other parity golden byte-identical.
- **F5 (non-blocking — adopted):** Removed `schemas/request.v2.json` from `LM-4`'s default scope (byte-pinned against donor in `tests/test_h3_pack_parity.py:41-47,236-245`; suffix stills are compiler-gated).
- **F6 (non-blocking — adopted):** `LM-1` defines the canonical `1,4,4,4,4` group helper in `h3/timing.py` (avoiding circular import with `h3/generation.py:17`); `LM-2` (first `h3/generation.py` writer) delegates `still_chunk` to it.
- **F7 (non-blocking — adopted):** Added the `_native_workflow_sources` stale-digest mutation refusal test directly to `LM-1` while keeping end-to-end replay in `LM-5`.
- **F8 (non-blocking — adopted):** Added pinned CPU paired-setter tensor shape/value assertions directly to `LM-2` and `LM-3` (including `frame_load_cap == Ta` in `LM-3`).

**Proof and limits:** Completion is stated in [plan.md](plan.md#completion). Proof is generated CPU tensors and decoded synthetic media: nested sampler-entry tensors, independently verified protected RGB and PCM, truthful dry-run and receipt spans, stale-binding refusal and equivalent installed execution. Deliberately not claimed: live GPU quality, aesthetics, seams, motion quality, real creator media, product tests or any paid run. Two-hosted-run assumptions remain open until the owner authorizes them.

**Review rounds:** 1 final round (`R`, at most 1 round; no intermediate stop) — approved by owner on 31 December 2026 ([`#5140/8239283628`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8239283628)).

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits. Owner approval [`#5140/8239283628`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8239283628) (31 Dec 2026); Lead placement & go recorded on `#5140` / `#4869` after `plan_judgment` sense-check ([sense-check-r1.md](evidence/sense-check-r1.md), F1 resolved & re-checked ACCEPT). Base: `banodoco/Steerable-Motion` `release/19/main@29cd2d7b89576b235fc6ad025d087ef9a7e6f152` → `release/19/plan-157`. `$0` CPU only; zero additional GPU spend or publication authority. **Check-ins:** Fast Pulse. Stop on pause or closure.

## Owner decisions

- **D1: Scope — DECIDED `(a)` (owner, 31 Dec 2026, [`#5140/8239283628`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8239283628)).** Bounded projection contract approved.
- **D2: Review budget and placement — DECIDED `(a)` (owner, 31 Dec 2026, [`#5140/8239283628`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8239283628)).** One final independent review round (`R`, at most 1), placed in Release 19 under `steerable-motion-orchestrator` (`#4869`) starting `LM-1` first; if freeze would be jeopardized, continue independent preparation and propose R20 landing.

## Source identities

| Repository | Active pack-PR pin (`release/19/main` post-`LM-1`, `Steerable-Motion#135`) |
| --- | --- |
| `Steerable-Motion` | `9d6d4b2a841a797fcaace32fca0b0122129fabe2` |

- Historical pre-`LM-1` anchor `29cd2d7b89576b235fc6ad025d087ef9a7e6f152` — `h3/generation.py:742-780,1191-1229,1551-1624,2164-2290`; `generation/compile.py:305-455,1267-1340,1853-1924`; `generation/take.py:54-74`; `extensions/vibecomfy.workflows/hooks.py:398-435,526-537`.
- Pinned H3 donor `361624fb406b63eb6694442eac6c895fc1533a70` — [fractional V2V](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/h3_v2v_fractional.py#L191-L250), [paired writer](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/existing_video_extension.py#L1105-L1240), [backed keyframes](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/blob/361624fb406b63eb6694442eac6c895fc1533a70/nodes.py#L1563-L1700).
- astrid-dev: the plan branch is `plan/steerable-motion-default-latent-masking`, cut from `368fe3945bb1e828b835e13239f0a117ebe2f779`. Steerable Motion changes land by pack pull request once the owner authorizes a base. Existing parity fixture anchors: `tests/test_h3_pack_parity.py:236-245,535-549,595-643,682-750`.

## References

- [Plan 141 mask evidence](../141-steerable-motion-extraction/evidence/latent-masks.md) and its [inputs](../141-steerable-motion-extraction/inputs.md)
- [Plan 151 open H3 control layer](../151-open-h3-control-layer/plan.md) and [Plan 149 composable signals and modulation](../149-composable-signals-and-modulation/plan.md), which own reference and minimum-overlap semantics
- [Plan 107 H3 passes](../107-h3-passes/plan.md), which owns the sampled-frame map this plan consumes
- [Card check](evidence/card-check.md) — each card's route and wait
