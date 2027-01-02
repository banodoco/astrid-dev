# Steerable Motion Latent Masking

**Project:** Steerable Motion Latent Masking

**Goal:** Creators can lock stills, continue footage and edit narrow moving regions or sound without the sampler shifting, weakening or losing their masks, and every protected pixel and audio sample stays exact in delivery.

**Status:** active

**Owner:** steerable-motion-orchestrator

**Estimate:** 7–10 engineering days of CPU implementation and proof. Any live qualification is separate and is not authorized by this record.

**Waiting on:** the `157/R` review — an independent read of the merged pack candidate on `banodoco/Steerable-Motion` `release/19/main@4827121a6819` (receipts `#6775/8281486124`; `LM-2`..`LM-5` landed as `#137` `ee50b2158cd9`, `#138` `966bc1de6572`, `#139` `b3367e86f812`, `#140` `4827121a6819`); nothing lane-side is still waiting to dispatch. Single-writer file locks govern `generation/compile.py`, `h3/generation.py`, `providers/contributions.py`, and parity fixtures.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [catalog](../index.md).

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary)

## Outcome and scope

Creators get one Steerable Motion-owned projection contract: **the creator specifies what may change and what must stay; the model adapter determines which sampler cells can represent it.** The existing H3 compiler keeps resolving occurrences, permissions, restrictions and the sampled-frame map, and gains a target-model grid step instead of each caller hand-writing masks.

The projection rules this plan implements:

- **Grid.** Sampled `R = 5 + 17k` frames become `Tv = 2 + 5k` video latents, with repeating `1, 4, 4, 4, 4` temporal coverage, 16×16 image pixels per latent and unified 2×2 latent patches. Padding and the sampled origin are accounted for before grouping.
- **Semantics.** White means generate. Temporal and regional edit grants combine with `max`; holds and restrictive claims combine with `min`. Grants and restrictions are combined separately before restrictions are applied, so an unrestricted neighbour cannot reopen a hold. **Per-class temporal pooling and broadcast (sense-check F1):** inside each temporal latent group, grants pool to the latent cell by `max` and holds/restrictions pool to the latent cell by `min`; once combined per cell, the projection broadcasts each cell value back across all frames of its group (`[R, Hv, Wv]`), so the kept V2V `mask_temporal_reduce="max"` reducer is an exact identity on the projected raster and an unrestricted neighbour frame inside a 4-frame group can never reopen a partial hold. This adopts the minimum semantics agreed in Plans 149 and 151 rather than the legacy multiplicative overlap: two overlapping 0.5 holds give 0.5, not 0.25. No new spatial-attention capability is added.
- **Video path.** The existing V2V encoder and temporal reducer are kept and given spatially prepooled, group-constant `[R, Hv, Wv]` rasters (broadcast from each projected latent cell), or a static singleton. Compressed `Tv` frame counts are never sent to its `source_mask`. Provider-only video is passed as `[Tv, Hv, Wv]` directly through the paired H3 setter.
- **Stills.** A hard `hold: chunk` means a backed image latent plus protection, using the donor-pinned `MiniMaxH3CustomKeyframesMasked` at `361624fb` (added to the `continuation` node requirement at `h3/generation.py:49` with declared native ports in `LM-4`, per sense-check F2) for sparse hard anchors, including suffix holds after the existing prefix initializer. `hold: frame` stays soft guidance plus exact one-picture composition. Ordinary references and timed guides remain conditioning. Collisions, protected-prefix overlap and ambiguous mappings are refused before sampling, and only multiples of 17 form singleton groups.
- **Context and custody.** The native `39 + 51k` context, its paired AV masks and the eight-tick audio feather are preserved. Suffix stills map against `origin = source_frames − context_frames`, not global frame zero. Source custody, `lead_in` take ranges and the original prefix RGB and PCM are preserved.
- **Audio.** `Ta = round(R × 40 / 24)`. Actual 48 kHz sample grants integrate over 1,200-sample ticks, with fixed PCM priority and overlapping restrictions rounded toward protection, and are emitted as `[Ta, 1, 1]` to the existing paired setter, producing `[1, 1, 2, Ta]`. The 24 Hz intermediate and the linear resampling are removed, and generic `SetLatentNoiseMask` is never used to overwrite paired masks.

Deferred, and out of scope: no new masking mode, no provider primitive, no second sampler, no MVEx dependency, no SDK abstraction, no automatic timestamp snapping, no editing of kept prefixes, no time-warp and no new multipass mechanism. The project is recorded as a new queued, unassigned post-parity plan; it changes no existing plan, completed task, review budget, release allocation or lane permit.

## Existing work and decision

The [planning evidence](inputs.md#planning-evidence) traces the actual source rather than assuming it. Paired H3 masking, the V2V source encoder and the backed-keyframe nodes already exist and are reused; what is missing is the grid projection between the compiler's resolved intent and those consumers. Plan 141 explicitly reserves mask-semantic changes for a separate proposal, Plan 70 requires continuation work in its own plan and Plan 140 excludes mask changes, so a new plan is the smallest sound home for the work.

Rejected: teaching each caller to build its own mask raster; a generic `SetLatentNoiseMask` path, because ComfyUI fills missing AV streams with ones and would silently rewrite the paired masks; snapping timestamps to latent boundaries alone, which moves beats and fixes neither the spatial nor the audio projection; and vendoring the Ablejones reducer, whose GPL-3.0 package is read for its geometry only.

## Sequence and readiness

LM-1 lands the model-owned projection first. LM-2, LM-3 and LM-4 then progress together, and LM-5 joins them before the single read-only review round. Independent fixtures can be built concurrently, but writes to `generation/compile.py`, `h3/generation.py`, the canonical provider contract and the parity fixtures serialize behind one writer at a time. Nothing here needs a live GPU gate, a paid machine or a new dependency. Exact proofs and the fixture arithmetic are in [tasks.md](tasks.md); recording this plan authorizes no implementation.

## Interfaces and handoff

Consumes: Steerable Motion and the pinned H3 donor at the identities in [Source identities](inputs.md#source-identities), Plan 107's sampled-frame map, and the minimum-overlap semantics implemented by Plan 151 and recorded in Plan 149 RS1.15 D12. Produces: the projection contract plus generated fixtures, so another agent can rely on actual nested sampler-entry tensors, independently verified protected RGB and PCM, truthful dry-run and receipt spans, refusal of a stale binding, and equivalent execution once installed.

Compatibility limits: the arithmetic is pinned to the current H3 grid and context behaviour, so a donor change to `39 + 51k`, the eight-tick feather or the paired setter invalidates it and requires a written, reviewed update. Unrelated parity fixtures and donor goldens stay byte-identical; only the named mask/audio/continuation golden expectations superseded by `LM-2`, `LM-3` and `LM-4` in [tasks.md](tasks.md) are updated with explicit per-case assertions (sense-check F4). Product pull requests and the final integrated completion pull request are linked here when they exist.

## Completion

Generated fixtures prove the actual nested sampler-entry tensors, independently verified protected RGB and PCM, truthful dry-run and receipt spans, refusal of a stale binding, and equivalent execution once the pack is installed. The negative cases carry the proof: a wrong stream or shape, an altered protected byte and a stale projection digest must each fail.

Limits: this is CPU tensor and decoded-media evidence. No live quality claim is made, and GPU aesthetics, seams, motion quality, product tests and paid runs need separate authorization. Release membership, the accountable holder and the pack base remain the owner's decisions, recorded in [Owner decisions](inputs.md#owner-decisions).
