# Tasks — Every renderer visible in the editor

[Plan](plan.md) · [Inputs](inputs.md)

This file is the manager's master document ([manager](../../agent/roles/manager.md)): each Progress cell is current state plus ids, at most 600 characters, with narrative in the post it cites. A draft can use a short outline with unknowns. Before dispatch, every task needs one bounded outcome, its input and deliverable, dependencies, a suitable route, and focused proof given as the exact command a worker runs. Name source identity where one task consumes another project's output. Reuse the prior-art and source identities in [inputs.md](inputs.md); don't repeat them.

**Task ids:** `PV-1` … `PV-7`.

**Critical path:** PV-1 → PV-2 → PV-3 → PV-4 → PV-7 → R. PV-5 and PV-6 run in parallel after PV-1.

**Test inventory** (re-check against the code at dispatch):
- astrid-app: the `TimelineRenderer`, `VisualClip` and `derivedAssetRegistry` tests, and Plan 128 PR-12's tests.
- astrid-agent: Plan 128's window-renderer and capture tests, and the rendering pack's action tests (`grep -rl "packs/rendering/actions" tests/`).

**Keep the table whole:** workflow tools read only the rows directly under the header, so give each row its own bare id (`AB-3`, not a link, and never an id used above), put no blank line, note, phase heading or status history inside the table (write those below it), and write no `|` in a cell, escaped or not (write `or`). The `task-table-integrity` check enforces this on changed task files.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| PV-1 Preview quality: the window request carries `quality: preview` (a scale factor and the renderer's fast settings, declared in its registration); the capture key adds the quality, so preview and final copies never collide | X | none (consumes Plan 128 PR-1 and PR-11) | astrid-agent the window-request builder and capture key from Plan 128 (`ffmpeg/elements.py`), the contract section in `docs/contracts/render-backend-v1.md` | Tests: a preview request renders at the declared scale; a preview and a final copy of the same clip have different keys and both are listed | [ ] |
| PV-2 Background preview action: a `rendering` pack action renders preview windows for one timeline revision, only for clips without a live preview whose current fingerprint has no preview copy; it reports progress per clip and stops cleanly when cancelled | X | PV-1 | astrid-agent `astrid/packs/rendering/actions/` (new preview action), `astrid/packs/rendering/pack.yaml` | Tests with a stub window renderer: the action renders only the missing clips, reports progress, and leaves no partial copy when cancelled mid-window | [ ] |
| PV-3 Trigger after commits: after a successful commit that changes a clip without a live preview, the app admits the preview task for the new revision after a short debounce (default 2 s), and cancels an older preview task for the same clip | X | PV-2 | astrid-app the commit-success path and a small preview scheduler module; Runtime routes used as they are (`admitTask`, `cancelTask`) | App tests with a fake client: one edit admits one task after the debounce; two quick edits admit one task and cancel none, or cancel the first if already admitted; an edit to a live clip type admits nothing | [ ] |
| PV-4 Clip states: the Player shows "Rendering preview" with task progress, the ready preview, "Out of date" over the last preview while a newer one renders, and the renderer's error on failure (extends Plan 128 PR-12) | X | PV-3 | astrid-app `TimelineRenderer.tsx` and `VisualClip.tsx` (material status from task progress), the placeholder component | App tests for the four states from a fake task stream; Plan 128 PR-12's tests still pass | [ ] |
| PV-5 Alpha in browsers: alpha preview copies are written as WebM VP9 with alpha for Chrome and HEVC with alpha for Safari, and the app picks by browser; opaque copies stay H.264 | X | PV-1 | astrid-agent the capture transcode (Plan 128 PR-11 code), astrid-app the source selection | Fixture: a semi-transparent Python element over a coloured base; a frame grab in headless Chromium shows the base through the element; the Safari path is checked on the release's macOS qualification row, not here | [ ] |
| PV-6 Author guidance: the "Add a renderer to Astrid" guide (Plan 128 PR-9) gains "prefer a live browser preview; otherwise declare a rendered preview and its fast settings", and the placeholder and state wording is final | T | PV-1 | astrid-agent the guide; astrid-app the state copy only | The docs reference check reports no new errors; a screenshot of the four states is in the plan's evidence folder | [ ] |
| PV-7 Fixture proof: on Plan 128's fixture, editing the world's parameters shows the progress state and then the new preview with no manual render; two quick edits complete one preview | N | PV-4, PV-5 | astrid-app and astrid-agent tests only (an end-to-end test against a local Runtime, integration-marked) | The integration test, with timings recorded in the plan's evidence folder | [ ] |
| R Review rounds (at most 1, agreed with the owner) | S | all other tasks | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md), run by the plan's manager: findings become rows `R<round>.<n>` added directly below this one, each with route, scope, dependencies and proof; publishing or closing waits for them | rounds used: 0 of 1 |

Total review budget: at most 1 round.
