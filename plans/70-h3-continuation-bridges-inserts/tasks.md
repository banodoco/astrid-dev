# Tasks — H3 continuation, bridges and inserts

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** `CC-7a` … `CC-7d`, `CC-12`; the integrated review is [Plan 67 R](../67-h3-community-steering/tasks.md). CC-7a to CC-7d keep the ids they had in Plan 66, so research files and other plans still resolve.

**Critical path:** Plan 66 RS1 and CC-10, Plan 68 CC-4 → CC-7a (bounded full-canvas comparison inside its proof) → CC-7b and CC-7c in parallel → CC-7d → CC-12. Full-CI remediation CC-7d.1 depends on CC-7d and can proceed alongside CC-12; the integrated review is Plan 67 R (28 Nov 2026).

**Test inventory:** Bare test filenames are under `tests/packs/h3_av/` in astrid-agent. Run them from the Agent checkout with the pinned worker command `env/agent-pytest.sh <paths>`. Run only the files a card names, not the whole suite. Product paths are under `astrid/packs/h3_av/` unless given in full. Cards name functions, not line numbers: find each function with `grep -n` at dispatch, and re-check each caller and test list against the integrated code then. Every task is CPU only (D1). No task claims a machine, rents a GPU or spends money. Request identity was already broken once, in Plan 64 SR-1 (D4). When a task changes an emitted graph, regenerate its fixtures in the same commit and list each change with its reason. Do not add code to preserve an old digest.

**Execution units** (28 Nov 2026; at most three human engineering days each, including focused proof; estimates are planning figures):

| Unit | Cards | Days | Depends on | Route |
| --- | --- | ---: | --- | --- |
| 70-U1 Native prefix continuation, with bounded comparison | CC-7a | 1.5–2.5 | Plan 66 RS1, CC-10; Plan 68 CC-4 | S |
| 70-U2 Bridge with its native initializer | CC-7b | 1–2 | 70-U1 | S |
| 70-U3 Insert through the shared context helper | CC-7c | 0.75–1.5 | 70-U1 (not 70-U2) | S |
| 70-U4 Delete captured workflows after CPU parity, then recipe files | CC-7d, CC-12 | 1–2 | 70-U2, 70-U3, Plan 66 CC-5 | X |

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| CC-7a Prefix continuation: one unchanged video prefix at frame 0 plus one generated suffix | S | Plan 66 RS1, CC-10; Plan 68 CC-4 | `shared/generation.py` (one function for the prefix case, porting only the captured graph's active `start_mode='existing_video'` path: source frames and audio → `MiniMaxH3ExistingVideoMaskedContext` with `insert_frame=0` → `MiniMaxH3AssembleExtension`; not the generated-starter branch); `shared/timing.py` (reuse); `shared/prepare.py` and `shared/compose.py` continuation intervals. The captured workflows stay in place until CC-7d. Details below. | `test_continuation_timing.py`, `test_compile_generalized.py`, `test_native_v2_contract.py`. Cases listed below. Assert node inputs and edges, one shared size and 24 fps across source decode, target, assembler and mux, reference tags, the source audio binding, and exact prefix pixels and PCM through composition against a contrasting stand-in. No claim of output-quality parity. | [x] Agent 6adc9b79; merged-tree proof [46764672261](https://github.com/banodoco/astrid-agent/actions/runs/46764672261), 386 passed / 2 inherited failures / 12 deselected. Claims left: inherited reds, authorized oracle migrations in integrated Plan 67 R, live inference. |
| CC-7b Bridge between two placed clips | S | CC-7a | `shared/generation.py` (bridge lowering with `MiniMaxH3MaskedAVBridge` and `MiniMaxH3AssembleBridgeAudio`; not routed through the existing-video context node); `shared/prepare.py` (the gap and two kept intervals); `shared/compose.py`. | `test_compile_generalized.py`, `test_handle_build_compose.py`, `test_native_v2_contract.py`. The smallest symmetric bridge: a 39-frame kept tail of clip A, 63 generated frames, then a 39-frame kept head of clip B, for a 141-frame target. Verify the placement and ownership intervals, the generated middle, the bridge audio wiring and the exact composition of both clips. Refusals: either kept context not 39 + 51k frames; no generated middle; a timeline that can't map onto a valid H3 run. Never silently enlarge or shrink the user's gap. With the Character Swap adapter on, the graph has both the adapter LoRA and the Turbo LoRA in the model chain feeding the sampler, and the bridge nodes are unchanged. Inspect the graph only; no inference-quality claim. Follow the bridge contract in [Assembly](#functional-additions-assembly): one shared preserve count `n` with matching audio and video trims, and a test with longer unequal owners (120 and 90 frames, n = 39), repeated source trims and 39/12/39. | [x] Agent 910609ce; merged-tree proof [46769960438](https://github.com/banodoco/astrid-agent/actions/runs/46769960438), 448 passed / 2 inherited failures / 12 deselected. Claims left: inherited reds, integrated Plan 67 R, live inference. |
| CC-7c Insert a placed clip between generated time | S | CC-7a | `shared/generation.py` (insert lowering: `MiniMaxH3ExistingVideoMaskedContext` with a nonzero `insert_frame`, sharing CC-7a's context helper, then `MiniMaxH3AssembleInterior`); `shared/prepare.py`; `shared/compose.py`. | `test_compile_generalized.py`, `test_handle_build_compose.py`, `test_native_v2_contract.py`. An insert at frame 51 compiles, with the node's snapped `insert_frame` and `preserved_frames` outputs wired into `MiniMaxH3AssembleInterior` and the same crop, fps and source mapping as the context. Generated time exists on both sides. Exact source pixels and PCM are delivered over the insert. A requested offset that isn't a multiple of 51 (for example 34, or 50) is refused before compilation, with no silent snapping. A clip that doesn't fit the target is refused. | [x] Agent 45605ebb; merged-tree proof [46779051953](https://github.com/banodoco/astrid-agent/actions/runs/46779051953), 508 passed / 2 inherited failures / 12 deselected. Claims left: inherited reds, integrated Plan 67 R, live inference. |
| CC-7d Delete the captured continuation workflows and the `continuation` flag | X | CC-7a, CC-7b, CC-7c | `workflows/native_h3_continuation*/`; the captured-workflow dispatch in `shared/compile.py`; the `continuation` field in `schemas/request.v2.json` and `shared/request_v2.py`; `test_workflow_pair.py`, `test_workflow_model_urls.py`, `test_runtime_declaration_sync.py`, `test_release_runtime_guard.py`; continuation fixtures and their references. Deletion follows CPU proof alone (D3). Remove the flag only after a repository search shows no live caller depends on it. Continue the recorded unit branch `task/70/70-U4-r17`. | Those four test files, plus `test_continuation_timing.py` and `test_native_v2_contract.py`. List every old assertion as kept, replaced or dropped. Keep the assertions that still protect runtime declarations and bundle integrity, now against the new graph. No captured bundle is selectable afterwards. Prefix, bridge and insert all compile through the shared lowerings. | [x] merged 66e0aa827a87374067bc4493b9b7649c09daa710; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7444763429; proof https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7445118314; claims left: the single inherited exact-base model-lock failure reproduced by #47514455195; no new failures by ID. Signed: h3-p70-u4-author |
| CC-7d.1 Restore trusted finish context and migrate forced CC-7d fixtures | M | CC-7d | In `tests/packs/h3_av/test_handle_build_compose.py`, restore trusted host execution context for the three own bridge/insert finish IDs. Migrate exactly these ten fixtures to retained-captured inputs without changing assertions: `test_compile.py::test_compile_freezes_bundle_and_is_deterministic`; `test_compile_generalized.py::test_captured_compatibility_route_is_sealed[True]`; `test_continuation_minimum_source_context.py::test_h3_continuation_requires_39_selected_source_context_frames[39]`; both `test_speedup_v1_public.py::test_v1_continuation_binds_explicit_strength_and_sampler[False/True]` cases; `test_socket_assembly.py::test_captured_continuation_mask_claim_has_named_refusal_before_artifacts`; and the four `test_provider_identity_drift.py` cases described in the CC-7d.1 Class B note below. Before each migration, record exact old/new lines in READY-PROOF for Plan 67 R. Also add only the fourth retained-captured kind ruled by Lead #2696/7448112170: audio-bearing sources with measured audio rate other than 48 kHz at offset zero. Tests first on the exact base: keep `test_real_media_preflight.py::test_44100hz_continuation_and_preserve_only_keep_existing_admission` passing, plus add one 48 kHz audio-bearing offset-zero case and one missing/unknown-rate case that both remain native. Before any production edit, post the exact old/new classifier clause for `shared/prepare.py::_select_captured_continuation` for orchestrator review; wait for its approval. Do not widen to other rates or unmeasured audio. The two CC-8.1 finish IDs are supplied by Agent PR #737 after it merges; do not fix them separately. | Own Class A: `test_handle_build_compose.py::test_bridge_digest_handles_reach_public_build_and_exact_av_finish[False/True]` and `test_handle_build_compose.py::test_native_insert_digest_handle_reaches_build_and_exact_av_delivery`. Class B: the ten exact IDs in Scope. Classifier boundaries: `test_real_media_preflight.py::test_44100hz_continuation_and_preserve_only_keep_existing_admission` plus the new 48 kHz and missing/unknown-rate IDs, named in READY-PROOF. After #737 merges, also prove `test_handle_build_compose.py::test_cc8_digest_stills_reach_actual_build_finish_and_exact_av[chunk/frame]`. Run the six CC-7d files: `test_workflow_pair.py`, `test_workflow_model_urls.py`, `test_runtime_declaration_sync.py`, `test_release_runtime_guard.py`, `test_continuation_timing.py`, and `test_native_v2_contract.py`. | [x] merged 461dbd0a0ff237747696dfa758acdc16fbb13f8d; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7451679671; proof https://github.com/banodoco/astrid-agent/actions/runs/47609111476; claims left: Inherited test_workflow_model_urls.py::test_h3_workflow_model_urls_match_lock red on base run 47514455195; Plan 67 R named migration review and remaining full-plan CI by orchestrator; live inference unclaimed. |
| CC-12 Recipes, skill section and final trim | N | CC-7d, Plan 66 CC-5 | Recipe files for continue, bridge, insert and a guide inside a continuation; flip the bridge and insert rows from `unavailable`; amend `docs/design.md`. The skill section and final trim are written once in Plan 67 CS-8. | `test_skill_examples_admitted.py` and `tests/test_pack_declared_skills.py`; each recipe fills, dry-runs and compiles. The cold read is Plan 67 CS-8's. | [x] merged aea76cd64d5ab313f558f70db0d570893465a421; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7447920420; proof https://github.com/banodoco/astrid-agent/actions/runs/47586182047; claims left: Continuation-guide admission awaits the single Agent VibeComfy pin for MiniMaxH3AddGuide; live inference and Plan 67 CS-8 integrated review remain unproven; inherited model-lock failure on base run 47514455195 and full Plan 70 CI #47610625490 remain with orchestrator. |
| R Integrated review (at most 1 round): combined into the H3 programme's integrated review, [Plan 67 R](../67-h3-community-steering/tasks.md) (28 Nov 2026) | S | — | — | Plan 67 R checks this plan's completion list on the joined head of Plans 66, 68, 70 and 67. | [ ]; rounds used: 0 of 1 (the integrated review has not run; 66-U7's seven unplanned card reviews are not counted against it, Lead #2030 7308831362) (the combined review: U7 rounds 1-7, counted on Plan 67 R) |

**CC-7d.1 Class B selector note (orchestrator #7449943435):** The four provider-identity drift IDs are the two `test_continuation_host_lock_provenance_preserves_graph_and_absent_entry_admission` cases (one missing destination and one `digest is None`) plus the two `test_workflow_source_bytes_drift[*-continuation]` cases (DID NOT RAISE). Migrate their shared `_prepared('continuation')` source to be silent while preserving assertions. Record the exact old/new lines for Plan 67 R before each migration.

**CC-7e removal list:** Remove the fourth captured route added by CC-7d.1 (audio-bearing continuation source with measured non-48 kHz audio at offset zero) only when the later CC-7e card is authorized and its proof passes. This records the deferred removal; it does not authorize removal now.

**CC-8 dependency join:** Agent `release/16/plan-70` at `18a424c4efce38c53cc480b8e061412b60a2e1f3`; merged-tree [proof 46824960504](https://github.com/banodoco/astrid-agent/actions/runs/46824960504) and [both-parent gate](https://github.com/banodoco/astrid-dev/issues/2090#issuecomment-7337629140): 922 passed, 4 inherited failures, 12 default exclusions. Claims left: inherited failures, changed compilation artifact hashes, live inference, and integrated Plan 67 R review of the named migrations and product-preservation repair. Task branches retained for owner-directed cleanup.

## CC-7a detail

**Outcome.** A continuation is one video timeline item at frame 0 whose end comes before the canvas end. Astrid generates one audio-video suffix:
- the prepared prefix is delivered exactly;
- it uses the existing timing function, the requested canvas and the effective references;
- incompatible edits are refused before claim, naming the offending item.

The prefix's video and audio are exact, and no grant modifies either stream. Soft image, video or audio conditioning may be present if admitted on its own. Source audio is required in this first port. No route flag is added or kept.

**The node.** Prefix continuation is `MiniMaxH3ExistingVideoMaskedContext` with `insert_frame=0`. The captured graph's `MiniMaxH3StartMaskedContext(start_mode="existing_video")` is only a wrapper that calls it. The prefix output uses `MiniMaxH3AssembleExtension`.

**Lattice.** The kept prefix context is a joint audio-video boundary of 39 + 51k frames (39, 90, 141, …), chosen no larger than the requested, usable source and target lengths. Fewer than 39 usable frames is an error. The target's video length separately follows H3's 5 + 17k frame rule.

**First, before porting:** check whether prefix, insert and bridge can be prepared by CC-8's full-canvas source with the V2V node and the SR-5 audio mask, instead of the three context nodes. If the latent and masks are equivalent, use that one preparation and drop CC-7b and CC-7c as separate lowerings. If not, record why, keep all preparation choices in one function, and add table rows for each pair that can't share a job (for example a continuation with an exact end still). This is unverified. Compare initial samples in kept and generated regions, VAE temporal phase, audio feather and row weights; equal mask shapes or identical final pasted frames do not show the sampler inputs are equivalent. Use a hand-built full-canvas fixture; no Plan 68 CC-8 code. When the evidence is insufficient, keep the context lowerings and the explicit pair refusals.

**Before writing code,** list each difference between the ported graph and the captured graph's active Existing Video path. Compare inputs, edges, weights, settings, seeds and outputs, and give each difference a reason. Bypassed branches and preview nodes don't count. Intended differences:
- **References:** every declared reference is bound once, in declared order and tags, keeping the speaker-video binding. The capture duplicates one image into two slots, and the port doesn't.
- **Size:** the 0.5 MP selector goes; the requested canvas is used for the target latent, source decode and resize, assembler and mux.
- **Audio feather:** keep the captured 8-tick audio feather for model conditioning. Composition still restores the original prefix PCM exactly; never feather delivered source audio.

**Refusals, all before claim, naming the item:**
- no source audio: `prefix continuation requires source audio`;
- a source trim that doesn't start at the prefix origin: suggest an explicit timeline placement;
- a region edit, full-frame regeneration, regenerated prefix audio or fixed replacement on the prefix: name the grant and suggest two jobs;
- a timed guide that can't be mapped to the sampled segment: name the guide and why;
- no hidden padding and no silent substitution.

A still-only start belongs to Plan 64 SR-4 and CC-8.

**Cases.**
- The existing 120-frame prefix plus 24 new frames: a 73-frame raw extension, 39 context frames, 34 frames of capacity, 10 trimmed.
- 38 and 39-frame usable prefixes.
- One image versus two independent references.
- Three images plus a speaker clip at 512×288.
- **Character Swap with continuation:** a 39-frame prefix, 24 generated frames, one image reference with Character Swap's tag and order, and the Character Swap adapter plus the existing Turbo adapter. Assert:
  - both LoRAs are in the model chain, in the declared order, and the sampler receives that model;
  - `MiniMaxH3ExistingVideoMaskedContext` has `insert_frame=0` and shares the target latent;
  - the prefix assembly follows [Assembly](#functional-additions-assembly): raw AV is trimmed to the generated span before `MiniMaxH3AssembleExtension`, which has no preserved-count input;
  - the reference binding is unchanged.

  Use tiny mock graph assets; load no LoRA weights and run no ComfyUI. If CC-1.2 hasn't generalized adapters, this pair is a capability refusal instead.

**Not in this task:** more than one extension block per job. An endless-continuation skill submits bounded jobs one after another.

## CC-7 lattice summary

| Placement | Nodes | Lattice (Astrid's rule) |
| --- | --- | --- |
| Prefix at frame 0, then generated time | `ExistingVideoMaskedContext` (`insert_frame=0`), `AssembleExtension` | context 39 + 51k frames |
| Clip A, generated gap, clip B | `MaskedAVBridge`, `AssembleBridgeAudio` | each kept context 39 + 51k; target a valid 5 + 17k run; non-empty middle |
| Clip inside generated time | `ExistingVideoMaskedContext` (nonzero `insert_frame`), `AssembleInterior` | offset a multiple of 51 (where video and 40 Hz audio line up exactly); refused otherwise |

The node itself accepts insert offsets on multiples of 17 and rounds the audio position. Astrid's multiple-of-51 rule is deliberately stricter, so audio is never shifted.

## Functional additions

### Functional additions assembly

**Assembly (CC-7a, CC-7b).**
- **Map complete owners** to one raw segment.
- **Bridges:** bind a single common `n` with matching audio and video trims. Then either pass only `n`-frame windows to the bridge audio assembler, or assemble whole owners with explicit final timeline offsets. Full clips of 120 and 90 frames with n = 39 would otherwise give audio for 273 frames against 141 of video.
- **Prefix:** decode raw AV, and trim both streams to the generated span before `MiniMaxH3AssembleExtension`. For 120 + 24, select raw picture `[39,63)`, conform the decoded generated PCM to exactly 24 frames, then append, and assert 144 final frames. Preserve the exact prefix bytes after mux.
- **Port differences:** list the overlap policy and the loss of streamed decoding.
- **Trim nodes:** don't add a trim node with its defaults; select the requested span on absolute boundaries or conform explicitly.

### Functional additions clocks

**Clocks (Plan 66 CC-9, CC-7, Plan 68 CC-8).** Map delivered spans into sampled segments explicitly. In a 120 + 24 continuation, delivered frame 143 is raw frame 62, because raw 0 is delivered 81; a guide at delivered 80 is outside the sampled segment and is refused, cropped or kept as stated. Infer the shot duration from measured placements, or require `duration` for circular expressions. Record the local frame and tick, and rebase guides. Derive stored and selected take spans from ownership: the default drop on 120 + 24 selects `[120,144)` from the stored `[0,144)`, and keep selects the whole file. Bridges and inserts don't inherit prefix drop. The Plan 59 take reader currently identifies continuation from the flag CC-7d deletes; move it to ownership in CC-7d.
