# Tasks — H3 guides and exact stills

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** `CC-4`, `CC-4.1`, `CC-8`, `CC-11`, `CC-12`. CC-4 and CC-8 keep the ids they had in Plan 66, so research files and other plans still resolve.

**Critical path:** Plan 66 RS1 and CC-3 → CC-4 → (with Plan 66 CC-10) CC-8 → CC-11. Timed guide examples additionally need CC-4.1 and the Agent VibeComfy pin merged to `release/17/main` before CC-12. Plan 70 needs only CC-4.

**Test inventory:** Bare test filenames are under `tests/packs/h3_av/` in astrid-agent. Run them from the Agent checkout with the pinned worker command `env/agent-pytest.sh <paths>`. Run only the files a card names, not the whole suite. Product paths are under `astrid/packs/h3_av/` unless given in full. Cards name functions, not line numbers: find each function with `grep -n` at dispatch, and re-check each caller and test list against the integrated code then. Every task is CPU only (D1). No task claims a machine, rents a GPU or spends money. Request identity was already broken once, in Plan 64 SR-1 (D4). When a task changes an emitted graph, regenerate its fixtures in the same commit and list each change with its reason. Do not add code to preserve an old digest.

**Execution units** (28 Nov 2026; at most three human engineering days each, including focused proof; estimates are planning figures):

| Unit | Cards | Days | Depends on | Route |
| --- | --- | ---: | --- | --- |
| 68-U1 Timed soft guides through H3's one assembler | CC-4 | 1–1.5 | Plan 66 RS1, CC-3 | X |
| 68-U2 Full-canvas stills and exact holds | CC-8 | 1.5–2.5 | 68-U1, Plan 66 CC-10 | S |
| 68-U3 Exact-still examples and design notes | CC-11 | 0.5–1 | 68-U2, Plan 66 CC-5 | N |
| 68-U4 Stock AddGuide provider catalog support | CC-4.1 | 0.5 | CC-4 | X |
| 68-U5 Timed guide recipes after provider pin | CC-12 | 0.5 | CC-4.1 | N |


| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| CC-4 Guides: soft image, clip or audio at a frame | X | Plan 66 RS1, CC-3 | `schemas/request.v2.json` and `shared/request_v2.py`: a new `role: guide` (timeline items stay exact; `hard` and `latent_pin` are read as today); `shared/generation.py`: one function that chains `MiniMaxH3AddGuide` per guide; capability rows; the guide's dry-run fields. Details below. | `test_generation.py`, `test_native_v2_contract.py`. Separate cases: a last-frame still; an interior clip; a 1-frame image guide; a clip that would overrun the canvas (refused); audio cropped to the remaining ticks; an audio guide starting past the audio track (refused); image and audio guides at the same frame; a guide beside an exact placement. An off-lattice shot where the sampled and delivered ends differ binds `at: -1` to the last delivered frame. The dry run lists each guide as soft. | [x] merged af9e90842c8e88a78a21460de4195f27d96bf720 |
| CC-8 Exact stills at any frame | S | CC-4, Plan 66 CC-10 | `shared/prepare.py` (build a full-canvas source from placed stills and gaps); `shared/generation.py` (freeze each still's H3 time chunk in the noise mask); composition by occurrence comes from Plan 66 CC-10; capability rows; the still's dry-run fields. Details below. | `test_native_masked_edit.py`, `test_handle_build_compose.py`, `test_native_v2_contract.py`. Separate cases: a still at frame 0; a still at frame 51 (a single-frame chunk); a still at frame 61; a still at the last delivered frame, in a request whose rounded H3 length is longer than the delivered length; stills at both 0 and the end with generated time between. Use different first, last and stand-in pixels. Decoded output equals each still on its held frames; generated frames come from the stand-in; audio is generated. The dry run shows each still's requested frame, snapped chunk, delivered hold, occurrence and source offset. Two exact items over the same frames on the same stream are refused. Two stills whose holds fall in one latent chunk (for example frames 61 and 62, both in `[60,64)`) are refused, naming both. Exactness is checked as in [Exact delivery](../66-h3-composable-core/tasks.md#functional-additions-exact). | [x] merged 89da84e87cdf6945dbd6c5de027c4ab7704dbbe7 |
| CC-8.1 Restore trusted finish context and migrate the modality fixture | S | CC-8 | Agent test-only repair: supply the host trusted build context in the CC-8 `finish` test, matching `tests/core/generation/test_h3_local_admission.py`; in `tests/packs/h3_av/test_character_swap.py`, change only the `[modality]` fixture canvas and video-track durations from `1/24` to `5/24`, retaining frame 0 and the assertion. Do not weaken production admission or edit the pack-neutral allowlist. Check every other `_resolved_job` caller for the same short-canvas assumption by exact test IDs. | The two `test_cc8_digest_stills_reach_actual_build_finish_and_exact_av` IDs (`[chunk]`, `[frame]`); `test_resolved_job_seals_lowering_discriminators_and_reloads[modality]`; exact IDs for other `_resolved_job` callers found by the assigned author; then the CC-8 selectors `test_native_masked_edit.py`, `test_handle_build_compose.py` and `test_native_v2_contract.py`. Compare failure IDs against the recorded base; no new failures. | [ ] |
| CC-11 Exact still recipes and design notes | N | CC-4, CC-8, Plan 66 CC-5 | Add the start/end exact-image and exact mid-shot still recipes under `astrid/packs/h3_av/docs/recipes/`; flip only the off-zero still row from `unavailable`; amend `docs/design.md`. The skill section is written once in Plan 67 CS-8. Timed guide recipes and the `role: guide` capability row moved to CC-12. | `test_skill_examples_admitted.py` and `tests/test_pack_declared_skills.py`; each recipe fills, dry-runs and compiles. The cold read is Plan 67 CS-8's. | [ ] holder: h3-p68-cc11-author; candidate 21d21a26739a57d1eb0e313e47a2bdf63815ef75; proof 47533042985 passed; waiting for Plan 68 integration |
| CC-4.1 Stock MiniMaxH3AddGuide in VibeComfy | X | CC-4 | In `banodoco/VibeComfy`, add official stock `MiniMaxH3AddGuide` recognition in `_defs.py`, `_install.py` `CORE_COMFY_CLASSES`, and `custom_nodes.lock`, from ComfyUI `6bfaacc6` `nodes_minimax_h3.py` lines 165–171. No other changes. Continue the existing `task/68/vc-addguide` author branch where applicable. | VibeComfy focused catalog/schema/install selectors plus an Agent dry-run-and-compile case against the new VibeComfy SHA. | [x] merged 9d176376d809e08d4208d1521c205dc69696c92f; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2823#issuecomment-7441900882; proof https://github.com/banodoco/astrid-dev/issues/2823#issuecomment-7447463432; claims left: Agent pin landing/merge plus live inference |
| CC-12 Timed guide recipes and availability | N | CC-4, CC-8, Plan 66 CC-5, CC-4.1 | Add the guided-end and soft-keyframe recipes; flip the `role: guide` capability row from `unavailable`. Do not change providers, the pack-neutral allowlist, or the shared skill section. | `test_skill_examples_admitted.py` and `tests/test_pack_declared_skills.py`; each recipe fills, dry-runs and compiles. | [ ] blocked: wait for proven CC-4.1 and its Agent pin to merge into `release/17/main`; holder: h3-p68-cc12-author |

CC-4 evidence: historical candidate branch `task/68/68-U1` at `af9e90842c8e88a78a21460de4195f27d96bf720` is ancestral to Plan 68 head `9c7023842f95555c66f91ba9ab259a85f5f44bea`. Hosted focused run [47506977366](https://github.com/banodoco/astrid-agent/actions/runs/47506977366) on that plan head: `test_generation.py` 84 passed, 1 accepted inherited failure, 1 deselected; `test_native_v2_contract.py` 61 passed, 4 deselected. Every CC-4 guide case passed. The sole failure, `test_generation_assets_use_recipe_lock_revisions` (38 vs 5), is the accepted inherited baseline failure (#2823/7422597317); deselected source-free/audio cases are outside CC-4.

CC-8 evidence: historical candidate branch `task/68/68-U2` at `89da84e87cdf6945dbd6c5de027c4ab7704dbbe7` is ancestral to Plan 68 head `9c7023842f95555c66f91ba9ab259a85f5f44bea`. Hosted focused run [47519371506](https://github.com/banodoco/astrid-agent/actions/runs/47519371506) on the exact plan head: `test_native_masked_edit.py` 71 passed; `test_handle_build_compose.py` 3 passed; `test_native_v2_contract.py` 61 passed, 4 deselected (source-free/audio cases outside CC-8). All CC-8 still-hold, decoded-output, refusal and dry-run cases passed.

## CC-4 detail

- **`role: guide`** is the only soft placed item: an image, video or audio occurrence at a zero-based 24 fps frame (`at.seconds` converts to that frame grid). Timeline media stay exact, whether `hard` is omitted or false, so old requests keep their meaning.
- **`edit.guides`** keeps its existing meaning: it points at reference occurrences.
- **`at: -1`** means the last delivered frame. Preparation resolves it to `delivered_frame_count - 1` and binds that positive index. Never pass `-1` to the node: the node resolves negative indices against the sampled latent, which can include trimmed frames.
- **Wiring:** chain one `MiniMaxH3AddGuide` per guide, in normalized occurrence order. Each reuses the same target latent and feeds its output conditioning to the next. Connect the video VAE for image and video guides, and the audio VAE for audio guides.
- **Clip guides** follow the node's rules:
  - 1–4 frames use only the first frame;
  - 5 or more frames are cropped down to the largest of 5, 22, 39 and so on;
  - a retained clip that runs past the target is refused.
- **Audio guides** are cropped to the remaining 40 Hz latent ticks. One starting past the audio track is refused.
- **The dry run** records the requested position, the resolved frame, the retained image-frame count and the audio crop.
- **Exact owners.** Guides are soft conditioning only; exact delivered pixels or samples come from composition. A guide may share a frame with an exact placement. Two exact owners of the same stream and span are still refused.
- **One function.** Keep the guide lowering as one function that takes the ordered guides and returns conditioning, so a later schedule over denoising progress wraps it without changing it. Two guides of the same type on one frame are refused.
- **Recipes this enables:** a guided end, or soft keyframes. For exact stills at any frame, see CC-8.

## CC-8 detail

Composition reads the ownership map and the media files, and imports nothing else from the pack.

- **How H3 chunks time.** The model's video latent uses frame chunks of 1, 4, 4, 4, 4, repeating (`comfy/ldm/minimax/model.py` `FRAME_PER_TOKEN`). The chunks are `[0,1)`, `[1,5)`, `[5,9)`, `[9,13)`, `[13,17)`, then the pattern repeats from 17. So frames 0, 17, 34, 51, … are single-frame chunks, and every other frame sits in a 4-frame chunk; frame 61, for example, is in `[60,64)`. The V2V mask takes the maximum over each chunk, so the model can only be told to keep a whole chunk.
- **`hold: chunk` (the default).** A placed still at a single-frame chunk holds one frame. At any other frame N, it snaps to the chunk containing N and holds for 4 frames, about 1/6 s. At the end of the output, the delivered hold is clipped to the last delivered frame, while the full latent chunk stays frozen.
- **`hold: frame`.** Keep the chunk's other frames generatable: place the still as a soft guide at N and paste it exactly on frame N alone. The dry run warns that a small jump is possible. Do not freeze the whole chunk and then call its other frames generated.
- **Preparation** builds a full-canvas source at the target size, from the placed stills and any declared source media. Gaps can hold stand-in pixels, because composition supplies the final generated pixels there. Keep the requested, H3-rounded and delivered frame counts separate, and never treat padding frames as delivered.
- **Composition** uses Plan 66 CC-10 (by occurrence, with exact delivery). A still's one frame repeats over its delivered span; a still never owns audio.
- **Refusals.** Two exact owners of the same stream are refused, even if they come from the same asset.
- **The dry run** lists each still's requested frame, snapped chunk, delivered hold, occurrence and source offset.
- **Recipes this enables:** start and end on exact images; exact keyframes mid-shot.
- **Not in this task:** exact stills inside a continuation prefix ([Plan 70](../70-h3-continuation-bridges-inserts/tasks.md) CC-7a).
