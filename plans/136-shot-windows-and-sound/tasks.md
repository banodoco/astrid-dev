# Tasks — Trim a shared shot and keep its sound in sync

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** SWN-1 onward. **Critical path:** SWN-1 and SWN-2 → RS1 → parallel edit and projection changes → SWN-7 → R. Both reference cases can start independently after authorization.

**Test inventory:** Use Agent pytest and App Vitest from their respective roots. The rows name existing files to extend. SWN-7 adds an integrated synthetic case to the managed-render tests.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| SWN-1 Reproduce the second-use cut | N | none | Agent `tests/editing_conformance/test_doc_patch_occurrence_history.py` and `test_commit_v2_validation.py` beside it | `python -m pytest -q tests/editing_conformance/test_doc_patch_occurrence_history.py tests/editing_conformance/test_commit_v2_validation.py` records both boundary pairs, wrong-use control and unchanged history on refusal. | [ ] |
| SWN-2 Capture the two audio intentions | N | none | Dev `plans/136-shot-windows-and-sound/evidence/audio.md` and synthetic vectors | `python3 scripts/astrid_dev.py check` plus read back two distinct tones on identically keyed child tracks. Reverse order at fixed times. Specify explicit bus, free score and linked clap controls. | [ ] |
| RS1 Review the mapping (at most 1 round) | S | SWN-1, SWN-2 | Read-only design review of both traces, cross-client invariants and historical reader behavior | Show where exact time, sharing and the inverse live. Identify a representable guarded request or hold the affected implementation. Name any shared schema writer. | [ ] |
| SWN-3 Save the chosen window | X | RS1 | Agent `astrid/sdk/timeline/validation.py` and `_doc_patch.py` in the same folder plus SWN-1 tests. Cross-module child invariants | Repeat SWN-1. B shortens once with A and the child intact. A newly overlong child still fails. A stale selection cannot write. Undo restores the original window. | [ ] |
| SWN-4 Bind the editor gesture | N | RS1 | App `src/tools/video-editor/commands/clipTrimGesture.ts` and `clipTrimCapture.ts` | `npm run test:app -- src/tools/video-editor/commands/clipTrimGesture.test.ts src/tools/video-editor/commands/clipTrimCapture.test.ts` checks target B, basis, window, source in and cancellation against RS1 examples. | [ ] |
| SWN-5 Project Agent audio | N | RS1 | Agent `astrid/core/timeline/shot_composition_projection.py` | `python -m pytest -q tests/timeline/test_shot_composition_projection.py` checks order reversal, explicit shared routing, mute, gain and offset vectors. | [ ] |
| SWN-6 Project editor audio | N | RS1 | App `src/tools/video-editor/data/shotCompositionProjection.ts` | `npm run test:app -- src/tools/video-editor/data/shotCompositionProjection.test.ts` matches the same vectors, including a parent lane name collision and two distinct revisions. | [ ] |
| SWN-7 Verify the installed edit | X | SWN-3, SWN-4, SWN-5, SWN-6 | Agent `tests/packs/rendering/test_managed_timeline_render.py` and Dev `plans/136-shot-windows-and-sound/evidence/join.md`. Cross-client retry and timing | `python -m pytest -q tests/packs/rendering/test_managed_timeline_render.py` plus the installed sequence below. Record the exact build, output hashes, commands and mismatches. | [ ] |
| R Review the combined result (at most 1 round) | S | SWN-7 | Read-only independent review | Replay a deliberately swapped ID and a shifted clap. Both must fail the comparison. Confirm compatibility and consumer evidence. | rounds used: 0 of 1 |

## Installed sequence

Use [Café twice](../130-adopt-open-timeline-format/authoring.md) at 24 fps with the source in at frame 24. Frames 71, 72, 131 and 132 must show 95, 24, 83 and black. Compare 288,000 score samples per channel. Drop the reply, retry with the same key and verify one receipt, then undo and restore picture at 132. Use a separate fixture with a 1.001 s source shift at 30000/1001 fps. The clap follows picture by exactly 30 frames while the score remains fixed. Repeat 100 one-frame moves at 24000/1001 against one absolute move and check historical playback.

Draft cards. Pin test commands on the selected base before claims. Paths are relative to the named repository and include the named tests. Each plan owner integrates disjoint changes serially and repeats the combined checks on the resulting tree. No project here starts a lane or changes a live project.
