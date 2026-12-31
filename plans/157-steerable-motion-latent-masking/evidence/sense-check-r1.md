# Plan 157 Sense-Check — Round 1 (`plan_judgment`)

- **Proposal:** `banodoco/astrid-dev#6742@678effc2e3d2edc9aed323f8a299a7573ceb4f2f` (Plan 157 — Steerable Motion Latent Masking)
- **Baseline:** `banodoco/Steerable-Motion@29cd2d7b89576b235fc6ad025d087ef9a7e6f152` (`release/19/main`)
- **Reviewer route:** `plan_judgment` / `aws/us.anthropic.claude-opus-5-5`. Fresh, independent and read-only. I wrote no part of Plan 157.
- **Verdict: `HOLD`**. One blocking finding (F1), fixed by a short edit to the plan text. `LM-1` can start as soon as F1 is applied. Every other finding is non-blocking and attaches to a later card.

## Rule 0 confirmations

These claims match the code at `29cd2d7b`:
- **Source ranges in `inputs.md#source-identities`:**
  - `compile.py:305-455` covers `_combined_strength_mask`, `_audio_time_mask` and `_resample_audio_mask`.
  - `compile.py:1267-1340` is `_bind_still_inputs`. `compile.py:1853-1924` is the still-canvas, prefix and continuation routing.
  - `take.py:54-74` is `take_range`.
  - `h3/generation.py:742-780` holds `still_chunk`, `still_frame_mask` and `bind_still_guides`. `1191-1229` holds `_socket_mask*`, `1551-1624` the prefix continuation and `2164-2290` `lower_masks`.
- **Grid:** `still_chunk` (`h3/generation.py:742-748`) already encodes the `1,4,4,4,4` grouping with singletons only at multiples of 17. `R=22` gives seven groups, and a hold at 17 gives `[1,1,1,1,1,0,1]`.
- **Continuation fixture:** `plan_continuation` (`h3/timing.py:212-255`) gives context 39, origin `360−39=321` and raw `smallest_h3_run_at_least(399)=413`. That yields `Tv=122` and `Ta=round(688.33)=688`. Anchors `[538,611,695]` map to local `[217,290,374]`, then to latents `[64,86,110]`. 374 is a singleton. Context 39 maps to latents 0–11 and ends on a group boundary, so no group straddles the context edge.
- **Origin mapping is necessary:** `_still_holds` (`generation/prepare.py:385-390`) chunks on the global frame. For example, `still_chunk(538)=[536,540]`, but the true local chunk is `[217,221]`, which is global `[538,542]`. The plan's `origin = source_frames − context_frames` matches `h3/generation.py:1600` and `compile.py:1907`.
- **Current semantics are multiplicative:** `_socket_mask_values` uses `*=` (`h3/generation.py:1199`), and the masks are combined with `MaskComposite(operation='multiply')` (`h3/generation.py:2252-2254`, `2272-2273`). The `[0.25]*4 + [0.125]*4` golden at `tests/test_h3_pack_parity.py:702-703` pins this. So the plan's statement of the Plan 149/151 `min` conflict is accurate.
- **Audio:** the 24 Hz intermediate plus linear resample is real (`compile.py:392-455`, `629`, `1339`, `1445`), and so is the eight-tick feather (`h3/generation.py` `_existing_video_context`, `audio_feather_ticks=8`). Generic noise-mask writes are already refused for providers (`providers/contributions.py:248-250`).
- **Sealed identity:** `_native_workflow_sources` hashes only `h3/generation.py` and `generation/compile.py` (`generation/prepare.py:349-359`). It is compared live at `compile.py:1571`, and every test helper recomputes it (`binding_support.py:170`, `test_socket_assembly.py:67`, `test_h3_pack_parity.py:512`). No stored fixture pins the value, so adding the projection module(s) breaks nothing.
- **Paths:** all 21 named paths exist. The five `tests/test_latent_*.py` files do not exist yet, which is correct because they are deliverables.

## Findings

### F1 — Rule for groups only partly covered by a hold or grant is unstated; the kept `max` reducer can reopen partial holds
- **Blocking: yes**
- **Evidence:**
  - Native V2V is lowered with `mask_temporal_reduce="max"` (`h3/generation.py:2251`).
  - Restrictions are multiplied into `source_mask` at R-frame resolution before that reducer (`h3/generation.py:2252-2257`).
  - Kept-owner spans are written into the still mask on arbitrary frame boundaries (`generation/compile.py:1296-1298`).
  - `plan.md` (Video path) keeps "the existing V2V encoder and temporal reducer" and feeds it "spatially prepooled `[R, Hv, Wv]` rasters". It never says the rasters are constant over each temporal group.
  - The `LM-1` proof (`tasks.md` LM-1) covers only a singleton hold at 17 and the boundary frames.
- **Impact:** Suppose a restriction or kept span covers frames 18–19 of the group 18–21. The donor `max` reducer then gives the whole latent group the unrestricted value from frames 20–21. An unrestricted neighbour reopens the hold, which is exactly what the Semantics bullet forbids. The plan says "max" for grants and "min" for restrictions, but it does not say whether that "combine" also applies when pooling cells inside a temporal group. That pooling rule is the core contract `LM-1` must implement. [INFERENCE: the donor reducer's exact pooling was not read, because the donor is not in the workspace. The `max` argument at `:2251` is enough to establish the risk.]
- **Smallest fix:** Add one sentence to plan.md (Grid/Semantics) and to the LM-1 scope:
  - Grants pool to each latent cell by `max`. Restrictions and holds pool by `min`.
  - The projection then broadcasts each cell value back across its R frames, so the kept `max` reducer is an identity on the projected raster.

  Also add two cases to the LM-1 proof: a hold covering frames 18–19 only, and a grant covering frames 18–19 only.

### F2 — `MiniMaxH3CustomKeyframesMasked` is not "existing pinned" in Steerable Motion
- **Blocking: no** (fix before `LM-4` starts)
- **Evidence:**
  - A repo-wide grep finds no match for `CustomKeyframesMasked`.
  - Only the unmasked `MiniMaxH3CustomKeyframes` is in a node requirement (`captured_continuation`, `h3/generation.py:254`).
  - The `continuation` requirement lists only `AudioVAECompatibility`, `ExistingVideoMaskedContext` and `AssembleExtension` (`h3/generation.py:49`).
  - No `_native_ports` wrapper for the masked class exists anywhere.
  - Node requirements flow into the snapshot (`providers/contributions.py:512-540`) and are identity-checked (`generation/compile.py:1598`, `generation/stages.py:640`). Parity goldens list the class inventory (`tests/fixtures/parity_goldens.json:1095`).
- **Impact:** For `LM-4`, Steerable Motion has to add the class to the continuation node requirement and declare its native ports. That changes the snapshot `node_requirements` and the class inventory in the continuation goldens. The plan currently implies nothing has to change. The donor class at `361624fb` is cited (`nodes.py#L1563-1700`), but I could not check it offline. [INFERENCE]
- **Smallest fix:** In plan.md (Stills) and the LM-4 scope, replace "existing pinned" with: "the donor-pinned `MiniMaxH3CustomKeyframesMasked` at `361624fb`, added to the `continuation` node requirement (`h3/generation.py:49`) with declared native ports". Name the continuation goldens whose expectations change.

### F3 — Writers on `LM-2`, `LM-4` and `LM-5` overlap live `141/R1.4-sm` files, and the card check does not name that wait
- **Blocking: no**
- **Evidence:**
  - `LM-2`, `LM-4` and `LM-5` all run and must edit `tests/test_h3_pack_parity.py`. The semantics change breaks the explicit product assertion at `:702-703` and the full-data `_assert_golden` comparisons at `:535-539`, `:692-700` and `:712-725`.
  - `LM-4` must edit `extensions/vibecomfy.workflows/hooks.py`, and not just "where necessary":
    - `:401-402` replaces the composition source with `prepared-still-source.mkv` whenever any timeline image exists, which would discard the prefix video.
    - `:529-536` re-points verification to the first still's occurrence.
  - Both files are under `141/R1.4-sm`. `card-check.md` lists LM-2 as waiting only on "LM-1 and the canonical provider handoff", and LM-4 on an unnamed "prefix writer reservation".
- **Impact:** None for `LM-1`, whose files (`h3/timing.py`, `h3/masks.py`, `generation/prepare.py`) do not overlap `141/R1.3-sm` or `141/R1.4-sm`. LM-2, LM-4 and LM-5 could otherwise be dispatched into a live permit.
- **Smallest fix:** In `card-check.md` and `tasks.md`, make LM-2, LM-4 and LM-5 wait explicitly on the release of `141/R1.4-sm` for `hooks.py` and `test_h3_pack_parity.py`. Change LM-4's "hooks.py … where necessary" to "hooks.py:401-402,529-537 (prefix-plus-stills composition and verification source)". Add `generation/stages.py` to the serialized-writer list, since both LM-3 and LM-5 write it.

### F4 — The parity goldens cannot "stay as they are" for the mask cases; name the ones being superseded
- **Blocking: no**
- **Evidence:**
  - `plan.md` (Compatibility limits) says "Existing parity fixtures and the frozen donor goldens stay as they are."
  - The following goldens encode the semantics this plan removes:
    - `mask_provider_only`: product values and R-length frames (`tests/test_h3_pack_parity.py:692-703`).
    - `mask_native_restrict`: `MaskComposite` multiply and `source_mask` inputs (`:712-726`).
    - The native-edit goldens carrying `source_mask` (`tests/fixtures/parity_goldens.json:2049,2334,3769,5484,5997`).
    - The still evidence carrying `resampled_40hz` (`compile.py:1339`).
- **Impact:** As written, "keep frozen" and "express new expectations explicitly" are ambiguous, which invites an unreviewed regeneration of the goldens.
- **Smallest fix:** In tasks.md, list the golden cases that LM-2, LM-3 and LM-4 intentionally supersede, with an explicit expected-value assertion per case. Keep every other golden byte-identical.

### F5 — `schemas/request.v2.json` is byte-pinned against the donor
- **Blocking: no**
- **Evidence:** `tests/test_h3_pack_parity.py:41-47` and `:236-245` pin both the raw SHA256 and the donor-canonical hash (with `controls` removed). The LM-4 scope lists `schemas/request.v2.json` "where necessary".
- **Impact:** Any edit outside `controls` fails both tests. Suffix stills appear to be refused by the compiler, not the schema (`compile.py:1859-1867`, `h3/generation.py:1565-1568`), so no schema edit is expected. [INFERENCE]
- **Smallest fix:** Remove `schemas/request.v2.json` from LM-4's scope, or state that any edit updates both pins explicitly on the card.

### F6 — The 1,4,4,4,4 geometry would end up in two places
- **Blocking: no**
- **Evidence:** `still_chunk` lives in `h3/generation.py:742-748` and is used by `prepare.py:385,891`. `h3/generation.py:17` imports `.timing` at module level, so `h3/timing.py` cannot import `still_chunk` back without a cycle. LM-1's scope excludes `h3/generation.py` but says "reuse the existing … still geometry".
- **Impact:** LM-1 will either add a second grouping implementation or need a write to the serialized file.
- **Smallest fix:** LM-1 implements the group function in `h3/timing.py`. The first holder of the `h3/generation.py` writer (LM-2 or LM-4) changes `still_chunk` to delegate to it, or deletes it and migrates its callers. Name that holder on the card.

### F7 — Sealed-identity negative witness lands only at `LM-5`
- **Blocking: no**
- **Evidence:** LM-1's scope adds the projection source to `_native_workflow_sources` (`prepare.py:349-359`). The stale-digest negative is proved only in LM-5. The compare at `compile.py:1571` already refuses generically.
- **Impact:** A projection module left out of `names` would go unnoticed for three cards.
- **Smallest fix:** Add one case to LM-1's proof: changing the projection module's bytes changes `_native_workflow_sources(job)`, and the change is refused at `compile.py:1571`. Keep the end-to-end stale replay in LM-5.

### F8 — Donor shape claims for the paired setter are proved only at the join
- **Blocking: no**
- **Evidence:** plan.md says provider-only `[Tv,Hv,Wv]` and audio `[Ta,1,1]` → `[1,1,2,Ta]` go through the paired setter. Today the setter receives R-length masks at full canvas size (`h3/generation.py:1215-1229`, `2270-2289`), and the audio transport loads `frame_load_cap=frames` with `force_rate=24` (`:2262-2265`). These claims depend on donor `existing_video_extension.py#L1105-1240`, which is not in the workspace. [INFERENCE]
- **Impact:** If the setter resizes or rejects latent-resolution input, LM-2 or LM-3 finds out only at LM-5.
- **Smallest fix:** Have the LM-2 and LM-3 proofs call the pinned CPU setter on a projected mask and assert the nested tensor shape and values. Have LM-3 assert that the loader's `frame_load_cap` equals `Ta`.

## Design sense-check (no further findings)
- **Grant/restriction separation:** combining grants with `max` and restrictions with `min`, separately and before restrictions are applied, is sound and matches the stated Plan 149/151 semantics, provided F1's pooling rule is added.
- **Singletons and clipping:** only multiples of 17 form singletons, which agrees with `still_chunk`. The delivered-tail clip is named (local 396–399 straddles the padding start at 399).
- **`take_range(drop)`:** `take.py:68-70` refuses anything other than one span, so the plan is right to require the whole suffix when stills split the permissions. It belongs in LM-4's scope as written.
- **Audio projection:** integrating 40 Hz ticks directly over 1,200 samples, with fixed PCM taking priority and overlaps rounded toward protection, removes a real distortion (`compile.py:446-455`).
- **Ceremony:** one review round, CPU-only proof and no new dependency fit the size of the change. No extra ceremony is warranted.

## Synthesis
- **What must be fixed first:** F1 only. Add the per-class pooling-and-broadcast rule and the two partial-group cases to plan.md and the LM-1 card. It is a short text edit and needs no second review round.
- **What can start immediately after F1:** `LM-1`. Its files are `h3/timing.py`, `h3/masks.py` and `generation/prepare.py:_native_workflow_sources`. None of them is held by `141/R1.3-sm` (`generation/managed_assets.py`) or `141/R1.4-sm` (`hooks.py`, `test_h3_pack_parity.py`). Folding in F6 and F7 now is cheap.
- **Before `LM-2`, `LM-3` and `LM-4` start:**
  - Record F3: wait for the `141/R1.4-sm` release and add `stages.py` to the serialized writers.
  - Record F4 (the superseded-golden list) and F8 (the setter-shape proofs).
  - Before `LM-4`, also correct F2 (node requirement and ports for `MiniMaxH3CustomKeyframesMasked`) and resolve F5 (drop or re-pin the schema).
- **Route:** `LM-1 → LM-2/LM-3/LM-4 → LM-5 → R` is otherwise sound. In practice LM-2, LM-3 and LM-4 take turns on the writers for `compile.py` and `h3/generation.py`. Only their fixtures can be built in parallel.

## Bounded re-check (F1 resolution)
- **Reviewer route:** fresh independent read-only `plan_judgment` (`aws/us.anthropic.claude-opus-5-5`, 31 Dec 2026).
- **Verdict: `ACCEPT`.** Verified F1 resolved in `plan.md:26-27` (grants pool by `max`, holds/restrictions pool by `min`, group-constant broadcast to `[R, Hv, Wv]` so `mask_temporal_reduce="max"` is an exact identity) and `tasks.md:9` (`LM-1` scope + partial-group hold and grant cases on frames 18–19 only).
